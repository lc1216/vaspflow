# tran_num_bb

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-tran_num_bb)

| 字段 | 值 |
| --- | --- |
| 参数 | `tran_num_bb` |
| 类型 | integer |
| 默认值 | 0 |

## 官方文档

Size of a bulk Hamiltonian matrix. This number is equal to the number of
WFs in one principal layer.

A one-dimensional system can be viewed as an array of principal layers
which are defined in a way that localized basis functions inside a
certain principal layer only interact with those in the nearest neighbor
principal layer. In `wannier90` a principal layer will be an integer
multiple of a unit cell, and the size is determined by `hr_cutoff`
and/or `dist_cutoff`. The criterion is rather arbitrary when WFs are
adopted as a localized basis set, and it is up to a user's choice.

The default value is 0.
