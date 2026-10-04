# NICS

> 来源：[VASP Wiki · NICS](https://vasp.at/wiki/NICS)

**说明**：The file contains the NMR nucleus-independent chemical shielding (NICS) in ppm. It is written if .TRUE. is set and no is present. …

| 字段 | 值 |
| --- | --- |
| 标签 | `NICS` |
| 类型 | — |
| 默认值 | — |

## 官方文档

The NICS file contains the NMR nucleus-independent chemical shielding (NICS) in ppm. It is written if [NUCIND](https://vasp.at/wiki/NUCIND) = .TRUE. is set and no [POSNICS](https://vasp.at/wiki/POSNICS) is present. The format is the same as [CHGCAR](https://vasp.at/wiki/CHGCAR) with a header to define the grid and then 9 blocks that correspond to the indices of the chemical shielding tensor ${ \sigma_{ij} }$: ${ \sigma_{xx} }$, ${ \sigma_{xy} }$, ${ \sigma_{xz} }$, ${ \sigma_{yx} }$, ${ \sigma_{yy} }$, ${ \sigma_{yz} }$, ${ \sigma_{zx} }$, ${ \sigma_{zy} }$, and ${ \sigma_{zz} }$.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG),
[NUCIND](https://vasp.at/wiki/NUCIND),
[LNICSALL](https://vasp.at/wiki/LNICSALL)

---

分类：INCAR tag、NMR
