# LPARDH5

> 来源：[VASP Wiki · LPARDH5](https://vasp.at/wiki/LPARDH5)

**说明**：determines whether the partial charges are written to or.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPARDH5` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LPARDH5 determines whether the partial charges are written to [PARCHG](https://vasp.at/wiki/PARCHG) or [vaspout.h5](https://vasp.at/wiki/Vaspout.h5).

> **Mind**: Available as of VASP 6.5.0

---


If the output is redirected to [vaspout.h5](https://vasp.at/wiki/Vaspout.h5), [py4vasp](https://vasp.at/py4vasp/latest/index.html) can be used to analyze the partial charge density and to simulate STM pictures.

For example, the following Python code would create a dictionary with the partial charge output and plot an STM simulation.

```
  import py4vasp as pv
  calc = pv.Calculation.from_path(".")
  part_charge_dict = calc.partial_density.to_dict()
  calc.partial_density.to_stm()
```

The command below prints the table of contents of the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file.

```
 h5ls -r vaspout.h5
```

The section relevant to partial charges will look similar to this:

```
 /results/partial_charges Group
 /results/partial_charges/bands Dataset {1}
 /results/partial_charges/grid Dataset {3}
 /results/partial_charges/kpoints Dataset {1}
 /results/partial_charges/parchg Dataset {1, 1, 2, 480, 48, 48}
```

[LPARD](https://vasp.at/wiki/LPARD),
[LWAVEH5](https://vasp.at/wiki/LWAVEH5),
[LCHARGH5](https://vasp.at/wiki/LCHARGH5),
[IBAND](https://vasp.at/wiki/IBAND),
[EINT](https://vasp.at/wiki/EINT),
[NBMOD](https://vasp.at/wiki/NBMOD),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[PARCHG](https://vasp.at/wiki/PARCHG),
[band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPARDH5%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
