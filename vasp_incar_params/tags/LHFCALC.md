# LHFCALC

> 来源：[VASP Wiki · LHFCALC](https://vasp.at/wiki/LHFCALC)

**说明**：specifies whether a Hartree-Fock/DFT hybrid functional type calculation is performed.

| 字段 | 值 |
| --- | --- |
| 标签 | `LHFCALC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LHFCALC specifies whether a Hartree-Fock/DFT hybrid functional type calculation is performed.

---

If one does not specifically request a particular hybrid functional (see [AEXX](https://vasp.at/wiki/AEXX), [ALDAX](https://vasp.at/wiki/ALDAX), [ALDAC](https://vasp.at/wiki/ALDAC), [AGGAX](https://vasp.at/wiki/AGGAX), [AGGAC](https://vasp.at/wiki/AGGAC), [AMGGAX](https://vasp.at/wiki/AMGGAX), [AMGGAC](https://vasp.at/wiki/AMGGAC), and the [list_of_hybrid_functionals](https://vasp.at/wiki/List_of_hybrid_functionals)) VASP will default to the [PBE0 hybrid functional](https://vasp.at/wiki/List_of_hybrid_functionals#PBE0).

> **Tip**: For the most reliable convergence, select a "direct optimization" algorithm for HF/DFT hybrid functonal type calculations, i.e., `ALGO = Damped` (`IALGO = 53`) or `ALGO = All` (`IALGO = 58`) in the INCAR file. You may also consider `ALGO = Normal` which in combination with `LFOCKACE = TRUE` (the default) can be a fast alternative. Do not use `ALGO = Fast` which is not properly supported (note: no warning is printed).

If the blocked-Davidson algorithm `ALGO = Normal` is used, in many cases the Pulay mixer will be unable to determine the proper ground-state. We hence recommend to select the blocked-Davidson algorithm only in combination with straight mixing or a Kerker-like mixing (see the [section on mixing](https://vasp.at/wiki/Density_mixing)). The following combination have been successfully applied for small and medium-sized systems

```
```

Decrease the parameter a until convergence is reached.

In most cases, however, it is recommended to use the "Damped" algorithm with a suitably chosen timestep. The following setup for the electronic optimization works reliably in most cases:

```
LHFCALC = .TRUE. ; ALGO = Damped ; TIME = 0.5
```

If convergence is not obtained, it is recommended to reduce the timestep [TIME](https://vasp.at/wiki/TIME).

> **Mind**: The stress tensor is not calculated by default for `LHFCALC = .TRUE.` (i.e., `ISIF = 0`) as it is expensive for hybrid functionals. It can be turned on by setting `ISIF = 2`.

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[LTHOMAS](https://vasp.at/wiki/LTHOMAS),
[LRHFCALC](https://vasp.at/wiki/LRHFCALC),
[LFOCKACE](https://vasp.at/wiki/LFOCKACE),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LHFCALC%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
