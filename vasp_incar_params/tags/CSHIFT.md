# CSHIFT

> 来源：[VASP Wiki · CSHIFT](https://vasp.at/wiki/CSHIFT)

**说明**：sets a Lorentzian broadening in eV of the dielectric tensor via the complex shift η in the Kramers-Kronig transformation of the response function.

| 字段 | 值 |
| --- | --- |
| 标签 | `CSHIFT` |
| 类型 | [real] |
| 默认值 | 0.1 for LOPTICS = OMEGAMAX *1.3 / max( NOMEGA ,40) for GW calculations = 0.1 for BSE calculations / Casida TDDFT calculations = 0.1 for Time Evolution TDDFT calculations |
| 默认值条件 | for → 1.3 / max(,40)；for GW calculations → 0.1；for BSE calculations/Casida TDDFT calculations → 0.1 |

## 官方文档

CSHIFT sets a Lorentzian broadening in eV of the dielectric tensor via the complex shift η in the [Kramers-Kronig transformation](https://vasp.at/wiki/LOPTICS#kramerskronig) of the response function.

---


> **Mind**: For the quartic-scaling GW algorithm, one should manually check that CSHIFT is at least as large as the grid spacing at low frequencies. If CSHIFT is smaller than the grid spacing, the QP energies might show erratic behavior (for instance large re-normalization factors Z).

### Related tags and articles

[OMEGAMIN](https://vasp.at/wiki/OMEGAMIN),
[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX),
[LOPTICS](https://vasp.at/wiki/LOPTICS),
[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CSHIFT%22_incategory:%22Examples%22)

---

---

分类：Dielectric properties、GW、INCAR tag、Linear response、Many-body perturbation theory
