# dis_proj_auto

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-dis_proj_auto)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_proj_auto` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

Determine the projectability thresholds `dis_proj_min` and `dis_proj_max`
automatically at runtime, instead of setting them by hand. The pooled
distribution of per-state projectabilities (over all bands and
$\mathbf{k}$-points) is split into `dis_proj_auto_num_classes` classes by
multi-level Otsu thresholding; `dis_proj_min` is set to the lowest
threshold and `dis_proj_max` to the highest.

Only has an effect when `dis_froz_proj = .true.`. If `dis_proj_min` and
`dis_proj_max` are set explicitly, they take precedence and the automatic
thresholding is disabled; explicitly setting `dis_proj_auto = .true.`
together with explicit thresholds is an error.

Note

As for projectability disentanglement in general (see `dis_froz_proj`),
this assumes the `amn` file uses orthonormal projectors, so that the
projectabilities $(A A^\dagger)_{nn}$ lie in $[0, 1]$. The pseudo-atomic
projection of `pw2wannier90` satisfies this by default
(`atom_proj_ortho = .true.`).

The default value is `.true.`.
