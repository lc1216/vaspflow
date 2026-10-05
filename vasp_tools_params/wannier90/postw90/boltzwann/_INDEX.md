# BoltzWann

BoltzWann 玻尔兹曼输运（boltzwann）

共 26 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`boltzwann`](boltzwann.md) | false | logical | 3 |  |
| [`boltz_kmesh`](boltz_kmesh.md) | — | integer(:) | — |  |
| [`boltz_kmesh_spacing`](boltz_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`boltz_2d_dir`](boltz_2d_dir.md) | no | character(len=4) | — |  |
| [`boltz_relax_time`](boltz_relax_time.md) | 10 fs | real(kind=dp) | 3 |  |
| [`boltz_mu_min`](boltz_mu_min.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_mu_max`](boltz_mu_max.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_mu_step`](boltz_mu_step.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_min`](boltz_temp_min.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_max`](boltz_temp_max.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_temp_step`](boltz_temp_step.md) | No default | real(kind=dp) | 3 |  |
| [`boltz_tdf_energy_step`](boltz_tdf_energy_step.md) | 0 | real(kind=dp) | — |  |
| [`boltz_tdf_smr_type`](boltz_tdf_smr_type.md) | the one given via the | character(len=120) | — |  |
| [`boltz_tdf_smr_fixed_en_width`](boltz_tdf_smr_fixed_en_width.md) | 0 eV | real(kind=dp) | — |  |
| [`boltz_calc_also_dos`](boltz_calc_also_dos.md) | false | logical | 3 |  |
| [`boltz_dos_energy_min`](boltz_dos_energy_min.md) | minval(eigval)-0 | real(kind=dp) | — |  |
| [`boltz_dos_energy_max`](boltz_dos_energy_max.md) | maxval(eigval)+0 | real(kind=dp) | — |  |
| [`boltz_dos_energy_step`](boltz_dos_energy_step.md) | 0 | real(kind=dp) | 3 |  |
| [`boltz_dos_smr_type`](boltz_dos_smr_type.md) | — | character(len=120) | — |  |
| [`boltz_dos_adpt_smr`](boltz_dos_adpt_smr.md) | — | logical | 3 |  |
| [`boltz_dos_adpt_smr_fac`](boltz_dos_adpt_smr_fac.md) | — | real(kind=dp) | — |  |
| [`boltz_dos_adpt_smr_max`](boltz_dos_adpt_smr_max.md) | — | real(kind=dp) | — |  |
| [`boltz_dos_smr_fixed_en_width`](boltz_dos_smr_fixed_en_width.md) | — | real(kind=dp) | 3 |  |
| [`boltz_bandshift`](boltz_bandshift.md) | false | logical | — |  |
| [`boltz_bandshift_firstband`](boltz_bandshift_firstband.md) | No default | integer | — |  |
| [`boltz_bandshift_energyshift`](boltz_bandshift_energyshift.md) | No default | real(kind=dp) | — |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
