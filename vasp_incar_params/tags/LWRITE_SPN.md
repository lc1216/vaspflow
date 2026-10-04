# LWRITE SPN

> 来源：[VASP Wiki · LWRITE SPN](https://vasp.at/wiki/LWRITE_SPN)

**说明**：Write wannier90.spn file for noncollinear calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `LWRITE SPN` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

Write **wannier90.spn** file for noncollinear calculations.

---

For noncollinear calculations ([LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=T using vasp_ncl) the **wannier90.spn** file is written when

```
 LWANNIER90=T ! switch on Wannier90 interface
```

The file is formatted, and the appropriate line (`spn_formatted = .true.`) is automatically added to the **wannier90.win** file.

> **Warning**: Only the default setting for SAXIS is supported.

> **Mind**: Available for VASP version > 6.4.2.

### Related tags and articles

[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWRITE_UNK](https://vasp.at/wiki/LWRITE_UNK),
[LWRITE_MMN_AMN](https://vasp.at/wiki/LWRITE_MMN_AMN),
[LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN),
[NUM_WANN](https://vasp.at/wiki/NUM_WANN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LWANNIER90%22_incategory:%22Examples%22)

---

分类：INCAR tag、Magnetism、Wannier functions
