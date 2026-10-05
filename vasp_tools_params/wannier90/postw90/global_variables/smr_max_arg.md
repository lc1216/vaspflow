# smr_max_arg

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-smr_max_arg)

| 字段 | 值 |
| --- | --- |
| 参数 | `smr_max_arg` |
| 类型 | real(kind=dp) |
| 默认值 | 5 |

## 官方文档

Cut-off on the argument of the broadened delta function. A state whose
energy $\epsilon$ satisfies
$|\epsilon-\epsilon_{F}|/\eta >$ `smr_max_arg`, where $\eta$ is the
smearing width, gives a negligible contribution and is skipped. This is
purely a way of saving time and does not change the result appreciably,
provided the value is not made too small.

The default value is 5.0.

Note

Although this is a global variable, the cut-off is at present
implemented only in the `gyrotropic` module, where it may also be set
separately through `gyrotropic_smr_max_arg`. The other modules ignore it.
