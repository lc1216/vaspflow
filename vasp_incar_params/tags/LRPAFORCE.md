# LRPAFORCE

> 来源：[VASP Wiki · LRPAFORCE](https://vasp.at/wiki/LRPAFORCE)

**说明**：.TRUE. calculates forces in the random-phase approximation (RPA).

| 字段 | 值 |
| --- | --- |
| 标签 | `LRPAFORCE` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

Available as of VASP.6.1.

This tag can be optionally set in low-scaling [RPA calculations](https://vasp.at/wiki/ACFDT/RPA_calculations#RPAFORCES) or [GW calculations](https://vasp.at/wiki/GW_calculations#RPAFORCES). It allows computing the [RPA forces](https://vasp.at/wiki/Forces#RPA-forces)[[1]](https://vasp.at/wiki/#cite_note-ramberger:prl:118-1) on each ion.
Setting

```
ALGO = RPAR ;  LRPAFORCE = .TRUE.
```

or equivalently

```
ALGO = G0W0R ; LRPAFORCE = .TRUE.
```

determines the RPA total energy with corresponding forces and the quasiparticle energies within the GW approximation.

The LRPAFORCE tag can be used in combination with the standard relaxation options [IBRION](https://vasp.at/wiki/IBRION) and [NSW](https://vasp.at/wiki/NSW) as explained in the corresponding [RPA calculations guide](https://vasp.at/wiki/ACFDT/RPA_calculations#RPAFORCES).

Generally, the energy calculated by the RPA can be quite noisy as a function of the ionic positions, in particular, if [PRECFOCK](https://vasp.at/wiki/PRECFOCK) = FAST and [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE) = 1 is set
(these are the default values for RPA calculations). Most of the noise is related to the exact exchange energy, and we are working on methods to improve this issue.
Currently, to reduce the noise in the energy and forces, it is sensible to set [PRECFOCK](https://vasp.at/wiki/PRECFOCK) = Normal (typically doubling the execution time and memory requirement). It is also possible to set [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE) = -1 (which implicitly sets [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE) = 0). This makes the correlation energies and the related forces less noisy, but technically less accurate (i.e. part of the correlation energy will be missing at high transition energies).
Overall, RPA forces must be used carefully and only after extensive testing of all relevant parameters.

> **Mind**: The RPA stress tensor is not available.

> **Warning**: Only ISIF=0 is supported.

> **Warning**: Using `LDAU = .TRUE.` with LRPAFORCE introduces double counting errors prior to version 6.6.0.

### Related tags and articles

[IBRION](https://vasp.at/wiki/IBRION),
[NSW](https://vasp.at/wiki/NSW),
[ALGO](https://vasp.at/wiki/ALGO),
[NBANDS](https://vasp.at/wiki/NBANDS),
[NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE),
[RPA calculations](https://vasp.at/wiki/ACFDT/RPA_calculations#RPAFORCES),
[GW calculations](https://vasp.at/wiki/GW_calculations#RPAFORCES)
[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LRPAFORCE%22_incategory:%22Examples%22)

---

### References

- [↑](https://vasp.at/wiki/#cite_ref-ramberger:prl:118_1-0) [B. Ramberger, T. Schäfer and G. Kresse, Phys. Rev. Lett **118**, 106403 (2017).](https://doi.org/10.1103/PhysRevLett.118.106403)

---

分类：Forces、GW、INCAR tag、Ionic minimization、Low-scaling GW and RPA、Molecular dynamics
