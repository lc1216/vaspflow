# IBRION

> 来源：[VASP Wiki · IBRION](https://vasp.at/wiki/IBRION)

**说明**：determines how the crystal structure changes during the calculation: no update

| 字段 | 值 |
| --- | --- |
| 标签 | `IBRION` |
| 类型 | -1 0 1 2 3 5 6 7 8 11 12 40 44 |
| 默认值 | -1 for NSW =−1 or 0 = 0 else |
| 默认值条件 | for −1 or 0 → 0 |

## 官方文档

determines how the crystal structure changes during the calculation:

- no update


- [Molecular dynamics](https://vasp.at/wiki/#Molecular_dynamics)

- `IBRION = 0`

- [Structure optimization](https://vasp.at/wiki/#Structure_optimization)

- `IBRION = 1` RMM-DIIS

- `IBRION = 2` conjugate gradient

- `IBRION = 3` damped molecular dynamics

- [Computing phonon modes](https://vasp.at/wiki/#Computing_the_phonon_modes)

- `IBRION = 5` finite differences without symmetry (deprecated; use 6 instead)

- `IBRION = 6` finite differences with symmetry

- `IBRION = 7` perturbation theory without symmetry (deprecated; use 8 instead)

- `IBRION = 8` perturbation theory with symmetry

- [Analyzing transition states](https://vasp.at/wiki/#Analyzing_transition_states)

- `IBRION = 40` [intrinsic-reaction-coordinate calculations](https://vasp.at/wiki/IRC_calculations)

- `IBRION = 44` [improved dimer method](https://vasp.at/wiki/Improved_dimer_method)

- [User-supplied interactive changes](https://vasp.at/wiki/#Interactively_supplied_positions_and_lattice_vectors)

- `IBRION = 11` from standard input

- `IBRION = 12` from Python plugin

---

- [1 Molecular dynamics](https://vasp.at/wiki/#Molecular_dynamics)

- [2 Structure optimization](https://vasp.at/wiki/#Structure_optimization)

- [3 Computing the phonon modes](https://vasp.at/wiki/#Computing_the_phonon_modes)

- [4 Analyzing transition states](https://vasp.at/wiki/#Analyzing_transition_states)

- [5 Interactively supplied positions and lattice vectors](https://vasp.at/wiki/#Interactively_supplied_positions_and_lattice_vectors)

- [6 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

### Molecular dynamics

In [molecular-dynamics (MD) simulations](https://vasp.at/wiki/Category:Molecular_dynamics) the positions of the ions are updated using a classical equation of motion for the ions. There are several algorithms for the [time propagation in MD](https://vasp.at/wiki/Time-propagation_algorithms_in_molecular_dynamics) controlled by selecting [MDALGO](https://vasp.at/wiki/MDALGO) and the choice of the [thermostats](https://vasp.at/wiki/Thermostats). The MD run performs [NSW](https://vasp.at/wiki/NSW) timesteps of length [POTIM](https://vasp.at/wiki/POTIM).

Frequently, performing an [ab-initio calculations](https://vasp.at/wiki/Electronic_minimization) in every step of an MD simulation is too expensive so that [machine-learned force fields](https://vasp.at/wiki/Category:Machine-learned_force_fields) are needed.

> **Tip**: In order to limit the output of the MD simulation, control the verbosity by setting NWRITE=0,1, or reduce the frequency of output using ML_OUTBLOCK, NBLOCK, or KBLOCK.

### Structure optimization

VASP optimizes the structure based on the degrees of freedom selected with the [ISIF](https://vasp.at/wiki/ISIF) tag and (if used) the selective dynamics [POSCAR](https://vasp.at/wiki/POSCAR) file.
Generally, the larger the number of degrees of freedom, the harder it is to find the optimal solution.
To find the solution, VASP provides multiple algorithms:

- RMM-DIIS (`IBRION = 1`) reduces the forces by linear combination of previous positions. It is the method of choice for larger systems (>20 degrees of freedom) that are reasonably close to the ground-state structure.

- Conjugate gradient (`IBRION = 2`) finds the optimal step size along a search direction. It is a robust default choice but may need more iterations than RMM-DIIS.

- Damped molecular dynamics (`IBRION = 3`) runs a MD simulation with decreasing velocity of the ions. Use this for large systems far away from the minimum to get to a better starting point for the other algorithms.

Consult the [structure optimization](https://vasp.at/wiki/Structure_optimization) page for advise on how to choose the optimization algorithm.

### Computing the phonon modes

The second-order derivatives of the total energy ${ E }$ with respect to ionic positions ${ R_{\alpha i} }$ of ion ${ \alpha }$ in the direction ${ i }$, is computed using a first-order derivative of the [forces](https://vasp.at/wiki/Forces) ${ F_{\beta j} }$. Then, the dynamical matrix ${ D_{\alpha i \beta j} }$ is constructed, diagonalized, and the phonon modes and frequencies of the system are reported in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file and [vaspout.h5](https://vasp.at/wiki/Vaspout.h5). Also see [theory on phonons](https://vasp.at/wiki/Phonons:_Theory).

> **Tip**: It may be necessary to set `EDIFF <= 1E-6` because the default (`EDIFF = 1E-4`) often results in unacceptably large errors.

VASP implements two different methods to compute the phonon modes and can use symmetry to reduce the number of computed displacements:

- `IBRION = 5` [finite differences](https://vasp.at/wiki/Phonons_from_finite_differences) **without** symmetry

- `IBRION = 6` [finite differences](https://vasp.at/wiki/Phonons_from_finite_differences) **with** symmetry

- `IBRION = 7` [density-functional-perturbation theory](https://vasp.at/wiki/Phonons_from_density-functional-perturbation_theory) **without** symmetry

- `IBRION = 8` [density-functional-perturbation theory](https://vasp.at/wiki/Phonons_from_density-functional-perturbation_theory) **with** symmetry

It is strongly recommended to use symmetry (6 or 8), as this can reduce the computational effort by several orders of magnitude without sacrifying accuracy.
For finite differences, the elastic tensors and internal strain tensors are computed for `ISIF >= 3`.
Compute Born-effective charges, piezoelectric constants, and the ionic contribution to the dielectric tensor by specifying `LEPSILON = .TRUE.` ([linear response theory](https://vasp.at/wiki/Linear_response)) or `LCALCEPS = .TRUE.` (finite external field).

Also see [computing the phonon dispersion and DOS](https://vasp.at/wiki/Computing_the_phonon_dispersion_and_DOS).

### Analyzing transition states

To study the kinetics of chemical reactions, one may want to construct [transition states](https://vasp.at/wiki/Transition_states) or follow the reaction path.
For the analysis of transition states the following methods are available:

- Setting `IBRION = 40`, you can start from a transition state and monitor the energy along an intrinsic-reaction coordinate (IRC). The [IRC calculations](https://vasp.at/wiki/IRC_calculations) section describes this method.

- With the [improved dimer method](https://vasp.at/wiki/Improved_dimer_method) (`IBRION = 44`), you can search for a the transition state starting from an arbitrary structure in the investigated phase space.

- The [nudged elastic bands](https://vasp.at/wiki/Nudged_elastic_bands) method finds an approximate reaction path based on the initial and final structure, i.e., reactant and product.

### Interactively supplied positions and lattice vectors

Occasionally, you may want to run VASP for related structures where the overhead of restarting VASP is significant.
In these scenarios, VASP provides the following alternatives

- With `IBRION = 11`, you can provide new structures via the standard input, cf. the [INTERACTIVE](https://vasp.at/wiki/INTERACTIVE) tag. For `ISIF >= 3`, a complete [POSCAR](https://vasp.at/wiki/POSCAR) file is read, otherwise just the positions in fractional coordinates.

- If you [linked VASP with Python](https://vasp.at/wiki/Makefile.include#Plugins_(optional)), you can [write a Python plugin](https://vasp.at/wiki/Plugins) to modify the structure. Set `IBRION = 12` or `PLUGINS/STRUCTURE = T` to activate it.

### Related tags and articles

Related tags: [NSW](https://vasp.at/wiki/NSW),
[POTIM](https://vasp.at/wiki/POTIM),
[MDALGO](https://vasp.at/wiki/MDALGO),
[SMASS](https://vasp.at/wiki/SMASS),
[NFREE](https://vasp.at/wiki/NFREE),
[ISIF](https://vasp.at/wiki/ISIF),
[LEPSILON](https://vasp.at/wiki/LEPSILON),
[LCALCEPS](https://vasp.at/wiki/LCALCEPS)

Related files: [POSCAR](https://vasp.at/wiki/POSCAR), [CONTCAR](https://vasp.at/wiki/CONTCAR), [XDATCAR](https://vasp.at/wiki/XDATCAR), [vaspout.h5](https://vasp.at/wiki/Vaspout.h5)

Related topics and how-to pages:  [Time-propagation algorithms in molecular dynamics](https://vasp.at/wiki/Time-propagation_algorithms_in_molecular_dynamics),
[Structure optimization](https://vasp.at/wiki/Structure_optimization),
[Selective dynamics](https://vasp.at/wiki/POSCAR#Full_format_specification),
[Computing the phonon dispersion and DOS](https://vasp.at/wiki/Computing_the_phonon_dispersion_and_DOS),
[Transition states](https://vasp.at/wiki/Transition_states),
[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[Improved Dimer Method](https://vasp.at/wiki/Improved_Dimer_Method),
[Writing a Python plugin](https://vasp.at/wiki/Plugins)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IBRION%22_incategory:%22Examples%22)

---

分类：INCAR tag、Ionic minimization、Molecular dynamics、Phonons、Transition states
