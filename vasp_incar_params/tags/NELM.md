# NELM

> 来源：[VASP Wiki · NELM](https://vasp.at/wiki/NELM)

**说明**：sets the maximum number of electronic SC (self-consistency) steps.

| 字段 | 值 |
| --- | --- |
| 标签 | `NELM` |
| 类型 | [integer] |
| 默认值 | 60 |

## 官方文档

NELM sets the maximum number of electronic SC (self-consistency) steps.

---

Normally, there is no need to change the default value: if the self-consistency loop does not converge within 40 steps, it will probably not converge at all. In this case you should reconsider the tags [IALGO](https://vasp.at/wiki/IALGO) or [ALGO](https://vasp.at/wiki/ALGO), [LSUBROT](https://vasp.at/wiki/LSUBROT), and the [mixing parameters](https://vasp.at/wiki/Category:Density_mixing).

The same stands for [ALGO](https://vasp.at/wiki/ALGO) = TIMEEV, as the value is set to be sufficient to ensure numerical stability when propagating in time. If you wish to set it by yourself, be advised that the input value must be greater than 100, otherwise VASP will ignore it and fall to the default settings.

### Related tags and articles

[NELMDL](https://vasp.at/wiki/NELMDL),
[NELMIN](https://vasp.at/wiki/NELMIN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NELM%22_incategory:%22Examples%22)

---

分类：Electronic minimization、INCAR tag
