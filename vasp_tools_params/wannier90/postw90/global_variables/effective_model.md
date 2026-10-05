# effective_model

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-effective_model)

| 字段 | 值 |
| --- | --- |
| 参数 | `effective_model` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, `postw90` does not read `seedname.chk`, but takes the matrix
elements of the operators in the Wannier basis directly from text files:
the Hamiltonian $H(\mathbf{R})$ from `seedname_HH_R.dat` and, for the
modules that need it, the position operator
$\mathbf{A}(\mathbf{R})$ from `seedname_AA_R.dat`. The number of
Wigner--Seitz points and `num_wann` are read from the header of
`seedname_HH_R.dat`, and the input keywords `num_bands`, `mp_grid` and
`kpoints` are then neither required nor used. This makes it possible to
run the interpolation machinery of `postw90` on a tight-binding model
that did not come from a Wannierisation.

Only these two operators can be supplied this way: there is no
file-reading path for $B(\mathbf{R})$, $C(\mathbf{R})$,
$S(\mathbf{R})$ or the spin-current matrices, so only the tasks that
need no more than $H$ and $\mathbf{A}$ can be run in this mode.
`scissors_shift` is not implemented either, and stops the run if given.
Note finally that `seedname.eig` is still opened if it is present; its
contents are simply not used.

The default value is `false`.
