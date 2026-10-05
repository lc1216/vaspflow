# Global variables

postw90 全局量：后处理 k 网格、有效模型、能带插值

共 27 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`kmesh`](kmesh.md) | — | integer(:) | 12 |  |
| [`kmesh_spacing`](kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`effective_model`](effective_model.md) | false | logical | — |  |
| [`wanint_kpoint_file`](wanint_kpoint_file.md) | false | logical | — |  |
| [`adpt_smr`](adpt_smr.md) | true | logical | — |  |
| [`adpt_smr_fac`](adpt_smr_fac.md) | $\sqrt{2}$ | real(kind=dp) | — |  |
| [`adpt_smr_max`](adpt_smr_max.md) | 1 | real(kind=dp) | — |  |
| [`smr_type`](smr_type.md) | gauss | character(len=120) | 3 |  |
| [`smr_fixed_en_width`](smr_fixed_en_width.md) | 0 eV | real(kind=dp) | — |  |
| [`smr_max_arg`](smr_max_arg.md) | 5 | real(kind=dp) | — |  |
| [`num_elec_per_state`](num_elec_per_state.md) | 1 if | integer | 2 |  |
| [`scissors_shift`](scissors_shift.md) | 0 eV (i | real(kind=dp) | 3 |  |
| [`num_valence_bands`](num_valence_bands.md) | No default | integer | 5 |  |
| [`spin_decomp`](spin_decomp.md) | false | logical | 1 |  |
| [`spin_axis_polar`](spin_axis_polar.md) | 0 | real(kind=dp) | — |  |
| [`spin_axis_azimuth`](spin_axis_azimuth.md) | 0 | real(kind=dp) | — |  |
| [`spin_moment`](spin_moment.md) | false | logical | 2 |  |
| [`spin_kmesh`](spin_kmesh.md) | — | integer(:) | — |  |
| [`spin_kmesh_spacing`](spin_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`uHu_formatted`](uHu_formatted.md) | — | logical | 22 |  |
| [`spn_formatted`](spn_formatted.md) | false | logical | 14 |  |
| [`berry_curv_unit`](berry_curv_unit.md) | ang2 | character(len=20) | 8 |  |
| [`sc_use_eta_corr`](sc_use_eta_corr.md) | true | logical | 2 |  |
| [`transl_inv`](transl_inv.md) | false | logical | 3 |  |
| [`transl_inv_full`](transl_inv_full.md) | false | logical | 6 |  |
| [`use_degen_pert`](use_degen_pert.md) | false | logical | — |  |
| [`degen_thr`](degen_thr.md) | $10^{-4}$ | real(kind=dp) | — |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
