# nnkpts

> 来源：[wannier90 · System](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-dimension-5-nnkpts)

| 字段 | 值 |
| --- | --- |
| 参数 | `nnkpts` |
| 类型 | integer, dimension(:, 5) |
| 默认值 | — |

## 官方文档

Specifies the nearest-neighbour k-points which are written to the
`.nnkp` file. This can be used to explicitly specify which overlap
matrices should be calculated.

Input file

```
begin nnkpts
1   2   0  0  0
.
.
end nnkpts
```

Each nearest neighbour $\mathbf{k + b}$ is given by a line of 5
integers. The first specifies the k-point number `nkp` of $\mathbf{k}$.
The second is the k-point number of the neighbour. The final three
integers specify the reciprocal lattice vector which brings the k-point
specified by the second integer to $\mathbf{k + b}$.

This format is the same as in the `.nnkp` file, except that the number
of neighbours per k-point is not specified. However, the number of
neighbours still needs to be a multiple of the number of k-points.

This input parameter can be used only if `postproc_setup = .true.`, and
is not intended to be used with a full Wannier90 run. It can be used
also if the k-points do not describe a regular mesh.
