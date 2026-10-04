# PLUGINS/MACHINE LEARNING

> 来源：[VASP Wiki · PLUGINS/MACHINE LEARNING](https://vasp.at/wiki/PLUGINS/MACHINE_LEARNING)

**说明**：calls the Python plugin for the machine learning interface for each ionic relaxation step

| 字段 | 值 |
| --- | --- |
| 标签 | `PLUGINS/MACHINE LEARNING` |
| 类型 | .True..False. |
| 默认值 | .False. |

## 官方文档

PLUGINS/MACHINE_LEARNING calls the Python plugin for the machine learning interface for each ionic relaxation step

> **Deprecated**: We do not recommend using this interface anymore. There is a mismatch in the units of ASE and VASP that makes this hard to use. Please use PLUGINS/FORCE_AND_STRESS in combination with `PLUGINS/ML_MODE = run`.

---

You can use this tag to replace VASP forces and the stress tensor to represent an external machine-learned interatomic potential.
This can be used if you want to combine an machine-learned interatomic potential with the different features of [IBRION](https://vasp.at/wiki/IBRION).
For example, you could compute the phonon frequencies of the interatomic potential and compare it to ab-initio data and be sure that the workflow is the same.

### Expected inputs

The `machine_learning` Python function is different from the other plugins because it does not provide any input from VASP.
Instead the plugin infrastructure handles the communication with VASP.
The only requirement of the plugin is that the function returns a class compatible with an [ASE Calculator](https://wiki.fysik.dtu.dk/ase/development/calculators.html).

```
def machine_learning():
    # code to setup calculator
    return calculator
```

VASP will take care to convert its internal data to be compatible with the Calculator.
We compute the forces and stress using the calculator on this data.
VASP packages the results on the Python side and sends them back to Fortran where they replace the usual force and stress values.

### Related tags and articles

[Plugins](https://vasp.at/wiki/Plugins),
[PLUGINS/FORCE_AND_STRESS](https://vasp.at/wiki/PLUGINS/FORCE_AND_STRESS),
[PLUGINS/LOCAL_POTENTIAL](https://vasp.at/wiki/PLUGINS/LOCAL_POTENTIAL),
[PLUGINS/ML_MODE](https://vasp.at/wiki/PLUGINS/ML_MODE),
[PLUGINS/STRUCTURE](https://vasp.at/wiki/PLUGINS/STRUCTURE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PLUGINS/MACHINE_LEARNING%22_incategory:%22Examples%22)

---

分类：INCAR tag
