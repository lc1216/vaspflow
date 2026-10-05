# K-points

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#k-points

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

Each line gives the coordinate $\mathbf{K}=K_1 \mathbf{B}_{1} + K_2
\mathbf{B}_{2} + K_3 \mathbf{B}_3$ of a k-point in relative
(crystallographic) units, i.e., in fractional units with respect to the
primitive reciprocal lattice vectors $\mathbf{B}_{i}$, $i \in [1,3]$.
The position of each k-point in this list assigns its numbering; the
first k-point is k-point 1, the second is k-point 2, and so on.

Input file

```
begin kpoints
```

$$
\begin{array}{ccc}
 K^{1}_{1} & K^{1}_{2} & K^{1}_{3} \\
 K^{2}_{1} & K^{2}_{2} & K^{2}_{3} \\
\vdots
\end{array}
$$

Input file

```
end kpoints
```

There is no default.

Note

There is a utility provided with `wannier90`, called
`kmesh.pl`, which helps to generate the explicit list of $k$-points
required by `wannier90`. See Sec. `kmesh.pl`.
