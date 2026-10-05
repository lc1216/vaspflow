# higher_order_n

> 来源：[wannier90 · System](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-higher_order_n)

| 字段 | 值 |
| --- | --- |
| 参数 | `higher_order_n` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

Specifies the order of finite-difference (FD) formula. The default is 1.
Assuming the first-order FD uses #1, #3 shells for neighbors,
then the n-th-order FD also includes 2, 3, ..., n times #1, #3 shells.
A very high value of n may require larger `search_shells`.
