# IPEAD

> 来源：[VASP Wiki · IPEAD](https://vasp.at/wiki/IPEAD)

**说明**：specifies the order of the finite difference stencil used to compute the derivative of the cell-periodic part of the orbitals w.r.t. k, |∇_{k}u_{nk}⟩ (.TRUE.), and the derivative of the polarization w.r.t. the orbitals, δP/δ⟨ψ_{nk}| for (.TRUE., or ≠0).

| 字段 | 值 |
| --- | --- |
| 标签 | `IPEAD` |
| 类型 | 1 2 3 4 |
| 默认值 | 4 |

## 官方文档

IPEAD specifies the order of the finite difference stencil used to compute the derivative of the cell-periodic part of the orbitals w.r.t. **k**, |∇**k**un**k**⟩ ([LPEAD](https://vasp.at/wiki/LPEAD)=.TRUE.), and the derivative of the polarization w.r.t. the orbitals, δ**P**/δ⟨ψn**k**| for ([LCALCEPS](https://vasp.at/wiki/LCALCEPS)=.TRUE., or [EFIELD_PEAD](https://vasp.at/wiki/EFIELD_PEAD)≠**0**).

---

A central finite differences formula or order IPEAD is used to compute the first-order derivative of the cell-periodic part of the orbitals w.r.t. **k**.
The coefficients for the different orders can be found [here](https://en.wikipedia.org/wiki/Finite_difference_coefficient#Central_finite_difference).

### Related tags and articles

[LPEAD](https://vasp.at/wiki/LPEAD),
[LCALCEPS](https://vasp.at/wiki/LCALCEPS),
[EFIELD_PEAD](https://vasp.at/wiki/EFIELD_PEAD),
[Berry phases and finite electric fields](https://vasp.at/wiki/Berry_phases_and_finite_electric_fields)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IPEAD%22_incategory:%22Examples%22)

---

---

分类：Berry phases、Dielectric properties、INCAR tag、Linear response
