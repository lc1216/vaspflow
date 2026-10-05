# kslice_task

> 来源：[wannier90 · kslice](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-kslice_task)

| 字段 | 值 |
| --- | --- |
| 参数 | `kslice_task` |
| 类型 | character(len=20) |
| 默认值 | fermi_lines |

## 官方文档

The quantity to plot when `kslice=true`

The valid options for this parameter are:

- `fermi_lines` Lines of intersection between constant-energy surfaces
    and the slice. The energy level is specified by the keyword
    `fermi_energy`. Output files:

-
`seedname-kslice-fermi-spn.dat` (data file when
        `kslice_fermi_lines_colour = spin`)

- `seedname-bnd_n.dat` (`gnuplot` data files when
        `kslice_fermi_lines_colour = none`)

- `seedname-kslice-coord.dat` (`python` data files when
        `kslice_fermi_lines_colour = none`)

- `seedname-kslice-bands.dat` (`python` data file when
        `kslice_fermi_lines_colour = none`)

- `seedname-kslice-fermi_lines.gnu` (`gnuplot` script)

- `seedname-kslice-fermi_lines.py` (`python` script)

- `curv`[+`fermi_lines`] Heatmap of the Berry curvature of the
    occupied states [together with the constant-energy contours]. The
    unit of Berry curvature is `berry_curv_unit`.

Output files:

-
`seedname-kslice-coord.dat` (data files)

- `seedname-kslice-curv.dat` (data file)

- `[seedname-kslice-bands.dat]` (data file)

- `seedname-kslice-curv_{x,y,z}[+fermi_lines].py` (`python`
        scripts)

- `morb`[+`fermi_lines`] Heatmap of the $k$-space orbital
    magnetization in eV$\cdot$Å$^2$ [together with the constant-energy
    contours]. Output files:

-
`seedname-kslice-coord.dat` (data files)

- `seedname-kslice-morb.dat` (data file)

- `[seedname-kslice-bands.dat]` (data file)

- `seedname-kslice-morb_{x,y,z}[+fermi_lines].py` (`python`
        scripts)

- `shc`[+`fermi_lines`] Heatmap of the Berry curvature-like term of
    the occupied states [together with the constant-energy contours].
    The unit of Berry curvature-like term is `berry_curv_unit`.

Output files:

-
`seedname-kslice-coord.dat` (data files)

- `seedname-kslice-shc.dat` (data file)

- `[seedname-kslice-bands.dat]` (data file)

- `seedname-kslice-shc[+fermi_lines].py` (`python` scripts)

The default value is `fermi_lines`.

Note

When `kslice_fermi_lines_colour = none` the `gnuplot` scripts draw
the $k$-slices with a square shape, even when `kslice_b1` and
`kslice_b2` below are not at right angles, or do not have equal lengths.
(The `python` scripts draw the slices with the correct parallelogram
shape.)
