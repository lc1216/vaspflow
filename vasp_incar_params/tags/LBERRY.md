# LBERRY

> 来源：[VASP Wiki · LBERRY](https://vasp.at/wiki/LBERRY)

**说明**：This tag is used in the the evaluation of the Berry phase expression for the electronic polarization of an insulating system.

| 字段 | 值 |
| --- | --- |
| 标签 | `LBERRY` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## INCAR 用法示例

```text
IGPAR = 1|2|3
```

```text
NPPSTR = number of points on the strings in the IGPAR direction
```

```text
DIPOL = center of cell (fractional coordinates)
```

## 官方文档

This tag is used in the the evaluation of the Berry phase expression for the electronic polarization of an insulating system.

---


Setting LBERRY=*.TRUE.* in the [INCAR](https://vasp.at/wiki/INCAR) file switches on the evaluation of the Berry phase expression for the electronic polarization of an insulating system, as modified for the application of USPP's and PAW datasets [[1]](https://vasp.at/wiki/#cite_note-berryformalism1-1)[[2]](https://vasp.at/wiki/#cite_note-berryformalism2-2)[[3]](https://vasp.at/wiki/#cite_note-berryformalism3-3)[[4]](https://vasp.at/wiki/#cite_note-berryformalism4-4)[[5]](https://vasp.at/wiki/#cite_note-berryformalism5-5)[[6]](https://vasp.at/wiki/#cite_note-berryultrasoft-6)[[7]](https://vasp.at/wiki/#cite_note-berrymmars-7).
In addition, the following keywords must be specified in order to generate the mesh of k-points:

```
IGPAR = 1|2|3
```

[IGPAR](https://vasp.at/wiki/IGPAR) tag specifies the socalled parallel or ${ \mathbf{G}_{\parallel} }$ direction in the integration over the reciprocal space unit cell.

```
NPPSTR = number of points on the strings in the IGPAR direction
```

[NPPSTR](https://vasp.at/wiki/NPPSTR) specifies the number of k-points on the strings ${ \mathbf{k}_{j} = \mathbf{k}_{\perp} + j\mathbf{G}_{\parallel}/\mathrm{NPPSTR}  }$ (with ${  j=0,..,\mathrm{NPPSTR}-1 }$).

```
DIPOL = center of cell (fractional coordinates)
```

[DIPOL](https://vasp.at/wiki/DIPOL) specifies the origin with respect to which the ionic contribution to the dipole moment in the cell is calculated. When comparing changes in this contribution due to the displacement of an ion, this center should be chosen in such a way that the ions in the distorted and the undistorted structure remain on the same side of [DIPOL](https://vasp.at/wiki/DIPOL) (in terms of a minimum image convention).

### An example: The fluorine displacement dipole (Born effective charge) in NaF

First one needs to determine the electronic polarization of the undistorted NaF.

Caluclation1:
It is usually convenient to calculate the self-consistent Kohn-Sham potential of the undistorted structure, using a symmetry reduced ${ 6\times6\times6 }$ Monkhorst-Pack sampling of the Brillouin zone. Using for instance the following [INCAR](https://vasp.at/wiki/INCAR) file:

```
PREC   = Med
ISMEAR = 0
EDIFF  = 1E-6
```

[KPOINTS](https://vasp.at/wiki/KPOINTS) file:

```
6x6x6
 0
Gamma
 6 6 6
 0 0 0
```

[POSCAR](https://vasp.at/wiki/POSCAR) file:

```
NaF
 4.5102
 0.0 0.5 0.5
 0.5 0.0 0.5
 0.5 0.5 0.0
1 1
Direct
  0.0000000000000000  0.0000000000000000  0.0000000000000000
  0.5000000000000000  0.5000000000000000  0.5000000000000000
```

and LDA Na_sv and F PAW datasets.

Calculation 2:
To calculate the electronic contribution to the polarization, along the reciprocal lattice vector ${ \mathbf{G}_{1} }$ (i.e. ${  \mathbf{P} \cdot \mathbf{G}_{1}  }$), add the following lines to the [INCAR](https://vasp.at/wiki/INCAR) file:

```
LBERRY = .TRUE.
IGPAR  = 1
NPPSTR = 8
DIPOL = 0.25 0.25 0.25
```

Setting LBERRY=*.TRUE.* automatically sets [ICHARG](https://vasp.at/wiki/ICHARG)=11, i.e., the charge density of the previous calculation is read and kept fixed, and only the orbitals and one-electron eigenenergies are recalculated for the new k-point set. This is advantageous, since the number of k-points used to evaluate the Berry phase expression can be quite large, and precalculating the charge density ([ICHARG](https://vasp.at/wiki/ICHARG)=11) saves significant CPU time.

The [OUTCAR](https://vasp.at/wiki/OUTCAR) will now contain the following lines:

```
                                e<r>_ev=(     0.00000     0.00000     0.00000 ) e*Angst
                                e<r>_bp=(     0.00000     0.00000     0.00000 ) e*Angst
```

```
 Total electronic dipole moment: p[elc]=(     0.00000     0.00000     0.00000 ) e*Angst
```

```
            ionic dipole moment: p[ion]=(     2.25510     2.25510     2.25510 ) e*Angst
```

Calculations 3 and 4:
The procedure mentioned under Calculation 2 now has to be repeated with [IGPAR](https://vasp.at/wiki/IGPAR)=2 and [IGPAR](https://vasp.at/wiki/IGPAR)=3 (again using the charge density obtained from Calculation 1), to obtain the contributions to the electronic polarization along ${ \mathbf{G}_2 }$ and ${ \mathbf{G}_{3} }$, respectively.

Calculations 5 to 8:
To calculate the change in the electronic polarization of NaF due to the displacement of the fluorine sublattice, one should repeat Calculations 1 to 4, using the following [POSCAR](https://vasp.at/wiki/POSCAR) file:

```
NaF
 4.5102
 0.0 0.5 0.5
 0.5 0.0 0.5
 0.5 0.5 0.0
1 1
Direct
  0.0000000000000000  0.0000000000000000  0.0000000000000000
  0.5100000000000000  0.5100000000000000  0.4900000000000000
```

This corresponds to a displacement of the F ion by ${ 0.01\times 4.51\AA }$ along the ${ \hat{z} }$ direction. The output of the Berry phase calculation using [IGPAR](https://vasp.at/wiki/IGPAR)=1 should now look similar to:

```
                                e<r>_ev=(     0.00000     0.00000     0.00004 ) e*Angst
                                e<r>_bp=(     0.00000     0.18028     0.18028 ) e*Angst

 Total electronic dipole moment: p[elc]=(     0.00000     0.18028     0.18031 ) e*Angst
```

```
            ionic dipole moment: p[ion]=(     2.25510     2.25510     1.93939 ) e*Angst
```

Collecting the results:
The change in the electronic contribution to the polarization due to the F-sublattice displacement should be calculated as follows:

- Take the average of the ${ e<\mathrm{r}>_\mathrm{ev} }$ terms obtained in calculations 2 to 4. Lets call this ${ e<\mathrm{r}>_{\mathrm{ev,undist}} }$

- Add the ${ e<\mathrm{r}>_{\mathrm{bp}}  }$ terms obtained in calculations 2 to 4. Lets call this ${ e<\mathrm{r}>_{\mathrm{bp,undist}} }$

- The electronic polarization of the undistorted structure is then given by:

${  e<\mathrm{r}>_{\mathrm{el,undist}}=e<\mathrm{r}>_{\mathrm{ev,undist}}+e<\mathrm{r}>_{\mathrm{bp,undist}}  }$

- Repeat the above three steps for the results obtained using the distorted structure (Calculations 6 to 8), to evaluate ${ e<\mathrm{r}>_{\mathrm{ev,dist}} }$, ${ e<\mathrm{r}>_{\mathrm{bp,dist}} }$, and ${ e<\mathrm{r}>_{\mathrm{el,dist}} }$

- The change in the electronic contribution to the polarization due to the F-sublattice displacement, ${ e\Delta<\mathrm{r}>_\mathrm{el} }$ is then given by ${ e<\mathrm{r}>_{\mathrm{el,dist}}-e<\mathrm{r}>_{\mathrm{el,undist}} }$

To calculate the total change in polarization, ${ e\Delta<\mathrm{r}>  }$, one should account for the ionic contribution to this change. This contribution can be calculated from p[ion] as given above from
Calculations 2 and 5:
${  \Delta\mathrm{p[ion]}=\mathrm{p[ion]}_{\mathrm{dist}}-\mathrm{p[ion]}_{\mathrm{undist}}  }$.

${  e\Delta<\mathrm{r}>  }$ is then given by ${  \Delta \mathrm{p[ion]}+e\Delta<\mathrm{r}>_\mathrm{el}  }$. In this example we find ${  e\Delta<\mathrm{r}>=0.04489 }$ electrons ${ \AA }$. Considering that the moved F-sublattice was displaced by 0.045102 ${ \AA  }$, this calculation yields a Born effective charge for fluorine in NaF of ${ Z^{*}=-0.995  }$.

N.B.(I) In the case of spinpolarized calculations ([ISPIN](https://vasp.at/wiki/ISPIN)=2),the Berry phase of the orbitals is evaluated separately for each spin direction. This means a *grep* on "${ <\mathrm{r}>  }$" will yield two sets of ${  <\mathrm{r}>_{\mathrm{ev}}  }$ and ${  <\mathrm{r}>_{\mathrm{bp}} }$ terms, which have to be added to oneanother to obtain the total electronic polarization of the system.

N.B.(II) One should take care of the fact that the calculated "Berry phase" term ${  <\mathrm{r}>_{\mathrm{bp}} }$ along ${ \mathbf{G}_{i} }$ is, in principle, obtained modulo a certain period, determined by the lattice vector ${  \mathbf{R}_{i}  }$ (${ \mathbf{R}_{i} \cdot \mathbf{G}_{i} = 2 \pi  }$), the spin multiplicity of the orbitals, the volume of the unit cell, the number of k-point in the "perpendicular" grid, and some aspects of the symmetry of the system. More information on this particular aspect of the Berry phase calculations can be found in references [[1]](https://vasp.at/wiki/#cite_note-berryformalism1-1)[[2]](https://vasp.at/wiki/#cite_note-berryformalism2-2)[[3]](https://vasp.at/wiki/#cite_note-berryformalism3-3)[[4]](https://vasp.at/wiki/#cite_note-berryformalism4-4)[[5]](https://vasp.at/wiki/#cite_note-berryformalism5-5)[[7]](https://vasp.at/wiki/#cite_note-berrymmars-7).

### Related tags and articles

[IGPAR](https://vasp.at/wiki/IGPAR), [DIPOL](https://vasp.at/wiki/DIPOL), [NPPSTR](https://vasp.at/wiki/NPPSTR), [LCALCPOL](https://vasp.at/wiki/LCALCPOL), [LCALCEPS](https://vasp.at/wiki/LCALCEPS), [LCALCEPS](https://vasp.at/wiki/LCALCEPS), [ICHARG](https://vasp.at/wiki/ICHARG), [ISPIN](https://vasp.at/wiki/ISPIN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LBERRY%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-berryformalism1_1-0) [b](https://vasp.at/wiki/#cite_ref-berryformalism1_1-1) [R. D. King-Smith and D. Vanderbilt, Phys. Rev. B 47, 1651 (1993).](http://journals.aps.org/prb/abstract/10.1103/PhysRevB.47.1651)

- ↑ [a](https://vasp.at/wiki/#cite_ref-berryformalism2_2-0) [b](https://vasp.at/wiki/#cite_ref-berryformalism2_2-1) [D. Vanderbilt and R. D. King-Smith, Phys. Rev. B 48, 4442 (1993).](http://journals.aps.org/prb/abstract/10.1103/PhysRevB.48.4442)

- ↑ [a](https://vasp.at/wiki/#cite_ref-berryformalism3_3-0) [b](https://vasp.at/wiki/#cite_ref-berryformalism3_3-1) [R. Resta, Ferroelectrtics 136, 51 (1992).](http://www.tandfonline.com/doi/abs/10.1080/00150199208016065)

- ↑ [a](https://vasp.at/wiki/#cite_ref-berryformalism4_4-0) [b](https://vasp.at/wiki/#cite_ref-berryformalism4_4-1) [R. Resta, Rev. Mod. Phys. 66, 899 (1994).](http://journals.aps.org/rmp/abstract/10.1103/RevModPhys.66.899)

- ↑ [a](https://vasp.at/wiki/#cite_ref-berryformalism5_5-0) [b](https://vasp.at/wiki/#cite_ref-berryformalism5_5-1) [R. Resta, in Berry Phase in Electronic Wavefunctions, Troisième Cycle de la Physique en Suisse Romande, Année Academique 1995-96, (1996).]

- [↑](https://vasp.at/wiki/#cite_ref-berryultrasoft_6-0) [D. Vanderbilt and R. D. King-Smith, in Electronic polarization in the ultrasoft pseudopotential formalism, Unpublished report, (1998).]

- ↑ [a](https://vasp.at/wiki/#cite_ref-berrymmars_7-0) [b](https://vasp.at/wiki/#cite_ref-berrymmars_7-1) [Available online at [http://cms.mpi.univie.ac.at/vasp/Welcome.html](http://cms.mpi.univie.ac.at/vasp/Welcome.html).]

---

---

分类：Berry phases、Dielectric properties、Howto、INCAR tag、Linear response
