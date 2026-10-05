# wannier_plot_list

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-wannier_plot_list)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_list` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

A list of WF to plot. The WF numbered as per the `seedname.wout` file
after the minimisation of the spread.

The default behaviour is to plot all WF. For example, to plot WF 4, 5, 6
and 10:

Input file

```
wannier_plot_list : 4-6, 10
```
