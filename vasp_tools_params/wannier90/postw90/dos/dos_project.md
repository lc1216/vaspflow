# dos_project

> 来源：[wannier90 · DOS](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-dos_project)

| 字段 | 值 |
| --- | --- |
| 参数 | `dos_project` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

If present `postw90` computes, instead of the total DOS, the partial DOS
projected onto the WFs listed. The WFs are numbered according to the
file `seedname.wout`.

For example, to project onto WFs 2, 6, 7, 8, and 12:

`dos_project : 2, 6-8, 12`

The DOS projected onto a set ${\cal S}$ of orbitals is calculated as

$$
\begin{equation}
\begin{aligned}
\rho_{\cal S}(E)&=\frac{1}{N_k}\sum_{\bf k}\sum_n
\langle \psi_{n\bf k}^{({\rm H})}\vert \hat{P}_{\bf k}({\cal S})\vert
\psi_{n\bf k}^{({\rm H})}\rangle\delta(\varepsilon_{n\bf k}-E)\\
\hat{P}_{\bf k}({\cal S})&=\sum_{m\in{\cal S}}
\vert \psi_{n\bf k}^{({\rm W})}\rangle\langle \psi_{n\bf k}^{({\rm W})}\vert,
\end{aligned}
\end{equation}
$$

where $N_k$ is the number of mesh points used to sample the BZ, and the
superscript (H) and (W) refer to *Hamiltonian gauge* and *Wannier
gauge* 3.
