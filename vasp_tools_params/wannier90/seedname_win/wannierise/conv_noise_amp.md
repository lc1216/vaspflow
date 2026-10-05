# conv_noise_amp

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-conv_noise_amp)

| 字段 | 值 |
| --- | --- |
| 参数 | `conv_noise_amp` |
| 类型 | real(kind=dp) |
| 默认值 | -1 |

## 官方文档

If `conv_noise_amp`$\:>0$, once convergence (as defined above) is
achieved, some random noise $f$ is added to the search direction, and
the minimisation is continued until convergence is achieved once more.
If the same value of $\Omega$ as before is arrived at, then the
calculation is considered to be converged. If not, then random noise is
added again and the procedure repeated up to a maximum of
`conv_noise_num` times. `conv_noise_amp` is the amplitude of the random
noise $f$ that is added to the search direction:
$0 1$. If `conv_window` is not specified, it is set to
the value 5 by default.

If `conv_noise_amp`$\:\leq 0$, then no noise is added (default).

The default value is -1.0
