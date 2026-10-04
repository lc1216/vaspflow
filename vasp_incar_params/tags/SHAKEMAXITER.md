# SHAKEMAXITER

> 来源：[VASP Wiki · SHAKEMAXITER](https://vasp.at/wiki/SHAKEMAXITER)

**说明**：specifies the maximum number of iterations in the SHAKE algorithm (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `SHAKEMAXITER` |
| 类型 | [Integer] |
| 默认值 | 1000 |

## 官方文档

SHAKEMAXITER specifies the maximum number of iterations in the SHAKE algorithm (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_options#-Dtbdyn)).

---

Constrained molecular dynamics ([MDALGO](https://vasp.at/wiki/MDALGO)=1 | 2) are performed using a [SHAKE algorithm](https://vasp.at/wiki/MDALGO#SHAKE).[[1]](https://vasp.at/wiki/#cite_note-Ryckaert77-1)

If the error for all geometric constraints does not decrease below a predefined tolerance ([SHAKETOL](https://vasp.at/wiki/SHAKETOL)) within the allowed number of iterations, VASP terminates with an error message.
The aforementioned maximum number of iterations is set by means of the SHAKEMAXITER tag.

### Related tags and articles

[SHAKETOL](https://vasp.at/wiki/SHAKETOL),
[SHAKETOLSOFT](https://vasp.at/wiki/SHAKETOLSOFT),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Constrained molecular dynamics](https://vasp.at/wiki/Constrained_molecular_dynamics)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SHAKEMAXITER%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Ryckaert77_1-0) [J. P. Ryckaert, G. Ciccotti, and H. J. C. Berendsen, J. Comp. Phys. 23, 327 (1977).](http://dx.doi.org/10.1016/0021-9991(77)90098-5)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
