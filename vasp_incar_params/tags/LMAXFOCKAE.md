# LMAXFOCKAE

> 来源：[VASP Wiki · LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE)

**说明**：Sets the maximum angular momentum quantum number $L$ up to which the all-electron charge density is restored on the plane-wave grid by shape restoration.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMAXFOCKAE` |
| 类型 | [integer] |
| 默认值 | -1 DFT, Hartree-Fock = 4 post-DFT methods |
| 默认值条件 | DFT, Hartree-Fock → 4 |

## 官方文档

Sets the maximum angular momentum quantum number ${ L }$ up to which the all-electron charge density is restored on the plane-wave grid by [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration).

---

[Shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration) adds radial functions with vanishing multipole moment to the PAW compensation charge, so that the *shape* of the all-electron density inside the augmentation spheres — and not only its moments — is reproduced on the plane-wave grid. The related tag [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK) controls the corresponding truncation for the ordinary compensation charge in Hartree-Fock-type routines.


- [1 Effective value](https://vasp.at/wiki/#Effective_value)

- [2 Recommendations](https://vasp.at/wiki/#Recommendations)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

### Effective value

The requested value is not always the one used. For each species the effective maximum is the smallest of [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK), ${ 2\,l_{\mathrm{max}} }$, and LMAXFOCKAE. Here, ${ l_{\mathrm{max}} }$ is the largest angular momentum quantum number among the projectors of that species' [POTCAR](https://vasp.at/wiki/POTCAR) dataset. Raising LMAXFOCKAE beyond this bound has no effect. Two consequences are worth keeping in mind:

- For a dataset with only *s* and *p* projectors, ${ 2\,l_{\mathrm{max}}=2 }$ and the effective maximum never exceeds 2, whatever is requested.

- For a dataset with *f* projectors, ${ 2\,l_{\mathrm{max}}=6 }$, so the default `LMAXFOCK = 4` becomes the binding constraint. Requesting `LMAXFOCKAE = 6` therefore requires raising [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK) as well; otherwise the effective maximum stays at 4.

The bound is applied per species, so in a cell with several species there is no single effective value for the whole calculation: each species is capped against its own dataset.

To check what VASP read from the [INCAR](https://vasp.at/wiki/INCAR) file, look in the *Exchange correlation treatment* block near the top of the [OUTCAR](https://vasp.at/wiki/OUTCAR) file:

|

```
grep -e LMAXFOCKAE -e NMAXFOCKAE OUTCAR
```

 |
| --- |

```
LMAXFOCKAE=   4    L truncation for all-electron charge restoration on plane wave grid
NMAXFOCKAE=   1    number of basis functions for all-electron charge restoration
```

The two lines do not mean the same thing. The echoed [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE) is the value in use, because out-of-range input is clamped while the [INCAR](https://vasp.at/wiki/INCAR) file is read: a request of 5 appears here as 2. The echoed LMAXFOCKAE, by contrast, is the requested value, reported before the per-species cap is applied, so it can be larger than the value actually used. The capped value itself is never written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.

What *is* reported per species is the augmentation setup, further down the same file under *Radii for the augmentation spheres in the non-local exchange*. For a cell with two species:

|

```
grep -e 'augmentation radius' -e 'error exchange integrals' OUTCAR
```

 |
| --- |

```
for species   1 augmentation radius   1.277 (default was   1.277)
error exchange integrals (PW-AE in eV) (mean, max) 0.437 2.117 density error[0,qmax] 0.0233
for species   2 augmentation radius   1.062 (default was   1.062)
error exchange integrals (PW-AE in eV) (mean, max) 0.529 4.955 density error[0,qmax] 0.0275
```

The *error exchange integrals* line is written only while shape restoration is active, one line per species, and gives the mean and maximum difference between the plane-wave and the all-electron exchange integrals for that species together with the corresponding density error. Its presence for every species is therefore the practical confirmation that shape restoration was set up throughout, and the numbers show how well it succeeded for each dataset. When `LMAXFOCKAE = -1` is set, the line is absent.

### Recommendations

Choose LMAXFOCKAE according to the elements in the calculation:

- ***s* and *p* elements**: `LMAXFOCKAE = 2`

- ***d* elements**: `LMAXFOCKAE = 4`, since a *d* electron creates charge densities with ${ L }$ up to 4

- ***f* elements**: `LMAXFOCKAE = 6` may be required; test for each case, and raise [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK) accordingly, as described in § Effective value

Setting `LMAXFOCKAE = 4` or larger forces an accurate treatment of the charge augmentation on the plane-wave grid. This can be selected in Hartree-Fock-type calculations as well, but it introduces additional noise. To suppress that noise in the correlation energies, set `LMAXFOCKAE = -1`.

For DFT calculations the exact one-center terms are implemented, so shape restoration is not required and does not change the results. For post-DFT calculations the one-center terms are presently not implemented, and Refs. [[1]](https://vasp.at/wiki/#cite_note-shishkin:prb:2006-1) and [[2]](https://vasp.at/wiki/#cite_note-unzog:prb:2022-2) report a substantial gain in accuracy from shape restoration there.

> **Mind**: LMAXFOCKAE and NMAXFOCKAE are strongly coupled, and absolute correlation energies depend on both. Use consistent settings for both tags whenever energy differences are compared, and check both echoed values in the OUTCAR file.

### Related tags and articles

[NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE), [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK), [QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE), [LFOCKAEDFT](https://vasp.at/wiki/LFOCKAEDFT), [LFOCKSTD](https://vasp.at/wiki/LFOCKSTD), [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LMAXFOCKAE%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-shishkin:prb:2006_1-0) [M. Shishkin and G. Kresse, Phys. Rev. B **74**, 035101 (2006).](https://doi.org/10.1103/PhysRevB.74.035101)

- [↑](https://vasp.at/wiki/#cite_ref-unzog:prb:2022_2-0) [M. Unzog, A. Tal, G. Kresse, *X-ray absorption using the projector augmented-wave method and the Bethe-Salpeter equation*, Phys. Rev. B **106**, 155133 (2022).](http://doi.org/10.1103/PhysRevB.106.155133)

---

分类：ACFDT、Exchange-correlation functionals、GW、Hybrid functionals、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
