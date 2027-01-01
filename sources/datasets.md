# 数据集与输入来源

## 外部矩阵

当前尚未使用外部矩阵。

如果以后使用，必须记录：名称、URL、下载日期、版本或 commit、矩阵大小、nnz、许可证、预处理方法。

## 自生成数据

2027-01-01 由 F1ves3ven 使用核心仓库 `scripts/generate_matrices.py`（生成器
版本 1.0，核心 commit `87e4eec234c5b674b16eb93bf017cf597651bc22`）生成。
未使用外部矩阵。基础随机种子为 `20270101`，输入格式与上游 CSR 串行程序一致。

| 矩阵 | 类型 | 规模 | nnz | seed |
|---|---|---:|---:|---:|
| small_dense | 可手算稠密 | 3×3 | 9 | 20270101 |
| random_sparse | 随机稀疏 | 50×60 | 200 | 20270102 |
| banded | 五对角带状 | 101×97 | 482 | 20270103 |
| empty_rows | 空行 | 6×5 | 4 | 20270104 |
| zero_nnz | 零非零元素 | 4×7 | 0 | 20270105 |
| uneven_small | 不均匀行长 | 12×20 | 77 | 20270106 |
| perf_random | 每行 20 项随机稀疏，密度 0.0002 | 100000×100000 | 2000000 | 20270202 |
| perf_banded | 九对角带状 | 200000×200000 | 1799980 | 20270203 |
| perf_uneven | 前 512 行各 2048 项，其余各 128 项 | 8192×4096 | 2031616 | 20270204 |

生成命令：

```sh
python scripts/generate_matrices.py --output-dir build/b-reproduction/data
```

文件 SHA-256、向量 seed 和生成时间见正式结果目录的 `matrix_manifest.json`。
9 组输入已独立重生成并核对全部哈希一致。自生成数据按所在 CSR2 项目的 MIT
License 处理；许可声明见 `sources/licenses.md`。

课程讲义、论文图表和其他第三方资料不能作为未经说明自生成的数据。
