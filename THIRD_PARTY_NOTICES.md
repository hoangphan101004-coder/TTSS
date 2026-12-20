# Nguồn và giấy phép của các thành phần dùng trong A1

Bản mã nguồn sử dụng lại lớp quản lý OpenCL của nhóm trong [opencl_runtime.py](A1_v2/src/opencl_runtime.py). Các công cụ và thư viện dưới đây được cài riêng. Kho không phân phối trình biên dịch, driver hay thư viện nhị phân.

| Thành phần | Nguồn và điều khoản |
| --- | --- |
| Python 3.12 | [Python Software Foundation License và thông báo kèm Python](https://docs.python.org/3.12/license.html) |
| NumPy | [BSD 3-Clause và thông báo cho thành phần đi kèm](https://numpy.org/doc/stable/license.html) |
| Matplotlib | [Giấy phép Matplotlib cho phiên bản từ 1.3.0](https://matplotlib.org/stable/project/license.html) |
| GCC và libgomp | [GCC](https://gcc.gnu.org/) từ [WinLibs](https://winlibs.com/). GCC dùng GPLv3 hoặc mới hơn. [GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html) áp dụng cho các tệp runtime có thông báo tương ứng. |
| OpenMP | [Đặc tả của OpenMP ARB](https://www.openmp.org/specifications/). Bản đo dùng triển khai của GCC. |
| OpenCL | [Đặc tả của Khronos](https://registry.khronos.org/OpenCL/). Trình điều khiển do [NVIDIA](https://www.nvidia.com/Download/index.aspx) cung cấp theo điều khoản của nhà sản xuất. |

## Các gói Python đi kèm môi trường đo

Phiên bản được ghi trong [requirements.txt](requirements.txt). Tham khảo giấy phép và thông báo bản quyền trong từng gói cài đặt.

- BSD 3-Clause — [contourpy](https://pypi.org/project/contourpy/), [cycler](https://pypi.org/project/cycler/), [kiwisolver](https://pypi.org/project/kiwisolver/), [python-dateutil](https://pypi.org/project/python-dateutil/).
- MIT — [fonttools](https://pypi.org/project/fonttools/) và [pyparsing](https://pypi.org/project/pyparsing/).
- MIT-CMU — [Pillow](https://pypi.org/project/pillow/).
- Apache 2.0 hoặc BSD 2-Clause — [packaging](https://pypi.org/project/packaging/).
- Apache 2.0 — [tzdata](https://pypi.org/project/tzdata/).
