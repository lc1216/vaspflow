# sc_phase_conv

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-sc_phase_conv)

| 字段 | 值 |
| --- | --- |
| 参数 | `sc_phase_conv` |
| 类型 | integer |
| 默认值 | 1 |

## 官方文档

Convention for the expansion of the Bloch states in shift-current
calculations. It can only take the values one or two. We follow the
convention of Ref. 4:

-
1: Include Wannier centre
    ${\bm \tau}_{n}=\langle w_{n{\bf 0}}|{\bf r}| w_{n{\bf 0}} \rangle$
    in the phase factor (so-called tight-binding convention):

$$
\begin{equation}
|u_{n\bf{k}}\rangle = \sum_{\bf{R}} e^{-i{\bf k}({\bf r}-{\bf R}
    -{\bm \tau}_{n})}| w_{n\bf{R}} \rangle
\end{equation}
$$

-
2: Do not include Wannier centre in the phase factor (usual
    `Wannier90` convention):

$$
\begin{equation}
|u_{n\bf{k}}\rangle = \sum_{\bf{R}} e^{-i\bf{k}(\bf{r}-\bf{R})}|
    w_{n\bf{R}} \rangle
\end{equation}
$$

If `sc_use_eta_corr=true`, the convention does not affect the full
shift-current matrix element, but it does affect the weights of the
internal components that compose it (see Ref.
5). If `sc_use_eta_corr=false`, the convention
can affect the full shift-current matrix element (see Ref.
1).

The default value is 1.
