# HFALPHA

> 来源：[VASP Wiki · HFALPHA](https://vasp.at/wiki/HFALPHA)

**说明**：sets the decay constant used in the method of Massida, Posternak, and Baldereschi, which is activated by 0.

| 字段 | 值 |
| --- | --- |
| 标签 | `HFALPHA` |
| 类型 | [real] |
| 默认值 | 6/sqrt( ENMAX )/(2π) if HFRCUT is 0 |

## 官方文档

HFALPHA sets the decay constant used in the method of Massida, Posternak, and Baldereschi, which is activated by [HFRCUT](https://vasp.at/wiki/HFRCUT)=0.

---

HFALPHA sets the decay constant in the error-function-like charge distribution for the method of Massida, Posternak, and Baldereschi[[1]](https://vasp.at/wiki/#cite_note-massidda:prb:93-1). The error-function-like charge distribution is used to calculate the difference between the isolated probe charge and the periodically repeated probe charge in a homogenous background. The default for HFALPHA is 6/sqrt([ENMAX](https://vasp.at/wiki/ENMAX))/(2π) in atomic units. This usually yields robust and accurate results in the range of meV compared to the Ewald summation used for a regular k-mesh. This is the default approach used to implement the convergence corrections of the [Coulomb singularity](https://vasp.at/wiki/Coulomb_singularity) in Hartree-Fock calculations. This does not work correctly for bandstructure calculations using the [0-weight scheme](https://vasp.at/wiki/Si_HSE_bandstructure) or [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) because the correction is only applied for points in the regular grid. To overcome this problem we recommend using the Coulomb truncation methods using [HFRCUT](https://vasp.at/wiki/HFRCUT).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[HFRCUT](https://vasp.at/wiki/HFRCUT),
[LTHOMAS](https://vasp.at/wiki/LTHOMAS),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism),
[Coulomb singularity](https://vasp.at/wiki/Coulomb_singularity)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HFALPHA%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-massidda:prb:93_1-0) [S. Massidda, M. Posternak, and A. Baldereschi, Phys. Rev. B **48**, 5058 (1993).](https://doi.org/10.1103/PhysRevB.48.5058)

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
