# LOBSTER 常用键清单

排序依据：**出现在多少份官方示例 input 里**，其次看正文/FAQ 里的被提及次数（统计对象：用户手册 §2.2 示例 lobsterin + FAQ 里的输入片段；另统计手册正文/FAQ 的提及次数）。

- 在官方示例 input 里真正写过的关键词：**8** 个
- 只在正文/FAQ 里被提到的：5 个
- 本目录共收录 **61** 个关键词

手册 §2.1 原文：*通常默认参数就够了，你一般只需要设能量窗口、局域基组、以及要做 COHP 分析的原子对*——下面的排名与之一致。

## 官方示例 input 里用到的（8 个）

| 排名 | 关键词 | 示例中出现 | 正文提及 | 说明 |
| --- | --- | --- | --- | --- |
| 1 | [`cohpBetween`](lobsterin/standard/cohpBetween.md) | 2 | 2 | This repeatable keyword selects a pair of two atoms for bonding analysis; seelobsterin |
| 2 | [`cohpGenerator`](lobsterin/standard/cohpGenerator.md) | 2 | 2 | （手册正文补录）from 1.4 to 1.5 type Ga type Sr |
| 3 | [`molecule`](lobsterin/standard/molecule.md) | 1 | 4 | （手册正文补录）keyword is defined, in the lobsterin file, bonds involving molecules can be defin… |
| 4 | [`basisFunctions`](lobsterin/standard/basisFunctions.md) | 1 | 2 | （手册正文补录）This repeatable keyword lets you specify the employed basis functions for each el… |
| 5 | [`cell`](lobsterin/standard/cell.md) | 1 | 1 | （手册正文补录）the corre-sponding translation vector can be added by the keyword  cell ” like t… |
| 6 | [`COHPStartEnergy`](lobsterin/standard/COHPStartEnergy.md) | 1 | 1 | Energy in eV where bonding analysis (pDOS, pCOOP and |
| 7 | [`COHPEndEnergy`](lobsterin/standard/COHPEndEnergy.md) | 1 | 0 | Energy in eV where bonding analysis (pDOS, pCOOP and pCOHP) stops, relative to the Fermi … |
| 8 | [`includeOrbitals`](lobsterin/standard/includeOrbitals.md) | 1 | 0 | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |

## 只在正文/FAQ 里提到的（5 个，按提及次数）

| 关键词 | 正文提及 | 说明 |
| --- | --- | --- |
| [`orbitalWise`](lobsterin/standard/orbitalWise.md) | 3 | Appending this keyword after thecohpBetweenor |
| [`pbeVaspFit2015`](lobsterin/standard/pbeVaspFit2015.md) | 2 | （手册正文补录）(up to Lr; yes, that is Z = 103). |
| [`gaussianSmearingWidth`](lobsterin/standard/gaussianSmearingWidth.md) | 1 | （手册正文补录）If using Gaussian broadening for energy integration (equiv-alent to ISMEAR = 0 in… |
| [`loadProjectionFromFile`](lobsterin/experts/loadProjectionFromFile.md) | 1 | （手册正文补录）The se two keywords allow you to sav e the results of the projection or load them… |
| [`printLmosOnAtoms`](lobsterin/standard/printLmosOnAtoms.md) | 1 | Followed by indices of targeted atoms, this keyword will calculate embedded localized mol… |

## Standard commands（示例里用到的 8 个）

| 关键词 | 示例中出现 | 正文提及 |
| --- | --- | --- |
| [`cohpBetween`](lobsterin/standard/cohpBetween.md) | 2 | 2 |
| [`cohpGenerator`](lobsterin/standard/cohpGenerator.md) | 2 | 2 |
| [`molecule`](lobsterin/standard/molecule.md) | 1 | 4 |
| [`basisFunctions`](lobsterin/standard/basisFunctions.md) | 1 | 2 |
| [`COHPStartEnergy`](lobsterin/standard/COHPStartEnergy.md) | 1 | 1 |
| [`cell`](lobsterin/standard/cell.md) | 1 | 1 |
| [`COHPEndEnergy`](lobsterin/standard/COHPEndEnergy.md) | 1 | 0 |
| [`includeOrbitals`](lobsterin/standard/includeOrbitals.md) | 1 | 0 |

## 官方示例 lobsterin（手册 §2.2，节选）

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

---

由 `fetch_lobster.py` 自动生成。
