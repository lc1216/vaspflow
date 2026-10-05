# ws_search_size

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#ws_search_size

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

Maximum absolute value for the integers $n,m,l$ that identify the
super-lattice vectors $\tilde{\mathbf{R}}_{nml}$ (see
chapter Some notes on the interpolation) when
searching for points inside the
Wigner-Seitz cell. If `ws_search_size` is provided as a single integer,
then the number of repetitions of the Born-von Karman cell is the same
along all three linear dimensions; otherwise, if three integers are
provided, the number of repetitions along the $i-$th linear dimension is
`ws_search_size(i)`. The variable is used both in `hamiltonian.F90` and
in `ws_distance.F90`. In the latter case, its value is incremented by
one in order to account for WFs whose centre wanders away from the
original reference unit cell.
The default value is generally sufficient, but might need to be
increased in case of elongated cells.

The default value is 2.
