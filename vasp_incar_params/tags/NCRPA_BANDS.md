# NCRPA BANDS

> 来源：[VASP Wiki · NCRPA BANDS](https://vasp.at/wiki/NCRPA_BANDS)

**说明**：Controls which bands are excluded in the constrained random-phase approximation. Check also.

| 字段 | 值 |
| --- | --- |
| 标签 | `NCRPA BANDS` |
| 类型 | [integer array] |
| 默认值 | — |

## INCAR 用法示例

```text
NCRPA_BANDS = 21 22 23
```

## 官方文档

Controls which bands are excluded in the constrained random-phase approximation. Check also [NTARGET_STATES](https://vasp.at/wiki/NTARGET_STATES).

---

This tag is effective for `ALGO = CRPA` and ignored otherwise.

For instance

```
```

removes all screening effects between bands 21, 22 and 23 from the constrained random-phase approximation of the screened Coulomb interaction.

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[NTARGET_STATES](https://vasp.at/wiki/NTARGET_STATES)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22NCRPA_BANDS%22_incategory:%22Howto%22)

---

分类：Constrained-random-phase approximation、INCAR tag、Many-body perturbation theory
