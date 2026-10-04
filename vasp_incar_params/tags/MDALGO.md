# MDALGO

> 来源：[VASP Wiki · MDALGO](https://vasp.at/wiki/MDALGO)

**说明**：Specifies the thermostat and lattice dynamics for molecular-dynamics calculations (in case).

| 字段 | 值 |
| --- | --- |
| 标签 | `MDALGO` |
| 类型 | 0 1 2 3 4 5 11 21 13 |
| 默认值 | 0 |

## 官方文档

Specifies the [thermostat](https://vasp.at/wiki/Thermostat) and lattice dynamics for [molecular-dynamics calculations](https://vasp.at/wiki/Molecular-dynamics_calculations) (in case `IBRION = 0`).

---

The algorithm for the [thermostat](https://vasp.at/wiki/Thermostat) and lattice dynamics is a crucial choise for any [molecular-dynamics (MD) calculations](https://vasp.at/wiki/Molecular-dynamics_calculations) (`IBRION = 0`). In combination with the selected lattice degrees of freedom ([ISIF](https://vasp.at/wiki/ISIF)), MDALGO determines the [ensemble](https://vasp.at/wiki/Ensemble) that is sampled during the [MD run](https://vasp.at/wiki/Molecular-dynamics_calculations). The main output file is the [REPORT](https://vasp.at/wiki/REPORT) file.

MDALGO can be applied in the context of standard [molecular-dynamics calculations](https://vasp.at/wiki/Molecular-dynamics_calculations), [constrained molecular dynamics](https://vasp.at/wiki/Constrained_molecular_dynamics), [metadynamics calculations](https://vasp.at/wiki/Metadynamics_calculations), the [slow-growth approach](https://vasp.at/wiki/Slow-growth_approach), monitoring geometric parameters using the [ICONST](https://vasp.at/wiki/ICONST) file, [biased molecular dynamics](https://vasp.at/wiki/Biased_molecular_dynamics), and more.


- [1 Options](https://vasp.at/wiki/#Options)

- [1.1 MDALGO = 1: Andersen thermostat](https://vasp.at/wiki/#MDALGO_=_1:_Andersen_thermostat)

- [1.2 MDALGO = 2: Nosé-Hoover thermostat](https://vasp.at/wiki/#MDALGO_=_2:_Nosé-Hoover_thermostat)

- [1.3 MDALGO = 3: Langevin thermostat](https://vasp.at/wiki/#MDALGO_=_3:_Langevin_thermostat)

- [1.4 MDALGO = 4: Nosé-Hoover chain thermostat](https://vasp.at/wiki/#MDALGO_=_4:_Nosé-Hoover_chain_thermostat)

- [1.5 MDALGO = 5: Canonical sampling through velocity-rescaling (CSVR thermostat)](https://vasp.at/wiki/#MDALGO_=_5:_Canonical_sampling_through_velocity-rescaling_(CSVR_thermostat))

- [1.6 MDALGO = 13: Multiple Andersen thermostats](https://vasp.at/wiki/#MDALGO_=_13:_Multiple_Andersen_thermostats)

- [1.7 MDALGO = 0 (deprecated)](https://vasp.at/wiki/#MDALGO_=_0_(deprecated))

- [1.8 MDALGO = 11 (deprecated)](https://vasp.at/wiki/#MDALGO_=_11_(deprecated))

- [1.9 MDALGO = 21 (deprecated)](https://vasp.at/wiki/#MDALGO_=_21_(deprecated))

- [2 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [3 References](https://vasp.at/wiki/#References)

### Options

#### `MDALGO = 1`: Andersen thermostat

The [Andersen thermostat](https://vasp.at/wiki/Andersen_thermostat) can be used to sample an [NVT ensemble](https://vasp.at/wiki/NVT_ensemble) or [NVE ensemble](https://vasp.at/wiki/NVE_ensemble). It requires setting an appropriate value for [ANDERSEN_PROB](https://vasp.at/wiki/ANDERSEN_PROB). For an [NVE ensemble](https://vasp.at/wiki/NVE_ensemble), set `ANDERSEN_PROB = 0.0`. This is usually done after thermalization to a certain target temperature.

> **Tip**: Leave the value for TEBEG that was set in the thermalization. For `TEBEG < 0.1`, some part of the code assumes it is used for structure optimization and not an MD run.

#### `MDALGO = 2`: Nosé-Hoover thermostat

The [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat) is currently only available for the [NVT ensemble](https://vasp.at/wiki/NVT_ensemble). It requires setting an appropriate value for [SMASS](https://vasp.at/wiki/SMASS).

> **Tip**: The Nosé-Hoover thermostat is a special case of the Nosé-Hoover chain thermostat (`MDALGO = 4` with NHC_NCHAINS = 1 ). The control tags for `MDALGO = 4` may be more convenient to use than the older implementation (`MDALGO = 2`).

#### `MDALGO = 3`: Langevin thermostat

The [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat) is available for sampling the [NVT ensemble](https://vasp.at/wiki/NVT_ensemble), [NpT ensemble](https://vasp.at/wiki/NpT_ensemble) and [NpH ensemble](https://vasp.at/wiki/NpH_ensemble). The Langevin dynamics in the [NpT ensemble](https://vasp.at/wiki/NpT_ensemble) is calculated by the method of Parrinello and Rahman[[1]](https://vasp.at/wiki/#cite_note-parrinello:prl:1980-1)[[2]](https://vasp.at/wiki/#cite_note-parrinello:jap:1981-2) combined with a [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat).

- [NVT ensemble](https://vasp.at/wiki/NVT_ensemble): Set an appropriate value for the friction coefficients ([LANGEVIN_GAMMA](https://vasp.at/wiki/LANGEVIN_GAMMA)) for all species in the [POSCAR](https://vasp.at/wiki/POSCAR) file to enables the [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat). Fix the cell shape and volume with `ISIF <= 2`.

- [NpT ensemble](https://vasp.at/wiki/NpT_ensemble): To enable lattice dynamics set `ISIF = 3` and specify a separate set of friction coefficient for the lattice degrees-of-freedom ([LANGEVIN_GAMMA_L](https://vasp.at/wiki/LANGEVIN_GAMMA_L)) as well as a ficticious mass for the lattice degrees-of-freedom ([PMASS](https://vasp.at/wiki/PMASS)). At the moment, dynamics with *fixed volume+variable shape* (`ISIF = 4`) or *fixed shape+variable volume* (`ISIF = 7`) are not available. Optionally, one may define an external pressure ([PSTRESS](https://vasp.at/wiki/PSTRESS)). Like for the NVT ensemble, set an appropriate value for the friction coefficients ([LANGEVIN_GAMMA](https://vasp.at/wiki/LANGEVIN_GAMMA)) for all species in the [POSCAR](https://vasp.at/wiki/POSCAR) file to enables the [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat).

Also see [stochastic boundary conditions](https://vasp.at/wiki/Stochastic_boundary_conditions).

#### `MDALGO = 4`: Nosé-Hoover chain thermostat

The [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat) can be only used to sample an [NVT ensemble](https://vasp.at/wiki/NVT_ensemble) and requires selecting the number of thermostats in the chain via [NHC_NCHAINS](https://vasp.at/wiki/NHC_NCHAINS) as well as choosing an appropriate setting for the thermostat parameter [NHC_PERIOD](https://vasp.at/wiki/NHC_PERIOD).

#### `MDALGO = 5`: Canonical sampling through velocity-rescaling (CSVR thermostat)

> **Mind**: This option is available as of VASP 6.4.3.

The [CSVR thermostat](https://vasp.at/wiki/CSVR_thermostat) can be used to sample an [NVT ensemble](https://vasp.at/wiki/NVT_ensemble). It requires setting [CSVR_PERIOD](https://vasp.at/wiki/CSVR_PERIOD).

#### `MDALGO = 13`: Multiple Andersen thermostats

Up to three user-defined atomic subsystems may be coupled with independent [Andersen thermostats](https://vasp.at/wiki/Andersen_thermostat)[[3]](https://vasp.at/wiki/#cite_note-andersen:jcp:1980-3) (`MDALGO = 1`). The [POSCAR](https://vasp.at/wiki/POSCAR) file must be organized such that the positions of atoms of subsystem *i+1* are defined after those for the subsystem *i*, and the following tags must be set: [NSUBSYS](https://vasp.at/wiki/NSUBSYS), [TSUBSYS](https://vasp.at/wiki/TSUBSYS), and [PSUBSYS](https://vasp.at/wiki/PSUBSYS).

#### `MDALGO = 0` (deprecated)

Selects a [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat) which allows sampling the [NVT ensemble](https://vasp.at/wiki/NVT_ensemble) at temperature [TEBEG](https://vasp.at/wiki/TEBEG). The [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat) requires an appropriate setting for [SMASS](https://vasp.at/wiki/SMASS). To sample an [NVE ensemble](https://vasp.at/wiki/NVE_ensemble) set `SMASS = -3`.

> **Deprecated**: If possible, we recommend using one of the newer Nosé-Hoover thermostat implementations VASP provides (`MDALGO = 2 or 4`). While the results (ensemble averages) should be identical ,this variant comes with some drawbacks regarding post-processing: the atom coordinates in output files will always be wrapped back into the box if atoms cross the periodic boundaries. This makes it impossible to carry out certain analysis, e.g., computing the mean squared displacement (MSD).

#### `MDALGO = 11` (deprecated)

For VASP 5.x MDALGO = 11  selects the [Andersen thermostat](https://vasp.at/wiki/Andersen_thermostat). This is replaced by `MDALGO = 1`.

#### `MDALGO = 21` (deprecated)

For VASP 5.x it selects the [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat). This is replaced by `MDALGO = 2`.

### Related tags and articles

| thermostats | related INCAR tag |
| --- | --- |
| Langevin thermostat and dynamics | LANGEVIN_GAMMA, LANGEVIN_GAMMA_L, PMASS, PSTRESS |
| Andersen thermostat | ANDERSEN_PROB |
| Multiple Andersen thermostats | NSUBSYS, TSUBSYS, PSUBSYS |
| Nosé-Hoover thermostat | SMASS |
| Nosé-Hoover chain thermostat | NHC_NCHAINS, NHC_PERIOD, NHC_NRESPA, NHC_NS |
| CSVR thermostat | CSVR_PERIOD |

General MD-related tags: [IBRION](https://vasp.at/wiki/IBRION), [NSW](https://vasp.at/wiki/NSW), [POTIM](https://vasp.at/wiki/POTIM), [ISIF](https://vasp.at/wiki/ISIF), [RANDOM_SEED](https://vasp.at/wiki/RANDOM_SEED)

MD output: [REPORT](https://vasp.at/wiki/REPORT)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22MDALGO%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:prl:1980_1-0) [M. Parrinello and A. Rahman, Phys. Rev. Lett. **45**, 1196 (1980).](https://doi.org/10.1103/PhysRevLett.45.1196)

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:jap:1981_2-0) [M. Parrinello and A. Rahman, J. Appl. Phys. **52**, 7182 (1981).](https://doi.org/10.1063/1.328693)

- [↑](https://vasp.at/wiki/#cite_ref-andersen:jcp:1980_3-0) [H. C. Andersen, J. Chem. Phys. **72**, 2384 (1980).](https://doi.org/10.1063/1.439486)

---

分类：INCAR tag、Molecular dynamics
