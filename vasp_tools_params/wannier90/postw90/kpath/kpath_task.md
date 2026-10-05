# kpath_task

> 来源：[wannier90 · kpath](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-kpath_task)

| 字段 | 值 |
| --- | --- |
| 参数 | `kpath_task` |
| 类型 | character(len=20) |
| 默认值 | bands |

## 官方文档

The quantities to plot when `kpath=true`

The valid options for this parameter are:

- `bands` Energy bands, in eV. The following files are created:

-
`seedname-bands.dat` (data file)

- `seedname-bands.gnu` (`gnuplot` script)

- `seedname-bands.py` (`python` script)

- `seedname-path.kpt` (list of $k$-points along the path, written
        in the `pwscf` format)

- `curv` Minus the Berry curvature given by
    Berry Eq. [anomalous Hall Conductivity] of
    Ch. Berry, in units of `berry_curv_unit`. The following
    files are created:

-
`seedname-curv.dat` (data file)

- `seedname-curv_{x,y,z}.gnu` (`gnuplot` scripts)

- `seedname-curv_{x,y,z}.py` (`python` scripts)

- `morb` The integrand of the $k$-space orbital magnetization formula
    [Berry Eq. [orbital magnetization] of
    Ch. Berry] in eV$\cdot$Å$^2$. Four output files are
    created:

-
`seedname-morb.dat` (data file)

- `seedname-morb_{x,y,z}.gnu` (`gnuplot` scripts)

- `seedname-morb_{x,y,z}.py` (`python` scripts)

- `shc` The band-projected Berry curvature-like term of spin Hall
    conductivity given by
    Berry Eq. [spin Hall conductivity] of
    Ch. Berry, in units of `berry_curv_unit`. The following
    files are created:

-
`seedname-shc.dat` (data file)

- `seedname-shc.gnu` (`gnuplot` scripts)

- `seedname-shc.py` (`python` scripts)

- Any combination of the above. The following combinations are of
    special interest

-
`kpath_task = bands+curv`

- `kpath_task = bands+morb`

- `kpath_task = bands+shc`

They generate the following files:

- `seedname-bands.dat` (data file)

- `seedname-{curv,morb,shc}.dat` (data file)

- `seedname-bands+{curv,morb}_{x,y,z}.py` or
        `seedname-bands+shc.py` (`python` scripts)

Two-panel figures are produced, with the energy bands within $\pm
0.65$ eV of the Fermi level in the top panel, and the Berry
curvature (or $k$-space orbital magnetization, or $k$-resolved Berry
curvature-like term of spin Hall conductivity) in the bottom panel.

The default value is `bands`.
