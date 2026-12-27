// So sánh các phương án cài đặt OpenMP cho bài tấn công từ điển, và tách thời
// gian theo phạm vi (đọc tệp, tìm kiếm).
//
//   Lập lịch:  static (bản của nhóm), dynamic khối 1, dynamic khối 1024, guided
//   Đồng bộ:   reduction (bản của nhóm), critical ở mọi vòng, critical khi khớp
//
// Hàm băm, hàm nạp dữ liệu, bản tuần tự và bản OpenMP của nhóm được dùng lại
// nguyên từ src/dict_attack.cpp. Cách đo giống chế độ bench: 3 lượt làm nóng rồi
// 7 lượt đo. Các phương án chạy xen kẽ trong mỗi lượt để cùng chịu một điều kiện
// nhiệt và xung.
//
// Biên dịch, tại thư mục gốc của kho:
//   g++ -O3 -std=c++17 -fopenmp -static experiments/openmp_variants.cpp -o openmp_variants.exe
// Chạy (mã đích do lệnh gen in ra):
//   .\dict_attack.exe gen bien_the.jsonl 1000000 20261206 absent
//   .\openmp_variants.exe bien_the.jsonl <target_hex> results\openmp_variants\lan1.csv

#define main dict_attack_main
#include "../src/dict_attack.cpp"
#undef main

#include <functional>
#include <map>
#ifdef _WIN32
#include <windows.h>
#endif

static inline bool khop(const Dict& d, size_t i, const sha256::Digest& t) {
    sha256::Digest h = sha256::hash(d.payload.data() + d.offsets[i], d.lengths[i]);
    return std::memcmp(h.data(), t.data(), 32) == 0;
}

// Giống search_openmp của nhóm, chỉ khác kiểu lập lịch.
static size_t tim_dynamic(const Dict& d, const sha256::Digest& t, int p, int khoi) {
    size_t first = NOT_FOUND;
    #pragma omp parallel for num_threads(p) schedule(dynamic, khoi) reduction(min:first)
    for (long long i = 0; i < (long long)d.size(); ++i)
        if (khop(d, (size_t)i, t) && (size_t)i < first) first = (size_t)i;
    return first;
}

static size_t tim_guided(const Dict& d, const sha256::Digest& t, int p) {
    size_t first = NOT_FOUND;
    #pragma omp parallel for num_threads(p) schedule(guided) reduction(min:first)
    for (long long i = 0; i < (long long)d.size(); ++i)
        if (khop(d, (size_t)i, t) && (size_t)i < first) first = (size_t)i;
    return first;
}

// critical bao quanh phép so sánh ở mọi vòng lặp.
static size_t tim_critical_moi_vong(const Dict& d, const sha256::Digest& t, int p) {
    size_t first = NOT_FOUND;
    #pragma omp parallel for num_threads(p) schedule(static)
    for (long long i = 0; i < (long long)d.size(); ++i) {
        bool k = khop(d, (size_t)i, t);
        #pragma omp critical
        { if (k && (size_t)i < first) first = (size_t)i; }
    }
    return first;
}

// critical chỉ khi khớp; phải so lại với first ở bên trong vùng găng.
static size_t tim_critical_khi_khop(const Dict& d, const sha256::Digest& t, int p) {
    size_t first = NOT_FOUND;
    #pragma omp parallel for num_threads(p) schedule(static)
    for (long long i = 0; i < (long long)d.size(); ++i)
        if (khop(d, (size_t)i, t)) {
            #pragma omp critical
            { if ((size_t)i < first) first = (size_t)i; }
        }
    return first;
}

// CỐ Ý SAI: first dùng chung và không đồng bộ, để cho thấy race condition.
static size_t tim_khong_dong_bo(const Dict& d, const sha256::Digest& t, int p) {
    size_t first = NOT_FOUND;
    #pragma omp parallel for num_threads(p) schedule(static)
    for (long long i = 0; i < (long long)d.size(); ++i)
        if (khop(d, (size_t)i, t) && (size_t)i < first) first = (size_t)i;
    return first;
}

struct PhuongAn {
    std::string ten;
    int p;
    std::function<size_t(const Dict&, const sha256::Digest&)> tim;
};

static double phan_vi(const std::vector<double>& v, double q) {  // v đã sắp xếp
    double x = q * (v.size() - 1);
    size_t a = (size_t)x;
    return a + 1 < v.size() ? v[a] + (x - a) * (v[a + 1] - v[a]) : v[a];
}

int main(int argc, char** argv) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8);
#endif
    if (argc < 4) { std::fprintf(stderr, "openmp_variants <in.jsonl> <target_hex> <out.csv>\n"); return 2; }
    const std::string tep = argv[1];
    const sha256::Digest dich = parse_target_hex(argv[2]);
    const int P = 8, PMAX = omp_get_max_threads(), LAM_NONG = 3, DO = 7;

    std::vector<PhuongAn> ds;
    ds.push_back({"tuan_tu", 1, [](const Dict& d, const sha256::Digest& t) { return search_serial(d, t); }});
    for (int p : {4, P, PMAX}) {
        ds.push_back({"static", p, [p](const Dict& d, const sha256::Digest& t) { return search_openmp(d, t, p); }});
        ds.push_back({"dynamic_1", p, [p](const Dict& d, const sha256::Digest& t) { return tim_dynamic(d, t, p, 1); }});
        ds.push_back({"dynamic_1024", p, [p](const Dict& d, const sha256::Digest& t) { return tim_dynamic(d, t, p, 1024); }});
        ds.push_back({"guided", p, [p](const Dict& d, const sha256::Digest& t) { return tim_guided(d, t, p); }});
    }
    ds.push_back({"critical_moi_vong", P, [=](const Dict& d, const sha256::Digest& t) { return tim_critical_moi_vong(d, t, P); }});
    ds.push_back({"critical_khi_khop", P, [=](const Dict& d, const sha256::Digest& t) { return tim_critical_khi_khop(d, t, P); }});

    // Từ điển nhỏ có 8 từ trùng mã đích, mỗi khối static một từ. Chỉ số đúng là 63.
    Dict nho;
    for (int i = 0; i < P * 64; ++i) {
        std::string s = i % 64 == 63 ? std::string("trung") : "khac" + std::to_string(i);
        nho.offsets.push_back(nho.payload.size());
        nho.lengths.push_back((uint32_t)s.size());
        nho.payload.insert(nho.payload.end(), s.begin(), s.end());
    }
    const sha256::Digest trung = sha256::hash((const uint8_t*)"trung", 5);

    // 1. Tính đúng: mọi phương án phải ra chỉ số nhỏ nhất, giống bản tuần tự.
    int sai = 0;
    for (auto& a : ds)
        for (int k = 0; k < 200; ++k) if (a.tim(nho, trung) != 63) ++sai;
    std::printf("[1] Tính đúng: %zu phương án x 200 lần trên từ điển có 8 từ trùng, sai %d lần\n", ds.size(), sai);

    // 2. Thời gian.
    std::ofstream csv(argv[3], std::ios::binary);
    if (!csv) { std::fprintf(stderr, "Không ghi được %s\n", argv[3]); return 2; }
    csv << "variant,threads,run,ms,first_index\n";
    std::map<std::pair<std::string, int>, std::vector<double>> t;
    std::vector<std::pair<std::string, int>> thu_tu = {{"doc_tep", 1}};
    for (auto& a : ds) thu_tu.push_back({a.ten, a.p});
    auto ghi = [&](const std::string& ten, int p, int r, double ms, const std::string& kq) {
        char b[160];
        std::snprintf(b, sizeof b, "%s,%d,%s%d,%.3f,%s\n", ten.c_str(), p, r < LAM_NONG ? "warmup" : "", r < LAM_NONG ? r + 1 : r - LAM_NONG + 1, ms, kq.c_str());
        csv << b;
        if (r >= LAM_NONG) t[{ten, p}].push_back(ms);
    };
    size_t N = 0;
    bool khop_het = true;
    for (int r = 0; r < LAM_NONG + DO; ++r) {
        auto a0 = Clock::now();
        Dict d = load_candidates(tep);
        auto a1 = Clock::now();
        N = d.size();
        ghi("doc_tep", 1, r, std::chrono::duration<double, std::milli>(a1 - a0).count(), "");
        size_t moc = 0;
        for (auto& a : ds) {
            auto b0 = Clock::now();
            size_t kq = a.tim(d, dich);
            auto b1 = Clock::now();
            if (a.ten == "tuan_tu") moc = kq;
            khop_het = khop_het && kq == moc;
            ghi(a.ten, a.p, r, std::chrono::duration<double, std::milli>(b1 - b0).count(), kq == NOT_FOUND ? "none" : std::to_string(kq));
        }
    }
    std::printf("\n[2] N = %zu, %d lượt làm nóng + %d lượt đo, máy có %d luồng phần cứng\n", N, LAM_NONG, DO, PMAX);
    std::printf("%-18s %6s %10s %18s %8s %8s\n", "variant", "luồng", "trung vị", "min-max", "IQR", "S");
    double moc_ms = 0;
    for (auto& k : thu_tu) {
        std::vector<double> v = t[k];
        std::sort(v.begin(), v.end());
        double m = phan_vi(v, 0.5);
        if (k.first == "tuan_tu") moc_ms = m;
        char mm[40], s[16] = "-";
        std::snprintf(mm, sizeof mm, "%.1f-%.1f", v.front(), v.back());
        if (moc_ms > 0) std::snprintf(s, sizeof s, "%.2f", moc_ms / m);
        std::printf("%-18s %6d %10.1f %18s %8.1f %8s\n", k.first.c_str(), k.second, m, mm, phan_vi(v, 0.75) - phan_vi(v, 0.25), s);
    }
    std::printf("Mọi lượt của mọi phương án %s bản tuần tự\n", khop_het ? "đều khớp" : "CÓ LƯỢT KHÁC");

    // 3. Race condition: bỏ reduction thì sai bao nhiêu lần?
    const int LAN = 60000;
    int sai1 = 0, sai2 = 0;
    for (int k = 0; k < LAN; ++k) if (tim_khong_dong_bo(nho, trung, P) != 63) ++sai1;
    for (int k = 0; k < LAN; ++k) if (search_openmp(nho, trung, P) != 63) ++sai2;
    std::printf("\n[3] Race condition, %d luồng, từ điển 512 từ có 8 từ trùng, chạy %d lần mỗi bản\n", P, LAN);
    std::printf("    không đồng bộ: sai %d lần;  reduction: sai %d lần\n", sai1, sai2);
    return (sai || !khop_het || sai2) ? 1 : 0;
}
