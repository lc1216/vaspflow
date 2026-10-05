# transl_inv_full

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-transl_inv_full)

| 字段 | 值 |
| --- | --- |
| 参数 | `transl_inv_full` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `transl_inv_full=true`, the translationally-invariant finite difference
formula is used for the computation of position and related matrix elements.
For example, the naive finite difference formula used in the computation of
off-diagonal position matrix elements is

$$
\mathbf{A}_{ij;\mathbf{R}} = \langle w_{i\mathbf{0}} | \hat{\mathbf{r}}
| w_{j\mathbf{R}} \rangle = \frac{i}{N_{\mathbf{k}}} \sum_{\mathbf{k},
\mathbf{b}} c_{\mathbf{b}} \mathbf{b} \, e^{-i\mathbf{k} \cdot \mathbf{R}}
M_{ij}^{(\mathbf{k,b})} \, .
$$

For the `transl_inv_full=true`, the following formula is used

$$
\mathbf{A}_{ij;\mathbf{R}} = \langle w_{i\mathbf{0}} | \hat{\mathbf{r}}
| w_{j\mathbf{R}} \rangle = \frac{i}{N_{\mathbf{k}}} \sum_{\mathbf{b}}
c_{\mathbf{b}} \mathbf{b} \, e^{i\mathbf{b} \cdot
\bar{\mathbf{r}}_{ij;\mathbf{R}}} \sum_\mathbf{k} e^{-i\mathbf{k}
\cdot \mathbf{R}} M_{ij}^{(\mathbf{k,b})} +
\bar{\mathbf{r}}_{ij;\mathbf{R}} \delta_{ij} \delta_\mathbf{0R}
$$

where $\bar{\mathbf{r}}_{ij;\mathbf{R}} =
(\mathbf{r}_i + \mathbf{r}_j - \mathbf{R}) / 2$, consistent with the
$e^{-i\mathbf{k} \cdot \mathbf{R}}$ convention used above. Equivalently,
$\bar{\mathbf{r}}_{ij;\mathbf{R}} = \mathbf{c}_{ij;\mathbf{R}} - \mathbf{R}$,
where $\mathbf{c}_{ij;\mathbf{R}} = (\mathbf{r}_i+\mathbf{r}_j+\mathbf{R}) / 2$
is the midpoint between the centres of $w_{i\mathbf{0}}$ and $w_{j\mathbf{R}}$.
The needed wannier centres are computed using
the Marzari-Vanderbilt formula.

This formalism is more accurate than the naive finite difference formula
and converges faster. The formula is also manifestly translationally-invariant,
that is, the results are the same if the system is translated by a whole.

The default value is `false`.
