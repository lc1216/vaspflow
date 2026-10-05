# LOBSTER 参数与文件（6.0.0）

从 LOBSTER 官方资料整理：用户手册（`lobsterin` 关键词 + 输出文件）、FAQ、CHANGELOG、论文。

- `lobsterin` 关键词：**33** 个标准命令 + **28** 个专家命令
- 输出文件：**33** 个 `.lobster` 文件
- FAQ：**53** 条；CHANGELOG：**13** 段

## 目录结构（按用户手册自身层级）

```text
lobster/
├── README.md            # 汇总说明
├── LOBSTER.md           # 关键词与文件总表
├── lobster_params.json  # 全量数据
├── lobsterin/
│   ├── standard/        # 手册 §2.3.1 Standard commands
│   └── experts/         # 手册 §2.3.2 For experts only
├── output_files/        # 手册 §3.1 Output files
├── faq/                 # Lobster_FAQ_6.0.0.pdf
├── changelog/           # CHANGELOG.pdf
└── paper/               # LOPOSTER 论文
```

## 最简用法

手册 §2.1 明确写着：*“Usually, the default parameters are fine: you should only need to set the energetic window, the local basis …”*——也就是通常只要三样东西：

```text
COHPStartEnergy -10        ! 能量窗口下界（相对费米能，eV）
COHPEndEnergy     5        ! 能量窗口上界
basisFunctions Ga 4s 4p    ! 每个元素的局域基组（或 includeOrbitals s p d）
cohpBetween atom 1 atom 10 ! 想做 COHP 分析的原子对
```

其余关键词都可不写。完整清单见 [`lobsterin/standard/_INDEX.md`](lobsterin/standard/_INDEX.md)。

## 官方示例 input（手册 §2.2）

```text
COHPStartEnergy -10
COHPEndEnergy 5
includeOrbitals s p d
!basisFunctions Ga 4
!cohpGenerator from 1.4 to 1.5 type Ga type Sr
cohpBetween atom 1 atom 10
!molecule atom 1 atom 2 atom 3
cell 1 0 0
```

## 注意

- 关键词**大小写不敏感**，注释用 `!`、`#` 或 `//`（注释符之前的同一行内容仍会被读取）。
- 本目录文本由 PDF 抽取而来，个别断行/连字符已做修复，若与 PDF 原文有出入以官方 PDF 为准。
