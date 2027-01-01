# 实验日志

所有最终报告引用的数值都必须能追溯到一条实验记录和相应的原始文件。

| 编号 | 日期 | 执行人 | 核心 commit | 假设或改动 | 执行命令 | 环境 | 结果文件 | 结论 |
|---|---|---|---|---|---|---|---|---|
| E-001 | 2027-01-01 | detvan0 | `085c37179f34a6af4fdeec4266800d7b1bd71da5` | 检查上游能否在 Windows/MinGW 直接构建 | `g++ -march=native -fopenmp -O2 CPU/CSR2_SPMV.cpp` | Ryzen 7 H 260；Windows 11；WinLibs GCC 16.2.0 | 本次仅做构建探测，无性能结果 | CSR2 源文件使用 MinGW 头文件未声明的 `aligned_alloc`；需要最小兼容层后才能做基线复现 |
| E-002 | 2027-01-01 | F1ves3ven | A 内核 `13ba4ed077e47905e67389a32b5a9e32ec6d545e`；测试 harness 为提交前探测 | 验证独立参考和初次计时驱动 | `python scripts/reproduce.py --compiler D:/mingw64/bin/g++.exe --output-dir artifacts/initial-results` | Core Ultra 5 125H；Windows 11 10.0.26200；GCC 8.1.0；同 E-003 flags | `results/raw/2027-01-01-timer-probe/` | 54 个正确性配置通过；MinGW 8 `steady_clock` 出现零时间并在汇总时除零。本批不作性能结论，改用 `omp_get_wtime()` 后完整重跑 |
| E-003 | 2027-01-01 | F1ves3ven | `87e4eec234c5b674b16eb93bf017cf597651bc22` | 从 B 最终提交重建；独立正确性、1/2/4/8/16 线程性能；预热 10、重复 15、每批 50；`OMP_DYNAMIC=FALSE` | `python scripts/reproduce.py --compiler D:/mingw64/bin/g++.exe --output-dir <materials>/results/raw/2027-01-01-openmp-stage1` | Core Ultra 5 125H（14 核/18 线程）；31.52 GiB；Windows 11 10.0.26200；MinGW-w64 GCC 8.1.0；`-std=c++17 -O3 -march=native -fopenmp -Wall -Wextra -Wpedantic` | `results/raw/2027-01-01-openmp-stage1/`；54 行正确性、270 行原始计时、18 组汇总 | 54/54 通过，abs/rel 容差均 1e-10，最大绝对误差 1.076e-13。16 线程加速比：随机 3.031、带状 3.882、不均匀 1.403；全部原始行保留，限制见报告 02 |
| E-004 | 2027-01-01 | F1ves3ven | `b4991b924493efedd180259294de4a6b6a2b875c` | 从合并后的最终核心提交在干净 detached worktree 完整重建；测法与 E-003 相同，不覆盖 E-003 | `python scripts/reproduce.py --compiler D:/mingw64/bin/g++.exe --output-dir <materials>/results/raw/2027-01-01-openmp-stage1-final-recheck` | 与 E-003 相同的成员 B 主机、MinGW-w64 GCC 8.1.0 和 flags | `results/raw/2027-01-01-openmp-stage1-final-recheck/`；54 行正确性、270 行原始计时、18 组汇总及 E-003 比较 JSON | 54/54 通过，最大绝对误差 1.076e-13；9 组矩阵和向量 SHA-256 与 E-003 全部一致。16 线程加速比：随机 3.742、带状 3.706、不均匀 1.500；方向与 E-003 一致，时间波动见复现说明 |

## 记录约定

- 正确性测试与性能测时分开执行。
- 记录完整 commit SHA，不以 `latest` 或分支名代替。
- 记录 CPU、编译器、flags、线程数、矩阵、预热次数和正式重复次数。
- 原始结果写入 `results/raw/` 后不得手工修改。
- 负结果和失败运行也应保留，并说明失败原因。
