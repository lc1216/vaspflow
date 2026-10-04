# SYMPREC

> 来源：[VASP Wiki · SYMPREC](https://vasp.at/wiki/SYMPREC)

**说明**：determines to which accuracy the positions in the file must be specified (as of VASP.4.4.4).

| 字段 | 值 |
| --- | --- |
| 标签 | `SYMPREC` |
| 类型 | [real] |
| 默认值 | 10^{-5} |

## 官方文档

SYMPREC determines to which accuracy the positions in the [POSCAR](https://vasp.at/wiki/POSCAR) file must be specified (as of VASP.4.4.4).

---

SYMPREC determines how accurately the positions in the [POSCAR](https://vasp.at/wiki/POSCAR) file must be specified.
Increasing SYMPREC means that the positions in the [POSCAR](https://vasp.at/wiki/POSCAR) file can be specified with less accuracy (increasing fuzziness). Please also have a look at [this section](https://vasp.at/wiki/POSCAR#Precision_and_symmetry).

### Related tags and articles

[ISYM](https://vasp.at/wiki/ISYM)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SYMPREC%22_incategory:%22Examples%22)

---

分类：INCAR tag、Symmetry
