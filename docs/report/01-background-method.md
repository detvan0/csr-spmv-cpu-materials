# 背景与方法：CPU 端 CSR/OpenMP SpMV

执行人：detvan0  
内核冻结提交：`13ba4ed077e47905e67389a32b5a9e32ec6d545e`

## 1. 背景与选题

稀疏矩阵向量乘（Sparse Matrix-Vector Multiplication，SpMV）计算
`y = A * x`。当矩阵 `A` 的大部分元素为零时，显式存储和遍历全部零元素会
浪费内存与带宽，因此通常只保存非零元素。SpMV 每个非零元素只参与少量浮点
运算，却需要读取矩阵值、列索引、输入向量并写回结果，访存模式又取决于矩阵
结构，所以它是把并行、存储格式与访存层次联系起来的典型 CPU 负载。

本项目选择课程题目中的 SpMV/CSR，并以上游 CSR2：
https://github.com/nulidangxueshen/CSR2
作为来源。上游保留 MIT License，并提供串行 CSR 基线以及 CSR2 SIMD/OpenMP
参考实现。我们只把标准 CSR 的并行化作为第一阶段可验证范围，没有把上游
CSR2 的已有结果当作本组优化成果。

基础版范围为：

- 保持上游文本输入格式、双精度数值和 CSR 数学语义；
- 建立可复用的串行 CSR 内核，作为公平基线；
- 以按行 OpenMP 并行作为唯一核心优化；
- 由成员 B 在独立主机上验证正确性、测量纯内核时间并保存全部原始数据。

进阶版中的 GPU、NUMA 页迁移、线程绑定、CSR2 新格式扩展等没有在第一阶段
实施。这样可以把有限时间用于确认接口、正确性和测量边界，而不是同时改变
算法、平台和数据表示。

## 2. CSR 数据结构与计算

CSR（Compressed Sparse Row）使用三个数组表示矩阵：

- `row_ptr` 长度为 `row_count + 1`。第 `i` 行的非零元素位于
  `[row_ptr[i], row_ptr[i+1])`；
- `col_idx` 保存每个非零元素的列号；
- `values` 保存对应矩阵值。

此外，`x` 长度为列数，`y` 长度为行数。每个输出行的基础计算为：

```text
sum = 0
for index = row_ptr[row] ... row_ptr[row + 1] - 1:
    sum += values[index] * x[col_idx[index]]
y[row] = sum
```

空行对应的区间为空，因此结果为 0。零非零元素矩阵的所有区间都为空。
对 `nnz` 个非零元素，SpMV 需要约 `2 * nnz` 次浮点运算，并读取行指针、
列索引、矩阵值和被选中的向量元素；总时间复杂度为 `O(rows + nnz)`，
存储空间为 `O(rows + nnz + columns)`。

## 3. 串行基线与 OpenMP 接口

A 在 `CPU/csr_spmv_kernels.hpp` 中提供以下可复用接口：

```cpp
void spmv_serial(
    int row_count, const int* row_ptr, const int* col_idx,
    const double* values, const double* x, double* y) noexcept;

void spmv_openmp(
    int row_count, const int* row_ptr, const int* col_idx,
    const double* values, const double* x, double* y) noexcept;
```

串行基线由提交 `2480338` 从 CLI 中拆出，随后作为 OpenMP 版本 `bb6aba0`
的对照。两个函数使用相同的参数、数据类型和按行累加逻辑；测试程序链接的
也是同一份 `CPU/csr_spmv_kernels.cpp`。因此 B 的比较不是在两种不同输入
程序或两种不同矩阵格式之间进行。

原始上游、重构后的串行版与 OpenMP 版在手算小矩阵上输出一致。正式实验则以
重构后的串行内核为相对基线，因为只有这一对内核具有相同的 I/O 边界、接口、
编译器与 flags。

## 4. 按行并行的正确性与浮点顺序

OpenMP 内核只对最外层行循环并行：

```cpp
#pragma omp parallel for schedule(static)
for (int row = 0; row < row_count; ++row) {
    double sum = 0.0;
    for (int index = row_ptr[row]; index < row_ptr[row + 1]; ++index) {
        sum += values[index] * x[col_idx[index]];
    }
    y[row] = sum;
}
```

`row_ptr`、`col_idx`、`values` 和 `x` 在线程间只读；每个线程只向互不相同的
`y[row]` 写入。每行只有一个线程拥有其临时变量 `sum`，所以不存在跨行数据
竞争，也不需要原子操作或归约。

每行内部的 `index` 循环仍由同一个线程按递增顺序执行。OpenMP 改变的是“不同
行由哪个线程计算”，不是“某一行内各非零元素的浮点累加次序”。因此同一行
在串行版与 OpenMP 版中的操作数和累加顺序保持一致。独立正确性检查另外使用
原始坐标项和 `long double` 参考，允许并行求和可能造成的微小浮点差异，而不
依赖内核自己证明自己。

## 5. `schedule(static)` 的工作分配

`schedule(static)` 不指定 chunk 时，运行时通常把行迭代空间划分为每个线程
一块大小近似相等的连续区间。它的调度决定简单、重复调用开销较小，适合每行
工作量相近的矩阵。

该方法不保证按非零元素数量均衡。若总行数能被线程数整除，线程得到的行数
相同，但连续行块中的行长可能差别很大。`perf_uneven` 正好把 512 条重行放在
矩阵开头，因此每个线程虽然得到相同行数，非零元素数量却可能显著不同。

## 6. 计算与 I/O 分离

上游 `CPU/CSR_SPMV.cpp` 原先把每行的累加与 `fprintf` 放在同一个循环中。
如果直接优化该循环，文件格式化与写出可能掩盖计算变化，所得时间也不能代表
SpMV 内核。

A 在打开 PR 前重构为：

1. 读取矩阵和向量；
2. 调用一个可复用内核计算完整的 `y`；
3. 内核返回后再统一输出结果文件。

命令行程序默认使用串行内核，并可通过最后的 `serial` 或 `openmp` 参数选择。
线程数由 `OMP_NUM_THREADS` 控制。CLI 外部计时仍包含输入解析与结果写出，
所以它只用于功能检查；正式性能数字来自直接调用内核的 benchmark driver。

## 7. 系统结构与测量边界

```text
文本矩阵 + 向量
      |
      v
读取并建立 CSR：row_ptr / col_idx / values / x
      |
      v
选择内核：spmv_serial 或 spmv_openmp
      |
      v
输出 y
      |
      +--> CLI：统一写出 answer_serial.mtx，用于功能检查
      |
      +--> benchmark：只对内核调用批次计时，计时段外做校验和
```

成员 B 的 `bench/csr_benchmark.cpp` 在计时前完成输入读取、内存分配和预热。
`omp_get_wtime()` 只包围重复的内核调用；校验和、CSV 输出和进程启动都在
计时段外。串行基线与 OpenMP 版使用同一编译器、flags、矩阵、预热、重复
次数和统计口径。每组保存全部计时行，以中位数计算加速比。

正式性能环境只采用成员 B 的 Intel Core Ultra 5 125H 与 GCC 8.1.0。
成员 A 的 AMD Ryzen 7 H 260 与 GCC 16.2.0 仅用于开发、编译和正确性复核，
两台主机的数据不混合计算加速比。
