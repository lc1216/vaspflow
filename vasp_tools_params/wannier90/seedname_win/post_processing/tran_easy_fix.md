# tran_easy_fix

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-tran_easy_fix)

| 字段 | 值 |
| --- | --- |
| 参数 | `tran_easy_fix` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Only used in automated lcr transport calculations. When the parities of
the WFs are enforced, `wannier90` compares the signature of each WF with
that of the corresponding WF in the first principal layer. If
`tran_easy_fix = true`, any WF whose first signature
component is found to be negative has its sign switched, and the
signature and the corresponding row and column of the Hamiltonian are
updated accordingly. This is a simple fix that is often enough to make
the signatures of equivalent WFs match.

The default value is `false`.
