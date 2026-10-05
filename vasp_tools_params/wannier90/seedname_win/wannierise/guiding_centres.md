# guiding_centres

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-guiding_centres)

| 字段 | 值 |
| --- | --- |
| 参数 | `guiding_centres` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Use guiding centres during the minimisation, in order to avoid local
minima.

`wannier90` uses a logarithm definition of the spread functional. As we
are taking the log of a complex argument there is a possibility that the
algorithm might make inconsistent choices for the branch cut. This
manifests itself as complex WF with a large spread. By using guiding
centres the code will attempt to make a consistent choice of branch cut.
Experience shows that with `guiding_centres` set to true this problem is
avoided and doing so does not cause any problems. For this reason we
recommend setting `guiding_centres` to `true` where possible (it is only
not possible if an explicit projection block is not defined).

The default value is `false`.
