# skip_B1_tests

> 来源：[wannier90 · System](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-skip_b1_tests)

| 字段 | 值 |
| --- | --- |
| 参数 | `skip_B1_tests` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If set to `.true.`, does not check the B1 condition
Eq. $\eqref{eq:B1}$. This
should *only* be used if one knows why the B1 condition should not be
verified. A typical use of this flag is in conjunction with the Z2PACK
code: https://z2pack.greschd.ch/en/latest/.

The default value is `.false.`.
