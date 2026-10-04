# NELMDL

> 来源：[VASP Wiki · NELMDL](https://vasp.at/wiki/NELMDL)

**说明**：specifies the number of non-self-consistent steps at the beginning.

| 字段 | 值 |
| --- | --- |
| 标签 | `NELMDL` |
| 类型 | [integer] |
| 默认值 | -12 if ISTART =0, INIWAV =1, and IALGO =48 or IALGO =50 = 0 if WAVECAR is present = -5 else |
| 默认值条件 | if 0, 1, and 48 or 50 → 0；if is present → -5 |

## 官方文档

NELMDL specifies the number of non-self-consistent steps at the beginning.

---

If the orbitals are initialized using a random number generator (the default in VASP),  the initial orbitals are usually unreasonable and the iterative matrix diagonalization will require 5-10 steps to obtain reasonable orbitals. The charge density corresponding to the initial orbitals is also, at best, erratic. It is hence advisable to perform a few electronic steps while keeping the initial Hamiltonian fixed. This initial Hamiltonian is usually determined from a superposition of atomic charge densities (see [ICHARG](https://vasp.at/wiki/ICHARG)).

Such a 'delay' is absolutely necessary if the SCF-convergence is slow and problematic (e.g. for surfaces or metallic clusters, low dimensional system). Without a delay, VASP will most likely not converge, or at least the convergence speed is slowed significantly.

NELMDL might be set to a positive or negative value. A negative value means that the delay is only performed in the first ionic step (usually the recommended option). A positive number means that a delay is employed after each ionic movement. This can improve the convergence speed in VASP.6 (see below) but is not recommended in VASP.5.

For calculations using a direct minimization of the Hamiltonian ([ALGO](https://vasp.at/wiki/ALGO)=ALL  or [ALGO](https://vasp.at/wiki/ALGO)=DAMPED), the Davidson algorithm is used during the delay phase and the Hamiltonian is kept fixed during these steps.

Special considerations for VASP.6:


- For HF-type calculations, if NELMDL is larger or equal to 3, VASP will perform  NELMDL non-selfconsistent steps using the Davidson algorithm, and a local Hamiltonian is calculated using the semi-local DFT functional corresponding to the chosen hybrid functional (i.e. PBE for HSE and PBE0). This is expedient if the ions move by a large distance between the ionic steps. Setting  NELMDL =3 can thus improve the stability and performance during relaxations using HF-type Hamiltonians. Try to use [ALGO](https://vasp.at/wiki/ALGO)=All and NELMDL=3 if you encounter convergence issues during relaxations using HF-type Hamiltonians.

### Related tags and articles

[NELM](https://vasp.at/wiki/NELM),
[NELMIN](https://vasp.at/wiki/NELMIN),
[IALGO](https://vasp.at/wiki/IALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NELMDL%22_incategory:%22Examples%22)

---

---

分类：Electronic minimization、INCAR tag
