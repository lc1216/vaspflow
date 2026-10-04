# PLUGINS/OCCUPANCIES

> 来源：[VASP Wiki · PLUGINS/OCCUPANCIES](https://vasp.at/wiki/PLUGINS/OCCUPANCIES)

**说明**：calls the Python plugin for the occupancies interface for each ionic relaxation step

| 字段 | 值 |
| --- | --- |
| 标签 | `PLUGINS/OCCUPANCIES` |
| 类型 | .True..False. |
| 默认值 | .False. |

## 官方文档

PLUGINS/OCCUPANCIES calls the Python plugin for the occupancies interface for each ionic relaxation step

---

The primary use-case of this tag to recompute the occupancies after performing modifications through other plugins such as [PLUGINS/LOCAL_POTENTIAL](https://vasp.at/wiki/PLUGINS/LOCAL_POTENTIAL). It also allows changing [NELECT](https://vasp.at/wiki/NELECT), [EFERMI](https://vasp.at/wiki/EFERMI), [NUPDOWN](https://vasp.at/wiki/NUPDOWN), [ISMEAR](https://vasp.at/wiki/ISMEAR), [SIGMA](https://vasp.at/wiki/SIGMA), [EMIN](https://vasp.at/wiki/EMIN) and [EMAX](https://vasp.at/wiki/EMAX) at the end of each SCF step, to be reflected in the next step.

### Expected inputs

The `occupancies` Python function expects the following inputs,

```
def occupancies(constants, additions):
    ...
```

where `constants` and `additions` and [Python dataclasses](https://docs.python.org/3/library/dataclasses.html).
The `constants` dataclass consists of the following inputs, listed here with their associated [datatypes](https://numpy.org/doc/stable/user/basics.types.html)

```
@dataclass(frozen=True)
class ConstantsOccupancies:
    NELECT: float
    EFERMI: float
    NUPDOWN: float
    ISMEAR: int
    SIGMA: float
    EMIN: float
    EMAX: float
```

The `additions` dataclass consists of the same quantities as the `constants` tag.

> **Mind**: Calling this interface implicitly triggers a recalculation of the occupancies

### Modifying quantities

Modify the quantities listed in additions by adding to them.

```
import numpy as np
def structure(constants, additions)
    additions.NELECT += 1
```

> **Warning**: You should not make modifications to quantities in `constants`. We implemented some safeguards to prevent accidental modifications. Intentional changes will lead to erratic behavior because we may change the VASP code assuming these quantities are constant.

### Related tags and articles

[Plugins](https://vasp.at/wiki/Plugins),
[PLUGINS/FORCE_AND_STRESS](https://vasp.at/wiki/PLUGINS/FORCE_AND_STRESS),
[PLUGINS/LOCAL_POTENTIAL](https://vasp.at/wiki/PLUGINS/LOCAL_POTENTIAL),
[PLUGINS/STRUCTURE](https://vasp.at/wiki/PLUGINS/STRUCTURE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PLUGINS/OCCUPANCIES%22_incategory:%22Examples%22)

---

分类：Electronic occupancy、INCAR tag
