# NTARGET STATES

> 来源：[VASP Wiki · NTARGET STATES](https://vasp.at/wiki/NTARGET_STATES)

**说明**：Controls which Wannier states are excluded in constrained random-phase approximation. Check also.

| 字段 | 值 |
| --- | --- |
| 标签 | `NTARGET STATES` |
| 类型 | [integer array] |
| 默认值 | — |

## INCAR 用法示例

```text
NTARGET_STATES = 1 2 4
```

## 官方文档

Controls which Wannier states are excluded in constrained random-phase approximation. Check also [NCRPA_BANDS](https://vasp.at/wiki/NCRPA_BANDS).

---

This tag is effective for `ALGO = CRPA` and ignored otherwise.
For instance

```
```

selects the Wannier state 1, 2 and 4, where the ordering of the Wannier states depends on the chosen basis set.

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[NCRPA_BANDS](https://vasp.at/wiki/NCRPA_BANDS),
[LOCALIZED_BASIS](https://vasp.at/wiki/LOCALIZED_BASIS)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22NTARGET_STATES%22_incategory:%22Howto%22)

---

分类：Constrained-random-phase approximation、INCAR tag、Many-body perturbation theory、Strongly correlated electrons、Wannier functions
