# 成员 A 交接记录

## 2027-01-01：首个可验证内核版本

- GitHub 账号：detvan0
- 核心分支：`feat/openmp-csr`
- 内部 PR：https://github.com/detvan0/CSR2/pull/1
- 稳定验证 commit：`13ba4ed`（以 PR 最终头提交为准）

### 已完成

1. `2480338`：把串行 CSR/SpMV 计算从输入解析和输出文件生成中分离。
2. `bb6aba0`：在相同可复用接口下实现 OpenMP 按行并行版本。
3. `13ba4ed`：补充内核接口、构建、输入格式和计时边界说明。

### 稳定接口

头文件：`CPU/csr_spmv_kernels.hpp`

实现：`CPU/csr_spmv_kernels.cpp`

```cpp
csr_spmv::spmv_serial(
    row_count, row_ptr, col_idx, values, x, y);

csr_spmv::spmv_openmp(
    row_count, row_ptr, col_idx, values, x, y);
```

### 构建命令

从核心仓库根目录执行：

```powershell
g++ -std=c++17 -O3 -march=native -fopenmp `
  -Wall -Wextra -Wpedantic `
  CPU/CSR_SPMV.cpp CPU/csr_spmv_kernels.cpp `
  -o CSR_SPMV.exe
```

Windows 运行前需要让 MinGW 的二进制目录和运行时 DLL 位于 PATH 中。

### 程序运行方式

```powershell
$env:OMP_NUM_THREADS = '4'
.\CSR_SPMV.exe matrix.txt vector.txt serial
.\CSR_SPMV.exe matrix.txt vector.txt openmp
```

不填写最后一个参数时使用串行版。

### A 的自检结果

- 与原始上游串行程序比较，可手算 3x3 矩阵结果完全一致。
- 串行版与 `OMP_NUM_THREADS=4` 的 OpenMP 版在三组输入上逐位一致：
  - 3x3 小矩阵：结果 `[1, 18, 2]`
  - 含空行的 4x5 矩阵：结果 `[5, -5, 0, 8]`
  - 3x4、零非零元素矩阵：结果全零
- 以上只是开发期冒烟检查，不替代成员 B 的独立测试和性能 benchmark。

### 需要 B 验证

1. 从 PR 指定 commit 独立构建。
2. 增加随机矩阵、带状矩阵和更多不规则行长检查。
3. 固定同一编译器、flags、数据和误差口径测量的时间。
4. 直接调用可复用内核时，才能报告纯内核耗时；运行整个 CLI 外部计时会包含输入读取和结果写出。
5. 正式测试线程数 1、2、4、8、16，并保存原始 CSV。

当前没有报告任何加速比，等待 B 的独立数据。
