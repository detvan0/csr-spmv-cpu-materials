# 复现说明：成员 B 的 CSR/OpenMP 实验

## 1. 固定版本

- 核心测试分支：`test/benchmark-harness`
- 核心提交：`87e4eec234c5b674b16eb93bf017cf597651bc22`
- A 的内核提交：`13ba4ed077e47905e67389a32b5a9e32ec6d545e`
- 资料分支：`docs/b-stage1`
- 执行人：F1ves3ven

核心提交包含 A 的三个提交及成员 B 的测试/benchmark 提交。B 没有修改
`CPU/CSR_SPMV.cpp`、`CPU/csr_spmv_kernels.hpp` 或
`CPU/csr_spmv_kernels.cpp`。

## 2. 一键复现

在干净工作树中检出核心提交：

```sh
git checkout 87e4eec234c5b674b16eb93bf017cf597651bc22
```

若 `g++` 已位于 PATH：

```sh
python scripts/reproduce.py --compiler g++ --output-dir artifacts/b-recheck
```

在本次 Windows 主机上的完整命令是：

```powershell
python scripts/reproduce.py --compiler D:/mingw64/bin/g++.exe --output-dir artifacts/b-recheck
```

建议使用新的输出目录，不覆盖 `results/raw/2027-01-01-openmp-stage1/` 中的冻结
原始数据。默认测法已经固定为：

- 数据：9 个矩阵，基础种子 20270101；
- 正确性容差：`abs=1e-10`、`rel=1e-10`；
- 线程：1、2、4、8、16；
- `OMP_DYNAMIC=FALSE`；
- 预热 10 次；
- 正式重复 15 次；
- 每次重复计时 50 次内核调用；
- flags：`-std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Wpedantic`。

只重建并复用已有输入时，可加 `--skip-generate`。若需要检查生成器是否确定性，
不要加此选项，并比较新 `matrix_manifest.json` 中的 SHA-256。

## 3. 一键脚本执行的步骤

1. 用同一编译器和 flags 分别构建 `csr_correctness` 与 `csr_benchmark`，两个
   可执行文件都链接 A 的 `CPU/csr_spmv_kernels.cpp`。
2. 调用 `scripts/generate_matrices.py` 生成文本矩阵、向量和 manifest。
3. 调用 `scripts/run_correctness.py`，对 9 个矩阵执行 1 个串行配置和 5 个
   OpenMP 配置，产生 54 行结果。失败配置也会写入 CSV。
4. 只对 manifest 标记为 performance 的三个矩阵测速，产生
   `3 matrices × 6 configurations × 15 repetitions = 270` 行原始计时。
5. 调用 `scripts/summarize_results.py`，对全部原始行按矩阵、模式和线程分组，
   计算 18 组统计量及相对串行中位数的加速比。
6. 保存输入 manifest 和 `run_metadata.json`。后者记录执行人、完整 SHA、CPU
   标识、OS、编译器、flags、完整构建命令和实际复现命令。

## 4. 预期校验点

```text
correctness_raw.csv: 54 data rows, all passed=true
benchmark_raw.csv: 270 data rows, all seconds_per_spmv > 0
benchmark_summary.csv: 18 data rows, repetitions=15 for every group
core_commit: 87e4eec234c5b674b16eb93bf017cf597651bc22
kernel_commit: 13ba4ed077e47905e67389a32b5a9e32ec6d545e
```

浮点时间不要求跨主机逐位一致。应检查线程数、数据哈希、分组行数和统计口径，
再重新计算中位数与加速比。正式数值结论只针对 `02-experiment-results.md`
列出的成员 B 主机。

## 5. 文件索引

| 文件 | 内容 |
|---|---|
| `correctness_raw.csv` | 每个矩阵/线程的容差、最大误差、失败行数、参考校验和、完整命令 |
| `benchmark_raw.csv` | 每次重复的原始总时间、单次时间、校验和及全部实验元数据 |
| `benchmark_summary.csv` | 中位数、最小值、最大值、标准差、加速比、GFLOP/s、ns/nnz |
| `matrix_manifest.json` | 生成器版本、seed、规模、nnz、输入 SHA-256、许可 |
| `run_metadata.json` | 主机和工具链、完整构建/复现命令、预热和重复参数 |

CSV 中 `full_command` 前面的 `OMP_NUM_THREADS=N OMP_DYNAMIC=FALSE` 表示该
子进程环境；编译命令则在 `run_metadata.json` 中单独保存。

## 6. 图表复现

从资料仓库根目录运行：

```sh
python docs/report/figures/plot_results.py
```

脚本只读取冻结的 `benchmark_summary.csv`，生成：

- `docs/report/figures/openmp_speedup.png`
- `docs/report/figures/openmp_time.png`

绘图不重新测量，也不会修改原始 CSV。

## 7. 失败记录与排障

`results/raw/2027-01-01-timer-probe/` 保留第一次计时探测的原始 CSV。MinGW 8
的 `steady_clock` 对短批次出现零时间，汇总因此抛出 `ZeroDivisionError`；这批
数据不能用于性能结论。后续驱动改用 `omp_get_wtime()`，对非正计时会直接报错，
正式测量改为每批 50 次调用，并从最终核心提交完整重跑。

若 Windows 运行时报缺少 OpenMP/MinGW DLL，把编译器的 `bin` 目录加入 PATH。
一键脚本会为它启动的子进程临时执行这一设置，不修改系统环境变量。
