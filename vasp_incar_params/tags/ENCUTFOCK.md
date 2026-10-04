# ENCUTFOCK

> 来源：[VASP Wiki · ENCUTFOCK](https://vasp.at/wiki/ENCUTFOCK)

**说明**：The tag sets the energy cutoff that determines the FFT grids used by the Hartree-Fock routines.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENCUTFOCK` |
| 类型 | [real] |
| 默认值 | none |

## 官方文档

The ENCUTFOCK tag sets the energy cutoff that determines the FFT grids used by the Hartree-Fock routines.

---

The flag ENCUTFOCK is no longer supported in VASP.5.2.4 and newer versions.
Please use [PRECFOCK](https://vasp.at/wiki/PRECFOCK) instead.

This implies that the smallest possible FFT grid, which just encloses the cutoff sphere
corresponding to the plane wave cutoff, is used.
This accelerates the calculations by roughly a factor two to three,
but causes slight changes in the total energies and  some noise in the calculated forces.
The FFT grid used internally in the exact exchange (Hartree-Fock) routines
is written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. Simply search for lines starting with

```
FFT grid for exact exchange (Hartree Fock)
```

In many cases, a sensible approach is to determine the electronic and ionic groundstate
using ENCUTFOCK=0, and to make one final total energy calculation
without the flag ENCUTFOCK.

### Related tags and articles

[PRECFOCK](https://vasp.at/wiki/PRECFOCK),
[PREC](https://vasp.at/wiki/PREC),
[ENCUT](https://vasp.at/wiki/ENCUT),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ENCUTFOCK%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
