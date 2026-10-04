# EMAX

> 来源：[VASP Wiki · EMAX](https://vasp.at/wiki/EMAX)

**说明**：specifies the upper boundary of the energy range for the evaluation of the electronic density of states (DOS).

| 字段 | 值 |
| --- | --- |
| 标签 | `EMAX` |
| 类型 | [real] |
| 默认值 | highest KS eigenvalue + \Delta |

## 官方文档

EMAX specifies the  upper boundary of the energy range for the evaluation of the electronic [density of states](https://vasp.at/wiki/Density_of_states) (DOS).

---

The DOS is evaluated each [NBLOCK](https://vasp.at/wiki/NBLOCK) steps, [DOSCAR](https://vasp.at/wiki/DOSCAR)  is updated each  [NBLOCK](https://vasp.at/wiki/NBLOCK)*[KBLOCK](https://vasp.at/wiki/KBLOCK) steps.

### Related tags and articles

[EMIN](https://vasp.at/wiki/EMIN), [NEDOS](https://vasp.at/wiki/NEDOS),
[DOSCAR](https://vasp.at/wiki/DOSCAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EMAX%22_incategory:%22Examples%22)

---

分类：Density of states、INCAR tag
