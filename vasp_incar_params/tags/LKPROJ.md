# LKPROJ

> 来源：[VASP Wiki · LKPROJ](https://vasp.at/wiki/LKPROJ)

**说明**：switches on the k-point projection scheme.

| 字段 | 值 |
| --- | --- |
| 标签 | `LKPROJ` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

switches on the **k**-point projection scheme.

---

This unit cell has to be supplied in the file [POSCAR.prim](https://vasp.at/wiki/POSCAR.prim), in the usual [POSCAR](https://vasp.at/wiki/POSCAR) format.

As a first step, the **k**-projection scheme determines the set {**k′**}, of **k**-points in the irreducible part of the first Brillouin zone of the structure given in [POSCAR.prim](https://vasp.at/wiki/POSCAR.prim), for which

${
\langle \mathbf{k}'+\mathbf{G}' | \mathbf{k}+\mathbf{G}\rangle \neq 0
 }$

where **G** and **G′** are reciprocal space vectors in the reciprocal spaces of the structures specified in [POSCAR](https://vasp.at/wiki/POSCAR) and [POSCAR.prim](https://vasp.at/wiki/POSCAR.prim), respectively. As usual, the set of points {**k**} is specified in the [KPOINTS](https://vasp.at/wiki/KPOINTS) file.
The set {**k′**} is written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. Look at the part of the [OUTCAR](https://vasp.at/wiki/OUTCAR) following NKPTS_PRIM.

Once the set {**k′**} has been determined VASP will compute the following

${
\Kappa_{n\mathbf{k}\sigma\mathbf{k}'}=\sum_{\mathbf{GG}'}
|\langle \mathbf{k}'+\mathbf{G}'| \mathbf{k}+\mathbf{G}\rangle
\langle \mathbf{k}+\mathbf{G} | \psi_{n\mathbf{k}\sigma}\rangle |^2
 }$

and writes this information onto the [PRJCAR](https://vasp.at/wiki/PRJCAR) and [vasprun.xml](https://vasp.at/wiki/Vasprun.xml) files.

Kn**k**σ**k′** provides a measure of how strongly the orbital ${ \Psi }$n**k**σ contributes at the point **k′** in the reciprocal space of structure [POSCAR.prim](https://vasp.at/wiki/POSCAR.prim).

One may, for instance, use this scheme to project the orbitals of a supercell onto the reciprocal space of a generating primitive cell.

> **Warning**: At the moment the k-point projection only works with NPAR=1.

> **Mind**: Available as of VASP version 6.0.0.

### Related tags and articles

[PRJCAR](https://vasp.at/wiki/PRJCAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LKPROJ%22_incategory:%22Examples%22)

---

分类：Crystal momentum、INCAR tag
