# Job Control

任务控制：读写文件、重启、打印级别、单位

共 14 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`postproc_setup`](postproc_setup.md) | false | logical | 3 |  |
| [`iprint`](iprint.md) | 1 | integer | 23 |  |
| [`optimisation`](optimisation.md) | 3 | integer | 2 |  |
| [`length_unit`](length_unit.md) | — | character(len=20) | 14 |  |
| [`exclude_bands`](exclude_bands.md) | — | integer(:) | 33 |  |
| [`select_projections`](select_projections.md) | — | integer(:) | 1 |  |
| [`auto_projections`](auto_projections.md) | — | logical | 9 |  |
| [`restart`](restart.md) | — | character(len=20) | 5 |  |
| [`wvfn_formatted`](wvfn_formatted.md) | — | character(len=20) | 5 |  |
| [`spin`](spin.md) | — | character(len=20) | — |  |
| [`timing_level`](timing_level.md) | 1 | integer | — |  |
| [`translate_home_cell`](translate_home_cell.md) | false | logical | 8 |  |
| [`write_xyz`](write_xyz.md) | false | logical | 3 |  |
| [`write_vdw_data`](write_vdw_data.md) | false | logical | 2 |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
