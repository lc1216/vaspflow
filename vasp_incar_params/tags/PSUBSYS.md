# PSUBSYS

> 来源：[VASP Wiki · PSUBSYS](https://vasp.at/wiki/PSUBSYS)

**说明**：sets the collision probabilities for the atoms in each atomic subsystem in calculations with multiple Anderson thermostats (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `PSUBSYS` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

PSUBSYS sets the collision probabilities for the atoms in each atomic subsystem in calculations with multiple Anderson thermostats (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

Up to three user-defined atomic subsystems may be coupled with independent Andersen thermostats[[1]](https://vasp.at/wiki/#cite_note-Andersen80-1) ([MDALGO](https://vasp.at/wiki/MDALGO)=13).

The collision probabilities for the atoms in each atomic subsystem is set by means of the PSUBSYS tag (one has to specify one number for each subsystem).

Note: 0 ≤ PSUBSYS ≤ 1

### Related Tags and Sections

[NSUBSYS](https://vasp.at/wiki/NSUBSYS),
[TSUBSYS](https://vasp.at/wiki/TSUBSYS),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PSUBSYS%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Andersen80_1-0) [H. C. Andersen, J. Chem. Phys. 72, 2384 (1980).](http://dx.doi.org/10.1063/1.439486)

---

---

分类：INCAR tag、Molecular dynamics
