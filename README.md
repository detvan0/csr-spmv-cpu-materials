# CPU 端 CSR/SpMV 课程项目资料仓库

本项目研究 CPU 端 CSR/SpMV 稀疏矩阵向量乘的并行与访存优化。

## 仓库关系

- 上游原始仓库：https://github.com/nulidangxueshen/CSR2
- 核心 Fork：https://github.com/detvan0/CSR2
- 资料仓库：https://github.com/detvan0/csr-spmv-cpu-materials

## 仓库分工

核心仓库保存：

- 优化代码和基线代码
- 正确性测试
- benchmark 与复现脚本
- 构建配置和 README

资料仓库保存：

- 报告源文件与最终 PDF
- 数据来源、版本和许可证
- 实验日志与讨论记录
- AI 使用说明
- 原始结果和图表

## 目录

- `docs/`：决定、实验日志、AI 使用记录和报告
- `sources/`：上游项目、数据集及许可证来源
- `results/raw/`：未经修改的原始实验结果

## 当前阶段

资料仓库初始化。成员 A 负责性能实现，成员 B 负责验证与复现，具体任务以实验日志和核心仓库 PR 为准。
