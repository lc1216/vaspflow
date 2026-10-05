# optimisation

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-optimisation)

| 字段 | 值 |
| --- | --- |
| 参数 | `optimisation` |
| 类型 | integer |
| 默认值 | 3 |

## 官方文档

This indicates the level of optimisation used in the code. This is a
trade between speed and memory. A positive number indicates fastest
execution time at the cost of more memory. Zero or negative numbers
indicates a smaller memory footprint - at increased execution time.

At the moment the only values that have an effect are `optimisation<=0`
(low memory) and `optimisation>0` (fast)

The default value is 3.
