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

## 2027-01-01：复核、冻结与整合

### 对两个 PR #2 的复核

- 核心 PR #2：head
  `87e4eec234c5b674b16eb93bf017cf597651bc22`
  - `bench/csr_benchmark.cpp` 直接调用 A 的 `spmv_serial` 与
    `spmv_openmp`，没有复制替代算法。
  - 串行和 OpenMP 使用同一驱动、GCC 8.1.0、相同 flags、矩阵、预热、
    重复次数和中位数口径。
  - `omp_get_wtime()` 只包围内核调用批次；解析、分配、预热和 checksum
    不在计时段内。
  - PR 未修改 A 的内核、CLI 或接口。
  - A 在自己主机从干净 detached worktree 重新生成 9 组输入，哈希与正式
    manifest 全部一致；54/54 配置再次通过。该次 A 主机检查只验证正确性，
    不并入 B 的正式性能数据。

- 资料 PR #2：head
  `653c0f797eb58a53b60f1100d2faa525386cffd8`
  - `correctness_raw.csv` 为 54 行，全部通过，最大绝对误差与报告一致。
  - `benchmark_raw.csv` 为 270 条正计时，18 组每组 15 次重复。
  - 从原始 CSV 重算的中位数、最小值和最大值与汇总 CSV 一致。
  - 3.031×、3.882×、1.403×以及随机 1 线程 0.951×和 4→8 线程不改善
    都能由 CSV 复现；报告保留了负结果和限制。
  - `coordination/B.md` 与当前内核、测法和无待修复项的状态一致。
  - 没有修改 B 的分支或任何原始 CSV。

两个 PR 均已由 detvan0 留下 approve 复核记录。

### 内核冻结

- 冻结内核提交：
  `13ba4ed077e47905e67389a32b5a9e32ec6d545e`
- 并行方式：OpenMP 按行并行，`schedule(static)`，未指定 chunk。
- 接口、算法、flags 和测法均未修改。
- 同意 E-003 作为第一阶段正式结果；它只适用于 B 的 Intel Core Ultra 5
  125H / GCC 8.1.0 主机。
- A 的 AMD Ryzen / GCC 16.2.0 仅用于开发与正确性复核，不混入正式加速比。

### 合并顺序

1. B 核心 PR #2 合入 `feat/openmp-csr`，merge commit：
   `bf270a7641f5452bf52a6b00fc0d956f724c122c`。
2. A 核心 PR #1 再合入 `master`，最终核心合并提交：
   `b4991b924493efedd180259294de4a6b6a2b875c`。
3. 本资料提交更新 A 方法、分析、冻结和交接记录；待 B 从最终核心提交
   `b4991b924493efedd180259294de4a6b6a2b875c` 做干净 worktree 最后重建，
   确认后合并资料 PR #1。

### 待办

- B 从最终核心提交重新构建并确认报告引用的冻结内核未曾变化。
- 双方核对总报告中的方法、实验、结果、结论和术语。
- 不再扩展 GPU、NUMA、CSR2 新格式或其他功能。
