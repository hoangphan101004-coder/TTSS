// Tấn công từ điển SHA-256 — bản tuần tự và bản song song OpenMP.
// Tương thích định dạng dữ liệu của repo TTSS: từ điển JSONL (mỗi dòng một
// chuỗi JSON ASCII 0..55 byte), mã đích 64 ký tự hex, khớp theo digest đầy đủ.
//
//   Biên dịch:  g++ -O3 -fopenmp dict_attack.cpp -o dict_attack
//   Chế độ:
//     gen    <out.jsonl> <N> <seed> [pos]   tạo từ điển thử (pos=first|middle|last|absent)
//     search <in.jsonl>  <target_hex> [threads]
//     bench  <in.jsonl>  <target_hex> [t1,t2,...]   tuần tự + OpenMP, in S và E
//
// Ghi chú: bản này do nhóm tự cài để so sánh với bản Python (ProcessPool),
// chỉ dùng số liệu đo thật; không tạo số liệu giả.

#include "sha256.hpp"

#include <cstdio>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
#include <random>
#include <algorithm>
#include <chrono>
#include <limits>
#include <omp.h>

using Clock = std::chrono::steady_clock;

// Một ứng viên: con trỏ vào vùng byte chung + độ dài (kiểu CSR, tránh cấp phát lẻ).
struct Dict {
    std::vector<uint8_t> payload;      // mọi byte nối liền nhau
    std::vector<size_t>  offsets;      // vị trí bắt đầu ứng viên i
    std::vector<uint32_t> lengths;     // độ dài ứng viên i
    size_t size() const { return lengths.size(); }
};

static const size_t NOT_FOUND = std::numeric_limits<size_t>::max();

// --- Phân tích một chuỗi JSON (đủ cho dữ liệu do generate_data tạo ra) -------
// Hỗ trợ \" \\ \/ \b \f \n \r \t và \uXXXX (ứng viên ASCII nên cp luôn < 128).
static bool parse_json_string(const std::string& line, std::string& out) {
    size_t i = 0, n = line.size();
    while (i < n && (line[i] == ' ' || line[i] == '\t' || line[i] == '\r' || line[i] == '\n')) ++i;
    if (i >= n || line[i] != '"') return false;
    ++i;
    out.clear();
    while (i < n) {
        char c = line[i++];
        if (c == '"') return true;
        if (c == '\\') {
            if (i >= n) return false;
            char e = line[i++];
            switch (e) {
                case '"': out.push_back('"'); break;
                case '\\': out.push_back('\\'); break;
                case '/': out.push_back('/'); break;
                case 'b': out.push_back('\b'); break;
                case 'f': out.push_back('\f'); break;
                case 'n': out.push_back('\n'); break;
                case 'r': out.push_back('\r'); break;
                case 't': out.push_back('\t'); break;
                case 'u': {
                    if (i + 4 > n) return false;
                    unsigned cp = 0;
                    for (int k = 0; k < 4; ++k) {
                        char h = line[i++]; cp <<= 4;
                        if (h >= '0' && h <= '9') cp |= unsigned(h - '0');
                        else if (h >= 'a' && h <= 'f') cp |= unsigned(h - 'a' + 10);
                        else if (h >= 'A' && h <= 'F') cp |= unsigned(h - 'A' + 10);
                        else return false;
                    }
                    out.push_back(char(cp & 0xFF));   // ứng viên là ASCII
                    break;
                }
                default: return false;
            }
        } else {
            out.push_back(c);
        }
    }
    return false;  // thiếu dấu " đóng
}

static Dict load_candidates(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in) { std::fprintf(stderr, "Không mở được %s\n", path.c_str()); std::exit(2); }
    Dict d;
    std::string line, value;
    size_t lineno = 0;
    while (std::getline(in, line)) {
        ++lineno;
        if (line.empty()) continue;
        if (!parse_json_string(line, value)) {
            std::fprintf(stderr, "Dòng %zu: không phải chuỗi JSON hợp lệ\n", lineno);
            std::exit(2);
        }
        if (value.size() > 55) {
            std::fprintf(stderr, "Dòng %zu: ứng viên dài quá 55 byte\n", lineno);
            std::exit(2);
        }
        d.offsets.push_back(d.payload.size());
        d.lengths.push_back(uint32_t(value.size()));
        d.payload.insert(d.payload.end(), value.begin(), value.end());
    }
    return d;
}

static sha256::Digest parse_target_hex(const std::string& hex) {
    if (hex.size() != 64) { std::fprintf(stderr, "Mã đích phải có đúng 64 ký tự hex\n"); std::exit(2); }
    sha256::Digest t;
    for (int i = 0; i < 32; ++i) {
        auto nib = [&](char h) -> int {
            if (h >= '0' && h <= '9') return h - '0';
            if (h >= 'a' && h <= 'f') return h - 'a' + 10;
            if (h >= 'A' && h <= 'F') return h - 'A' + 10;
            std::fprintf(stderr, "Mã đích có ký tự không phải hex\n"); std::exit(2);
        };
        t[i] = uint8_t((nib(hex[2*i]) << 4) | nib(hex[2*i+1]));
    }
    return t;
}

// --- Bản tuần tự: quét hết, trả chỉ số khớp nhỏ nhất ------------------------
static size_t search_serial(const Dict& d, const sha256::Digest& target) {
    size_t first = NOT_FOUND;
    for (size_t i = 0; i < d.size(); ++i) {
        sha256::Digest h = sha256::hash(d.payload.data() + d.offsets[i], d.lengths[i]);
        if (std::memcmp(h.data(), target.data(), 32) == 0 && i < first) first = i;
    }
    return first;
}

// --- Bản song song OpenMP: cùng phép băm, gộp bằng reduction min ------------
// Mỗi luồng ghi vào biến rút gọn riêng (OpenMP tự tạo bản sao), cuối vòng
// OpenMP gộp bằng phép min — tương đương reduction trong bản Python/GPU,
// nhưng các luồng chia sẻ bộ nhớ nên không phải sao chép dữ liệu.
static size_t search_openmp(const Dict& d, const sha256::Digest& target, int threads) {
    size_t first = NOT_FOUND;                 // phần tử trung hoà của phép min
    const size_t n = d.size();
    #pragma omp parallel for num_threads(threads) schedule(static) reduction(min:first)
    for (long long i = 0; i < (long long)n; ++i) {
        sha256::Digest h = sha256::hash(d.payload.data() + d.offsets[i], d.lengths[i]);
        if (std::memcmp(h.data(), target.data(), 32) == 0 && (size_t)i < first)
            first = (size_t)i;
    }
    return first;
}

// --- Chế độ tạo dữ liệu thử (để chạy được mà không cần repo Python) ---------
static int do_gen(int argc, char** argv) {
    if (argc < 5) { std::fprintf(stderr, "gen <out.jsonl> <N> <seed> [pos]\n"); return 2; }
    std::string out = argv[2];
    long long N = std::atoll(argv[3]);
    unsigned seed = (unsigned)std::strtoul(argv[4], nullptr, 10);
    std::string pos = (argc >= 6) ? argv[5] : "absent";
    if (N < 3) { std::fprintf(stderr, "N phải >= 3\n"); return 2; }

    const char* ALPHA = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    std::mt19937 rng(seed);
    std::uniform_int_distribution<int> lenD(1, 55), chD(0, 61);

    long long anchor = -1;
    if (pos == "first") anchor = 0;
    else if (pos == "middle") anchor = N/2;
    else if (pos == "last") anchor = N-1;
    std::string planted = "TARGET-" + std::to_string(seed);  // chuỗi đích cấy vào

    std::ofstream f(out, std::ios::binary);
    if (!f) { std::fprintf(stderr, "Không ghi được %s\n", out.c_str()); return 2; }
    for (long long i = 0; i < N; ++i) {
        std::string s;
        int len = lenD(rng);
        for (int k = 0; k < len; ++k) s.push_back(ALPHA[chD(rng)]);
        if (i == anchor) s = planted;
        // Mọi ký tự ở đây đều an toàn trong JSON (chữ, số, dấu -).
        f << '"' << s << "\"\n";
    }
    sha256::Digest dig;
    if (anchor >= 0) dig = sha256::hash((const uint8_t*)planted.data(), planted.size());
    else {
        std::string miss = "NO-SUCH-CANDIDATE-" + std::to_string(seed);
        dig = sha256::hash((const uint8_t*)miss.data(), miss.size());
    }
    std::string hex; char buf[3];
    for (uint8_t b : dig) { std::snprintf(buf, sizeof buf, "%02x", b); hex += buf; }
    std::printf("Đã tạo %lld ứng viên vào %s\n", N, out.c_str());
    std::printf("pos=%s  target_hex=%s\n", pos.c_str(), hex.c_str());
    return 0;
}

static std::string digest_hex(const sha256::Digest& d) {
    std::string hex; char buf[3];
    for (uint8_t b : d) { std::snprintf(buf, sizeof buf, "%02x", b); hex += buf; }
    return hex;
}

static int do_search(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "search <in.jsonl> <target_hex> [threads]\n"); return 2; }
    Dict d = load_candidates(argv[2]);
    sha256::Digest target = parse_target_hex(argv[3]);
    int threads = (argc >= 5) ? std::atoi(argv[4]) : omp_get_max_threads();

    auto t0 = Clock::now();
    size_t idx = search_openmp(d, target, threads);
    auto t1 = Clock::now();
    double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();

    if (idx == NOT_FOUND) std::printf("Không tìm thấy (%zu ứng viên, %d luồng, %.3f ms)\n", d.size(), threads, ms);
    else std::printf("Khớp tại chỉ số %zu (%zu ứng viên, %d luồng, %.3f ms)\n", idx, d.size(), threads, ms);
    return 0;
}

// --- Chế độ benchmark: tuần tự + OpenMP nhiều mức luồng, in S và E ----------
static double median(std::vector<double>& v) {
    std::sort(v.begin(), v.end());
    size_t n = v.size();
    return (n % 2) ? v[n/2] : 0.5 * (v[n/2 - 1] + v[n/2]);
}

static int do_bench(int argc, char** argv) {
    if (argc < 4) { std::fprintf(stderr, "bench <in.jsonl> <target_hex> [t1,t2,...]\n"); return 2; }
    Dict d = load_candidates(argv[2]);
    sha256::Digest target = parse_target_hex(argv[3]);

    std::vector<int> threads;
    if (argc >= 5) {
        std::stringstream ss(argv[4]); std::string tok;
        while (std::getline(ss, tok, ',')) if (!tok.empty()) threads.push_back(std::atoi(tok.c_str()));
    } else {
        threads = {1, 2, 4};
        int mx = omp_get_max_threads();
        if (std::find(threads.begin(), threads.end(), mx) == threads.end() && mx > 4) threads.push_back(mx);
    }

    const int WARMUP = 3, REPEAT = 7;
    std::printf("N = %zu ứng viên   |   %d lượt làm nóng + %d lượt đo (lấy trung vị)\n\n",
                d.size(), WARMUP, REPEAT);

    // Tuần tự (mốc để tính tăng tốc).
    size_t ref_idx = 0;
    std::vector<double> st;
    for (int r = 0; r < WARMUP + REPEAT; ++r) {
        auto a = Clock::now(); size_t idx = search_serial(d, target); auto b = Clock::now();
        if (r == 0) ref_idx = idx;
        if (r >= WARMUP) st.push_back(std::chrono::duration<double, std::milli>(b - a).count());
    }
    double serial_ms = median(st);
    std::printf("%-10s %12s %10s %10s %8s\n", "Cấu hình", "Thời gian(ms)", "S", "E", "Khớp");
    std::printf("%-10s %12.3f %10s %10s %8s\n", "tuần tự", serial_ms, "1.000", "-",
                ref_idx == NOT_FOUND ? "none" : std::to_string(ref_idx).c_str());

    bool all_ok = true;
    for (int p : threads) {
        std::vector<double> pt;
        size_t pidx = 0;
        for (int r = 0; r < WARMUP + REPEAT; ++r) {
            auto a = Clock::now(); size_t idx = search_openmp(d, target, p); auto b = Clock::now();
            if (r == 0) pidx = idx;
            if (r >= WARMUP) pt.push_back(std::chrono::duration<double, std::milli>(b - a).count());
        }
        double ms = median(pt);
        double S = serial_ms / ms;
        double E = S / p;
        bool ok = (pidx == ref_idx);
        all_ok = all_ok && ok;
        std::printf("%-8dL %12.3f %10.3f %9.1f%% %8s\n", p, ms, S, E * 100.0,
                    ok ? "đúng" : "SAI");
    }
    std::printf("\nMã đích: %s\n", digest_hex(target).c_str());
    std::printf("Đối chiếu chỉ số khớp giữa song song và tuần tự: %s\n",
                all_ok ? "tất cả trùng khớp" : "CÓ SAI LỆCH");
    return all_ok ? 0 : 1;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr,
            "Cách dùng:\n"
            "  %s gen    <out.jsonl> <N> <seed> [first|middle|last|absent]\n"
            "  %s search <in.jsonl>  <target_hex> [threads]\n"
            "  %s bench  <in.jsonl>  <target_hex> [t1,t2,...]\n",
            argv[0], argv[0], argv[0]);
        return 2;
    }
    std::string mode = argv[1];
    if (mode == "gen")    return do_gen(argc, argv);
    if (mode == "search") return do_search(argc, argv);
    if (mode == "bench")  return do_bench(argc, argv);
    std::fprintf(stderr, "Chế độ không hợp lệ: %s\n", mode.c_str());
    return 2;
}
