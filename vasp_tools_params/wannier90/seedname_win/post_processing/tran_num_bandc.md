# tran_num_bandc

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-tran_num_bandc)

| 字段 | 值 |
| --- | --- |
| 参数 | `tran_num_bandc` |
| 类型 | integer |
| 默认值 | 0 |

## 官方文档

Half-bandwidth+1 of a band-diagonal conductor Hamiltonian matrix.

The Hamiltonian matrix of a central conductor part, which is read from
`seedname_htC.dat`, will be diagonally dominant when `tran_num_cc` is
very large. `tran_num_bandc` is used to construct a compact matrix which
contains the non-zero band-diagonal part of a full conductor Hamiltonian
matrix. Setting this parameter is only meaningful when `tran_num_bandc`
is greater than `tran_num_lc` and `tran_num_cr`.

The default value is 0.
