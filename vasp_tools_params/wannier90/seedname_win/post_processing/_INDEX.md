# Post-Processing

后处理：能带/费米面绘图、输运、hopping 输出

共 55 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`wannier_plot`](wannier_plot.md) | — | logical | 16 |  |
| [`wannier_plot_list`](wannier_plot_list.md) | — | integer(:) | 4 |  |
| [`wannier_plot_supercell`](wannier_plot_supercell.md) | 2 | integer | 15 |  |
| [`wannier_plot_format`](wannier_plot_format.md) | — | character(len=20) | 1 |  |
| [`wannier_plot_mode`](wannier_plot_mode.md) | — | character(len=20) | 1 |  |
| [`wannier_plot_radius`](wannier_plot_radius.md) | 3 | real(kind=dp) | 1 |  |
| [`wannier_plot_scale`](wannier_plot_scale.md) | 1 | real(kind=dp) | — |  |
| [`wannier_plot_spinor_mode`](wannier_plot_spinor_mode.md) | — | character(len=20) | — |  |
| [`wannier_plot_spinor_phase`](wannier_plot_spinor_phase.md) | — | logical | — |  |
| [`bands_plot`](bands_plot.md) | false | logical | 54 |  |
| [`bands_num_points`](bands_num_points.md) | — | integer | 30 |  |
| [`bands_plot_format`](bands_plot_format.md) | — | character(len=20) | 11 |  |
| [`bands_plot_project`](bands_plot_project.md) | — | integer(:) | — |  |
| [`bands_plot_mode`](bands_plot_mode.md) | — | character(len=20) | 1 |  |
| [`bands_plot_dim`](bands_plot_dim.md) | — | integer | 1 |  |
| [`fermi_surface_plot`](fermi_surface_plot.md) | false | logical | — |  |
| [`fermi_surface_num_points`](fermi_surface_num_points.md) | — | integer | — |  |
| [`fermi_energy`](fermi_energy.md) | 0 | real(kind=dp) | 45 |  |
| [`fermi_energy_min`](fermi_energy_min.md) | No default | real(kind=dp) | 15 |  |
| [`fermi_energy_max`](fermi_energy_max.md) | fermi_energy_min + 1 | real(kind=dp) | 15 |  |
| [`fermi_energy_step`](fermi_energy_step.md) | 0 | real(kind=dp) | 15 |  |
| [`fermi_surface_plot_format`](fermi_surface_plot_format.md) | — | character(len=20) | — |  |
| [`write_hr`](write_hr.md) | false | logical | 14 |  |
| [`write_rmn`](write_rmn.md) | false | logical | 3 |  |
| [`write_bvec`](write_bvec.md) | false | logical | 1 |  |
| [`write_tb`](write_tb.md) | false | logical | — |  |
| [`write_ndegen_applied`](write_ndegen_applied.md) | false | logical | 3 |  |
| [`transport`](transport.md) | — | logical | 5 |  |
| [`transport_mode`](transport_mode.md) | — | character(len=20) | 5 |  |
| [`tran_win_min`](tran_win_min.md) | -3 | real(kind=dp) | 5 |  |
| [`tran_win_max`](tran_win_max.md) | 3 | real(kind=dp) | 5 |  |
| [`tran_energy_step`](tran_energy_step.md) | 0 | real(kind=dp) | 5 |  |
| [`tran_num_bb`](tran_num_bb.md) | 0 | integer | 2 |  |
| [`tran_num_ll`](tran_num_ll.md) | 0 | integer | 2 |  |
| [`tran_num_rr`](tran_num_rr.md) | 0 | integer | — |  |
| [`tran_num_cc`](tran_num_cc.md) | 0 | integer | — |  |
| [`tran_num_lc`](tran_num_lc.md) | 0 | integer | — |  |
| [`tran_num_cr`](tran_num_cr.md) | 0 | integer | — |  |
| [`tran_num_cell_ll`](tran_num_cell_ll.md) | 0 | integer | 2 |  |
| [`tran_num_cell_rr`](tran_num_cell_rr.md) | 0 | integer | — |  |
| [`tran_num_bandc`](tran_num_bandc.md) | 0 | integer | — |  |
| [`tran_write_ht`](tran_write_ht.md) | false | logical | — |  |
| [`tran_read_ht`](tran_read_ht.md) | false | logical | 3 |  |
| [`tran_easy_fix`](tran_easy_fix.md) | false | logical | — |  |
| [`tran_use_same_lead`](tran_use_same_lead.md) | true | logical | — |  |
| [`tran_group_threshold`](tran_group_threshold.md) | — | real(kind=dp) | — |  |
| [`translation_centre_frac`](translation_centre_frac.md) | (0 | real(kind=dp)(3) | 5 |  |
| [`use_ws_distance`](use_ws_distance.md) | true | logical | 79 |  |
| [`ws_distance_tol`](ws_distance_tol.md) | $10^{-5}$ | real(kind=dp) | — |  |
| [`write_u_matrices`](write_u_matrices.md) | false | logical | 2 |  |
| [`hr_cutoff`](hr_cutoff.md) | 0 | real(kind=dp) | — |  |
| [`dist_cutoff`](dist_cutoff.md) | 1000 | real(kind=dp) | 5 |  |
| [`dist_cutoff_hc`](dist_cutoff_hc.md) | the value of | real(kind=dp) | — |  |
| [`dist_cutoff_mode`](dist_cutoff_mode.md) | — | character(len=20) | 5 |  |
| [`one_dim_axis`](one_dim_axis.md) | No default | character(len=20) | 5 |  |

## 非键值型构造

- **kpoint_path** → [`kpoint_path.md`](kpoint_path.md)
- **explicit_kpath and explicit_kpath_labels** → [`explicit_kpath_and_explicit_kpath_labels.md`](explicit_kpath_and_explicit_kpath_labels.md)
- **ws_search_size** → [`ws_search_size.md`](ws_search_size.md)

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
