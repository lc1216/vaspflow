# wanint_kpoint_file

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-wanint_kpoint_file)

| 字段 | 值 |
| --- | --- |
| 参数 | `wanint_kpoint_file` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, the interpolation is carried out on an explicit list of
k-points with weights, read from a file named `kpoint.dat`, instead of
on the uniform mesh generated from `kmesh`. Note that this file name is
fixed and does not depend on the seedname.

The intended use is to sample only the irreducible wedge of the
Brillouin zone, giving each k-point the weight of its symmetry star, so
that fewer points are needed for the same accuracy. The first line of
the file contains the number of k-points; each of the following lines
contains the three reduced coordinates of a k-point followed by its
weight. The weights should add up to the same total as on a full uniform
mesh, where each of the $N_{1}N_{2}N_{3}$ points carries a weight of
$1/(N_{1}N_{2}N_{3})$. The k-points are distributed over the MPI ranks
in the order in which they appear in the file.

The flag is honoured by the `berry`, `dos` and `spin` modules. It cannot
be combined with `tetrahedron_method`. Note that `berry_kmesh` (or
`kmesh`) must still be given even when the k-points come from the file,
because its nominal value is what sets up the adaptive smearing in the
`kubo` part of the `berry` module.

The default value is `false`.

Warning

Sampling the irreducible wedge is safe for the density of states,
but not in general: the code itself warns that "IBZ implementation is
currently limited to simple cases" and asks you to check the results
against a full Brillouin-zone calculation. Treat anything other than
a `dos` run with this flag as something to validate.
