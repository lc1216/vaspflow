# Gyrotropic

旋光（gyrotropic_task）

共 16 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`gyrotropic`](gyrotropic.md) | false | logical | 8 |  |
| [`gyrotropic_task`](gyrotropic_task.md) | No default | character(len=120) | 8 |  |
| [`gyrotropic_kmesh`](gyrotropic_kmesh.md) | — | integer(:) | 8 |  |
| [`gyrotropic_kmesh_spacing`](gyrotropic_kmesh_spacing.md) | — | real(kind=dp) | — |  |
| [`gyrotropic_freq_min`](gyrotropic_freq_min.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_freq_max`](gyrotropic_freq_max.md) | dis_froz_max | real(kind=dp) | 8 |  |
| [`gyrotropic_freq_step`](gyrotropic_freq_step.md) | 0 | real(kind=dp) | 8 |  |
| [`gyrotropic_eigval_max`](gyrotropic_eigval_max.md) | the upper | real(kind=dp) | — |  |
| [`gyrotropic_smr_fixed_en_width`](gyrotropic_smr_fixed_en_width.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_smr_max_arg`](gyrotropic_smr_max_arg.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_smr_type`](gyrotropic_smr_type.md) | — | character(len=120) | — |  |
| [`gyrotropic_degen_thresh`](gyrotropic_degen_thresh.md) | — | real(kind=dp) | 8 |  |
| [`gyrotropic_box_center`](gyrotropic_box_center.md) | value is 0 | character(len=120) | 8 |  |
| [`gyrotropic_box_b1`](gyrotropic_box_b1.md) | value is 1 | character(len=120) | 8 |  |
| [`gyrotropic_box_b2`](gyrotropic_box_b2.md) | value is 0 | character(len=120) | 8 |  |
| [`gyrotropic_box_b3`](gyrotropic_box_b3.md) | value is 0 | character(len=120) | 8 |  |

## 非键值型构造

- **output data format** → [`output_data_format.md`](output_data_format.md)

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
