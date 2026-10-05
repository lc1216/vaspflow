# Ionic Positions

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#ionic-positions

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

The ionic positions may be specified in fractional coordinates relative
to the lattice vectors of the unit cell, or in absolute Cartesian
coordinates. Only one of `atoms_cart` and `atoms_frac` may be given in
the input file.

Cartesian coordinates

Input file

```
begin atoms_cart
[units]
```

$$
\begin{array}{cccc}
P  & R^{P}_{x} & R^{P}_{y} & R^{P}_{z} \\
Q  & R^{Q}_{x} & R^{Q}_{y} & R^{Q}_{z} \\
\vdots
\end{array}
$$

Input file

```
end atoms_cart
```

The first entry on a line is the atomic symbol. The next three entries
are the atom's position $\mathbf{R}=(R_x , R_y, R_z)$ in Cartesian
coordinates. The first line of the block, `[units]`, specifies the units
in which the coordinates are given and can be either `bohr` or `ang`. If
not present, the default is `ang`.

Fractional coordinates

Input file

```
begin atoms_frac
```

$$
\begin{array}{cccc}
P  & F^{P}_{1} & F^{P}_{2} & F^{P}_{3} \\
Q  & F^{Q}_{1} & F^{Q}_{2} & F^{Q}_{3} \\
\vdots
\end{array}
$$

Input file

```
end atoms_frac
```

The first entry on a line is the atomic symbol. The next three entries
are the atom's position in fractional coordinates $\mathbf{F} = F_1
\mathbf{A}_{1} + F_2 \mathbf{A}_{2} + F_3 \mathbf{A}_{3}$ relative to
the cell lattice vectors $\mathbf{A}_i$, $i\in [1,3]$.
