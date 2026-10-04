# POTIM

> 来源：[VASP Wiki · POTIM](https://vasp.at/wiki/POTIM)

**说明**：sets the time step in molecular dynamics or the step width in ionic relaxations.

| 字段 | 值 |
| --- | --- |
| 标签 | `POTIM` |
| 类型 | [real] |
| 默认值 | none, must be set if IBRION = 0 (MD) = 0.5 if IBRION = 1, 2, and 3 (ionic relaxation), and 5 (up to VASP.4.6) = 0.015 if IBRION =5, and 6 (as of VASP.5.1) |
| 默认值条件 | must be set if 0 (MD) → 0.5；if 1, 2, and 3 (ionic relaxation), and 5 (up to VASP.4.6) → 0.015 |

## 官方文档

POTIM sets the time step in molecular dynamics or the step width in ionic relaxations.

---

- For [IBRION](https://vasp.at/wiki/IBRION) = 0, POTIM gives the time step (in fs) in all ab-initio Molecular Dynamics runs, it *has* to be supplied therefore, otherwise VASP crashes immediately after having started.

- For [IBRION](https://vasp.at/wiki/IBRION) =1, 2, and 3, which corresponds to ionic relaxation using a quasi-Newton algorithm, conjugate-gradient algorithm, and damped molecular dynamics, respectively, the POTIM tag serves as a scaling constant for the step widths. The quasi-Newton algorithm is especially sensitive to the choice of this parameter.

- For [IBRION](https://vasp.at/wiki/IBRION) = 5, and 6, a phonon calculations using the finite differences approach is done, where POTIM is the width of the displacement of each ion to calculate the Hessian Matrix.

VASP.4.6 and older releases: POTIM has to be small enough to ensure that the displacements are within the harmonic limit. The vibrational frequencies using the frozen phonon approach are based on the harmonic approximation.

> **Mind**: For VASP.5.1 and newer releases, POTIM is automatically reset to 0.015 Å, if the supplied value for POTIM is unreasonably large.

### Related tags and articles

[structure optimization](https://vasp.at/wiki/Structure_optimization), [IBRION](https://vasp.at/wiki/IBRION), [NFREE](https://vasp.at/wiki/NFREE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22POTIM%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Ionic minimization、Molecular dynamics、Phonons
