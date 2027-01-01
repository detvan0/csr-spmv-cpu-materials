# 成员 B 协调记录

## 2027-01-01：OpenMP CSR 第一阶段独立验证

- GitHub 账号：F1ves3ven
- 核心分支：`test/benchmark-harness`
- 核心提交：`87e4eec234c5b674b16eb93bf017cf597651bc22`
- 验证的 A 内核提交：`13ba4ed077e47905e67389a32b5a9e32ec6d545e`
- 资料分支：`docs/b-stage1`
- 资料提交：以本分支 PR 的最终头提交为准

### 已固定测法

- 直接调用 A 的 `spmv_serial` / `spmv_openmp`，不把文件 I/O 算入内核时间。
- 9 个自生成矩阵，基础 seed 20270101，manifest 保存逐项 SHA-256。
- 独立参考：原始坐标项直接以 `long double` 串行累加。
- 容差：`abs(actual-reference) <= 1e-10 + 1e-10*abs(reference)`。
- 性能：1/2/4/8/16 线程，`OMP_DYNAMIC=FALSE`，预热 10 次，15 次正式重复，
  每次计时 50 次调用；保留全部原始行并报告中位数。
- 基线与 OpenMP 使用相同 GCC 8.1.0、相同 flags 和相同成员 B 主机。

### 当前正确性状态

54/54 配置通过，最大绝对误差 `1.0761183610874525e-13`。覆盖随机、带状、
空行、零 nnz、不均匀行长和三个性能矩阵。未发现需要 A 修复的正确性问题。

### 性能结论

| 矩阵 | 串行中位数 | 最佳已测配置 | 加速比 |
|---|---:|---:|---:|
| perf_random | 1.9400 ms | OpenMP 16 线程，0.6400 ms | 3.031× |
| perf_banded | 1.3200 ms | OpenMP 16 线程，0.3400 ms | 3.882× |
| perf_uneven | 1.8800 ms | OpenMP 16 线程，1.3400 ms | 1.403× |

不均匀矩阵在 4 线程后基本饱和，结果与静态连续行块划分的负载不均风险一致；
没有硬件计数器，不能把该解释写成唯一已证明原因。随机矩阵 OpenMP 1 线程
中位数为串行的 0.951×，该退化也已保留。

### 原始数据

- 正式：`results/raw/2027-01-01-openmp-stage1/`
- 正确性：`correctness_raw.csv`，54 行
- 计时：`benchmark_raw.csv`，270 行
- 汇总：`benchmark_summary.csv`，18 组
- 环境/命令：`run_metadata.json`
- 输入来源与哈希：`matrix_manifest.json`
- 失败计时器探测：`results/raw/2027-01-01-timer-probe/`，不作性能结论

### 需要 A 修改的最小复现

当前没有正确性修复请求，因此没有失败矩阵或错误输出需要 A 修改。B 未直接
改动 A 的内核。若 A 后续修改调度或内核，应给出新的完整 commit，B 会从该
commit 重建并使用同一 manifest 重新验证，而不是沿用本批加速比。

### 下一步

1. A 复核 `docs/report/02-experiment-results.md` 的结构解释，补充方法章节。
2. 双方检查报告中的主机差异，避免混用 A 的 AMD/GCC 16.2 环境和 B 的
   Intel/GCC 8.1 环境。
3. 内部冻结前如需改变内核或测法，另开实验记录，不覆盖本批原始 CSV。

## 2027-01-01：最终核心提交复核（E-004）

- 最终干净 detached worktree 检出的核心提交：
  `b4991b924493efedd180259294de4a6b6a2b875c`。
- `CPU/CSR_SPMV.cpp`、`CPU/csr_spmv_kernels.cpp` 和
  `CPU/csr_spmv_kernels.hpp` 与冻结提交
  `13ba4ed077e47905e67389a32b5a9e32ec6d545e` 比较均无差异。
- 从该提交完整重建并重新生成输入；54/54 正确性配置通过，最大绝对误差
  `1.0761183610874525e-13`；270 条计时全为正，18 组统计每组 15 次。
- 9 组矩阵和向量的 SHA-256 与 E-003 全部一致，比较证据见
  `results/raw/2027-01-01-openmp-stage1-final-recheck/comparison_to_e003.json`。
- E-004 的 16 线程加速比为随机 3.742×、带状 3.706×、不均匀 1.500×，
  与 E-003 的并行有效及不均匀矩阵加速受限这一结论一致。
- 相比 E-003，16 线程中位时间随机由 0.6400 ms 变为 0.6200 ms，带状由
  0.3400 ms 保持为 0.3400 ms，不均匀由 1.3400 ms 变为 1.2800 ms；
  对应加速比相对变化为 +23.45%、-4.55%、+6.91%。随机矩阵串行中位时间
  同期由 1.9400 ms 变为 2.3200 ms，说明跨轮加速比还受到基线时间波动影响。
- 随机矩阵 1 线程加速比本轮为 1.365×，E-003 的 0.951× 不作为跨轮稳定数值；
  4 与 8 线程均为 3.515×，仍未呈现随线程数严格单调扩展。
- A 的 `docs/report/01-background-method.md` 和
  `docs/report/03-analysis-conclusion.md` 均通过最终复核，未发现需修复的技术
  问题，未修改 A 的报告正文或归属。
- E-003 保持正式结果不变；E-004 仅作为最终提交的独立复现证据。资料 PR #1
  可在保留双方提交历史的前提下进行最终合并。
