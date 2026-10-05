# Wannier90 参数总表

共 **248** 个参数（248 条参数条目，按官方层级分组；无跨层级重复。）

详细说明见各子目录。

> **wannier90.x**（[上游文档](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/)）
>
> Parameters

> **postw90.x**（[上游文档](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/)）
>
> Parameters

本工具的参数分属两个程序，各自读取同一个 `seedname.win` 的不同部分：

- **wannier90.x**（`seedname_win/`）：`seedname.win` 里由 wannier90.x 读取的参数（官方 Keyword List）
- **postw90.x**（`postw90/`）：`seedname.win` 里由 postw90.x 读取的后处理参数（按功能模块分组）

## wannier90.x（`seedname_win/`）

### System（13 个参数）

体系设置：单元格、k 点网格、投影基组、Shells

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`num_wann`](seedname_win/system/num_wann.md) | No default | integer | 162 |  |
| [`num_bands`](seedname_win/system/num_bands.md) | num_bands | integer | 131 |  |
| [`mp_grid`](seedname_win/system/mp_grid.md) | No default | integer, dimension(3) | 167 |  |
| [`gamma_only`](seedname_win/system/gamma_only.md) | false | logical | 12 |  |
| [`spinors`](seedname_win/system/spinors.md) | false | logical | 55 |  |
| [`shell_list`](seedname_win/system/shell_list.md) | — | integer(:) | — |  |
| [`kmesh_shell_from_file`](seedname_win/system/kmesh_shell_from_file.md) | — | logical | 1 |  |
| [`search_shells`](seedname_win/system/search_shells.md) | 36 | integer | 72 |  |
| [`skip_B1_tests`](seedname_win/system/skip_B1_tests.md) | — | logical | — |  |
| [`nnkpts`](seedname_win/system/nnkpts.md) | — | integer, dimension(:, 5) | — |  |
| [`kmesh_tol`](seedname_win/system/kmesh_tol.md) | 0 | real(kind=dp) | — |  |
| [`higher_order_n`](seedname_win/system/higher_order_n.md) | — | integer | 9 |  |
| [`higher_order_nearest_shells`](seedname_win/system/higher_order_nearest_shells.md) | — | logical | 1 |  |

非键值型构造：`Cell Lattice Vectors`、`Ionic Positions`、`K-points`、`Shells`

### Job Control（14 个参数）

任务控制：读写文件、重启、打印级别、单位

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`postproc_setup`](seedname_win/job_control/postproc_setup.md) | false | logical | 3 |  |
| [`iprint`](seedname_win/job_control/iprint.md) | 1 | integer | 23 |  |
| [`optimisation`](seedname_win/job_control/optimisation.md) | 3 | integer | 2 |  |
| [`length_unit`](seedname_win/job_control/length_unit.md) | — | character(len=20) | 14 |  |
| [`exclude_bands`](seedname_win/job_control/exclude_bands.md) | — | integer(:) | 33 |  |
| [`select_projections`](seedname_win/job_control/select_projections.md) | — | integer(:) | 1 |  |
| [`auto_projections`](seedname_win/job_control/auto_projections.md) | — | logical | 9 |  |
| [`restart`](seedname_win/job_control/restart.md) | — | character(len=20) | 5 |  |
| [`wvfn_formatted`](seedname_win/job_control/wvfn_formatted.md) | — | character(len=20) | 5 |  |
| [`spin`](seedname_win/job_control/spin.md) | — | character(len=20) | — |  |
| [`timing_level`](seedname_win/job_control/timing_level.md) | 1 | integer | — |  |
| [`translate_home_cell`](seedname_win/job_control/translate_home_cell.md) | false | logical | 8 |  |
| [`write_xyz`](seedname_win/job_control/write_xyz.md) | false | logical | 3 |  |
| [`write_vdw_data`](seedname_win/job_control/write_vdw_data.md) | false | logical | 2 |  |

### Disentanglement（15 个参数）

解纠缠：能量窗口与收敛控制

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`dis_win_min`](seedname_win/disentanglement/dis_win_min.md) | — | real(kind=dp) | 53 |  |
| [`dis_win_max`](seedname_win/disentanglement/dis_win_max.md) | — | real(kind=dp) | 108 |  |
| [`dis_froz_min`](seedname_win/disentanglement/dis_froz_min.md) | — | real(kind=dp) | 41 |  |
| [`dis_froz_max`](seedname_win/disentanglement/dis_froz_max.md) | No default | real(kind=dp) | 102 |  |
| [`dis_froz_proj`](seedname_win/disentanglement/dis_froz_proj.md) | — | logical | 4 |  |
| [`dis_proj_min`](seedname_win/disentanglement/dis_proj_min.md) | No default | real(kind=dp) | 3 |  |
| [`dis_proj_max`](seedname_win/disentanglement/dis_proj_max.md) | No default | real(kind=dp) | 3 |  |
| [`dis_proj_auto`](seedname_win/disentanglement/dis_proj_auto.md) | — | logical | 1 |  |
| [`dis_proj_auto_num_classes`](seedname_win/disentanglement/dis_proj_auto_num_classes.md) | 5 | integer | — |  |
| [`dis_num_iter`](seedname_win/disentanglement/dis_num_iter.md) | 200 | integer | 100 |  |
| [`dis_mix_ratio`](seedname_win/disentanglement/dis_mix_ratio.md) | 0 | real(kind=dp) | 64 |  |
| [`dis_conv_tol`](seedname_win/disentanglement/dis_conv_tol.md) | 1 | real(kind=dp) | 33 |  |
| [`dis_conv_window`](seedname_win/disentanglement/dis_conv_window.md) | — | integer | 10 |  |
| [`dis_spheres_num`](seedname_win/disentanglement/dis_spheres_num.md) | — | integer | 5 |  |
| [`dis_spheres_first_wann`](seedname_win/disentanglement/dis_spheres_first_wann.md) | — | integer | 5 |  |

非键值型构造：`dis_spheres`

### Wannierise（23 个参数）

Wannierise：展宽最小化的迭代与收敛

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`num_iter`](seedname_win/wannierise/num_iter.md) | 100 | integer | 137 |  |
| [`num_cg_steps`](seedname_win/wannierise/num_cg_steps.md) | 5 | integer | 1 |  |
| [`conv_window`](seedname_win/wannierise/conv_window.md) | -1 | integer | 45 |  |
| [`conv_tol`](seedname_win/wannierise/conv_tol.md) | 1 | real(kind=dp) | 42 |  |
| [`precond`](seedname_win/wannierise/precond.md) | false | logical | 2 |  |
| [`conv_noise_amp`](seedname_win/wannierise/conv_noise_amp.md) | -1 | real(kind=dp) | — |  |
| [`conv_noise_num`](seedname_win/wannierise/conv_noise_num.md) | 3 | integer | — |  |
| [`num_dump_cycles`](seedname_win/wannierise/num_dump_cycles.md) | — | integer | 11 |  |
| [`num_print_cycles`](seedname_win/wannierise/num_print_cycles.md) | — | integer | 49 |  |
| [`write_r2mn`](seedname_win/wannierise/write_r2mn.md) | — | logical | — |  |
| [`write_proj`](seedname_win/wannierise/write_proj.md) | — | logical | 2 |  |
| [`guiding_centres`](seedname_win/wannierise/guiding_centres.md) | false | logical | 31 |  |
| [`use_ss_functional`](seedname_win/wannierise/use_ss_functional.md) | false | logical | 4 |  |
| [`num_guide_cycles`](seedname_win/wannierise/num_guide_cycles.md) | 1 | integer | 1 |  |
| [`num_no_guide_iter`](seedname_win/wannierise/num_no_guide_iter.md) | 0 | integer | — |  |
| [`trial_step`](seedname_win/wannierise/trial_step.md) | 2 | real(kind=dp) | — |  |
| [`fixed_step`](seedname_win/wannierise/fixed_step.md) | No default | real(kind=dp) | — |  |
| [`use_bloch_phases`](seedname_win/wannierise/use_bloch_phases.md) | false | logical | 5 |  |
| [`site_symmetry`](seedname_win/wannierise/site_symmetry.md) | false | logical | 10 |  |
| [`symmetrize_eps`](seedname_win/wannierise/symmetrize_eps.md) | 1 | real(kind=dp) | 10 |  |
| [`slwf_num`](seedname_win/wannierise/slwf_num.md) | — | integer | 2 |  |
| [`slwf_constrain`](seedname_win/wannierise/slwf_constrain.md) | — | logical | 1 |  |
| [`slwf_lambda`](seedname_win/wannierise/slwf_lambda.md) | — | real(kind=dp) | 1 |  |

非键值型构造：`Constraints on centres`

### Post-Processing（55 个参数）

后处理：能带/费米面绘图、输运、hopping 输出

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`wannier_plot`](seedname_win/post_processing/wannier_plot.md) | — | logical | 16 |  |
| [`wannier_plot_list`](seedname_win/post_processing/wannier_plot_list.md) | — | integer(:) | 4 |  |
| [`wannier_plot_supercell`](seedname_win/post_processing/wannier_plot_supercell.md) | 2 | integer | 15 |  |
| [`wannier_plot_format`](seedname_win/post_processing/wannier_plot_format.md) | — | character(len=20) | 1 |  |
| [`wannier_plot_mode`](seedname_win/post_processing/wannier_plot_mode.md) | — | character(len=20) | 1 |  |
| [`wannier_plot_radius`](seedname_win/post_processing/wannier_plot_radius.md) | 3 | real(kind=dp) | 1 |  |
| [`wannier_plot_scale`](seedname_win/post_processing/wannier_plot_scale.md) | 1 | real(kind=dp) | — |  |
| [`wannier_plot_spinor_mode`](seedname_win/post_processing/wannier_plot_spinor_mode.md) | — | character(len=20) | — |  |
| [`wannier_plot_spinor_phase`](seedname_win/post_processing/wannier_plot_spinor_phase.md) | — | logical | — |  |
| [`bands_plot`](seedname_win/post_processing/bands_plot.md) | false | logical | 54 |  |
| [`bands_num_points`](seedname_win/post_processing/bands_num_points.md) | — | integer | 30 |  |
| [`bands_plot_format`](seedname_win/post_processing/bands_plot_format.md) | — | character(len=20) | 11 |  |
| [`bands_plot_project`](seedname_win/post_processing/bands_plot_project.md) | — | integer(:) | — |  |
| [`bands_plot_mode`](seedname_win/post_processing/bands_plot_mode.md) | — | character(len=20) | 1 |  |
| [`bands_plot_dim`](seedname_win/post_processing/bands_plot_dim.md) | — | integer | 1 |  |
| [`fermi_surface_plot`](seedname_win/post_processing/fermi_surface_plot.md) | false | logical | — |  |
| [`fermi_surface_num_points`](seedname_win/post_processing/fermi_surface_num_points.md) | — | integer | — |  |
| [`fermi_energy`](seedname_win/post_processing/fermi_energy.md) | 0 | real(kind=dp) | 45 |  |
| [`fermi_energy_min`](seedname_win/post_processing/fermi_energy_min.md) | No default | real(kind=dp) | 15 |  |
| [`fermi_energy_max`](seedname_win/post_processing/fermi_energy_max.md) | fermi_energy_min + 1 | real(kind=dp) | 15 |  |
| [`fermi_energy_step`](seedname_win/post_processing/fermi_energy_step.md) | 0 | real(kind=dp) | 15 |  |
| [`fermi_surface_plot_format`](seedname_win/post_processing/fermi_surface_plot_format.md) | — | character(len=20) | — |  |
| [`write_hr`](seedname_win/post_processing/write_hr.md) | false | logical | 14 |  |
| [`write_rmn`](seedname_win/post_processing/write_rmn.md) | false | logical | 3 |  |
| [`write_bvec`](seedname_win/post_processing/write_bvec.md) | false | logical | 1 |  |
| [`write_tb`](seedname_win/post_processing/write_tb.md) | false | logical | — |  |
| [`write_ndegen_applied`](seedname_win/post_processing/write_ndegen_applied.md) | false | logical | 3 |  |
| [`transport`](seedname_win/post_processing/transport.md) | — | logical | 5 |  |
| [`transport_mode`](seedname_win/post_processing/transport_mode.md) | — | character(len=20) | 5 |  |
| [`tran_win_min`](seedname_win/post_processing/tran_win_min.md) | -3 | real(kind=dp) | 5 |  |
| [`tran_win_max`](seedname_win/post_processing/tran_win_max.md) | 3 | real(kind=dp) | 5 |  |
| [`tran_energy_step`](seedname_win/post_processing/tran_energy_step.md) | 0 | real(kind=dp) | 5 |  |
| [`tran_num_bb`](seedname_win/post_processing/tran_num_bb.md) | 0 | integer | 2 |  |
| [`tran_num_ll`](seedname_win/post_processing/tran_num_ll.md) | 0 | integer | 2 |  |
| [`tran_num_rr`](seedname_win/post_processing/tran_num_rr.md) | 0 | integer | — |  |
| [`tran_num_cc`](seedname_win/post_processing/tran_num_cc.md) | 0 | integer | — |  |
| [`tran_num_lc`](seedname_win/post_processing/tran_num_lc.md) | 0 | integer | — |  |
| [`tran_num_cr`](seedname_win/post_processing/tran_num_cr.md) | 0 | integer | — |  |
| [`tran_num_cell_ll`](seedname_win/post_processing/tran_num_cell_ll.md) | 0 | integer | 2 |  |
| [`tran_num_cell_rr`](seedname_win/post_processing/tran_num_cell_rr.md) | 0 | integer | — |  |
| [`tran_num_bandc`](seedname_win/post_processing/tran_num_bandc.md) | 0 | integer | — |  |
| [`tran_write_ht`](seedname_win/post_processing/tran_write_ht.md) | false | logical | — |  |
| [`tran_read_ht`](seedname_win/post_processing/tran_read_ht.md) | false | logical | 3 |  |
| [`tran_easy_fix`](seedname_win/post_processing/tran_easy_fix.md) | false | logical | — |  |
| [`tran_use_same_lead`](seedname_win/post_processing/tran_use_same_lead.md) | true | logical | — |  |
| [`tran_group_threshold`](seedname_win/post_processing/tran_group_threshold.md) | — | real(kind=dp) | — |  |
| [`translation_centre_frac`](seedname_win/post_processing/translation_centre_frac.md) | (0 | real(kind=dp)(3) | 5 |  |
| [`use_ws_distance`](seedname_win/post_processing/use_ws_distance.md) | true | logical | 79 |  |
| [`ws_distance_tol`](seedname_win/post_processing/ws_distance_tol.md) | $10^{-5}$ | real(kind=dp) | — |  |
| [`write_u_matrices`](seedname_win/post_processing/write_u_matrices.md) | false | logical | 2 |  |
| [`hr_cutoff`](seedname_win/post_processing/hr_cutoff.md) | 0 | real(kind=dp) | — |  |
| [`dist_cutoff`](seedname_win/post_processing/dist_cutoff.md) | 1000 | real(kind=dp) | 5 |  |
| [`dist_cutoff_hc`](seedname_win/post_processing/dist_cutoff_hc.md) | the value of | real(kind=dp) | — |  |
| [`dist_cutoff_mode`](seedname_win/post_processing/dist_cutoff_mode.md) | — | character(len=20) | 5 |  |
| [`one_dim_axis`](seedname_win/post_processing/one_dim_axis.md) | No default | character(len=20) | 5 |  |

非键值型构造：`kpoint_path`、`explicit_kpath and explicit_kpath_labels`、`ws_search_size`

## postw90.x（`postw90/`）

### Global variables（27 个参数）

postw90 全局量：后处理 k 网格、有效模型、能带插值

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`kmesh`](postw90/global_variables/kmesh.md) | — | integer(:) | 12 |  |
| [`kmesh_spacing`](postw90/global_variables/kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`effective_model`](postw90/global_variables/effective_model.md) | false | logical | — |  |
| [`wanint_kpoint_file`](postw90/global_variables/wanint_kpoint_file.md) | false | logical | — |  |
| [`adpt_smr`](postw90/global_variables/adpt_smr.md) | true | logical | — |  |
| [`adpt_smr_fac`](postw90/global_variables/adpt_smr_fac.md) | $\sqrt{2}$ | real(kind=dp) | — |  |
| [`adpt_smr_max`](postw90/global_variables/adpt_smr_max.md) | 1 | real(kind=dp) | — |  |
| [`smr_type`](postw90/global_variables/smr_type.md) | gauss | character(len=120) | 3 |  |
| [`smr_fixed_en_width`](postw90/global_variables/smr_fixed_en_width.md) | 0 eV | real(kind=dp) | — |  |
| [`smr_max_arg`](postw90/global_variables/smr_max_arg.md) | 5 | real(kind=dp) | — |  |
| [`num_elec_per_state`](postw90/global_variables/num_elec_per_state.md) | 1 if | integer | 2 |  |
| [`scissors_shift`](postw90/global_variables/scissors_shift.md) | 0 eV (i | real(kind=dp) | 3 |  |
| [`num_valence_bands`](postw90/global_variables/num_valence_bands.md) | No default | integer | 5 |  |
| [`spin_decomp`](postw90/global_variables/spin_decomp.md) | false | logical | 1 |  |
| [`spin_axis_polar`](postw90/global_variables/spin_axis_polar.md) | 0 | real(kind=dp) | — |  |
| [`spin_axis_azimuth`](postw90/global_variables/spin_axis_azimuth.md) | 0 | real(kind=dp) | — |  |
| [`spin_moment`](postw90/global_variables/spin_moment.md) | false | logical | 2 |  |
| [`spin_kmesh`](postw90/global_variables/spin_kmesh.md) | — | integer(:) | — |  |
| [`spin_kmesh_spacing`](postw90/global_variables/spin_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`uHu_formatted`](postw90/global_variables/uHu_formatted.md) | — | logical | 22 |  |
| [`spn_formatted`](postw90/global_variables/spn_formatted.md) | false | logical | 14 |  |
| [`berry_curv_unit`](postw90/global_variables/berry_curv_unit.md) | ang2 | character(len=20) | 8 |  |
| [`sc_use_eta_corr`](postw90/global_variables/sc_use_eta_corr.md) | true | logical | 2 |  |
| [`transl_inv`](postw90/global_variables/transl_inv.md) | false | logical | 3 |  |
| [`transl_inv_full`](postw90/global_variables/transl_inv_full.md) | false | logical | 6 |  |
| [`use_degen_pert`](postw90/global_variables/use_degen_pert.md) | false | logical | — |  |
| [`degen_thr`](postw90/global_variables/degen_thr.md) | $10^{-4}$ | real(kind=dp) | — |  |

### DOS（13 个参数）

态密度（dos_task）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`dos`](postw90/dos/dos.md) | false | logical | 5 |  |
| [`dos_task`](postw90/dos/dos_task.md) | dos_plot | character(len=20) | — |  |
| [`dos_energy_min`](postw90/dos/dos_energy_min.md) | the minimum value of the energy eigenvalues stored | real(kind=dp) | 5 |  |
| [`dos_energy_max`](postw90/dos/dos_energy_max.md) | the upper | real(kind=dp) | 5 |  |
| [`dos_energy_step`](postw90/dos/dos_energy_step.md) | 0 | real(kind=dp) | 5 |  |
| [`dos_project`](postw90/dos/dos_project.md) | — | integer(:) | — |  |
| [`dos_kmesh`](postw90/dos/dos_kmesh.md) | — | integer(:) | — |  |
| [`dos_kmesh_spacing`](postw90/dos/dos_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`dos_adpt_smr`](postw90/dos/dos_adpt_smr.md) | — | logical | 1 |  |
| [`dos_adpt_smr_fac`](postw90/dos/dos_adpt_smr_fac.md) | — | real(kind=dp) | — |  |
| [`dos_adpt_smr_max`](postw90/dos/dos_adpt_smr_max.md) | — | real(kind=dp) | — |  |
| [`dos_smr_fixed_en_width`](postw90/dos/dos_smr_fixed_en_width.md) | — | real(kind=dp) | 1 |  |
| [`dos_smr_type`](postw90/dos/dos_smr_type.md) | — | character(len=20) | — |  |

### kpath（4 个参数）

沿 k 路径的能带（kpath_task）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`kpath`](postw90/kpath/kpath.md) | false | logical | 8 |  |
| [`kpath_task`](postw90/kpath/kpath_task.md) | bands | character(len=20) | 19 |  |
| [`kpath_num_points`](postw90/kpath/kpath_num_points.md) | 100 | integer | 19 |  |
| [`kpath_bands_colour`](postw90/kpath/kpath_bands_colour.md) | none | character(len=20) | 8 |  |

### kslice（7 个参数）

k 空间切面 / 费米面（kslice_task）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`kslice`](postw90/kslice/kslice.md) | false | logical | 3 |  |
| [`kslice_task`](postw90/kslice/kslice_task.md) | fermi_lines | character(len=20) | 13 |  |
| [`kslice_corner`](postw90/kslice/kslice_corner.md) | $(0 | real(kind=dp)(3) | 13 |  |
| [`kslice_b1`](postw90/kslice/kslice_b1.md) | $(1 | real(kind=dp)(3) | 13 |  |
| [`kslice_b2`](postw90/kslice/kslice_b2.md) | $(0 | real(kind=dp)(3) | 13 |  |
| [`kslice_2dkmesh`](postw90/kslice/kslice_2dkmesh.md) | — | integer(2) | 13 |  |
| [`kslice_fermi_lines_colour`](postw90/kslice/kslice_fermi_lines_colour.md) | none | character(len=20) | — |  |

### berry（32 个参数）

Berry 相位：反常霍尔、圆二色、位移电流等（berry_task）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`berry`](postw90/berry/berry.md) | false | logical | 33 |  |
| [`berry_task`](postw90/berry/berry_task.md) | No default | character(len=120) | 41 |  |
| [`berry_kmesh`](postw90/berry/berry_kmesh.md) | — | integer(:) | 38 |  |
| [`berry_kmesh_spacing`](postw90/berry/berry_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`berry_curv_adpt_kmesh`](postw90/berry/berry_curv_adpt_kmesh.md) | 1 | integer | 1 |  |
| [`berry_curv_adpt_kmesh_thresh`](postw90/berry/berry_curv_adpt_kmesh_thresh.md) | 100 | real(kind=dp) | 1 |  |
| [`kubo_freq_min`](postw90/berry/kubo_freq_min.md) | — | real(kind=dp) | 13 |  |
| [`kubo_freq_max`](postw90/berry/kubo_freq_max.md) | dis_froz_max | real(kind=dp) | 16 |  |
| [`kubo_freq_step`](postw90/berry/kubo_freq_step.md) | 0 | real(kind=dp) | 16 |  |
| [`kubo_eigval_max`](postw90/berry/kubo_eigval_max.md) | the upper | real(kind=dp) | 2 |  |
| [`kubo_adpt_smr`](postw90/berry/kubo_adpt_smr.md) | — | logical | 15 |  |
| [`kubo_adpt_smr_fac`](postw90/berry/kubo_adpt_smr_fac.md) | — | real(kind=dp) | 1 |  |
| [`kubo_adpt_smr_max`](postw90/berry/kubo_adpt_smr_max.md) | — | real(kind=dp) | 1 |  |
| [`kubo_smr_fixed_en_width`](postw90/berry/kubo_smr_fixed_en_width.md) | — | real(kind=dp) | 7 |  |
| [`kubo_smr_type`](postw90/berry/kubo_smr_type.md) | — | character(len=120) | — |  |
| [`shc_freq_scan`](postw90/berry/shc_freq_scan.md) | false | logical | 15 |  |
| [`shc_method`](postw90/berry/shc_method.md) | — | character(len=120) | 15 |  |
| [`shc_alpha`](postw90/berry/shc_alpha.md) | 1 | integer | 15 |  |
| [`shc_beta`](postw90/berry/shc_beta.md) | 2 | integer | 15 |  |
| [`shc_gamma`](postw90/berry/shc_gamma.md) | 3 | integer | 15 |  |
| [`shc_bandshift`](postw90/berry/shc_bandshift.md) | false | logical | — |  |
| [`shc_bandshift_firstband`](postw90/berry/shc_bandshift_firstband.md) | No default | integer | — |  |
| [`shc_bandshift_energyshift`](postw90/berry/shc_bandshift_energyshift.md) | No default | real(kind=dp) | — |  |
| [`tetrahedron_method`](postw90/berry/tetrahedron_method.md) | false | logical | 2 |  |
| [`tetrahedron_cutoff`](postw90/berry/tetrahedron_cutoff.md) | $10^{-4}$ | real(kind=dp) | 2 |  |
| [`tetrahedron_avoid_degeneracy`](postw90/berry/tetrahedron_avoid_degeneracy.md) | $3\times10^{-4}$ | real(kind=dp) | 1 |  |
| [`sc_eta`](postw90/berry/sc_eta.md) | 0 | real(kind=dp) | 8 |  |
| [`sc_phase_conv`](postw90/berry/sc_phase_conv.md) | 1 | integer | 7 |  |
| [`sc_w_thr`](postw90/berry/sc_w_thr.md) | 5 | real(kind=dp) | — |  |
| [`kdotp_kpoint`](postw90/berry/kdotp_kpoint.md) | 0 | real(kind=dp)(3) | 2 |  |
| [`kdotp_num_bands`](postw90/berry/kdotp_num_bands.md) | No default | integer | 2 |  |
| [`kdotp_bands`](postw90/berry/kdotp_bands.md) | No default | integer(kdotp_num_bands) | 2 |  |

### Gyrotropic（16 个参数）

旋光（gyrotropic_task）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`gyrotropic`](postw90/gyrotropic/gyrotropic.md) | false | logical | 8 |  |
| [`gyrotropic_task`](postw90/gyrotropic/gyrotropic_task.md) | No default | character(len=120) | 8 |  |
| [`gyrotropic_kmesh`](postw90/gyrotropic/gyrotropic_kmesh.md) | — | integer(:) | 8 |  |
| [`gyrotropic_kmesh_spacing`](postw90/gyrotropic/gyrotropic_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`gyrotropic_freq_min`](postw90/gyrotropic/gyrotropic_freq_min.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_freq_max`](postw90/gyrotropic/gyrotropic_freq_max.md) | dis_froz_max | real(kind=dp) | 8 |  |
| [`gyrotropic_freq_step`](postw90/gyrotropic/gyrotropic_freq_step.md) | 0 | real(kind=dp) | 8 |  |
| [`gyrotropic_eigval_max`](postw90/gyrotropic/gyrotropic_eigval_max.md) | the upper | real(kind=dp) | — |  |
| [`gyrotropic_smr_fixed_en_width`](postw90/gyrotropic/gyrotropic_smr_fixed_en_width.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_smr_max_arg`](postw90/gyrotropic/gyrotropic_smr_max_arg.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_smr_type`](postw90/gyrotropic/gyrotropic_smr_type.md) | — | character(len=120) | — |  |
| [`gyrotropic_degen_thresh`](postw90/gyrotropic/gyrotropic_degen_thresh.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_box_center`](postw90/gyrotropic/gyrotropic_box_center.md) | value is 0 | character(len=120) | 8 |  |
| [`gyrotropic_box_b1`](postw90/gyrotropic/gyrotropic_box_b1.md) | value is 1 | character(len=120) | 8 |  |
| [`gyrotropic_box_b2`](postw90/gyrotropic/gyrotropic_box_b2.md) | value is 0 | character(len=120) | 8 |  |
| [`gyrotropic_box_b3`](postw90/gyrotropic/gyrotropic_box_b3.md) | value is 0 | character(len=120) | 8 |  |

非键值型构造：`output data format`

### BoltzWann（26 个参数）

BoltzWann 玻尔兹曼输运（boltzwann）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`boltzwann`](postw90/boltzwann/boltzwann.md) | false | logical | 3 |  |
| [`boltz_kmesh`](postw90/boltzwann/boltz_kmesh.md) | — | integer(:) | — |  |
| [`boltz_kmesh_spacing`](postw90/boltzwann/boltz_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`boltz_2d_dir`](postw90/boltzwann/boltz_2d_dir.md) | no | character(len=4) | — |  |
| [`boltz_relax_time`](postw90/boltzwann/boltz_relax_time.md) | 10 fs | real(kind=dp) | 3 |  |
| [`boltz_mu_min`](postw90/boltzwann/boltz_mu_min.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_mu_max`](postw90/boltzwann/boltz_mu_max.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_mu_step`](postw90/boltzwann/boltz_mu_step.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_min`](postw90/boltzwann/boltz_temp_min.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_max`](postw90/boltzwann/boltz_temp_max.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_step`](postw90/boltzwann/boltz_temp_step.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_tdf_energy_step`](postw90/boltzwann/boltz_tdf_energy_step.md) | 0 | real(kind=dp) | — |  |
| [`boltz_tdf_smr_type`](postw90/boltzwann/boltz_tdf_smr_type.md) | the one given via the | character(len=120) | — |  |
| [`boltz_tdf_smr_fixed_en_width`](postw90/boltzwann/boltz_tdf_smr_fixed_en_width.md) | 0 eV | real(kind=dp) | — |  |
| [`boltz_calc_also_dos`](postw90/boltzwann/boltz_calc_also_dos.md) | false | logical | 3 |  |
| [`boltz_dos_energy_min`](postw90/boltzwann/boltz_dos_energy_min.md) | minval(eigval)-0 | real(kind=dp) | — |  |
| [`boltz_dos_energy_max`](postw90/boltzwann/boltz_dos_energy_max.md) | maxval(eigval)+0 | real(kind=dp) | — |  |
| [`boltz_dos_energy_step`](postw90/boltzwann/boltz_dos_energy_step.md) | 0 | real(kind=dp) | 3 |  |
| [`boltz_dos_smr_type`](postw90/boltzwann/boltz_dos_smr_type.md) | — | character(len=120) | — |  |
| [`boltz_dos_adpt_smr`](postw90/boltzwann/boltz_dos_adpt_smr.md) | — | logical | 3 |  |
| [`boltz_dos_adpt_smr_fac`](postw90/boltzwann/boltz_dos_adpt_smr_fac.md) | — | real(kind=dp) | — |  |
| [`boltz_dos_adpt_smr_max`](postw90/boltzwann/boltz_dos_adpt_smr_max.md) | — | real(kind=dp) | — |  |
| [`boltz_dos_smr_fixed_en_width`](postw90/boltzwann/boltz_dos_smr_fixed_en_width.md) | — | real(kind=dp) | 3 |  |
| [`boltz_bandshift`](postw90/boltzwann/boltz_bandshift.md) | false | logical | — |  |
| [`boltz_bandshift_firstband`](postw90/boltzwann/boltz_bandshift_firstband.md) | No default | integer | — |  |
| [`boltz_bandshift_energyshift`](postw90/boltzwann/boltz_bandshift_energyshift.md) | No default | real(kind=dp) | — |  |

### Generic Band Interpolation（3 个参数）

通用能带插值（geninterp）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`geninterp`](postw90/generic_band_interpolation/geninterp.md) | false | logical | 4 |  |
| [`geninterp_alsofirstder`](postw90/generic_band_interpolation/geninterp_alsofirstder.md) | false | logical | 4 |  |
| [`geninterp_single_file`](postw90/generic_band_interpolation/geninterp_single_file.md) | true | logical | — |  |

## 数据来源

- wannier90.x：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/
- postw90.x：https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/

---

由 `fetch_tool_params.py` 自动生成。
