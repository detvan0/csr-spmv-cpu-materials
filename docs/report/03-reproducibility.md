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

## 8. 最终核心提交的 E-004 复核

E-004 在新的干净 detached worktree 中检出合并后的最终核心提交：

```sh
git checkout b4991b924493efedd180259294de4a6b6a2b875c
```

以下三个内核相关文件与 A 的冻结提交
`13ba4ed077e47905e67389a32b5a9e32ec6d545e` 比较均无差异：

```text
CPU/CSR_SPMV.cpp
CPU/csr_spmv_kernels.cpp
CPU/csr_spmv_kernels.hpp
```

在本次 Windows 主机上，从最终核心 worktree 根目录执行的完整命令为：

```powershell
python scripts/reproduce.py --compiler D:/mingw64/bin/g++.exe --output-dir D:/Users/33715/Documents/kimi/tasks/2027-01-01/19-51-25-7aa5220a/repos/csr-materials-final-recheck/results/raw/2027-01-01-openmp-stage1-final-recheck
```

该命令自动完成矩阵生成、两个驱动的构建、54 项正确性检查、270 次正式计时
和 18 组汇总。构建 flags 与 E-003 相同：

```text
-std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Wpedantic
```

E-004 的 54/54 正确性配置通过，最大绝对误差为
`1.0761183610874525e-13`；270 条计时均为正，18 组统计每组均有 15 次重复。
重新生成的 9 组矩阵及向量 SHA-256 与 E-003 全部一致。逐项自动比较见：

```text
results/raw/2027-01-01-openmp-stage1-final-recheck/comparison_to_e003.json
```

16 线程结果及跨轮变化如下。E-003 仍是报告采用的正式结果，E-004 只作为最终
核心提交的复现证据，不替换既有数据。

| 矩阵 | E-003 串行中位数 | E-004 串行中位数 | E-003 OpenMP 16 线程中位数 | E-004 OpenMP 16 线程中位数 | E-003 加速比 | E-004 加速比 |
|---|---:|---:|---:|---:|---:|---:|
| perf_random | 1.9400 ms | 2.3200 ms | 0.6400 ms | 0.6200 ms | 3.031× | 3.742× |
| perf_banded | 1.3200 ms | 1.2600 ms | 0.3400 ms | 0.3400 ms | 3.882× | 3.706× |
| perf_uneven | 1.8800 ms | 1.9200 ms | 1.3400 ms | 1.2800 ms | 1.403× | 1.500× |

对应加速比相对变化为 +23.45%、-4.55%、+6.91%。性能方向与 E-003 一致，
但随机矩阵的串行基线和加速比波动较明显；随机矩阵 OpenMP 1 线程加速比本轮
为 1.365×，4 与 8 线程均为 3.515×。因此不能把单次跨轮数值差异解释为代码
变化，也不能声称性能随线程数严格单调提升。本轮没有修改内核或测法。
