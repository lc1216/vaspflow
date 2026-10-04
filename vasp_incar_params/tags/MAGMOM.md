# MAGMOM

> 来源：[VASP Wiki · MAGMOM](https://vasp.at/wiki/MAGMOM)

**说明**：Initial magnetic moment for each atom if no magnetization density is present. Considered when symmetry is determined.

| 字段 | 值 |
| --- | --- |
| 标签 | `MAGMOM` |
| 类型 | [real array] |
| 默认值 | NIONS * 1.0 for ISPIN =2 = 3 * NIONS * 1.0 for noncollinear magnetic systems ( LNONCOLLINEAR =.TRUE.) |
| 默认值条件 | for 2 → 3 * NIONS * 1.0 |

## 官方文档

Initial magnetic moment for each atom if no magnetization density is present. Considered when symmetry is determined.

---

- For a **magnetic calculation from scratch** ([ISTART](https://vasp.at/wiki/ISTART)=0), MAGMOM specifies (i) the initial on-site magnetic moment for each atom, and (ii) lowers the symmetry of the system (as of VASP.4.4.4). A magnetic calculation could be either a spin-polarized calculation ([ISPIN](https://vasp.at/wiki/ISPIN)=2) or noncollinear calculation ([LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=T). If the MAGMOM line breaks a symmetry of the crystal, the corresponding symmetry operation is removed and not applied during the symmetrization of, e.g., charges and forces.

- When **restarting a magnetic calculation**, MAGMOM is only used to determine the symmetry of the system and not to set the on-site magnetic moment. Therefore, if you remove the MAGMOM tag before restarting from a converged [WAVECAR](https://vasp.at/wiki/WAVECAR) or [CHGCAR](https://vasp.at/wiki/CHGCAR), the magnetization is likely to be symmetrized away.

- MAGMOM also specifies the initial on-site magnetic moments when a **magnetic calculation** ([ISPIN](https://vasp.at/wiki/ISPIN)=2 or [LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=T) is **started from a non-spin-polarized calculation** ([ISPIN](https://vasp.at/wiki/ISPIN)=1 and [LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=F). This implies restarting with [ICHARG](https://vasp.at/wiki/ICHARG)=1 while the [CHGCAR](https://vasp.at/wiki/CHGCAR) file contains no magnetization density. Starting magnetic calculations from a non-spin-polarized calculation can improve convergence.

The [I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M) tag can constrain the on-site magnetic moments.

> **Tip**: To converge to the magnetic ground state, we recommend setting the magnetic moments slightly larger than the expected values, e.g., using the experimental magnetic moment multiplied by 1.2-1.5. A growing collection of experimental data is available at the Bilbao crystallographic server.[1] If no experimental data is available, MAGMOM can be defined according to the procedure outlined in the Huebsch et al. 2021.[2]

> **Important**: The final magnetic state strongly depends on the initial values for MAGMOM.[2] This is true even if no symmetry is used (ISYM=-1), because of the many local minima that most exchange-correlation functionals have within spin-density-functional theory.

### Format and basis

- For a spin-polarized calculation ([ISPIN](https://vasp.at/wiki/ISPIN)=2), MAGMOM is a list of NIONS positive or negative values that specify the magnitude and relative orientation of the magnetization on each ion. The on-site magnetic moments have no direction in real space, i.e., no orientation in the lattice.

- For noncollinear calculation ([LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=T), the on-site magnetic moment is specified by three components for each ion. Without spin-orbit coupling ([LSORBIT](https://vasp.at/wiki/LSORBIT)=False), the total energy depends only on the relative direction of the on-site magnetic moments. Hence, you can give the desired magnetic structure in Cartesian coordinates without considering how the lattice matrix or [SAXIS](https://vasp.at/wiki/SAXIS) is defined.

- With spin-orbit coupling ([LSORBIT](https://vasp.at/wiki/LSORBIT)=True), the three components must be specified in the basis of spinor space that is defined by [SAXIS](https://vasp.at/wiki/SAXIS). The default is  ${ \sigma_1=\hat x }$, ${ \sigma_2 =\hat y }$, ${ \sigma_3 = \hat z }$, such that MAGMOM can be given in Cartesian coordinates. The orientation of MAGMOM with respect to the lattice only matters if spin-orbit coupling is included ([LSORBIT](https://vasp.at/wiki/LSORBIT)).

### Examples

- The most simple input for a bcc cell with antiferromagnetic (AFM) spin alignment would be the following.

[POSCAR](https://vasp.at/wiki/POSCAR) file:

```
AFM
 2.80000
 1.00000   .00000   .00000
  .00000  1.00000   .00000
  .00000   .00000  1.00000
 1 1
Cartesian
  .00000   .00000   .00000
  .50000   .50000   .50000
```

with

```
 ISPIN = 2
```

specified in [INCAR](https://vasp.at/wiki/INCAR). In a perfectly AFM ordered cell, the total net magnetisation is zero, but the local magnetic moments can be written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file by setting [LORBIT](https://vasp.at/wiki/LORBIT) tag (and if [LORBIT](https://vasp.at/wiki/LORBIT)MAGMOM input on a single line can be hard to read, especially in the noncollinear case. It is possible to provide [INCAR](https://vasp.at/wiki/INCAR) input on [multiple lines](https://vasp.at/wiki/INCAR#Format) using backslashes (**\**) as linebreaks. E.g. for a noncollinear system with AFM alignment and 16 atoms (the first 8 of them magnetic), the multi-line input could look like this:

```
MAGMOM =  3.0  2.0  1.0 \
         -3.0 -2.0 -1.0 \
          3.0  2.0  1.0 \
         -3.0 -2.0 -1.0 \
          3.0  2.0  1.0 \
         -3.0 -2.0 -1.0 \
          3.0  2.0  1.0 \
         -3.0 -2.0 -1.0 \
          24*0.0
```

### Related Tags and Sections

[ISPIN](https://vasp.at/wiki/ISPIN),
[LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR), [LSORBIT](https://vasp.at/wiki/LSORBIT), [SAXIS](https://vasp.at/wiki/SAXIS),
[LORBIT](https://vasp.at/wiki/LORBIT),
[I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M),
[NUPDOWN](https://vasp.at/wiki/NUPDOWN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22MAGMOM%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-bilbao.crystal.server_1-0) [MAGNDATA, Bilbao crystallographic server](https://www.cryst.ehu.es/magndata/search.php?show_db=1)

- ↑ [a](https://vasp.at/wiki/#cite_ref-huebsch:prx:11_2-0) [b](https://vasp.at/wiki/#cite_ref-huebsch:prx:11_2-1) [Huebsch, M-T and Nomoto, T and Suzuki, M-T and Arita, R,*Benchmark for ab initio prediction of magnetic structures based on cluster-multipole theory*, Phys. Rev. X **11**, 011031 (2021).](http://doi.org/10.1103/PhysRevX.11.011031)

---

分类：INCAR tag、Magnetism、Spin-orbit coupling、Symmetry
