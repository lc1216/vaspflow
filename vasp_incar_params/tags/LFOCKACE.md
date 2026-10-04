# LFOCKACE

> 来源：[VASP Wiki · LFOCKACE](https://vasp.at/wiki/LFOCKACE)

**说明**：determines whether the Adaptively Compressed Exchange Operator is used.

| 字段 | 值 |
| --- | --- |
| 标签 | `LFOCKACE` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .TRUE. Default: LFOCKACE = .TRUE. for VASP.6 = N/A for VASP.5.X and older |
| 默认值条件 | for VASP.6 → N/A |

## 官方文档

LFOCKACE determines whether the Adaptively Compressed Exchange Operator is used.[[1]](https://vasp.at/wiki/#cite_note-linlin:jctc:2016-1)

- N.B.:Available for CPU and GPU versions of VASP.6 when compiled with [-Dfock_dblbuf](https://vasp.at/wiki/Precompiler_flags).

---


For LFOCKACE=.FALSE. the conventional orbital representation is used.

Note: it is good scientific practice to cite the original publication (Ref. [[1]](https://vasp.at/wiki/#cite_note-linlin:jctc:2016-1)) if you use this feature. The feature is used by default, if the Davidson algorithm ([ALGO](https://vasp.at/wiki/ALGO) = Normal) is used; ACE is not used for [ALGO](https://vasp.at/wiki/ALGO) = Damped or [ALGO](https://vasp.at/wiki/ALGO) = All.

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[AEXX](https://vasp.at/wiki/AEXX),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LHFCALC%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-linlin:jctc:2016_1-0) [b](https://vasp.at/wiki/#cite_ref-linlin:jctc:2016_1-1) [L. Lin, J. Chem. Theory Comput. **12**, 2242-2249 (2016).](https://doi.org/10.1021/acs.jctc.6b00092)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
