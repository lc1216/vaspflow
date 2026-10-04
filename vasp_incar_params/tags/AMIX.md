# AMIX

> 来源：[VASP Wiki · AMIX](https://vasp.at/wiki/AMIX)

**说明**：specifies the linear mixing parameter.

| 字段 | 值 |
| --- | --- |
| 标签 | `AMIX` |
| 类型 | [real] |
| 默认值 | 0.8 if ISPIN =1 and one uses US-PPs = 0.4 if ISPIN =2 and one uses US-PPs = 0.4 if one uses PAW datasets |
| 默认值条件 | if 1 and one uses US-PPs → 0.4；if 2 and one uses US-PPs → 0.4 |

## 官方文档

AMIX specifies the linear mixing parameter.

---

In VASP the eigenvalue spectrum of the charge dielectric matrix is calculated and written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file at each electronic step. This allows a rather easy optimization of the mixing parameters, if required. Search in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file for

```
eigenvalues of (default mixing * dielectric matrix)
```


### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22AMIX%22_incategory:%22Examples%22)

---

分类：Density mixing、INCAR tag
