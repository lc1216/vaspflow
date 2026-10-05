# transl_inv

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-transl_inv)

| 字段 | 值 |
| --- | --- |
| 参数 | `transl_inv` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `transl_inv=true`, the Marzari-Vanderbilt formula is used
for diagonal part of position matrix elements, or equivalently,
for the wannier centres

$$
\mathbf{r}_i = - \frac{1}{N_{\mathbf{k}}}
\sum_{\mathbf{k},\mathbf{b}} c_{\mathbf{b}}
\mathbf{b} \, \text{Im} \ln M_{ii}^{(\mathbf{k,b})}
$$

instead of the naive finite difference formula.

$$
\mathbf{r}_i = \frac{i}{N_{\mathbf{k}}}
\sum_{\mathbf{k},\mathbf{b}} c_{\mathbf{b}} \mathbf{b}
\, M_{ii}^{(\mathbf{k,b})}
$$

where $M_{ij}^{(\mathbf{k,b})}$ is the overlap matrix in the Wannier gauge.

$$
M_{ij}^{(\mathbf{k,b})} = \sum_{m,n}
U_{im}^{\dagger (\mathbf{k})} \langle u_{m\mathbf{k}}^{(\text{H})}
| u_{n\mathbf{k+b}}^{(\text{H})} \rangle U_{nj}^{(\mathbf{k+b})}
$$

The default value is `false`.
