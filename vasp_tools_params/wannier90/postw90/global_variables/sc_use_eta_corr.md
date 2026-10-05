# sc_use_eta_corr

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-sc_use_eta_corr)

| 字段 | 值 |
| --- | --- |
| 参数 | `sc_use_eta_corr` |
| 类型 | logical |
| 默认值 | true |

## 官方文档

If `sc_use_eta_corr=true`, apply the finite-eta correction of the shift
current (Eq. (19) of Ref. 1). Without the
correction, the convention of the Bloch sum (determined by
`sc_phase_conv`) can affect the computed shift-current spectra. See Ref.
1 for details.

The default value is `true`.
