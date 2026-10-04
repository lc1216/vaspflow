# LNONCOLLINEAR

> 来源：[VASP Wiki · LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)

**说明**：Switch on noncollinear magnetic calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `LNONCOLLINEAR` |
| 类型 | .True..False. |
| 默认值 | .False. = .True. if spin-orbit coupling is included ( LSORBIT =.True.) |

## 官方文档

Switch on noncollinear magnetic calculations.

---


${
n_{\sigma\sigma'}(\mathbf{r}) = \sum_{n=1}^N \psi_{n\sigma}(\mathbf{r})\psi^*_{n\sigma'}(\mathbf{r}),
 }$

which is written to the [CHGCAR](https://vasp.at/wiki/CHGCAR) file. In spinor space, the part of the spin density proportional to the 2x2 unit matrix corresponds to the charge density, and the part proportional to the vector of Pauli matrices is the magnetization density.
This enables the consideration of noncollinear magnetic structures within spin-density-functional theory. [MAGMOM](https://vasp.at/wiki/MAGMOM) sets the initial magnetic moments. Write the final magnetic moments by setting [LORBIT](https://vasp.at/wiki/LORBIT).

It is possible to **restart a noncollinear calculation** from a previous nonmagnetic calculation ([ISPIN](https://vasp.at/wiki/ISPIN)=1 and LNONCOLLINEAR=F) or spin-polarized calculation ([ISPIN](https://vasp.at/wiki/ISPIN)=2) by reading [WAVECAR](https://vasp.at/wiki/WAVECAR) or [CHGCAR](https://vasp.at/wiki/CHGCAR) files. The magnetization of the spin-polarized calculation is interpreted to point along [SAXIS](https://vasp.at/wiki/SAXIS) (default: Cartesian direction ${ \hat z }$). It is not possible to rotate the magnetic moment locally on selected atoms when restarting with a magnetization density. The magnetic configuration can globally be rotated with respect to the lattice by restarting with a different [SAXIS](https://vasp.at/wiki/SAXIS).

In practice, we recommend performing noncollinear calculations in two steps:

- First, calculate the nonmagnetic ground state and generate a [WAVECAR](https://vasp.at/wiki/WAVECAR) and a [CHGCAR](https://vasp.at/wiki/CHGCAR) file.

- Second, read the [WAVECAR](https://vasp.at/wiki/WAVECAR) and [CHGCAR](https://vasp.at/wiki/CHGCAR) file, and supply initial magnetic moments using the [MAGMOM](https://vasp.at/wiki/MAGMOM) tag.

We recommend setting [GGA_COMPAT](https://vasp.at/wiki/GGA_COMPAT) = False and [LASPH](https://vasp.at/wiki/LASPH)= True for noncollinear calculations since this improves the numerical precision of calculations using the generalized-gradient approximation (GGA).

Consider setting [AMIX_MAG](https://vasp.at/wiki/AMIX_MAG) and [BMIX_MAG](https://vasp.at/wiki/BMIX_MAG) for better convergence when using [density mixing](https://vasp.at/wiki/Density_mixing).

The [I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M) tag can constrain the on-site magnetic moments.

Supported as of VASP.4.5.

> **Important**: For noncollinear calculations ISPIN is ignored. In VASP 6.5.0, the calculation will exit with an error message if ISPIN=2 and MAGMOM is used in combination with the LNONCOLLINEAR=.TRUE.

### Related tags and articles

[MAGMOM](https://vasp.at/wiki/MAGMOM),
[LSORBIT](https://vasp.at/wiki/LSORBIT),
[SAXIS](https://vasp.at/wiki/SAXIS),
[GGA_COMPAT](https://vasp.at/wiki/GGA_COMPAT),
[LASPH](https://vasp.at/wiki/LASPH),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG), [BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LNONCOLLINEAR%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-hobbs:prb:00_1-0) [Hobbs, D., G. Kresse, and J. Hafner, *Fully unconstrained noncollinear magnetism within the projector augmented-wave method.*, Phys. Rev. B **62**, 11556 (2000).](http://doi.org/10.1103/PhysRevB.62.11556)

---

分类：INCAR tag、Magnetism、Noncollinear magnetism、Spin-orbit coupling
