# dis_spheres

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#dis_spheres

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

Each line gives the coordinate $\mathbf{K}=K_1 \mathbf{B}_{1} + K_2
\mathbf{B}_{2} + K_3 \mathbf{B}_3$ of a k-point representing the center
of one of the spheres used for k-dependent disentanglement. The same
crystallographic units as for `kpoints` are used here. Each k-point
coordinate $\mathbf{K}^i$ must the followed by the respectice sphere
radius $r_{i}$ in inverse angstrom (on the same line).

The number of lines must be equal to `dis_spheres_num`.

Input file

```
begin dis_spheres
```

$$
\begin{array}{cccc}
 K^{1}_{1} & K^{1}_{2} & K^{1}_{3} & r_{1} \\
 K^{2}_{1} & K^{2}_{2} & K^{2}_{3} & r_{2} \\
\vdots
\end{array}
$$

Input file

```
end dis_spheres
```

There is no default.
