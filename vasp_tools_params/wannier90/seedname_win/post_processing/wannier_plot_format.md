# wannier_plot_format

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-wannier_plot_format)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_format` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

WF can be plotted in either XCrySDen (xsf) format or Gaussian cube
format. The valid options for this parameter are:

- `xcrysden` (default)

- `cube`

If `wannier_plot_format=xsf`: the code outputs the WF on the entire
super-unit-cell specified by `wannier_plot_supercell`.

If `wannier_plot_format=cube`: the code outputs the WF on a grid that is
smaller than the super-unit-cell specified by `wannier_plot_supercell`.
This grid is determined by `wannier_plot_mode`, `wannier_plot_radius`
and `wannier_plot_scale`, described in detail below.

The code is able to output Gaussian cube files for systems with
non-orthogonal lattice vectors. Many visualisation programs (including
XCrySDen), however, are only able to handle cube files for systems with
*orthogonal* lattice vectors. One visualisation program that is capable
of dealing with non-orthogonal lattice vectors is VESTA
(http://jp-minerals.org/vesta/en/).

Note

It's worth noting that another visualisation program, VMD
(http://www.ks.uiuc.edu/Research/vmd), is able to deal with
certain special cases of non-orthogonal lattice vectors; see
http://www.ks.uiuc.edu/Research/vmd/plugins/molfile/cubeplugin.html
for details.
