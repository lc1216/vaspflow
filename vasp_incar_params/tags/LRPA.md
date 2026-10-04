# LRPA

> 来源：[VASP Wiki · LRPA](https://vasp.at/wiki/LRPA)

**说明**：.TRUE. includes local field effect on the Hartree level only.

| 字段 | 值 |
| --- | --- |
| 标签 | `LRPA` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

For LRPA=.TRUE. local field effects are included on the Hartree level only. This means that cell periodic microscopic changes of the local potential related to the change of the Hartree potential are included.

For LRPA=.FALSE. changes of the Hartree *and the exchange-correlation potential* are included. This usually increases the dielectric constants. The final values for the dielectric tensor can be found in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file after the lines.

```
MACROSCOPIC STATIC DIELECTRIC TENSOR (including local field effects in RPA (Hartree))
```

For LRPA=.FALSE. the dielectric tensor is written after the lines:

```
MACROSCOPIC STATIC DIELECTRIC TENSOR (including local field effects in DFT)
```

The dielectric tensor *excluding* local field effects is always calculated (regardless of LRPA). The piezoelectric tensors and the Born effective charges as well as the ionic contributions the to dielectric tensor are only calculated for LRPA=.FALSE..

> **Warning**: We recommend using the LRPA tag only in combination with LEPSILON or LCALCEPS, where the treatment of the terms beyond RPA is unambiguous. In the MBPT calculations various approximations beyond RPA can be used, hence more precise control of the included terms should be used via the tags LHARTREE, LADDER, and LFXC.

### Related tags and articles

[LEPSILON](https://vasp.at/wiki/LEPSILON),
[LCALCEPS](https://vasp.at/wiki/LCALCEPS),
[LHARTREE](https://vasp.at/wiki/LHARTREE),
[LADDER](https://vasp.at/wiki/LADDER),
[LFXC](https://vasp.at/wiki/LFXC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LRPA%22_incategory:%22Examples%22)

---

---

分类：Dielectric properties、INCAR tag、Linear response
