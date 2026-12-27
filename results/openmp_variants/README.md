# So sánh các phương án cài đặt OpenMP

Số liệu gốc của các slide về race condition, định luật Amdahl và so sánh phương án
cài đặt. Sinh bằng [experiments/openmp_variants.cpp](../../experiments/openmp_variants.cpp).

- **Máy:** Intel Core i7-1255U, 10 nhân (2P + 8E), 12 luồng, RAM 16 GB, Windows 11 build 26300.
  Đây **không** phải máy đo chính (i7-13650HX) nên không so trực tiếp với `../summary.csv`.
- **Biên dịch:** GCC 16.1 (MSYS2 UCRT64), `-O3 -std=c++17 -fopenmp -static`.
- **Dữ liệu:** `dict_attack gen bien_the.jsonl 1000000 20261206 absent`.
- **Cách đo:** 3 lượt làm nóng (`warmup1`–`warmup3`) rồi 7 lượt đo, các phương án chạy xen kẽ.
  Chạy ba lần: hai lần đêm 25/12/2026, lần ba rạng sáng 26/12/2026. Slide dùng số của lần 1.
- **Tệp:** `lanN.csv` là từng lượt đo của lần N, `lanN.txt` là bảng chương trình in ra,
  có cả phép thử race condition: bỏ `reduction` sai 73, 53 và 59 lần trên 60.000 lần chạy, có `reduction` sai 0 lần.

Trung vị (min–max), đơn vị ms:

| Phương án | Luồng | Lần 1 | Lần 2 | Lần 3 |
|---|---|---|---|---|
| Đọc và kiểm tra tệp | 1 | 112,6 (107,3–136,7) | 119,3 (104,6–176,6) | 107,9 (107,4–108,6) |
| Tuần tự (mốc) | 1 | 220,0 (212,6–236,5) | 225,6 (200,9–297,2) | 213,3 (210,8–219,7) |
| `static` + `reduction` (bản của nhóm) | 4 | 79,2 (70,3–90,6) | 81,2 (74,8–100,7) | 74,3 (70,2–82,4) |
| `dynamic`, khối 1 | 4 | 252,2 (200,9–291,5) | 242,7 (228,5–284,6) | 172,4 (164,4–208,3) |
| `dynamic`, khối 1024 | 4 | 78,6 (76,7–163,5) | 73,5 (66,5–84,2) | 69,5 (68,7–80,3) |
| `guided` | 4 | 88,9 (79,9–106,1) | 72,3 (69,6–83,7) | 73,0 (70,6–79,1) |
| `static` + `reduction` (bản của nhóm) | 8 | 54,5 (52,6–57,0) | 52,9 (49,7–58,1) | 52,0 (50,3–55,1) |
| `dynamic`, khối 1 | 8 | 297,1 (292,7–299,0) | 290,3 (274,7–330,8) | 313,4 (281,2–351,6) |
| `dynamic`, khối 1024 | 8 | 50,9 (47,7–53,6) | 50,7 (46,5–65,3) | 47,6 (47,3–49,5) |
| `guided` | 8 | 52,5 (49,6–54,7) | 50,9 (49,5–65,1) | 50,7 (49,2–52,9) |
| `static` + `reduction` (bản của nhóm) | 12 | 42,0 (39,8–54,5) | 44,2 (39,2–62,2) | 40,1 (39,6–55,7) |
| `dynamic`, khối 1 | 12 | 328,1 (297,5–334,2) | 315,0 (305,9–355,3) | 343,5 (304,1–346,9) |
| `dynamic`, khối 1024 | 12 | 39,6 (37,7–69,8) | 39,4 (37,4–57,9) | 37,9 (37,7–40,8) |
| `guided` | 12 | 40,1 (39,0–54,6) | 38,9 (37,0–52,2) | 38,4 (37,8–40,8) |
| `critical` ở mọi vòng | 8 | 209,3 (198,4–212,0) | 212,7 (199,9–221,0) | 211,7 (210,3–222,1) |
| `critical` khi khớp | 8 | 53,4 (51,3–62,6) | 54,7 (49,2–60,8) | 52,2 (51,6–52,9) |
