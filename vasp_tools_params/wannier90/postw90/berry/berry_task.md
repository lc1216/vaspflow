# berry_task

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen120-berry_task)

| 字段 | 值 |
| --- | --- |
| 参数 | `berry_task` |
| 类型 | character(len=120) |
| 默认值 | No default |

## 官方文档

The quantity to compute when `berry=true`

The valid options for this parameter are:

- `kubo` Complex optical conductivity and joint density of states.

Output files:

-
`seedname-kubo-S_{xx,yy,zz,xy,xz,yz}.dat` (data files). First
    column: optical frequency $\hbar\omega$ in eV. Second and third
    columns: real and imaginary parts of the symmetric conductivity
    $\sigma^{\rm
        S}_{\alpha\beta}(\hbar\omega)=\sigma^{\rm
        S}_{\beta\alpha}(\hbar\omega)$ in S/cm. Six additional
    columns are present if `spin_decomp = true`.

- `seedname-kubo-A_{yz,zx,xy}.dat` (data files). First column:
    optical frequency $\hbar\omega$ in eV. Second and third columns:
    real and imaginary parts of the antisymmetric conductivity
    $\sigma^{\rm A}_{\alpha\beta}(\hbar\omega)=-\sigma^{\rm
        A}_{\beta\alpha}(\hbar\omega)$ in S/cm. Six additional
    columns are present if `spin_decomp = true`.

- `seedname-jdos.dat` (data file). First column: energy difference
    $\hbar\omega$ in eV between conduction ($c$) and valence ($v$)
    states with the same crystal momentum ${\bf
        k}$. Second column: joint density of states
    $\rho_{cv}(\hbar\omega)$ (number of states per unit cell per
    unit energy range, in eV$^{-1}$). Three additional columns are
    present if `spin_decomp = true`.

- `ahc` Anomalous Hall conductivity, in S/cm. The three independent
    components $\sigma_x=\sigma_{yz}$, $\sigma_y=\sigma_{zx}$, and
    $\sigma_z=\sigma_{xy}$ are computed.

Output files:

- `seedname-ahc-fermiscan.dat` (data file). The first column
    contains the Fermi level $\varepsilon_F$ in eV, and the
    following three column the values of
    $\sigma_{x,y,z}(\varepsilon_F)$. This file is written if a range
    of Fermi energies is specified via `fermi_energy_min` and
    `fermi_energy_max`. If a single Fermi energy is given, the AHC
    is printed in `seedname.wpout` only.

-
`morb` Orbital magnetisation, in bohr magnetons per cell.

Output files:

- `seedname-morb-fermiscan.dat` (data file). The first column
    contains the Fermi level $\varepsilon_F$ in eV, and the
    following three column the values of $M^{\rm
        orb}_{x,y,z}(\varepsilon_F)$. This file is written if a
    range of Fermi energies is specified via `fermi_energy_min` and
    `fermi_energy_max`. If a single Fermi energy is given, ${\bf
        M}^{\rm orb}$ is printed in `seedname.wpout` only.

-
`sc` Nonlinear shift current.

Output files:

- `seedname-sc_{xxx,xxy,xxz,...}.dat` (data files). The shift
    current is described by a $3\times3\times3$ tensor
    $\sigma^{abc}$. The program outputs a set of 18 files, and the 9
    remaining components can be obtained by taking into account that
    $\sigma^{abc}$ is symmetric under $b\leftrightarrow c$ index
    exchange. First column: optical frequency $\hbar\omega$ in eV.
    Second column: nonlinear shift current
    $\sigma^{abc}(\hbar\omega)$ in A/V$^{2}$.

-
`shc` Spin Hall conductivity (SHC), in $(\hbar/e)$S/cm.

Output files:

-
`seedname-shc-fermiscan.dat` (data file). The first column is
    the number of entries in the list, the second column contains
    the Fermi level $\varepsilon_F$ in eV, and the last column
    contains the values of
    $\sigma_{\alpha\beta}^{\text{spin}\gamma}(\varepsilon_F)$. This
    file is written if a range of Fermi energies is specified via
    `fermi_energy_min` and `fermi_energy_max`. If a single Fermi
    energy is given, the file will contain SHC at this specific
    energy.

- `seedname-shc-freqscan.dat` (data file). The first column is the
    number of the entry in the list, the second column contains the
    frequency $\hbar\omega$ in eV, and the following two columns
    contain the values of the real part
    $\Re[\sigma_{\alpha\beta}^{\text{spin}\gamma}(\omega)]$ and
    imaginary part
    $\Im[\sigma_{\alpha\beta}^{\text{spin}\gamma}(\omega)]$ of ac
    SHC. This file is written if a range of frequencies is specified
    via `kubo_freq_min` and `kubo_freq_max`.

-
`kdotp` $k\cdot p$ expansion coefficients.

Output files:

- `seedname-kdotp_{0,1,2}.dat` (data files); respectively, the
    zeroth, first and second order $k\cdot p$ expansion
    coefficients, in units of eV, eV$\cdot$Å, and eV$\cdot$Å$^{2}$.

There is no default value.
