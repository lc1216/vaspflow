# wannier_plot_spinor_mode

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-wannier_plot_spinor_mode)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_spinor_mode` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

If `spinors = true` then this parameter controls the
quantity to plot. For a spinor WF with components $[\phi,\psi]$ the
quatity plotted is

- `total` (default). $\sqrt{[|\phi|^2+|\psi|^2]}$

- `up`. $|\phi|\times sign(Re\{\phi\})$ if
    `wannier_plot_spinor_phase = true`, otherwise $|\phi|$

- `down`. $|\psi|\times sign(Re\{\psi\})$ if
    `wannier_plot_spinor_phase = true`, otherwise $|\psi|$

Note

making a visual representation of a spinor WF is not as
straightforward as for a scalar WF. While a scalar WF is typically a
real valued function, a spinor WF is a complex, two component spinor.
`wannier90` is able to plot several different quantities derived from a
spinor WF which should give you a good idea of the nature of the WF.
