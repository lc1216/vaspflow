# LEFG

> 来源：[VASP Wiki · LEFG](https://vasp.at/wiki/LEFG)

**说明**：The computes the electric field gradient (EFG) at positions of the atomic nuclei.

| 字段 | 值 |
| --- | --- |
| 标签 | `LEFG` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## INCAR 用法示例

```text
Electric field gradients (V/A^2)
 ---------------------------------------------------------------------
  ion       V_xx      V_yy      V_zz      V_xy      V_xz      V_yz
 ---------------------------------------------------------------------
    1        -         -         -         -         -         -
```

```text
Electric field gradients after diagonalization (V/A^2)
  (convention: |V_zz| > |V_xx| > |V_yy|)
 ----------------------------------------------------------------------
  ion       V_xx      V_yy      V_zz     asymmetry (V_yy - V_xx)/ V_zz
 ----------------------------------------------------------------------
    1       -         -         -             -
```

```text
NMR quadrupolar parameters

  Cq : quadrupolar parameter    Cq=e*Q*V_zz/h
  eta: asymmetry parameters     (V_yy - V_xx)/ V_zz
  Q  : nuclear electric quadrupole moment in mb (millibarn)
 ----------------------------------------------------------------------
  ion       Cq(MHz)       eta       Q (mb)
 ----------------------------------------------------------------------
    1        -             -         -
```

## 官方文档

The LEFG computes the electric field gradient (EFG) at positions of the atomic nuclei.

---


The EFG tensors are symmetric. The principal components *V*ii and asymmetry parameter η are printed for each atom. Following convention the principal components *V*ii are ordered such that:

${
|V_{zz}| > |V_{xx}| > |V_{yy}|.
 }$

The asymmetry parameter is defined as ${ \eta = {(V_{yy} - V_{xx})}/ V_{zz} }$.
For so-called "quadrupolar nuclei", *i.e.*, nuclei with nuclear spin I>1/2, NMR experiments can
access *V*zz and η.

To convert the *V*zz values into the *C*q often encountered in NMR literature, one has to specify the nuclear quadrupole moment by means of the [QUAD_EFG](https://vasp.at/wiki/QUAD_EFG)-tag.

> **Mind**: Several definitions of ${ C_q }$ are used in the NMR community, ensure that you are comparing between the same definitions in calculation and experiment.

> **Important**: For heavy nuclei inaccuracies are to be expected because of an incomplete treatment of relativistic effects.

A guide for calculating the electric field gradient can be found in this [article](https://vasp.at/wiki/Calculating_the_electric_field_gradient).

### Output

The EFG is listed atom-wise after the SCF cycle has been completed. First, the full 3x3 tensor is printed:

```
  Electric field gradients (V/A^2)
 ---------------------------------------------------------------------
  ion       V_xx      V_yy      V_zz      V_xy      V_xz      V_yz
 ---------------------------------------------------------------------
    1        -         -         -         -         -         -
```

The tensor is then diagonalized and reprinted:

```
  Electric field gradients after diagonalization (V/A^2)
  (convention: |V_zz| > |V_xx| > |V_yy|)
 ----------------------------------------------------------------------
  ion       V_xx      V_yy      V_zz     asymmetry (V_yy - V_xx)/ V_zz
 ----------------------------------------------------------------------
    1       -         -         -             -
```

The corresponding eigenvectors are printed atom-wise. Finally, the quadrupolar parameters are presented, which are commonly reported in NMR experiments.

```
            NMR quadrupolar parameters

  Cq : quadrupolar parameter    Cq=e*Q*V_zz/h
  eta: asymmetry parameters     (V_yy - V_xx)/ V_zz
  Q  : nuclear electric quadrupole moment in mb (millibarn)
 ----------------------------------------------------------------------
  ion       Cq(MHz)       eta       Q (mb)
 ----------------------------------------------------------------------
    1        -             -         -
```

### Related tags and articles

[QUAD_EFG](https://vasp.at/wiki/QUAD_EFG)

[Calculating the electric field gradient](https://vasp.at/wiki/Calculating_the_electric_field_gradient)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LEFG%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-petrilli:prb:1998_1-0) [H. M. Petrilli, P. E. Blöchl, P. Blaha, and K. Schwarz, *Electric-field-gradient calculations using the projector augmented wave method*, Phys. Rev. B **57**, 14690 (1998).](https://doi.org/10.1103/PhysRevB.57.14690)

---

分类：INCAR tag、NMR
