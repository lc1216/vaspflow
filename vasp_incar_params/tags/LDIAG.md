# LDIAG

> 来源：[VASP Wiki · LDIAG](https://vasp.at/wiki/LDIAG)

**说明**：Determines whether a subspace diagonalization is performed within the algorithm selected by or.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDIAG` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## INCAR 用法示例

```text
ALGO = VeryFast ; LDIAG = .FALSE.

 ALGO = Damped ; LDIAG = .FALSE.

Other combinations using {{TAG|LDIAG}} = <tt>.FALSE.</tt> are likely to yield undesirable results.
```

## 官方文档

Determines whether a subspace diagonalization is performed within the algorithm selected by [ALGO](https://vasp.at/wiki/ALGO) or [IALGO](https://vasp.at/wiki/IALGO).

---

For [ALGO](https://vasp.at/wiki/ALGO) = Normal, Fast, and VeryFast, VASP performs a diagonalization in the subspace spanned by all orbitals. This is often referred to as the [Rayleigh–Ritz method](https://en.wikipedia.org/wiki/Rayleigh%E2%80%93Ritz_method).
This step increases the convergence rate and thus is expedient in most cases.
Furthermore, the subspace diagonalization sorts the orbital/eigenvalues in ascending order.

For the direct optimization algorithms (for instance [ALGO](https://vasp.at/wiki/ALGO) = All or Damped),
a subspace diagonalization is usually not performed, but in order to improve the accuracy of the calculated forces,
after convergence has been reached one single diagonalization in the subspace spanned by all orbitals is performed.

Specifically, for [ALGO](https://vasp.at/wiki/ALGO) = VeryFast, LDIAG = .FALSE. changes from an exact Rayleigh–Ritz diagonalization to Loewdin perturbation theory.

Note, Loewdin perturbation theory strictly conserves the orbital order, *i.e.*, the *n*-th orbital will remain stored in the *n*-th storage slot and only small rotations into that orbital can occur.
For [ALGO](https://vasp.at/wiki/ALGO) = Damped and All, the final subspace diagonalization is simply skipped if LDIAG = .FALSE. is set.
Generally using LDIAG = .FALSE. is only advised, if one wants to maintain a certain orbital order, for instance, when reading the orbitals from an existing [WAVECAR](https://vasp.at/wiki/WAVECAR) file.

For the algorithms [ALGO](https://vasp.at/wiki/ALGO) = Normal or Fast, by construction it is not possible to switch off subspace diagonalization, as these algorithms require subspace diagonalizations during the iterative refinement of the orbitals.
Furthermore, algorithms that minimize the total energy ([ALGO](https://vasp.at/wiki/ALGO) = All) are often too "greedy" and tend to alternate the orbital order in the course of the SCF cycle and energy optimization.

In summary, the following combinations are potentially useful:

```
ALGO = VeryFast ; LDIAG = .FALSE.
```

```
ALGO = Damped ; LDIAG = .FALSE.
```

Other combinations using LDIAG = .FALSE. are likely to yield undesirable results.

> **Warning**: ALGO = VeryFast is not supported for hybrid functionals.

### Related tags and articles

[IALGO](https://vasp.at/wiki/IALGO),
[ALGO](https://vasp.at/wiki/ALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDIAG%22_incategory:%22Examples%22)

---

分类：Electronic minimization、INCAR tag
