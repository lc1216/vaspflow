# sc_eta

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-sc_eta)

| 字段 | 值 |
| --- | --- |
| 参数 | `sc_eta` |
| 类型 | real(kind=dp) |
| 默认值 | 0 |

## 官方文档

The width $\eta$ used to broaden energy differences in denominators of
the form

$$
\begin{equation}
\frac{1}{\varepsilon_{n\bf{k}}-\varepsilon_{m\bf{k}}}\rightarrow
\text{Re}\frac{1}{\varepsilon_{n\bf{k}}-\varepsilon_{m\bf{k}}+i\eta}.
\end{equation}
$$

The above is needed in shift-current calculations in order to avoid
numerical problems caused by near-degeneracies in the sum over virtual
states.

The units are eV. The default value is 0.4.
