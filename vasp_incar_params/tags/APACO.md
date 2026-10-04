# APACO

> 来源：[VASP Wiki · APACO](https://vasp.at/wiki/APACO)

**说明**：sets the maximum distance in the evaluation of the pair-correlation function (in Å).

| 字段 | 值 |
| --- | --- |
| 标签 | `APACO` |
| 类型 | [real] |
| 默认值 | 10 |

## 官方文档

APACO sets the maximum distance in the evaluation of the pair-correlation function (in Å).

---

VASP evaluates the pair-correlation function each [NBLOCK](https://vasp.at/wiki/NBLOCK) steps and writes it after [NBLOCK](https://vasp.at/wiki/NBLOCK)×[KBLOCK](https://vasp.at/wiki/KBLOCK) steps to the [PCDAT](https://vasp.at/wiki/PCDAT) file.

### Related tags and articles

[NPACO](https://vasp.at/wiki/NPACO),
[NBLOCK](https://vasp.at/wiki/NBLOCK),
[KBLOCK](https://vasp.at/wiki/KBLOCK),
[PCDAT](https://vasp.at/wiki/PCDAT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22APACO%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics
