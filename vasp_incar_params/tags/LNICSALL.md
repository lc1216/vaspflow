# LNICSALL

> 来源：[VASP Wiki · LNICSALL](https://vasp.at/wiki/LNICSALL)

**说明**：.TRUE. calculates the NICS at the positions on the fine FFT grid x x.

| 字段 | 值 |
| --- | --- |
| 标签 | `LNICSALL` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

> **Mind**: Available as of VASP 6.6.0

---

LNICSALL=.TRUE. ensures that the FFT grid [NGXF](https://vasp.at/wiki/NGXF) x [NGYF](https://vasp.at/wiki/NGYF) x [NGZF](https://vasp.at/wiki/NGZF) is used to calculate the NICS (nucleus-independent chemical shift) points. These chemical shieldings will be printed to [NICS](https://vasp.at/wiki/NICS).

> **Mind**: If `LNICSALL = True` is set, and POSNICS is also present, LNICSALL will take precedent.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG),
[NUCIND](https://vasp.at/wiki/NUCIND),
[NICS](https://vasp.at/wiki/NICS),
[tutorial](https://www.vasp.at/tutorials/latest/nmr/part3/#NMR-e11)

---

分类：INCAR tag、NMR
