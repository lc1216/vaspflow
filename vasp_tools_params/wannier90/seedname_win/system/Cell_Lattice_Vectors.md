# Cell Lattice Vectors

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#cell-lattice-vectors

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

The cell lattice vectors should be specified in Cartesian coordinates.

Input file

```
begin unit_cell_cart
[units]
```

$$
\begin{array}{ccc}
A_{1x} & A_{1y} & A_{1z} \\
A_{2x} & A_{2y} & A_{2z} \\
A_{3x} & A_{3y} & A_{3z}
\end{array}
$$

Input file

```
end unit_cell_cart
```

Here $A_{1x}$ is the $x$-component of the first lattice vector
$\mathbf{A}_1$, $A_{2y}$ is the $y$-component of the second lattice
vector $\mathbf{A}_2$, etc.

`[units]` specifies the units in which the lattice vectors are defined:
either `Bohr` or `Ang`.

The default value is `Ang`.
