# System

体系设置：单元格、k 点网格、投影基组、Shells

共 13 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`num_wann`](num_wann.md) | No default | integer | 162 |  |
| [`num_bands`](num_bands.md) | num_bands | integer | 131 |  |
| [`mp_grid`](mp_grid.md) | No default | integer, dimension(3) | 167 |  |
| [`gamma_only`](gamma_only.md) | false | logical | 12 |  |
| [`spinors`](spinors.md) | false | logical | 55 |  |
| [`shell_list`](shell_list.md) | — | integer(:) | — |  |
| [`kmesh_shell_from_file`](kmesh_shell_from_file.md) | — | logical | 1 |  |
| [`search_shells`](search_shells.md) | 36 | integer | 72 |  |
| [`skip_B1_tests`](skip_B1_tests.md) | — | logical | — |  |
| [`nnkpts`](nnkpts.md) | — | integer, dimension(:, 5) | — |  |
| [`kmesh_tol`](kmesh_tol.md) | 0 | real(kind=dp) | — |  |
| [`higher_order_n`](higher_order_n.md) | — | integer | 9 |  |
| [`higher_order_nearest_shells`](higher_order_nearest_shells.md) | — | logical | 1 |  |

## 非键值型构造

- **Cell Lattice Vectors** → [`Cell_Lattice_Vectors.md`](Cell_Lattice_Vectors.md)
- **Ionic Positions** → [`Ionic_Positions.md`](Ionic_Positions.md)
- **K-points** → [`K-points.md`](K-points.md)
- **Shells** → [`Shells.md`](Shells.md)

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
