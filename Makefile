# Tấn công từ điển SHA-256 song song bằng C++ OpenMP
# Dùng: make            -> biên dịch dict_attack
#       make demo       -> sinh dữ liệu mẫu và chạy thử
#       make clean      -> xóa sản phẩm biên dịch

CXX      ?= g++
CXXFLAGS ?= -O3 -std=c++17 -fopenmp -Wall -Wextra
TARGET    = dict_attack
SRC       = src/dict_attack.cpp
HDR       = src/sha256.hpp

$(TARGET): $(SRC) $(HDR)
	$(CXX) $(CXXFLAGS) $(SRC) -o $(TARGET)

demo: $(TARGET)
	./$(TARGET) gen demo.jsonl 100000 20261206 middle > demo.meta
	./$(TARGET) search demo.jsonl $$(sed -n 's/^target_hex=//p' demo.meta) 8

clean:
	rm -f $(TARGET) $(TARGET).exe demo.jsonl demo.meta

.PHONY: demo clean
