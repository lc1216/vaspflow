# CLL

> 来源：[VASP Wiki · CLL](https://vasp.at/wiki/CLL)

**说明**：selects the angular quantum number $l$ of the excited core electron when using >0.

| 字段 | 值 |
| --- | --- |
| 标签 | `CLL` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

CLL selects the angular quantum number ${ l }$ of the excited core electron when using [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)>0.

---

> **Mind**: Currently the spin-orbit coupling is only supported in the valence and conduction states but not in the core states. Hence, the splitting of an absorption edge with the orbital quantum number L>0 is not captured. For example, the splitting to L2 and L3-edges is not captured in the calculations and instead, a single L-edge is shown.

### Related tags and articles

[ICORELEVEL](https://vasp.at/wiki/ICORELEVEL),
[CLZ](https://vasp.at/wiki/CLZ)
[CLNT](https://vasp.at/wiki/CLNT),
[CLN](https://vasp.at/wiki/CLN),
CLL
[LADDER](https://vasp.at/wiki/LADDER),
[LHARTREE](https://vasp.at/wiki/LHARTREE),
[NBANDSV](https://vasp.at/wiki/NBANDSV),
[NBANDSO](https://vasp.at/wiki/NBANDSO),
[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX),
[ANTIRES](https://vasp.at/wiki/ANTIRES)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CLL%22_incategory:%22Examples%22)

---

---

分类：Dielectric properties、INCAR tag、Linear response、XAS
