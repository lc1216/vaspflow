# CHECKPOINT FD

> 来源：[VASP Wiki · CHECKPOINT FD](https://vasp.at/wiki/CHECKPOINT_FD)

**说明**：Enables a finite differences calculation to be restarted or split up into displacements.

| 字段 | 值 |
| --- | --- |
| 标签 | `CHECKPOINT FD` |
| 类型 | CONTINUE RESET NONE SINGLE |
| 默认值 | RESET |

## 官方文档

Enables a finite differences calculation to be restarted or split up into displacements.

---


> **Mind**: Available as of VASP 6.6.0

> **Important**: This feature requires HDF5 support.

> **Mind**: This is currently only available for `IBRION = 6`.

---

- [1 CHECKPOINT_FD = CONTINUE](https://vasp.at/wiki/#CHECKPOINT_FD_=_CONTINUE)

- [2 CHECKPOINT_FD = RESET (default)](https://vasp.at/wiki/#CHECKPOINT_FD_=_RESET_(default))

- [3 CHECKPOINT_FD = NONE](https://vasp.at/wiki/#CHECKPOINT_FD_=_NONE)

- [4 CHECKPOINT_FD = PREPARE](https://vasp.at/wiki/#CHECKPOINT_FD_=_PREPARE)

- [5 CHECKPOINT_FD = SINGLE](https://vasp.at/wiki/#CHECKPOINT_FD_=_SINGLE)

- [6 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

#### `CHECKPOINT_FD = CONTINUE`

The [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file is read (if it exists) and the calculation continues where it left off. If the [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file is missing, a [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) is created and the displacements are written to it. In both cases, the calculation will finish with the complete [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5). Repeating `CHECKPOINT_FD = CONTINUE` will perform a single SCF at the equilibrium structure and read the displacements from [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5).

This mode also detects if the calculation is a single VASP calculation or if it was split into separate pieces. If it has been split, all the calculations need to have finished, or an error will be produced.

#### `CHECKPOINT_FD = RESET` (default)

Overwrite the [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file and start from scratch. The rest is identical to `CHECKPOINT_FD = CONTINUE`.

#### `CHECKPOINT_FD = NONE`

No [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file is written. This is the behavior of the code before VASP 6.6.0.

#### `CHECKPOINT_FD = PREPARE`

The [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file is created (or overwritten) and filled with metadata. For each displacement, a [CONTCAR_disp-N](https://vasp.at/wiki/CONTCAR_disp-N) file is written containing the Nth displacement. The calculation stops after performing one [electronic minimization](https://vasp.at/wiki/Electronic_minimization) to obtain the SCF solution of the unperturbed structure.

To run the calculation for a specific displacement, create a directory `disp-N`, copy across the corresponding [CONTCAR_disp-N](https://vasp.at/wiki/CONTCAR_disp-N) file and rename it to [POSCAR](https://vasp.at/wiki/POSCAR). Then, run the calculation with `CHECKPOINT_FD = SINGLE`.

#### `CHECKPOINT_FD = SINGLE`

This mode is used to run the individual single-shot VASP calculations produced by `CHECKPOINT_FD = PREPARE`. This also produces a [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5) file in the corresponding directory that contains the displaced data.

### Related tags and articles

[Phonons from finite differences](https://vasp.at/wiki/Phonons_from_finite_differences), [Restarting finite differences calculations](https://vasp.at/wiki/Restarting_finite_differences_calculations), [IBRION](https://vasp.at/wiki/IBRION), [vaspcheckfd.h5](https://vasp.at/wiki/Vaspcheckfd.h5), [CONTCAR_disp-N](https://vasp.at/wiki/CONTCAR_disp-N)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22CHECKPOINT_FD%22_incategory:%22HowTo%22)

---

分类：INCAR tag、Phonons
