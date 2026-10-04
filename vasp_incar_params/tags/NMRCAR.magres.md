# NMRCAR.magres

> 来源：[VASP Wiki · NMRCAR.magres](https://vasp.at/wiki/NMRCAR.magres)

**说明**：The file is writte when calculating the chemical shieldings or calculating the electric field gradient if (default). The file format followes the [https://www.ccpnc.ac.uk/docs/magres Magres format] in order to allow easy analysis using e.g. …

| 字段 | 值 |
| --- | --- |
| 标签 | `NMRCAR.magres` |
| 类型 | — |
| 默认值 | — |

## 官方文档

The NMRCAR.magres file is writte when [calculating the chemical shieldings](https://vasp.at/wiki/Calculating_the_chemical_shieldings) or [calculating the electric field gradient](https://vasp.at/wiki/Calculating_the_electric_field_gradient) if `LNMRCAR = T` (default). The file format followes the [Magres format](https://www.ccpnc.ac.uk/docs/magres) in order to allow easy analysis using e.g. [magresview](https://ccp-nc.github.io/magresview-2/) or the Python package [Soprano](https://ccp-nc.github.io/soprano/intro.html) [[1]](https://vasp.at/wiki/#cite_note-liborio:jcp:2018-1). Mind that, while the Magres format does not clearly state if the [macroscopic susceptibility](https://vasp.at/wiki/Category:NMR#Magnetic_susceptibility) should be included, here it is included in the chemical shielding.

> **Mind**: Available as of VASP 6.6.0

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG), [LEFG](https://vasp.at/wiki/LEFG), [LNMRCAR](https://vasp.at/wiki/LNMRCAR)

[Calculating the chemical shieldings](https://vasp.at/wiki/Calculating_the_chemical_shieldings), [Calculating the electric field gradient](https://vasp.at/wiki/Calculating_the_electric_field_gradient)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LNMRCAR%22_incategory:%22HowTo%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-liborio:jcp:2018_1-0) [L. Liborio, S. Sturniolo, and D. Jochym, *Computational prediction of muon stopping sites using ab initio random structure searching (AIRSS)*, J. Chem. Phys. **148**, 134114 (2018).](https://doi.org/10.1063/1.5024450)

---

分类：INCAR tag、NMR
