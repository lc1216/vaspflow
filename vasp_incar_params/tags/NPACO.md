# NPACO

> 来源：[VASP Wiki · NPACO](https://vasp.at/wiki/NPACO)

**说明**：sets the number of slots in the pair-correlation function written to.

| 字段 | 值 |
| --- | --- |
| 标签 | `NPACO` |
| 类型 | [integer] |
| 默认值 | 256 |

## 官方文档

NPACO sets the number of slots in the pair-correlation function written to [PCDAT](https://vasp.at/wiki/PCDAT).

---

VASP evaluates the pair-correlation function each [NBLOCK](https://vasp.at/wiki/NBLOCK) steps and writes the PC-function after [NBLOCK](https://vasp.at/wiki/NBLOCK)×[KBLOCK](https://vasp.at/wiki/KBLOCK) steps to the [PCDAT](https://vasp.at/wiki/PCDAT) file.

### Related tags and articles

[APACO](https://vasp.at/wiki/APACO),
[NBLOCK](https://vasp.at/wiki/NBLOCK),
[KBLOCK](https://vasp.at/wiki/KBLOCK),
[PCDAT](https://vasp.at/wiki/PCDAT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NPACO%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics
