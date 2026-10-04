# PREC

> 来源：[VASP Wiki · PREC](https://vasp.at/wiki/PREC)

**说明**：specifies the "precision" mode.

| 字段 | 值 |
| --- | --- |
| 标签 | `PREC` |
| 类型 | Normal Single SingleN Accurate Low Medium High |
| 默认值 | Medium for VASP.4.X = Normal since VASP.5.X |
| 默认值条件 | for VASP.4.X → Normal |

## 官方文档

PREC specifies the "precision" mode.

---

PREC sets default values for the energy cutoff [ENCUT](https://vasp.at/wiki/ENCUT), the FFT grids ([NGX](https://vasp.at/wiki/NGX),[NGY](https://vasp.at/wiki/NGY),[NGZ](https://vasp.at/wiki/NGZ)) and ([NGXF](https://vasp.at/wiki/NGXF),[NGYF](https://vasp.at/wiki/NGYF),[NGZF](https://vasp.at/wiki/NGZF)), and the accuracy of the projectors in real space [ROPT](https://vasp.at/wiki/ROPT) (used only when [LREAL](https://vasp.at/wiki/LREAL)=.TRUE.). Details are given below in the table.


> **Important**: • We strongly recommend specifying the energy cutoff ENCUT always manually in the INCAR file to ensure the same accuracy between calculations. Otherwise, the default ENCUT may differ among the different calculations (e.g., for the calculation of the cohesive energy), with the consequence that the total energies, for instance, can not be compared. • Setting PREC=Accurate does not necessarily mean that the results are converged. The convergence of the results with respect to the energy cutoff ENCUT has to be checked separately. • Setting ENAUG has an effect only if PREC is set to one of the deprecated settings (Low, Medium or High); otherwise, it is ignored.

> **Mind**: • The value of a parameter set by PREC (e.g., ENCUT) can be overridden by specifying explicitly the value of that parameter in the INCAR file. • PREC=Normal and PREC=Accurate are only available in VASP.4.5 and newer versions. The setting PREC=Single is only available as of VASP.5.1, and has been updated in VASP.6.

> **Deprecated**: The old settings PREC=Medium, High and Low are no longer recommended and are available only for backward compatibility. Essentially, PREC=High only increases the energy cutoff by 30 %, which can also be achieved by just manually increasing ENCUT.

### Default values set by PREC

Default values set by PREC for the parameters [ENCUT](https://vasp.at/wiki/ENCUT), ([NGX](https://vasp.at/wiki/NGX),[NGY](https://vasp.at/wiki/NGY),[NGZ](https://vasp.at/wiki/NGZ)), ([NGXF](https://vasp.at/wiki/NGXF),[NGYF](https://vasp.at/wiki/NGYF),[NGZF](https://vasp.at/wiki/NGZF)) and [ROPT](https://vasp.at/wiki/ROPT):

| PREC | ENCUT | NGX,Y,Z | NGXF,YF,ZF | ROPT (LREAL=A) | ROPT (LREAL=O) |
| --- | --- | --- | --- | --- | --- |
| Normal | max(ENMAX) | 3/2×${ G_{\rm cut} }$ | 2×NGX | -5×10-4 | 1.0 |
| Single (VASP.5) | max(ENMAX) | 3/2×${ G_{\rm cut} }$ | NGX | -5×10-4 | 1.0 |
| Single (VASP.6) | max(ENMAX) | 2×${ G_{\rm cut} }$ | NGX | -5×10-4 | 1.0 |
| SingleN (VASP.6) | max(ENMAX) | 3/2×${ G_{\rm cut} }$ | NGX | -5×10-4 | 1.0 |
| Accurate | max(ENMAX) | 2×${ G_{\rm cut} }$ | 2×NGX | -2.5×10-4 | 1.0 |
| Deprecated settings: |  |  |  |  |  |
| Low | max(ENMIN) | 3/2×${ G_{\rm cut} }$ | 3×${ G_{\rm aug} }$ | -1×10-2 | 2/3 |
| Medium | max(ENMAX) | 3/2×${ G_{\rm cut} }$ | 4×${ G_{\rm aug} }$ | -2×10-3 | 1.0 |
| High | 1.3×max(ENMAX) | 2×${ G_{\rm cut} }$ | 16/3×${ G_{\rm aug} }$ | -4×10-4 | 1.5 |

where max([ENMAX](https://vasp.at/wiki/ENMAX)) and max([ENMIN](https://vasp.at/wiki/ENMIN)) are the maxima of [ENMAX](https://vasp.at/wiki/ENMAX) and [ENMIN](https://vasp.at/wiki/ENMIN) found in the [POTCAR](https://vasp.at/wiki/POTCAR) file, and ${ G_{\rm cut} }$ and ${ G_{\rm aug} }$ are defined by

${ E_{\rm cut}=\frac{\hbar^2}{2m_e}G_{\rm cut}^2 \qquad E_{\rm aug}=\frac{\hbar^2}{2m_e}G_{\rm aug}^2 }$

with ${ E_{\rm cut} }$=[ENCUT](https://vasp.at/wiki/ENCUT) and ${ E_{\rm aug} }$=[ENAUG](https://vasp.at/wiki/ENAUG).

### Further remarks

- With PREC=Normal, Single, and Accurate the grid ([NGXF](https://vasp.at/wiki/NGXF),[NGYF](https://vasp.at/wiki/NGYF),[NGZF](https://vasp.at/wiki/NGZF)) representing the augmentation charges, charge densities and potentials has either the same size (PREC=Single) or the double size (PREC=Normal or Accurate) as the grid ([NGX](https://vasp.at/wiki/NGX),[NGY](https://vasp.at/wiki/NGY),[NGZ](https://vasp.at/wiki/NGZ)). With the deprecated (and no longer recommended) settings for PREC (Low, Medium and High), the grid ([NGXF](https://vasp.at/wiki/NGXF),[NGYF](https://vasp.at/wiki/NGYF),[NGZF](https://vasp.at/wiki/NGZF)) is determined by some heuristic formula from [ENAUG](https://vasp.at/wiki/ENAUG).

- PREC=Single uses the same grid ([NGX](https://vasp.at/wiki/NGX),[NGY](https://vasp.at/wiki/NGY),[NGZ](https://vasp.at/wiki/NGZ)) as PREC=Normal in VASP.5, but the same grid as PREC=Accurate in VASP.6. However, the double grid technique is not used, i.e., ([NGXF](https://vasp.at/wiki/NGXF),[NGYF](https://vasp.at/wiki/NGYF),[NGZF](https://vasp.at/wiki/NGZF))=([NGX](https://vasp.at/wiki/NGX),[NGY](https://vasp.at/wiki/NGY),[NGZ](https://vasp.at/wiki/NGZ)). This is convenient if one needs to cut down on storage demands or if one wants to reduce the size of the files [CHG](https://vasp.at/wiki/CHG) and [CHGCAR](https://vasp.at/wiki/CHGCAR). Furthermore, PREC=Single avoids high-frequency oscillations caused by the double-grid technique and the resulting Fourier interpolation. It is often expedient for scanning tunneling simulations or other calculations where high-frequency wiggles of the charge density in the vacuum region are undesirable.

- PREC=High should guarantee that the absolute energies are converged to a few meV and the stress tensor converged within a few kBar.

### Related tags and articles

[NGX](https://vasp.at/wiki/NGX),
[NGY](https://vasp.at/wiki/NGY),
[NGZ](https://vasp.at/wiki/NGZ),
[NGXF](https://vasp.at/wiki/NGXF),
[NGYF](https://vasp.at/wiki/NGYF),
[NGZF](https://vasp.at/wiki/NGZF),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENAUG](https://vasp.at/wiki/ENAUG),
[ENMIN](https://vasp.at/wiki/ENMIN),
[ENMAX](https://vasp.at/wiki/ENMAX),
[ROPT](https://vasp.at/wiki/ROPT),
[LREAL](https://vasp.at/wiki/LREAL),
[ADDGRID](https://vasp.at/wiki/ADDGRID),
[PRECFOCK](https://vasp.at/wiki/PRECFOCK),
[Energy cutoff and FFT mesh](https://vasp.at/wiki/Energy_cut_off_and_FFT_mesh),
[Wrap-around errors](https://vasp.at/wiki/Wrap-around_errors)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PREC%22_incategory:%22Examples%22)

---

分类：INCAR tag、Memory、Projector-augmented-wave method
