# EMIN

> 来源：[VASP Wiki · EMIN](https://vasp.at/wiki/EMIN)

**说明**：specifies the lower boundary of the energy range for the evaluation of the electronic density of states (DOS).

| 字段 | 值 |
| --- | --- |
| 标签 | `EMIN` |
| 类型 | [real] |
| 默认值 | lowest KS eigenvalue - \Delta |

## 官方文档

EMIN specifies the  lower boundary of the energy range for the evaluation of the electronic [density of states](https://vasp.at/wiki/Density_of_states) (DOS).

---

The DOS is evaluated each [NBLOCK](https://vasp.at/wiki/NBLOCK) steps, [DOSCAR](https://vasp.at/wiki/DOSCAR) is updated each [NBLOCK](https://vasp.at/wiki/NBLOCK)*[KBLOCK](https://vasp.at/wiki/KBLOCK) steps.

> **Tip**: Set EMIN to a value larger than EMAX, if you are not sure where the region of interest lies.

### Related tags and articles

[EMAX](https://vasp.at/wiki/EMAX), [NEDOS](https://vasp.at/wiki/NEDOS),
[DOSCAR](https://vasp.at/wiki/DOSCAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EMIN%22_incategory:%22Examples%22)

---

分类：Density of states、INCAR tag
