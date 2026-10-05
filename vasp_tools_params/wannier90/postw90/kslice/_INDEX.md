# kslice

k 空间切面 / 费米面（kslice_task）

共 7 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`kslice`](kslice.md) | false | logical | 3 |  |
| [`kslice_task`](kslice_task.md) | fermi_lines | character(len=20) | 13 |  |
| [`kslice_corner`](kslice_corner.md) | $(0 | real(kind=dp)(3) | 13 |  |
| [`kslice_b1`](kslice_b1.md) | $(1 | real(kind=dp)(3) | 13 |  |
| [`kslice_b2`](kslice_b2.md) | $(0 | real(kind=dp)(3) | 13 |  |
| [`kslice_2dkmesh`](kslice_2dkmesh.md) | — | integer(2) | 13 |  |
| [`kslice_fermi_lines_colour`](kslice_fermi_lines_colour.md) | none | character(len=20) | — |  |

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
