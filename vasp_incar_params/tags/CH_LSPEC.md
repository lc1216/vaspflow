# CH LSPEC

> 来源：[VASP Wiki · CH LSPEC](https://vasp.at/wiki/CH_LSPEC)

**说明**：This flag controls whether the dielecectric function using the supercell core-hole method is calculated or not.

| 字段 | 值 |
| --- | --- |
| 标签 | `CH LSPEC` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

This flag controls whether the dielecectric function using the supercell core-hole method is calculated or not.

---

How to calculate X-ray absorption spectra from the supercell core-hole method are is explained [here](https://vasp.at/wiki/Supercell_core-hole_calculations).

This tag should be used in combination with the following important tags for the core-hole approximation:

- [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL): To enable core-hole calculations in the final-state approximation with self-consistent field cycles (SCF) one has to set [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)=2. Core-hole calculations in the initial-state approximation ([ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)=1) are also available, but they are physically less relevant and should be only used if especially needed.

- [CLNT](https://vasp.at/wiki/CLNT): This tag selects the species holding the core hole. This number corresponds to the species defined in the [POSCAR](https://vasp.at/wiki/POSCAR) and [POTCAR](https://vasp.at/wiki/POTCAR) files.

- [CLN](https://vasp.at/wiki/CLN): Specifies the ${ n }$ quantum number of the excited electron.

- [CLL](https://vasp.at/wiki/CLL): Specifies the ${ l }$ quantum number of the excited electron.

- [CLZ](https://vasp.at/wiki/CLZ): Specifies how much of a faction of the chosen electron should be excited. Usually one always sets [CLZ](https://vasp.at/wiki/CLZ)=1.0, but in some cases values lesser than 1 can lead to better agreement with experiment. However, this should be handled with caution since the physics behind is very dubious.

And following tags to control the calculation of the dieletric function:

- [CH_SIGMA](https://vasp.at/wiki/CH_SIGMA): The broadening of the spectrum is by default of Gaussian form and the broadening width in eV is set by [CH_SIGMA](https://vasp.at/wiki/CH_SIGMA). We recommend using a very small broadening [CH_SIGMA](https://vasp.at/wiki/CH_SIGMA)${ \le }$0.001 in the calculations and to broaden the spectrum in post-processing. Also, the spectrum can be recalculated with different parameters without the need to redo the electronic self-consistent field cycle. For that one can use the converged [WAVECAR](https://vasp.at/wiki/WAVECAR) from the previous calculation and set [ALGO](https://vasp.at/wiki/ALGO)=*None* together with the new parameters for the spectrum "CH_*" in the [INCAR](https://vasp.at/wiki/INCAR) file.

- [CH_NEDOS](https://vasp.at/wiki/CH_NEDOS): Sets the number of grid points on the energy axis of the spectrum.

- [CH_AMPLIFICATION](https://vasp.at/wiki/CH_AMPLIFICATION): Scaling of the spectrum by the specified value. This tag is not important but can be useful sometimes if one needs to scale the spectrum a priori. Otherwise, it is recommended to scale the spectrum a posteriori.

> **Warning**: For XAS calculations it is strongly recommended to use the available GW PAW potentials for the POTCAR files, since many standard potentials don't have projectors with quantum numbers 2 or larger and the GW potentials are more exact for excited states than the standard potentials.

### Related tags and articles

[CH_SIGMA](https://vasp.at/wiki/CH_SIGMA), [CH_NEDOS](https://vasp.at/wiki/CH_NEDOS), [CH_AMPLIFICATION](https://vasp.at/wiki/CH_AMPLIFICATION), [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL), [CLNT](https://vasp.at/wiki/CLNT), [CLN](https://vasp.at/wiki/CLN), [CLL](https://vasp.at/wiki/CLL), [CLZ](https://vasp.at/wiki/CLZ), [ISMEAR](https://vasp.at/wiki/ISMEAR), [CH_AMPLIFICATION](https://vasp.at/wiki/CH_AMPLIFICATION)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CH_LSPEC%22_incategory:%22Examples%22)

---

---

分类：Dielectric properties、INCAR tag、Linear response、XAS
