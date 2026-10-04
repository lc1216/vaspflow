# LBONE

> 来源：[VASP Wiki · LBONE](https://vasp.at/wiki/LBONE)

**说明**：adds the small B-component to the chemical shift tensor.

| 字段 | 值 |
| --- | --- |
| 标签 | `LBONE` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LBONE adds the small *B*-component to the chemical shift tensor.

---

LBONE restores the small *B*-component of the wave function inside
the PAW spheres in the linear-response calculation of the NMR chemical shift
tensor. The POTCARs used in VASP are scalar-relativistic and the
AE-partial waves are solutions of the scalar-relativistic Kohn-Sham
equation for the spherical atom. These have a large (*A*) and a small (*B*) component.
LBONE only affects the one-center valence contributions to the chemical shift. The contribution of the core electrons includes the *B*-component by default.

### Related tags and articless

[LCHIMAG](https://vasp.at/wiki/LCHIMAG)

### References

- [↑](https://vasp.at/wiki/#cite_ref-dewijs:laskowski:jcp:2017_1-0) [G. A. de Wijs, R. Laskowski, P. Blaha, R. W. A. Havenith, G. Kresse, and M. Marsman, *NMR shieldings from density functional perturbation theory: GIPAW versus all-electron calculations*, J. Chem. Phys. **146**, 064115 (2017).](https://doi.org/10.1063/1.4975122)

---

分类：INCAR tag、NMR
