# bands_plot_project

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-bands_plot_project)

| 字段 | 值 |
| --- | --- |
| 参数 | `bands_plot_project` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

If present `wannier90` will compute the contribution of this set of WF
to the states at each point of the interpolated band structure. The WF
are numbered according to the seedname.wout file. The result is written
as a third column in the `seedname_band.dat` file, and a corresponding
gnuplot script to `seedname_band_proj.gnu`.

For example, to project on to WFs 2, 6, 7, 8 and 12:

Input file

```
bands_plot_project : 2, 6-8, 12
```
