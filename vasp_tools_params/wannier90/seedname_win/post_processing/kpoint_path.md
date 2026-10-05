# kpoint_path

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#kpoint_path

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

Defines the path in k-space along which to calculate the bandstructure.
Each line gives the start and end point (with labels) for a section of
the path. Values are in fractional coordinates with respect to the
primitive reciprocal lattice vectors.

Input file

```
begin kpoint_path
```

$$
\begin{array}{cccccccc}
G & 0.0 & 0.0 & 0.0 & L & 0.0 & 0.0 & 1.0 \\
L & 0.0 & 0.0 & 1.0 & N & 0.0 & 1.0 & 1.0 \\
\vdots
\end{array}
$$

Input file

```
end kpoint_path
```

There is no default
