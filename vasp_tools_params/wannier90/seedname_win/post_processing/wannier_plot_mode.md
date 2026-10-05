# wannier_plot_mode

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-wannier_plot_mode)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_mode` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

Choose the mode in which to plot the WF, either as a molecule or as a
crystal.

The valid options for this parameter are:

- `crystal` (default)

- `molecule`

If `wannier_plot_format=cube`:

- if `wannier_plot_mode = molecule`, then wherever the WF centre sits
    in the supercell, the origin of the cube is shifted (for the purpose
    of plotting only, ie, nothing is done to the U matrices etc) to
    coincide with the centre of mass of the atomic positions specified
    by the user in the `.win` input file. These atomic positions are
    also written to the cube file, so when it is visualised, the WF
    appears superimposed on the molecular structure.

- if `wannier_plot_mode = crystal`, then the WF is not shifted, but
    instead the code searches for atoms that are within a radius of
    `wannier_plot_scale` $\times$ `wannier_plot_radius` of the WF centre
    and writes the coordinates of these atoms to the cube file. In this
    way, when the cube file is visualised, the WF appears superimposed
    on the nearest atoms to the WF centre.

- `crystal` mode can be used for molecules, and `molecule` mode can be
    used for crystals.
