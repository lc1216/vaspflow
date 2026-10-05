# Disentanglement

解纠缠：能量窗口与收敛控制

共 15 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`dis_win_min`](dis_win_min.md) | — | real(kind=dp) | 53 |  |
| [`dis_win_max`](dis_win_max.md) | — | real(kind=dp) | 108 |  |
| [`dis_froz_min`](dis_froz_min.md) | — | real(kind=dp) | 41 |  |
| [`dis_froz_max`](dis_froz_max.md) | No default | real(kind=dp) | 102 |  |
| [`dis_froz_proj`](dis_froz_proj.md) | — | logical | 4 |  |
| [`dis_proj_min`](dis_proj_min.md) | No default | real(kind=dp) | 3 |  |
| [`dis_proj_max`](dis_proj_max.md) | No default | real(kind=dp) | 3 |  |
| [`dis_proj_auto`](dis_proj_auto.md) | — | logical | 1 |  |
| [`dis_proj_auto_num_classes`](dis_proj_auto_num_classes.md) | 5 | integer | — |  |
| [`dis_num_iter`](dis_num_iter.md) | 200 | integer | 100 |  |
| [`dis_mix_ratio`](dis_mix_ratio.md) | 0 | real(kind=dp) | 64 |  |
| [`dis_conv_tol`](dis_conv_tol.md) | 1 | real(kind=dp) | 33 |  |
| [`dis_conv_window`](dis_conv_window.md) | — | integer | 10 |  |
| [`dis_spheres_num`](dis_spheres_num.md) | — | integer | 5 |  |
| [`dis_spheres_first_wann`](dis_spheres_first_wann.md) | — | integer | 5 |  |

## 非键值型构造

- **dis_spheres** → [`dis_spheres.md`](dis_spheres.md)

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
