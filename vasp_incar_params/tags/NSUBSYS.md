# NSUBSYS

> 来源：[VASP Wiki · NSUBSYS](https://vasp.at/wiki/NSUBSYS)

**说明**：defines the atomic subsystems in calculations with multiple Anderson thermostats (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `NSUBSYS` |
| 类型 | [integer array] |
| 默认值 | — |

## 官方文档

NSUBSYS defines the atomic subsystems in calculations with multiple Anderson thermostats (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

Up to three user-defined atomic subsystems may be coupled with independent Andersen thermostats[[1]](https://vasp.at/wiki/#cite_note-Andersen80-1) ([MDALGO](https://vasp.at/wiki/MDALGO)=13).

These subsystems are defined by specifying the last atom for each subsystem (two or three values must be supplied). For instance, if total of 20 atoms is defined in the [POSCAR](https://vasp.at/wiki/POSCAR)-file, and the initial 10 atoms belong to the subsystem 1, the next 7 atoms to the subsystem 2, and the last 3 atoms to the subsystem 3, NSUBSYS should be defined as follows:

```
```

Note that the last number in the previous example is actually redundant (clearly the last three atoms belong to the last subsystem) and does not have to be user-supplied.

### Related tags and articles

[TSUBSYS](https://vasp.at/wiki/TSUBSYS),
[PSUBSYS](https://vasp.at/wiki/PSUBSYS),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NSUBSYS%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Andersen80_1-0) [H. C. Andersen, J. Chem. Phys. 72, 2384 (1980).](http://dx.doi.org/10.1063/1.439486)

---

---

分类：INCAR tag、Molecular dynamics
