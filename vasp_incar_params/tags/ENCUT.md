# ENCUT

> 来源：[VASP Wiki · ENCUT](https://vasp.at/wiki/ENCUT)

**说明**：specifies the energy cutoff for the plane-wave basis set in eV.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENCUT` |
| 类型 | [real] |
| 默认值 | largest ENMAX in the POTCAR file |

## 官方文档

ENCUT specifies the energy cutoff for the plane-wave basis set in eV.

---

All plane waves with a kinetic energy smaller than ${ E_{\mathrm{cut}} }$ are included in the basis set, i.e.,

${  | \mathbf{G} + \mathbf{k} | < G_{\mathrm{cut}}  }$ with ${  E_{\mathrm{cut}} = \frac{\hbar^2}{2m} G^2_{\mathrm{cut}}  }$

With this energy cutoff, the number of plane waves included in the basis set depends on the **k**-point, leading to a superior behavior. For instance, for energy-volume calculations the total number of plane waves changes fairly smoothly according to the volume, while the criterion ${ | \mathbf{G} | < G_{\mathrm{cut}}  }$ (i.e. same number of plane waves for all **k**-points) would lead to a very rough energy-volume curve and, generally, to a slower energy convergence with respect to the basis set size.

The [POTCAR](https://vasp.at/wiki/POTCAR) files contain a default [ENMAX](https://vasp.at/wiki/ENMAX) (and [ENMIN](https://vasp.at/wiki/ENMIN)). Therefore, it is, in principle, not necessary to specify ENCUT in the [INCAR](https://vasp.at/wiki/INCAR) file.
For calculations with more than one species, the maximum cutoff [ENMAX](https://vasp.at/wiki/ENMAX) (or [ENMIN](https://vasp.at/wiki/ENMIN)) value is used for the calculation (see [PREC](https://vasp.at/wiki/PREC)).

> **Important**: • The convergence of the quantity of interest with respect to the energy cutoff ENCUT should always be checked. • We strongly recommend specifying the energy cutoff ENCUT always manually in the INCAR file to ensure the same accuracy between calculations. Otherwise, the default ENCUT may differ among the different calculations (e.g., for the calculation of the cohesive energy), with the consequence that the total energies, for instance, can not be compared.

### Related tags and articles

[ENMAX](https://vasp.at/wiki/ENMAX),
[ENMIN](https://vasp.at/wiki/ENMIN),
[ENINI](https://vasp.at/wiki/ENINI),
[ENAUG](https://vasp.at/wiki/ENAUG),
[PREC](https://vasp.at/wiki/PREC),
[NGX](https://vasp.at/wiki/NGX),
[NGY](https://vasp.at/wiki/NGY),
[NGZ](https://vasp.at/wiki/NGZ),
[NGXF](https://vasp.at/wiki/NGXF),
[NGYF](https://vasp.at/wiki/NGYF),
[NGZF](https://vasp.at/wiki/NGZF),
[POTCAR](https://vasp.at/wiki/POTCAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ENCUT%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
