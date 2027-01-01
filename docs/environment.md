# 实验主机与工具链

首次环境检查日期：2027-01-01。

## 主机

- CPU：AMD Ryzen 7 H 260 w/ Radeon 780M Graphics
- 物理核心：8
- 逻辑处理器：16
- 内存：31.3 GB
- 操作系统：Windows 11 家庭版中文版，版本 10.0.26300

正式测速前需要重新记录后台负载、电源模式和实际可用线程数。

## 编译与运行工具

- Visual Studio Community 2022 17.14.9
- MSVC toolset 14.44.35207
- WinLibs GCC/MinGW-w64 16.2.0，POSIX threads，UCRT runtime
- CMake 4.4.4
- Ninja 1.13.2
- Git 2.50.1
- GitHub CLI 2.108.0
- Python 3.12.4
- NumPy、Pandas、Matplotlib、SciPy、pytest

MSVC 和 GCC 的独立 OpenMP 冒烟测试均成功，检测到 16 个逻辑线程。

## 上游构建说明

CSR2 上游主要提供 ICC 和 GCC 构建参数。其优化程序使用了 POSIX 风格的
`sys/time.h` 以及 C11 `aligned_alloc`；后者未被本机 MinGW-w64 UCRT 头文件
声明。因此，原样编译 `CPU/CSR2_SPMV.cpp` 会失败，不能把失败结果当作性能
基线。正式实验前应加入最小 Windows 兼容层，并分别验证正确性和性能。

本地工程应放在全英文路径，例如 `D:\course-projects\repos`，避免 MinGW
链接器处理中文输出路径时出现问题。

## 成员 B 正式实验环境（2027-01-01）

以下是 B 的实际测速主机，不与上面的 A 主机混用：

- CPU：Intel Core Ultra 5 125H，14 个物理核心、18 个逻辑处理器。
- 内存：31.52 GiB（Windows 可见内存）。
- OS：Windows 11 家庭中文版，10.0.26200，64 位。
- 编译器：MinGW-w64 GCC 8.1.0，x86_64-win32-seh。
- flags：`-std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Wpedantic`。
- Python 3.12.16，Git 2.47.1.windows.1。
- 正式线程：1、2、4、8、16，`OMP_DYNAMIC=FALSE`；未设置线程绑核。
- 计时：`omp_get_wtime()`。初版 MinGW 8 `steady_clock` 的零时间失败见 E-002。

E-003 的构建命令、原始 CSV 内 CPU 标识和完整复现命令见
`results/raw/2027-01-01-openmp-stage1/run_metadata.json`。
