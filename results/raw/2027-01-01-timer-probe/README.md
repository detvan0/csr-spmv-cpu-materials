# 失败探测说明：计时器分辨率

日期：2027-01-01  
执行人：F1ves3ven  
A 内核 commit：`13ba4ed077e47905e67389a32b5a9e32ec6d545e`

本目录原样保存首次 harness 探测生成的 CSV。该轮 54 个正确性配置通过，
但 benchmark 使用 MinGW 8 的 `std::chrono::steady_clock`，部分批次返回
`total_seconds=0` 和 `seconds_per_spmv=0`，汇总脚本随后出现
`ZeroDivisionError: float division by zero`。

**这些计时不是有效性能结果，不得用于加速比或图表。**

后续修复：

1. 改用 `omp_get_wtime()`；
2. 非正计时直接报错；
3. 正式每批计时 50 次内核调用，预热 10 次；
4. 从最终核心提交 `87e4eec234c5b674b16eb93bf017cf597651bc22` 完整重跑。

有效正式结果在 `results/raw/2027-01-01-openmp-stage1/`。
