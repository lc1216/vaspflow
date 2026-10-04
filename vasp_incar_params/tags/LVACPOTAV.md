# LVACPOTAV

> 来源：[VASP Wiki · LVACPOTAV](https://vasp.at/wiki/LVACPOTAV)

**说明**：Switch on determining the vacuum potential by averaging the local potential over a field-free region.

| 字段 | 值 |
| --- | --- |
| 标签 | `LVACPOTAV` |
| 类型 | .True..False. |
| 默认值 | .False. |

## 官方文档

Switch on determining the vacuum potential by averaging the local potential over a field-free region.

---

LVACPOTAV switches on the computation of the vacuum potential, i.e., the average of the local potential in the vacuum region.
It computes the average potential by searching regions that are field-free ([VACPOTFLAT](https://vasp.at/wiki/VACPOTFLAT)), and the 2D-averaged charge density is nearly zero. The averaging is done in the direction of [IDIPOL](https://vasp.at/wiki/IDIPOL) and is reported as the vacuum potential in the [OUTCAR](https://vasp.at/wiki/OUTCAR).

> **Tip**: As LVACPOTAV performs a post-processing step, you may use it together with ALGO = None by restarting a converged calculation.

The vacuum potential is one of the quantities needed to [compute the work function](https://vasp.at/wiki/Computing_the_work_function). It can be extracted from the [OUTCAR](https://vasp.at/wiki/OUTCAR) by the following bash command

```
 grep upper OUTCAR
```

Note that two vacuum potentials will be produced, one corresponding to the upper termination of the slab and one corresponding to the lower. Depending on the system, one might be more interesting than the other.

> **Tip**: For determining the work function, we suggest using LVACPOTAV along with the LVHAR tag such that only the sum of the Hartree and ionic potentials are used in the calculation of the vacuum potential. This choice is because the exchange-correlation potential might be noisy in the vacuum region but should, in principle, be zero.

> **Mind**: LVACPOTAV is available only for versions after 6.4.3.

Before VASP 6.4.3, the default algorithm reports the 2D-averaged potential four grid points from the the minimum 2D-averaged charge density in the direction of [IDIPOL](https://vasp.at/wiki/IDIPOL), i.e., no averaging is performed along the surface normal of the 2D-averaged potential.

- [1 Use in conjunction with the dipole correction](https://vasp.at/wiki/#Use_in_conjunction_with_the_dipole_correction)

- [2 Warnings](https://vasp.at/wiki/#Warnings)

- [2.1 Vacuum region is likely too small](https://vasp.at/wiki/#Vacuum_region_is_likely_too_small)

- [2.2 The minimum charge density in your cell may be too large](https://vasp.at/wiki/#The_minimum_charge_density_in_your_cell_may_be_too_large)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

#### Use in conjunction with the dipole correction

A typical use case for LVACPOTAV is together with the dipole correction (including tags [LDIPOL](https://vasp.at/wiki/LDIPOL) and [IDIPOL](https://vasp.at/wiki/IDIPOL)). Switching on the dipole correction is crucial for determining the vacuum potential; without it, there will be no field-free region for dipolar systems.

> **Mind**: Note that LVACPOTAV is currently implemented for IDIPOL between 1 and 3.

#### Warnings

In case LVACPOTAV is not able to generate an accurate work function, the following warnings may be found in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.

##### Vacuum region is likely too small

```
|     Did not find any points to average over, which means that no vacuum     |
|     field-free region was found. Please increase the size of  your cell     |
|     in the dimension of the dipole correction to obtain accurate            |
|     workfunction values.                                                    |
```

A possible solution to this problem is to increase the size of the vacuum dimension in your cell.

##### The minimum charge density in your cell may be too large

```
|     The minimum charge density times volume of the cell along the axis      |
|     of the dipole correction is larger 1E-1, which could mean that your     |
|     workfunction is not accurate as there is no field free region in        |
|     your cell. Please consider either increasing the size of your cell      |
|     along the dipole correction (vacuum dimension) or perhaps               |
|     increasing the precision of your calculation.                           |
```

Possible solutions include:

- Making sure you have a large enough vacuum dimension.

- Increasing the precision of your calculation by changing [EDIFF](https://vasp.at/wiki/EDIFF).

### Related tags and articles

[DIPOL](https://vasp.at/wiki/DIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[VACPOTFLAT](https://vasp.at/wiki/VACPOTFLAT),
[WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL),
[LVTOT](https://vasp.at/wiki/LVTOT),
[LVHAR](https://vasp.at/wiki/LVHAR)

[Computing the work function](https://vasp.at/wiki/Computing_the_work_function)

---

分类：Electrostatics、INCAR tag
