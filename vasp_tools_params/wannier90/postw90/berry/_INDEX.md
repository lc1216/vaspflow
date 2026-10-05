# berry

Berry 相位：反常霍尔、圆二色、位移电流等（berry_task）

共 32 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`berry`](berry.md) | false | logical | 33 |  |
| [`berry_task`](berry_task.md) | No default | character(len=120) | 41 |  |
| [`berry_kmesh`](berry_kmesh.md) | — | integer(:) | 38 |  |
| [`berry_kmesh_spacing`](berry_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`berry_curv_adpt_kmesh`](berry_curv_adpt_kmesh.md) | 1 | integer | 1 |  |
| [`berry_curv_adpt_kmesh_thresh`](berry_curv_adpt_kmesh_thresh.md) | 100 | real(kind=dp) | 1 |  |
| [`kubo_freq_min`](kubo_freq_min.md) | — | real(kind=dp) | 13 |  |
| [`kubo_freq_max`](kubo_freq_max.md) | dis_froz_max | real(kind=dp) | 16 |  |
| [`kubo_freq_step`](kubo_freq_step.md) | 0 | real(kind=dp) | 16 |  |
| [`kubo_eigval_max`](kubo_eigval_max.md) | the upper | real(kind=dp) | 2 |  |
| [`kubo_adpt_smr`](kubo_adpt_smr.md) | — | logical | 15 |  |
| [`kubo_adpt_smr_fac`](kubo_adpt_smr_fac.md) | — | real(kind=dp) | 1 |  |
| [`kubo_adpt_smr_max`](kubo_adpt_smr_max.md) | — | real(kind=dp) | 1 |  |
| [`kubo_smr_fixed_en_width`](kubo_smr_fixed_en_width.md) | — | real(kind=dp) | 7 |  |
| [`kubo_smr_type`](kubo_smr_type.md) | — | character(len=120) | — |  |
| [`shc_freq_scan`](shc_freq_scan.md) | false | logical | 15 |  |
| [`shc_method`](shc_method.md) | — | character(len=120) | 15 |  |
| [`shc_alpha`](shc_alpha.md) | 1 | integer | 15 |  |
| [`shc_beta`](shc_beta.md) | 2 | integer | 15 |  |
| [`shc_gamma`](shc_gamma.md) | 3 | integer | 15 |  |
| [`shc_bandshift`](shc_bandshift.md) | false | logical | — |  |
| [`shc_bandshift_firstband`](shc_bandshift_firstband.md) | No default | integer | — |  |
| [`shc_bandshift_energyshift`](shc_bandshift_energyshift.md) | No default | real(kind=dp) | — |  |
| [`tetrahedron_method`](tetrahedron_method.md) | false | logical | 2 |  |
| [`tetrahedron_cutoff`](tetrahedron_cutoff.md) | $10^{-4}$ | real(kind=dp) | 2 |  |
| [`tetrahedron_avoid_degeneracy`](tetrahedron_avoid_degeneracy.md) | $3\times10^{-4}$ | real(kind=dp) | 1 |  |
| [`sc_eta`](sc_eta.md) | 0 | real(kind=dp) | 8 |  |
| [`sc_phase_conv`](sc_phase_conv.md) | 1 | integer | 7 |  |
| [`sc_w_thr`](sc_w_thr.md) | 5 | real(kind=dp) | — |  |
| [`kdotp_kpoint`](kdotp_kpoint.md) | 0 | real(kind=dp)(3) | 2 |  |
| [`kdotp_num_bands`](kdotp_num_bands.md) | No default | integer | 2 |  |
| [`kdotp_bands`](kdotp_bands.md) | No default | integer(kdotp_num_bands) | 2 |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
