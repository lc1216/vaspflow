# Shells

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#shells

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

The MV scheme requires a finite difference expression for
$\nabla_{\bf k}$ defined on a uniform Monkhorst-Pack mesh of k-points.
The vectors $\{{\bf b}\}$ connect each mesh-point ${\bf k}$ to its
nearest neighbours. $N_{\mathrm{sh}}$ shells of neighbours are included
in the finite-difference formula, with $M_s$ vectors in the
$s^{\mathrm{th}}$ shell. For $\nabla_{{\bf k}}$ to be correct to linear
order, we require that the following equation is satisfied (Eq. B1 of
Ref. 1):

$$
\begin{equation}
\label{eq:B1}
\sum_{s}^{N_{\mathrm{sh}}} w_s \sum_i^{M_{\mathrm{s}}}
b_{\alpha}^{i,s} b_{\beta}^{i,s} = \delta_{\alpha\beta}\:,
\end{equation}
$$

where
${\bf b}^{i,s}$, $i\in[1,M_s]$, is the $i^{\mathrm{th}}$ vector
belonging to the $s^{\mathrm{th}}$ shell with associated weight $w_s$,
and $\alpha$ and $\beta$ run over the three Cartesian indices.
