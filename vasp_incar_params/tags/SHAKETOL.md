# SHAKETOL

> 来源：[VASP Wiki · SHAKETOL](https://vasp.at/wiki/SHAKETOL)

**说明**：specifies the tolerance for the SHAKE algorithm (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `SHAKETOL` |
| 类型 | [Real] |
| 默认值 | 10^{-5} |

## 官方文档

SHAKETOL specifies the tolerance for the SHAKE algorithm (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_options#-Dtbdyn)).

---

Constrained molecular dynamics ([MDALGO](https://vasp.at/wiki/MDALGO)=1 | 2  | 3  | 4  | 5) are performed using a [SHAKE algorithm](https://vasp.at/wiki/MDALGO#SHAKE).[[1]](https://vasp.at/wiki/#cite_note-Ryckaert77-1)

SHAKETOL specifies the tolerance for the SHAKE algorithm.
If the error for all geometric constraints does not decrease below this predefined tolerance within the allowed number of iterations ([SHAKEMAXITER](https://vasp.at/wiki/SHAKEMAXITER)), VASP terminates with an error message. This behavior can be changed by defining the soft convergence tolerance [SHAKETOLSOFT](https://vasp.at/wiki/SHAKETOLSOFT) > SHAKETOL, in which case the algorithm will not terminate if at least accuracy specified by [SHAKETOLSOFT](https://vasp.at/wiki/SHAKETOLSOFT) was reached.

### Related tags and articles

[SHAKETOLSOFT](https://vasp.at/wiki/SHAKETOLSOFT),
[SHAKEMAXITER](https://vasp.at/wiki/SHAKEMAXITER),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Constrained molecular dynamics](https://vasp.at/wiki/Constrained_molecular_dynamics)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SHAKETOL%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Ryckaert77_1-0) [J. P. Ryckaert, G. Ciccotti, and H. J. C. Berendsen, J. Comp. Phys. 23, 327 (1977).](http://dx.doi.org/10.1016/0021-9991(77)90098-5)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
