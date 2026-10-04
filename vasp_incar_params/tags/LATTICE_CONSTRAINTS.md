# LATTICE CONSTRAINTS

> 来源：[VASP Wiki · LATTICE CONSTRAINTS](https://vasp.at/wiki/LATTICE_CONSTRAINTS)

**说明**：Sets three boolean to selectively allow changes in the lattice vectors.

| 字段 | 值 |
| --- | --- |
| 标签 | `LATTICE CONSTRAINTS` |
| 类型 | [logical][logical][logical] |
| 默认值 | — |

## 官方文档

Sets three boolean to selectively allow changes in the lattice vectors.

---

The lattice vectors ${ \mathbf{a}_{1} }$, ${ \mathbf{a}_{2} }$, ${ \mathbf{a}_{3} }$
defined in the [POSCAR](https://vasp.at/wiki/POSCAR) file can be represented by following matrix:

${
   \mathbf{A} =
   \begin{bmatrix}
     a_{11} & a_{12} & a_{13} \\
     a_{21} & a_{22} & a_{23} \\
     a_{31} & a_{32} & a_{33}
  \end{bmatrix}.
 }$

LATTICE_CONSTRAINTS is used to constrain certain entries of this matrix during an MD run.

### Orthorhombic case

For orthorhombic unit cells ${ \mathbf{A} }$ is of diagonal form:

${
   \mathbf{A} =
   \begin{bmatrix}
     a_{11} & 0      & 0 \\
      0     & a_{22} & 0 \\
      0     & 0      & a_{33}
  \end{bmatrix},
 }$

Therefore by setting one of the entries of LATTICE_CONSTRAINTS to FALSE the lattice parameter in this direction will not be allowed to change.
For [MD simulations](https://vasp.at/wiki/MD) ([IBRION](https://vasp.at/wiki/IBRION)=0), we recommend using LATTICE_CONSTRAINTS for (orthorhombic) liquids in the isobaric-isothermal ([NpT](https://vasp.at/wiki/NpT_ensemble)) ensemble in the following way:

```
```

Here, the first two lattice constants are not allowed to change. The third lattice constant needs to be free to allow volume changes for the barostat. The system is then like a piston. The constraints are necessary for liquids in [NpT](https://vasp.at/wiki/NpT_ensemble) simulations because if all lattice degrees of freedom are allowed to relax, irreversible deformations of the cell are very likely to happen. This can lead to undesirable results like a very flat supercell, which cannot be used to obtain valid MD trajectories.

For [structure relaxation](https://vasp.at/wiki/Ionic_minimization) ([IBRION](https://vasp.at/wiki/IBRION)=1,2), LATTICE_CONSTRAINTS is useful to relax the lattice constants of 2D materials. In case of a slab in the ${ \mathbf{a}_1 }$-${ \mathbf{a}_2 }$ plane, add vacuum padding along ${ \mathbf{a}_3 }$ and set

```
LATTICE_CONSTRAINTS = .TRUE. .TRUE. .FALSE.
```

### Non-orthorhombic case

For non-orthorhombic boxes LATTICE_CONSTRAINTS is more complicated to use. The tag will set certain rows and columns of the stress tensor

${
   \mathbf{\sigma} =
   \begin{bmatrix}
     xx & xy & xz \\
     yx & yy & yz \\
     zx & zy & zz
  \end{bmatrix},
 }$

to zero. By setting certain entries of the stress tensor to zero the corresponding entries of the lattice ${ \mathbf{A} }$ will not be updated.
For example when setting LATTICE_CONSTRAINTS = .FALSE. .TRUE. .TRUE. the used stress tensor will look like

${
   \mathbf{\sigma} =
   \begin{bmatrix}
     0 & 0 & 0 \\
     0 & yy & yz \\
     0 & zy & zz
  \end{bmatrix},
 }$

and therefore the first row and the first column of the lattice ${ \mathbf{A} }$ will not change.
Another example would be to set LATTICE_CONSTRAINTS = .FALSE. .TRUE. .FALSE. resulting in the following
stress tensor

${
   \mathbf{\sigma} =
   \begin{bmatrix}
     0 & 0  & 0 \\
     0 & yy & 0 \\
     0 & 0  & 0
  \end{bmatrix}
 }$

So only the ${ yy }$/${ a_{22} }$ entry of the lattice ${ \mathbf{A} }$ will change.

> **Mind**: Note that for non-orthorhombic boxes the angles between the lattice vectors ${ \mathbf{a}_{1} }$, ${ \mathbf{a}_{2} }$, ${ \mathbf{a}_{3} }$ will not be conserved.

> **Mind**: LATTICE_CONSTRAINTS in combination with IBRION=1,2 is available from VASP 6.4.3.

> **Mind**: LATTICE_CONSTRAINTS in combination with ISIF=4,5 is available from VASP 6.5.1.

> **Warning**: Be aware of a bug in versions [1].

### Related tags and articles

[IBRION](https://vasp.at/wiki/IBRION), [MDALGO](https://vasp.at/wiki/MDALGO), [Interface pinning](https://vasp.at/wiki/Category:Interface_pinning)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LATTICE_CONSTRAINTS%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics、Symmetry
