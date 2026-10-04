# NMAXFOCKAE

> 来源：[VASP Wiki · NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE)

**说明**：Sets the number of shape-restoring functions used for each angular momentum quantum number $L$ in shape restoration.

| 字段 | 值 |
| --- | --- |
| 标签 | `NMAXFOCKAE` |
| 类型 | 12 |
| 默认值 | 1 |

## 官方文档

Sets the number of shape-restoring functions used for each angular momentum quantum number ${ L }$ in [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration).

---

In [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration), radial functions with vanishing multipole moment are added to the PAW compensation charge for each angular momentum quantum number ${ L }$. [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE) sets the maximum ${ L }$; NMAXFOCKAE sets how many functions are used per ${ L }$, and thereby the wave vectors at which the all-electron density is matched:


- `NMAXFOCKAE = 2`: two functions per ${ L }$, matched at [QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE) and twice [QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE) (default 5 and 10 Å-1, corresponding to approximately 95 eV and 380 eV).

The wave vectors [QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE) are the points at which the density is fitted, not a guarantee of the accuracy reached at a given cutoff.

NMAXFOCKAE only accepts the values 1 and 2. Values outside that range are corrected to the nearest allowed one, so a larger number does not give a finer expansion.

> **Mind**: Whenever `LMAXFOCKAE = -1` is set — the default for DFT and Hartree-Fock — shape restoration is inactive and NMAXFOCKAE has no effect. Shape restoration applies only to the Fock exchange and to many-body perturbation theory, i.e., GW, RPA and MP2.

> **Important**: The total energies of calculations that differ in NMAXFOCKAE and/or LMAXFOCKAE cannot be compared.

### Recommendations

`NMAXFOCKAE = 1`, the default, is sufficient in most cases and balances accuracy against computational cost. Refs. [[1]](https://vasp.at/wiki/#cite_note-shishkin:prb:2006-1) and [[2]](https://vasp.at/wiki/#cite_note-unzog:prb:2022-2) report accurate energy differences and quasiparticle energies at this setting.

`NMAXFOCKAE = 2` is reported to give very accurate results for post-DFT methods, including for the 3*d* elements where the one-center error is largest[[2]](https://vasp.at/wiki/#cite_note-unzog:prb:2022-2). It is not free: the noise and the egg-box effects grow with NMAXFOCKAE, and two shape-restoring functions per ${ L }$ need a fine FFT grid. Set [NGX](https://vasp.at/wiki/NGX), [NGY](https://vasp.at/wiki/NGY) and [NGZ](https://vasp.at/wiki/NGZ) explicitly when using it. VASP issues an alert to that effect whenever two functions are requested. We recommend using it only after tests that establish the higher accuracy is needed for your application.

Two specific expectations from the literature:

- For [GW calculations](https://vasp.at/wiki/GW_approximation_of_Hedin%27s_equations), going from `NMAXFOCKAE = 1` to `NMAXFOCKAE = 2` may shift quasiparticle energies by 100 to 200 meV for 3*d* and late 4*d* and 5*d* elements[[2]](https://vasp.at/wiki/#cite_note-unzog:prb:2022-2).

- For [RPA](https://vasp.at/wiki/ACFDT/RPA_calculations) and [MP2](https://vasp.at/wiki/MP2) total energies, the two settings usually differ little in energy *differences*, even though the absolute correlation energies change[[2]](https://vasp.at/wiki/#cite_note-unzog:prb:2022-2).

The two tags are coupled: see [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE) for the consistency requirement that applies when energy differences are compared, and for how to read both values back from the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.

### Related tags and articles

[LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE), [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK), [QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE), [LFOCKAEDFT](https://vasp.at/wiki/LFOCKAEDFT), [LFOCKSTD](https://vasp.at/wiki/LFOCKSTD), [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22NMAXFOCKAE%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-shishkin:prb:2006_1-0) [M. Shishkin and G. Kresse, Phys. Rev. B **74**, 035101 (2006).](https://doi.org/10.1103/PhysRevB.74.035101)

- ↑ [a](https://vasp.at/wiki/#cite_ref-unzog:prb:2022_2-0) [b](https://vasp.at/wiki/#cite_ref-unzog:prb:2022_2-1) [c](https://vasp.at/wiki/#cite_ref-unzog:prb:2022_2-2) [d](https://vasp.at/wiki/#cite_ref-unzog:prb:2022_2-3) [M. Unzog, A. Tal, G. Kresse, *X-ray absorption using the projector augmented-wave method and the Bethe-Salpeter equation*, Phys. Rev. B **106**, 155133 (2022).](http://doi.org/10.1103/PhysRevB.106.155133)

---

分类：ACFDT、Exchange-correlation functionals、GW、Hybrid functionals、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
