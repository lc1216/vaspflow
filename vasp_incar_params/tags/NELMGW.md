# NELMGW

> 来源：[VASP Wiki · NELMGW](https://vasp.at/wiki/NELMGW)

**说明**：sets the number of self-consistent GW steps. Available as of 6.3.0.

| 字段 | 值 |
| --- | --- |
| 标签 | `NELMGW` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

NELMGW sets the number of self-consistent GW steps.
Available as of 6.3.0.

---

This tag is effective for [ALGO](https://vasp.at/wiki/ALGO)=EVGW[0] | QPGW[0] | GW[0][R][K] and ignored otherwise.
For instance

```
ALGO = EVGW0
```

performs a [partially self-consistent GW calculations](https://vasp.at/wiki/GW_calculations#gw0), where ${ G }$ is updated four times.

Omit [NBANDS](https://vasp.at/wiki/NBANDS) and [NELM](https://vasp.at/wiki/NELM) to select the [single-step GW procedure](https://vasp.at/wiki/GW_calculations#GW_in_one_go).

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO), [GW calculations](https://vasp.at/wiki/GW_calculations)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NELMGW%22_incategory:%22Examples%22)

---

---

分类：GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
