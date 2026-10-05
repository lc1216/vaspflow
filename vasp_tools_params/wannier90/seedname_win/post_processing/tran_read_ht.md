# tran_read_ht

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-tran_read_ht)

| 字段 | 值 |
| --- | --- |
| 参数 | `tran_read_ht` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `tran_write_ht = true`, then the Hamiltonian matrix
formatted for the transport calculation will be read from a set of files
described in the parameter `transport_mode`. Set
`tran_write_ht = false` to perform automated lcr
calculations (see Section
Automated lcr Transport Calculations: The 2c2 Geometry).

The default value is `false`.
