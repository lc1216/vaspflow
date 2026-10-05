# DOS

态密度（dos_task）

共 13 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`dos`](dos.md) | false | logical | 5 |  |
| [`dos_task`](dos_task.md) | dos_plot | character(len=20) | — |  |
| [`dos_energy_min`](dos_energy_min.md) | the minimum value of the energy eigenvalues stored | real(kind=dp) | 5 |  |
| [`dos_energy_max`](dos_energy_max.md) | the upper | real(kind=dp) | 5 |  |
| [`dos_energy_step`](dos_energy_step.md) | 0 | real(kind=dp) | 5 |  |
| [`dos_project`](dos_project.md) | — | integer(:) | — |  |
| [`dos_kmesh`](dos_kmesh.md) | — | integer(:) | — |  |
| [`dos_kmesh_spacing`](dos_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`dos_adpt_smr`](dos_adpt_smr.md) | — | logical | 1 |  |
| [`dos_adpt_smr_fac`](dos_adpt_smr_fac.md) | — | real(kind=dp) | — |  |
| [`dos_adpt_smr_max`](dos_adpt_smr_max.md) | — | real(kind=dp) | — |  |
| [`dos_smr_fixed_en_width`](dos_smr_fixed_en_width.md) | — | real(kind=dp) | 1 |  |
| [`dos_smr_type`](dos_smr_type.md) | — | character(len=20) | — |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
