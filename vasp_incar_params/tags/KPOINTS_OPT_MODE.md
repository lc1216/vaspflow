# KPOINTS OPT MODE

> 来源：[VASP Wiki · KPOINTS OPT MODE](https://vasp.at/wiki/KPOINTS_OPT_MODE)

**说明**：Selects which diagonalization algorithm to use for the optional k-points driver

| 字段 | 值 |
| --- | --- |
| 标签 | `KPOINTS OPT MODE` |
| 类型 | 0 1 2 |
| 默认值 | 1 |

## 官方文档

Selects which diagonalization algorithm to use for the optional k-points driver

> **Mind**: Available as of VASP 6.5.0

---

Sometimes, the electronic Kohn-Sham orbitals are required on an alternative k-point mesh, for example via [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) or [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH).
In this case, the tag KPOINTS_OPT_MODE selects which diagonalization algorithm should be used to obtain these eigenvalues.

### Tag options


The diagonalization of the Hamiltonian at the alternative k-points is skipped entirely

`KPOINTS_OPT_MODE = 1`

Uses the [Blocked-Davidson algorithm](https://vasp.at/wiki/Blocked-Davidson_algorithm) (same as `ALGO = Normal`)

`KPOINTS_OPT_MODE = 2`

Performs an exact diagonalization (same as `ALGO = Exact`)

### Related tags and articles

- [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT)

- [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH)

- [ALGO](https://vasp.at/wiki/ALGO)

---

分类：Electron-phonon_interactions、Electronic minimization、INCAR tag
