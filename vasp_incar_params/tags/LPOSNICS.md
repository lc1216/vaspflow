# LPOSNICS

> 来源：[VASP Wiki · LPOSNICS](https://vasp.at/wiki/LPOSNICS)

**说明**：controls if VASP reads the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPOSNICS` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .TRUE. if POSNICS file is present. |

## 官方文档

LPOSNICS controls if VASP reads the [POSNICS](https://vasp.at/wiki/POSNICS) file.

> **Mind**: Available as of VASP 6.6.0

---

To avoid reading the [POSNICS](https://vasp.at/wiki/POSNICS) file without removing it from the working directory, the LPOSNICS tag can be set to `.FALSE.` in the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG),
[NUCIND](https://vasp.at/wiki/NUCIND),
[POSNICS](https://vasp.at/wiki/POSNICS),
[tutorial](https://www.vasp.at/tutorials/latest/nmr/part3/#NMR-e09)

---

分类：INCAR tag、NMR
