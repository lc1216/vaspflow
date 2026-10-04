# ANTIRES

> 来源：[VASP Wiki · ANTIRES](https://vasp.at/wiki/ANTIRES)

**说明**：determines whether the Tamm-Dancoff approximation is used or not.

| 字段 | 值 |
| --- | --- |
| 标签 | `ANTIRES` |
| 类型 | 0 1 2 |
| 默认值 | 0 |

## 官方文档

ANTIRES determines whether the Tamm-Dancoff approximation is used or not.

---


- ANTIRES=1 yields exact results at ω=0 at roughly the same cost  as TDA

- ANTIRES=2 beyond Tamm-Dancoff, coupling between positive and negative frequencies

VASP uses the procedures outlined in reference [[1]](https://vasp.at/wiki/#cite_note-Sander-1) to include contributions beyond TDA. Beyond-TDA calculations increase the computational time and memory requirements by typically a factor of 2.

### Related tags and articles

[BSE calculations](https://vasp.at/wiki/BSE_calculations)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ANTIRES%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Sander_1-0) [T. Sander, E. Maggio and G. Kresse, Phys. Rev. B 92, 045209 (2015).](http://journals.aps.org/prb/abstract/10.1103/PhysRevB.92.045209)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
