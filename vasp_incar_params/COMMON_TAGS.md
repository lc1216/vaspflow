# VASP INCAR 常用标签清单

全量标签见 [`INCAR_TAGS.md`](INCAR_TAGS.md)（613 个）。这个文件只挑**实际会被用到**的那些：

- **核心标签（72 个）**：在官方教程/操作类页面里被引用 **≥ 4** 次，日常计算基本只需要这些。
- **扩展标签（303 个）**：被引用 **1–3** 次，按需查。
- 其余 **238 个** 是专用方法的细节开关（`ML_*`、`ELPH_*`、`SELFEN_*` 等），留在全量表里备用。

统计口径：爬取 [`Category:Tutorials`](https://vasp.at/wiki/Category%3ATutorials)、[`Category:Howto`](https://vasp.at/wiki/Category%3AHowto)、[`Category:Calculation setup`](https://vasp.at/wiki/Category%3ACalculation_setup) 共 **114** 个页面，统计每个标签被 `{{TAG|...}}` 引用的次数。
引用次数只代表"官方文档里被提到的频繁程度"，不代表对某个具体计算的必要性。

## 核心标签（72 个，引用 ≥ 4 次）

| 标签 | 教程引用 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| [`ENCUT`](https://vasp.at/wiki/ENCUT) | 23 | [real] | largest ENMAX in the POTCAR file | specifies the energy cutoff for the plane-wave basis set in eV. |
| [`IBRION`](https://vasp.at/wiki/IBRION) | 23 | -1 0 1 2 3 5 6 7 8 11 12 40 44 | -1 for NSW =−1 or 0 = 0 else | determines how the crystal structure changes during the calculation: no update |
| [`ALGO`](https://vasp.at/wiki/ALGO) | 20 | [string] | Normal | Selects the electronic-minimization algorithm and/or the many-body method: Electronic minimization (ground state) |
| [`NBANDS`](https://vasp.at/wiki/NBANDS) | 18 | [integer] | \max \left( \frac{1}{2}\operatorname{nint} \left(N_{\mathrm{elect}}... | specifies the total number of KS or QP orbitals in the calculation. |
| [`PREC`](https://vasp.at/wiki/PREC) | 17 | Normal Single SingleN Accurate Low Medium High | Medium for VASP.4.X = Normal since VASP.5.X | specifies the "precision" mode. |
| [`ISIF`](https://vasp.at/wiki/ISIF) | 15 | 0 1 2 3 4 5 6 7 8 | 0 for IBRION = 0 (molecular dynamics) or LHFCALC = .TRUE. (hybrid f... | Determines if the stress tensor is calculated and which ionic degrees of freedom are varied. |
| [`MDALGO`](https://vasp.at/wiki/MDALGO) | 15 | 0 1 2 3 4 5 11 21 13 | 0 | Specifies the thermostat and lattice dynamics for molecular-dynamics calculations (in case). |
| [`NSW`](https://vasp.at/wiki/NSW) | 15 | [integer] | 0 | sets the maximum number of ionic steps. |
| [`ISMEAR`](https://vasp.at/wiki/ISMEAR) | 13 | -15 -14 -5 -4 -3 -2 -1 0 [integer]>0 | 1 | determines how the partial occupancies f_{nk} are set for each orbital. determines the width of the smearing in eV. |
| [`IVDW`](https://vasp.at/wiki/IVDW) | 12 | [integer] | 0 (no correction) | specifies a vdW dispersion term of the atom-pairwise or many-body type. |
| [`POTIM`](https://vasp.at/wiki/POTIM) | 12 | [real] | none, must be set if IBRION = 0 (MD) = 0.5 if IBRION = 1, 2, and 3 ... | sets the time step in molecular dynamics or the step width in ionic relaxations. |
| [`EDIFF`](https://vasp.at/wiki/EDIFF) | 11 | [real] | 10^{-4} | specifies the global break condition for the electronic SC-loop. is specified in units of eV. |
| [`ICHARG`](https://vasp.at/wiki/ICHARG) | 11 | 0 1 2 4 5 | 2 if ISTART =0 = 0 else | determines how VASP constructs the initial charge density. |
| [`NELM`](https://vasp.at/wiki/NELM) | 10 | [integer] | 60 | sets the maximum number of electronic SC (self-consistency) steps. |
| [`SIGMA`](https://vasp.at/wiki/SIGMA) | 10 | [real] | 0.2 | specifies the width of the smearing in eV. |
| [`ISTART`](https://vasp.at/wiki/ISTART) | 9 | 0 1 2 3 | 1 if a WAVECAR file exists = 0 else | determines whether or not to read the file. |
| [`GGA`](https://vasp.at/wiki/GGA) | 8 | [string] | The functional specified by LEXCH in the POTCAR if METAGGA and XC a... | Selects a LDA or GGA exchange-correlation functional. |
| [`ISYM`](https://vasp.at/wiki/ISYM) | 8 | -1 0 1 2 3 | 1 if VASP runs with USPPs = 3 if LHFCALC =.TRUE. = 2 else | determines the way VASP treats symmetry. |
| [`NGXF`](https://vasp.at/wiki/NGXF) | 8 | [integer] | set in accordance with PREC , NGX , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the first lattice vector. |
| [`NGYF`](https://vasp.at/wiki/NGYF) | 8 | [integer] | set in accordance with PREC , NGY , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the second lattice vector. |
| [`NGZF`](https://vasp.at/wiki/NGZF) | 8 | [integer] | set in accordance with PREC , NGZ , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the first lattice vector. |
| [`LCALCEPS`](https://vasp.at/wiki/LCALCEPS) | 7 | .TRUE..FALSE. | .FALSE. | for .TRUE. the macroscopic ion-clamped static dielectric tensor, Born effective charge tensors, and the ion-clamped piezoelectric tensor of the system are de... |
| [`NELECT`](https://vasp.at/wiki/NELECT) | 7 | [real] | number of valence electrons | sets the number of electrons. |
| [`OMEGAMAX`](https://vasp.at/wiki/OMEGAMAX) | 7 | [real] | outermost node in dielectric function \epsilon(\omega) /1.3 | specifies the maximum frequency for the dense part of the frequency grid for GW calculations (old GW code, does not apply to GWR). For CRPA calculations, is ... |
| [`SMASS`](https://vasp.at/wiki/SMASS) | 7 | -3 -2 -1 [real] ≥ 0 | -3 | controls the velocities during an ab-initio molecular-dynamics run. |
| [`VDW RADIUS`](https://vasp.at/wiki/VDW_RADIUS) | 7 | [real] | 50 if IVDW =1, 2, 3, 4, or 21 = 50.20 if IVDW =11, 12, or 15 = 31.7... | (in Å) sets the two-body interaction cutoff in van der Waals methods. |
| [`VDW S6`](https://vasp.at/wiki/VDW_S6) | 7 | [real] | — | sets a parameter in the damping function of van der Waals methods. |
| [`VDW SR`](https://vasp.at/wiki/VDW_SR) | 7 | [real] | — | sets a parameter in the damping function of van der Waals methods. |
| [`ADDGRID`](https://vasp.at/wiki/ADDGRID) | 6 | .TRUE..FALSE. | .FALSE. | determines whether an additional support grid is used for the evaluation of the augmentation charges. |
| [`AEXX`](https://vasp.at/wiki/AEXX) | 6 | [real] | 0.25 if LHFCALC =.TRUE. .AND. LRHFCALC =.FALSE. = 1 if LRHFCALC =.T... | specifies the fraction of exact exchange in a Hartree-Fock-type/hybrid-functional calculation. |
| [`ANDERSEN PROB`](https://vasp.at/wiki/ANDERSEN_PROB) | 6 | 0≤[real]≤1 | 0 | sets the collision probability for the Anderson thermostat (in case VASP was compiled with -Dtbdyn). |
| [`KPAR`](https://vasp.at/wiki/KPAR) | 6 | [integer] | 1 | determines the number of k-points that are to be treated in parallel (available as of VASP.5.3.2). Also, is used as parallelization tag for Laplace transform... |
| [`LADDER`](https://vasp.at/wiki/LADDER) | 6 | [logical] | .NOT. LRPA | Controls whether the ladder diagrams are included in the calculation. Note that the default for and therefore LADDER is somewhat convoluted; so better to alw... |
| [`LEPSILON`](https://vasp.at/wiki/LEPSILON) | 6 | .TRUE..FALSE. | .FALSE. | .TRUE. determines the static dielectric matrix, ion-clamped piezoelectric tensor, and the Born effective charges using density functional perturbation theory. |
| [`LHARTREE`](https://vasp.at/wiki/LHARTREE) | 6 | [logical] | .TRUE. | Controls whether the bubble diagrams are included in the calculation. |
| [`LHFCALC`](https://vasp.at/wiki/LHFCALC) | 6 | .TRUE..FALSE. | .FALSE. | specifies whether a Hartree-Fock/DFT hybrid functional type calculation is performed. |
| [`LMODELHF`](https://vasp.at/wiki/LMODELHF) | 6 | .TRUE..FALSE. | .FALSE. | selects dielectric-dependent range-separated hybrid functionals with and for the exact Hartree-Fock exchange at long- and short-range, respectively. |
| [`LOPTICS`](https://vasp.at/wiki/LOPTICS) | 6 | .TRUE..FALSE. | .FALSE. | .TRUE. calculates the frequency dependent dielectric matrix after the electronic ground state has been determined. |
| [`LORBIT`](https://vasp.at/wiki/LORBIT) | 6 | 0 1 2 5 10 11 12 | 0 | Selects a projection method onto local quantum numbers ($lm$) and writes / file. |
| [`LWAVE`](https://vasp.at/wiki/LWAVE) | 6 | [logical] | .TRUE. | Determines whether the wavefunctions are written at the end of a run. |
| [`METAGGA`](https://vasp.at/wiki/METAGGA) | 6 | [string] | The functional specified by LEXCH in the POTCAR if GGA and XC are a... | Selects a meta-GGA exchange-correlation functional. |
| [`ML MODE`](https://vasp.at/wiki/ML_MODE) | 6 | train select refit refitbayesian run delta none | none | String-based tag selecting operation mode for machine learning force fields. |
| [`NBANDSO`](https://vasp.at/wiki/NBANDSO) | 6 | [integer] | number of occupied orbitals | determines how many occupied orbitals are included in the Casida/BSE calculations or time propagation (TIMEEV. |
| [`NBANDSV`](https://vasp.at/wiki/NBANDSV) | 6 | [integer] | — | determines how many unoccupied orbitals are included in the Casida/BSE calculations or timepropagation. |
| [`TEBEG`](https://vasp.at/wiki/TEBEG) | 6 | [real] | 0 | sets the starting temperature (in K) for an ab-initio molecular dynamics run (0) and other routines (e.g.). |
| [`DIPOL`](https://vasp.at/wiki/DIPOL) | 5 | [real array] | — | specifies the center of the cell in direct lattice coordinates with respect to which the total dipole-moment in the cell is calculated. |
| [`EDIFFG`](https://vasp.at/wiki/EDIFFG) | 5 | [real] | EDIFF ×10 | defines the break condition for the ionic relaxation loop. |
| [`HFSCREEN`](https://vasp.at/wiki/HFSCREEN) | 5 | [real] | 0 (none) | (in Å^{-1}) specifies the range-separation parameter in range-separated hybrid functionals. |
| [`IBSE`](https://vasp.at/wiki/IBSE) | 5 | 0 1 2 3 | 2 | can be used to select the algorithm for solving the Bethe-Salpeter or Casida equation. |
| [`ISPIN`](https://vasp.at/wiki/ISPIN) | 5 | 1 2 | 1 | specifies whether a calculation is performed with or without spin polarization. |
| [`LASPH`](https://vasp.at/wiki/LASPH) | 5 | .TRUE..FALSE. | .FALSE. | include non-spherical contributions related to the gradient of the density in the PAW spheres. |
| [`LMAXMIX`](https://vasp.at/wiki/LMAXMIX) | 5 | [integer] | 2 | controls up to which l-quantum number the one-center PAW charge densities are passed through the charge density mixer and written to the file. |
| [`NFREE`](https://vasp.at/wiki/NFREE) | 5 | [integer] | 1 if IBRION =2 = 0 else | depending on, specifies the number of remembered steps in the history of ionic convergence runs, or the number of ionic displacements in frozen phonon calcul... |
| [`NGX`](https://vasp.at/wiki/NGX) | 5 | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the first lattice vector. |
| [`SYSTEM`](https://vasp.at/wiki/SYSTEM) | 5 | [string] | unknown system | The "title string" defined by is for the user only and should help the user to identify what he/she wants to do with this specific input file. |
| [`VDW C6`](https://vasp.at/wiki/VDW_C6) | 5 | [real (array)] | — | defines the $C_6$ parameters ($\mathrm{Jnm}^{6}\mathrm{mol}^{-1}$) for each species defined in the file. |
| [`VDW R0`](https://vasp.at/wiki/VDW_R0) | 5 | [real (array)] | — | defines the $R_0$ parameters ($\AA$) for each species defined in the file. |
| [`CSHIFT`](https://vasp.at/wiki/CSHIFT) | 4 | [real] | 0.1 for LOPTICS = OMEGAMAX *1.3 / max( NOMEGA ,40) for GW calculati... | sets a Lorentzian broadening in eV of the dielectric tensor via the complex shift η in the Kramers-Kronig transformation of the response function. |
| [`ICORELEVEL`](https://vasp.at/wiki/ICORELEVEL) | 4 | 0 1 2 | 0 | controls whether the core energies are explicitly calculated or not and how they are calculated. |
| [`LDIPOL`](https://vasp.at/wiki/LDIPOL) | 4 | .TRUE..FALSE. | .FALSE. | switches on corrections to the potential and forces. Can be applied for charged molecules and slabs or any system possessing a net dipole moment. |
| [`LFXC`](https://vasp.at/wiki/LFXC) | 4 | .TRUE..FALSE. | .FALSE. | enables the (semi-)local exchange-correlation kernel in Casida and time-evolution TDDFT calculations. |
| [`LPEAD`](https://vasp.at/wiki/LPEAD) | 4 | .TRUE..FALSE | .FALSE. | for .TRUE., the derivative of the cell-periodic part of the orbitals w.r.t. k, \|∇_{k}u_{nk}⟩, is calculated using finite differences ("perturbation expansio... |
| [`LVHAR`](https://vasp.at/wiki/LVHAR) | 4 | [logical] | .FALSE. | Determines whether the local potential $V_{\text{ionic}}(\mathbf{r}) +V_{\text{hartree}}(\mathbf{r})$ (in eV) is written to the file. |
| [`ML OUTBLOCK`](https://vasp.at/wiki/ML_OUTBLOCK) | 4 | [integer] | 1 if 0<= VCAIMAGES <=1 and ML_LMLFF =.FALSE. in one of the two imag... | Output distance in number of steps for molecular-dynamics simulations with machine-learned force fields in prediction-only mode (). |
| [`NCORE`](https://vasp.at/wiki/NCORE) | 4 | [integer] | 1 | controls how many MPI ranks collaborate on a single band, parallelizing the FFTs for that band. |
| [`NCORE IN IMAGE1`](https://vasp.at/wiki/NCORE_IN_IMAGE1) | 4 | [integer] | 0 | This tag specifies the number of cores in the first image. |
| [`NGY`](https://vasp.at/wiki/NGY) | 4 | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the second lattice vector. |
| [`NGZ`](https://vasp.at/wiki/NGZ) | 4 | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the third lattice vector. |
| [`NOMEGA`](https://vasp.at/wiki/NOMEGA) | 4 | [integer] | 100 for GW calculations = 12 for ACFDT calculations | specifies the number of (imaginary) frequency and imaginary time grid points. |
| [`POMASS`](https://vasp.at/wiki/POMASS) | 4 | [real array] | values read from POTCAR | Array of masses of the atoms in atomic units. |
| [`VCAIMAGES`](https://vasp.at/wiki/VCAIMAGES) | 4 | [real] | -1 | The tag allows to perform thermodynamic integrations (TI); it defines the coupling parameter λ. |
| [`WRT POTENTIAL`](https://vasp.at/wiki/WRT_POTENTIAL) | 4 | string | None | Select which component of the local potential to be written as a post-processing step. |

## 扩展标签（303 个，引用 1–3 次）

| 标签 | 教程引用 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| [`AMIX`](https://vasp.at/wiki/AMIX) | 3 | [real] | 0.8 if ISPIN =1 and one uses US-PPs = 0.4 if ISPIN =2 and one uses ... | specifies the linear mixing parameter. |
| [`ANTIRES`](https://vasp.at/wiki/ANTIRES) | 3 | 0 1 2 | 0 | determines whether the Tamm-Dancoff approximation is used or not. |
| [`ENCUTGW`](https://vasp.at/wiki/ENCUTGW) | 3 | [real] | 2/3 ENCUT | The tag sets the energy cutoff for the response function. It controls the basis set for the response functions in exactly the same manner as does for the orb... |
| [`HILLS BIN`](https://vasp.at/wiki/HILLS_BIN) | 3 | [Integer] | NSW | sets the number of steps after which the bias potential is updated in a metadynamics run (in case VASP was compiled with -Dtbdyn). |
| [`IDIPOL`](https://vasp.at/wiki/IDIPOL) | 3 | 1 2 3 4 | IDIPOL | switches on monopole/dipole and quadrupole corrections to the total energy in a specific direction (1-3) or all directions (4). If the system is charged, mon... |
| [`IMAGES`](https://vasp.at/wiki/IMAGES) | 3 | [integer] | 0 | Defines the number of VASP calculations in separate directories, (e.g., 01, 02, 03, etc.) for nudged elastic band calculations, parallel tempering, and therm... |
| [`IRC DIRECTION`](https://vasp.at/wiki/IRC_DIRECTION) | 3 | -1 1 | 1 | Defines the direction of the initial displacement of the initial transition-state structure in IRC calculations. |
| [`IRC VNORM0`](https://vasp.at/wiki/IRC_VNORM0) | 3 | real | 0.002 | The constant velocity vector (in Å/fs) in an IRC calculation. |
| [`LANGEVIN GAMMA`](https://vasp.at/wiki/LANGEVIN_GAMMA) | 3 | [Real array] | NTYP×0 | specifies the friction coefficients (in ps^{-1}) for atomic degrees-of-freedom when using a Langevin thermostat (in case VASP was compiled with -Dtbdyn). |
| [`LBLUEOUT`](https://vasp.at/wiki/LBLUEOUT) | 3 | .TRUE..FALSE. | .FALSE. | for .TRUE., VASP writes output for the free-energy gradient calculation to the file (in case VASP was compiled with -Dtbdyn). |
| [`LCHARG`](https://vasp.at/wiki/LCHARG) | 3 | [logical] | .True. | Determines whether the charge density is written. |
| [`LMAXFOCKAE`](https://vasp.at/wiki/LMAXFOCKAE) | 3 | [integer] | -1 DFT, Hartree-Fock = 4 post-DFT methods | Sets the maximum angular momentum quantum number $L$ up to which the all-electron charge density is restored on the plane-wave grid by shape restoration. |
| [`LNONCOLLINEAR`](https://vasp.at/wiki/LNONCOLLINEAR) | 3 | .True..False. | .False. = .True. if spin-orbit coupling is included ( LSORBIT =.True.) | Switch on noncollinear magnetic calculations. |
| [`LRPA`](https://vasp.at/wiki/LRPA) | 3 | .TRUE..FALSE. | .FALSE. | .TRUE. includes local field effect on the Hartree level only. |
| [`LSORBIT`](https://vasp.at/wiki/LSORBIT) | 3 | .TRUE..FALSE. | .FALSE. | Switch on spin-orbit coupling. |
| [`LVDW EWALD`](https://vasp.at/wiki/LVDW_EWALD) | 3 | logical | .FALSE. | decides whether the lattice summation in $E_{disp}$ expression by means of Ewald's summation is computed. |
| [`MAGMOM`](https://vasp.at/wiki/MAGMOM) | 3 | [real array] | NIONS * 1.0 for ISPIN =2 = 3 * NIONS * 1.0 for noncollinear magneti... | Initial magnetic moment for each atom if no magnetization density is present. Considered when symmetry is determined. |
| [`ML ESTBLOCK`](https://vasp.at/wiki/ML_ESTBLOCK) | 3 | [integer] | ML_OUTBLOCK | Calculation and output frequency of error estimates for RUN computations. |
| [`ML ICRITERIA`](https://vasp.at/wiki/ML_ICRITERIA) | 3 | [integer] | 3 if ML_MODE = SELECT and ML_CALGO = 0 = 1 if ML_MODE != SELECT and... | Decides how the error threshold () is updated within the machine learning force field method. determines whether a first-principles calculation is performed. |
| [`ML LMLFF`](https://vasp.at/wiki/ML_LMLFF) | 3 | [logical] | .FALSE. | Main control tag which enables/disables the use of machine learning force fields. |
| [`NBLOCK`](https://vasp.at/wiki/NBLOCK) | 3 | [integer] | 1 | After ionic steps the pair-correlation function and the DOS are calculated and the ionic configuration is written to the -file. |
| [`NELMIN`](https://vasp.at/wiki/NELMIN) | 3 | [integer] | 2 | specifies the minimum number of electronic self-consistency steps. |
| [`NOMEGAPAR`](https://vasp.at/wiki/NOMEGAPAR) | 3 | [integer] | NOMEGA used in low scaling GW and RPA/ACFDT calculations. | available as of VASP.6, specifies the number of processor groups sharing the same imaginary frequency grid points. |
| [`NUPDOWN`](https://vasp.at/wiki/NUPDOWN) | 3 | [positive real] | not set | Sets the difference between the number of electrons in the up and down spin components. |
| [`PRECFOCK`](https://vasp.at/wiki/PRECFOCK) | 3 | Normal Accurate Fast Medium Single Low | Fast for RPAR calculations = Single if PREC =Single or SingleN = No... | controls the FFT grids used in the exact exchange routines (Hartree-Fock and hybrid functionals). |
| [`RANDOM SEED`](https://vasp.at/wiki/RANDOM_SEED) | 3 | [integer][integer][integer] | based on the system clock | specifies the seed of the random-number generator (compile VASP with -Dtbdyn). |
| [`SHAKEMAXITER`](https://vasp.at/wiki/SHAKEMAXITER) | 3 | [Integer] | 1000 | specifies the maximum number of iterations in the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`SHAKETOL`](https://vasp.at/wiki/SHAKETOL) | 3 | [Real] | 10^{-5} | specifies the tolerance for the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`SHAKETOLSOFT`](https://vasp.at/wiki/SHAKETOLSOFT) | 3 | [Real] | SHAKETOL | specifies the soft tolerance for the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`TEEND`](https://vasp.at/wiki/TEEND) | 3 | [real] | TEBEG | sets the final temperature (in K) for an ab-initio molecular-dynamics run. |
| [`VDW A1`](https://vasp.at/wiki/VDW_A1) | 3 | [real] | — | sets the scaling $a_{1}$ of the critical radii in the rational Becke-Johnson damping function of the DFT-D3 and DFT-D4 methods. |
| [`VDW A2`](https://vasp.at/wiki/VDW_A2) | 3 | [real] | — | sets the offset $a_{2}$ of the critical radii in the rational Becke-Johnson damping function of the DFT-D3 and DFT-D4 methods. |
| [`VDW ALPHA`](https://vasp.at/wiki/VDW_ALPHA) | 3 | [real (array)] | — | defines the polarizability $\alpha_{0}$ (bohr$^{3}$) for each species defined in the file. |
| [`VDW CNRADIUS`](https://vasp.at/wiki/VDW_CNRADIUS) | 3 | [real] | 21.17 if IVDW =11, 12 or 15 = 15.88 if IVDW =13 | (in Å) sets the coordination number cutoff of the DFT-D3 and DFT-D4 methods. |
| [`VDW D`](https://vasp.at/wiki/VDW_D) | 3 | [real] | 20 for DFT-D2 and Tkatchenko-Scheffler = 0.6966 for DFT-ulg = 6 for... | defines the damping parameter $d$. |
| [`VDW S8`](https://vasp.at/wiki/VDW_S8) | 3 | [real] | — | sets the scaling $s_{8}$ of the dipole-quadrupole dispersion of the DFT-D3 and DFT-D4 methods. |
| [`XC`](https://vasp.at/wiki/XC) | 3 | Combination of functionals | GGA if the GGA tag is used = METAGGA if the METAGGA tag is used = T... | Specifies a combination of exchange-correlation functionals. |
| [`AGGAC`](https://vasp.at/wiki/AGGAC) | 2 | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. an... | is a parameter that multiplies the gradient correction in the GGA correlation functional. |
| [`ALDAC`](https://vasp.at/wiki/ALDAC) | 2 | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. an... | is a parameter that multiplies the LDA correlation functional or the LDA part of the GGA correlation functional. |
| [`AMIX MAG`](https://vasp.at/wiki/AMIX_MAG) | 2 | [real] | 1.6 | Linear mixing parameter for the magnetization density. |
| [`BMIX`](https://vasp.at/wiki/BMIX) | 2 | [real] | 1.0 | sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1). |
| [`BMIX MAG`](https://vasp.at/wiki/BMIX_MAG) | 2 | [real] | 1.0 | Sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1) for the magnetization density. |
| [`CH AMPLIFICATION`](https://vasp.at/wiki/CH_AMPLIFICATION) | 2 | [real] | 1.0 | This tag is used to scale (amplify) the calculated dielectric function within the supercell core-hole method and the BSE+GW method for core electrons. |
| [`CLL`](https://vasp.at/wiki/CLL) | 2 | [integer] | 0 | selects the angular quantum number $l$ of the excited core electron when using >0. |
| [`CLN`](https://vasp.at/wiki/CLN) | 2 | [integer] | 1 | selects the main quantum number $n$ of the excited core electron when using >0. |
| [`CLNT`](https://vasp.at/wiki/CLNT) | 2 | [integer] | 1 | selects the type of the excited atoms in XAS calculations with >0. |
| [`EFERMI`](https://vasp.at/wiki/EFERMI) | 2 | MIDGAP LEGACY [real] | LEGACY | Defines how the Fermi energy is calculated in VASP. It is recommended to use EFERMI MIDGAP. |
| [`ENAUG`](https://vasp.at/wiki/ENAUG) | 2 | [real] | largest EAUG read from the POTCAR file | Specifies the cutoff energy of the plane-wave representation of the augmentation charges in eV. |
| [`ENCUTGWSOFT`](https://vasp.at/wiki/ENCUTGWSOFT) | 2 | [real] | ENCUTGW \times 0.8 for ALGO = ACFDT = ENCUTGW \times 0.8 as of VASP... | Descprition: The flag sets the energy cutoff for the response function, such that it allows to truncate the Coulomb kernel slowly between the energy specifie... |
| [`FERDO`](https://vasp.at/wiki/FERDO) | 2 | [real array] | — | sets the occupancies of the states in the down-spin channel for -2 and 2. |
| [`FERWE`](https://vasp.at/wiki/FERWE) | 2 | [real array] | — | sets the occupancies of the states for -2. |
| [`FMP DIRECTION`](https://vasp.at/wiki/FMP_DIRECTION) | 2 | 1 2 3 | 3 | Index of the lattice vector $\mathbf{a}_i$ along which the temperature gradient is created in the (Müller-Plathe method). |
| [`GGA COMPAT`](https://vasp.at/wiki/GGA_COMPAT) | 2 | .TRUE..FALSE. | .TRUE. | If set to .FALSE., this tag restores the full lattice symmetry for gradient-corrected functionals. |
| [`HFRCUT`](https://vasp.at/wiki/HFRCUT) | 2 | [real] | 0 | specifies how the Coulomb kernel is approximated at G=0 when the Fock energy and the exchange potential are evaluated. |
| [`HILLS H`](https://vasp.at/wiki/HILLS_H) | 2 | [Real] | 10^{-3} | specifies the height of the Gaussian hill (in eV) used in metadynamics (in case VASP was compiled with -Dtbdyn). |
| [`IGPAR`](https://vasp.at/wiki/IGPAR) | 2 | 1 2 3 | IGPAR | This tag specifies the socalled parallel or $\mathbf{G}_{\parallel}$ direction in the integration over the reciprocal space unit cell needed for. |
| [`IMAGE 1`](https://vasp.at/wiki/IMAGE_1) | 2 | block construct | None | Group settings for calculations using. |
| [`IRC DELTA0`](https://vasp.at/wiki/IRC_DELTA0) | 2 | real | 0.0015 | Defines the tolerance factor $\Delta_0$ in Å used in the. |
| [`IRC STOP`](https://vasp.at/wiki/IRC_STOP) | 2 | integer | 20 | Sets the number of steps in which the energy must monotonously increase before an IRC calculation terminates. |
| [`KPOINT BSE`](https://vasp.at/wiki/KPOINT_BSE) | 2 | [integer] (optionally [integer],[integer],[integer]) | — | specifies the k-point index at which VASP calculates the dielectric matrix. |
| [`KSPACING`](https://vasp.at/wiki/KSPACING) | 2 | [real] | 0.5 | Spacing between k points in automatically generated mesh if the file is not present. |
| [`LANGEVIN GAMMA L`](https://vasp.at/wiki/LANGEVIN_GAMMA_L) | 2 | [Real] | 0 | specifies the friction coefficient (in ps^{-1}) for lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with -Dtbdyn). |
| [`LATTICE CONSTRAINTS`](https://vasp.at/wiki/LATTICE_CONSTRAINTS) | 2 | [logical][logical][logical] | — | Sets three boolean to selectively allow changes in the lattice vectors. |
| [`LBERRY`](https://vasp.at/wiki/LBERRY) | 2 | [logical] | .FALSE. | This tag is used in the the evaluation of the Berry phase expression for the electronic polarization of an insulating system. |
| [`LCALCPOL`](https://vasp.at/wiki/LCALCPOL) | 2 | .TRUE..FALSE. | .FALSE. | .TRUE. switches on the evaluation of the Berry phase expressions for the macroscopic electronic polarization in accordance with the so-called Modern Theory o... |
| [`LCHIMAG`](https://vasp.at/wiki/LCHIMAG) | 2 | .TRUE..FALSE. | .FALSE. | Calculate the chemical shifts and magnetic susceptibility within linear response theory. |
| [`LDAU`](https://vasp.at/wiki/LDAU) | 2 | .TRUE..FALSE. | .FALSE. | .TRUE. switches on DFT+U. |
| [`LEFG`](https://vasp.at/wiki/LEFG) | 2 | .TRUE..FALSE. | .FALSE. | The computes the electric field gradient (EFG) at positions of the atomic nuclei. |
| [`LFOCKSTD`](https://vasp.at/wiki/LFOCKSTD) | 2 | [logical] | False | Evaluate the exact exchange in RPA and GW calculations fully consistent with the standard treatment in HF calculations. |
| [`LOCPROJ`](https://vasp.at/wiki/LOCPROJ) | 2 | : | None | The tag specifies local functions on which the orbitals are projected. These projections are written to the file, LOCPROJ file, and file. |
| [`LPHON DISPERSION`](https://vasp.at/wiki/LPHON_DISPERSION) | 2 | .TRUE..FALSE. | .FALSE. | requests the calculation of the phonon dispersion along the q-point path supplied in file (same format as). |
| [`LPHON READ FORCE CONSTANTS`](https://vasp.at/wiki/LPHON_READ_FORCE_CONSTANTS) | 2 | .TRUE..FALSE. | .FALSE. | read the force constants from a vaspin.h5 file containing the force constants computed with a previous VASP run. |
| [`LSCSGRAD`](https://vasp.at/wiki/LSCSGRAD) | 2 | .TRUE..FALSE. | .TRUE. | decides whether to compute gradients in the calculation of the MBD dispersion energy or the SCS contribution. |
| [`LSINGLES`](https://vasp.at/wiki/LSINGLES) | 2 | .TRUE..FALSE. | .FALSE. | Switch on singles contribution to correlation energy for GW algorithms. |
| [`LVDWEXPANSION`](https://vasp.at/wiki/LVDWEXPANSION) | 2 | .TRUE..FALSE. | .FALSE. | decides whether to write the two- to six- body contributions to MBD dispersion energy in the file. |
| [`LVTOT`](https://vasp.at/wiki/LVTOT) | 2 | [logical] | .FALSE. | Determines whether the total local potential $V_{\text{LOCPOT}}(\mathbf{r})$ (in eV) is written to the file. |
| [`MAXMEM`](https://vasp.at/wiki/MAXMEM) | 2 | [integer] | 2800 (VASP.5.4.4. and older), automatically set as of VASP.6 | specifies the maximum memory one MPI rank will attempt to allocate (in MByte). Since, the default varies somewhat between VASP versions, it is safer to set t... |
| [`MAXMIX`](https://vasp.at/wiki/MAXMIX) | 2 | [integer] | -45 | specifies the maximum number of steps stored in the Broyden mixer (4). |
| [`ML CTIFOR`](https://vasp.at/wiki/ML_CTIFOR) | 2 | — | 0.002 if ML_CALGO = 0 = 0.02 if ML_CALGO = 1 | This flag sets the threshold for the error estimation in the machine learning force field method. |
| [`ML MB`](https://vasp.at/wiki/ML_MB) | 2 | [integer] | see below | This tag sets the maximum number of local reference configurations (i.e. basis functions in the kernel) in the machine learning force field method. |
| [`ML MRB1`](https://vasp.at/wiki/ML_MRB1) | 2 | [integer] | 12 | This tag sets the number $N_\text{R}^0$ of radial basis functions used to expand the radial descriptor $\rho^{(2)}_i(r)$ within the machine learning force fi... |
| [`ML MRB2`](https://vasp.at/wiki/ML_MRB2) | 2 | [integer] | 8 | This tag sets the number $N_\text{R}^l$ (for all $l$) of radial basis functions used to expand the angular descriptor within the machine learning force field... |
| [`ML RCUT1`](https://vasp.at/wiki/ML_RCUT1) | 2 | [real] | 8.0 | Sets the cutoff radius $R_\text{cut}$ for the radial descriptor $\rho^{(2)}_i(r)$ in $\AA$. |
| [`ML RCUT2`](https://vasp.at/wiki/ML_RCUT2) | 2 | [real] | 5.0 | This flag sets the cutoff radius $R_\text{cut}$ for the angular descriptor $\rho^{(3)}_i(r)$ in the machine learning force field method. The unit of the cut-... |
| [`ML TYPE`](https://vasp.at/wiki/ML_TYPE) | 2 | kernel vasp grace | kernel | String-based tag selecting type of machine-learned force field to use. |
| [`NBANDSGW`](https://vasp.at/wiki/NBANDSGW) | 2 | [integer] | twice the number of occupied states | The flag determines how many QP energies are calculated and updated in GW type calculations. |
| [`NBSEEIG`](https://vasp.at/wiki/NBSEEIG) | 2 | [integer] | 0 | sets the number of BSE eigenvectors written to the file. If or is set, exciton wavefunctions are written to the.XX files. |
| [`NEDOS`](https://vasp.at/wiki/NEDOS) | 2 | [integer] | 301 | Number of grid points for the electronic density of states (DOS) and dielectric function. |
| [`NOMEGAR`](https://vasp.at/wiki/NOMEGAR) | 2 | [integer] | NOMEGA for GW calculations = 0 for ACFDT calculations | specifies the number of frequency grid points along the real axis. |
| [`NPPSTR`](https://vasp.at/wiki/NPPSTR) | 2 | [integer] | — | specifies the number of k-points on the strings in the direction. |
| [`NTAUPAR`](https://vasp.at/wiki/NTAUPAR) | 2 | [integer] | depends on MAXMEM used in low scaling GW and RPA/ACFDT calculations. | available as of VASP.6, specifies the number of MPI groups sharing same imaginary time grid points. The default value of NTAUPAR is set to the largest possib... |
| [`NWRITE`](https://vasp.at/wiki/NWRITE) | 2 | 0 1 2 3 4 | 2 | This tag determines how much will be written to the file ('verbosity tag'). |
| [`OMEGATL`](https://vasp.at/wiki/OMEGATL) | 2 | [real] | 10 × outermost node in dielectric function \epsilon(\omega) | specifies the maximum frequency for the coarse part of the frequency grid. |
| [`PHON BORN CHARGES`](https://vasp.at/wiki/PHON_BORN_CHARGES) | 2 | [3x3xNIONS real] | None | sets the Born effective charges to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when .TRUE. |
| [`PHON DIELECTRIC`](https://vasp.at/wiki/PHON_DIELECTRIC) | 2 | [3x3 real] | None | sets the static dielectric tensor to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when .TRUE. |
| [`PHON NSTRUCT`](https://vasp.at/wiki/PHON_NSTRUCT) | 2 | [integer] | none | Sets the number of structures for electron-phonon interactions from Monte-Carlo (MC) sampling. |
| [`PLUGINS/FORCE AND STRESS`](https://vasp.at/wiki/PLUGINS/FORCE_AND_STRESS) | 2 | .True..False. | .False. | calls the Python plugin for the force and stress interface for each ionic relaxation step |
| [`PLUGINS/ML MODE`](https://vasp.at/wiki/PLUGINS/ML_MODE) | 2 | none run | none | String-based tag selecting operation mode for running plugins. |
| [`PSTRESS`](https://vasp.at/wiki/PSTRESS) | 2 | [real] | 0 | Sets the external pressure in kB or adds corrections to the stress tensor. |
| [`RWIGS`](https://vasp.at/wiki/RWIGS) | 2 | [real array] | -1 | specifies the Wigner-Seitz radius (in $\AA$) for each atom type. |
| [`SPRING`](https://vasp.at/wiki/SPRING) | 2 | [integer] | -5 | gives the spring constant between the images as used in the elastic band method. |
| [`TIME`](https://vasp.at/wiki/TIME) | 2 | [real] | 0.4 | controls the time step for 5X and for the initial (steepest descent) phase of 4X. |
| [`VDW S9`](https://vasp.at/wiki/VDW_S9) | 2 | [real] | 1 if IVDW =13 (DFT-D4 package) = 0 if IVDW =15 (simple DFT-D3 packa... | sets the contribution of the three-body term to the dispersion energy. |
| [`VDW SR8`](https://vasp.at/wiki/VDW_SR8) | 2 | [real] | — | sets the radii scaling $s_{r,8}$ in the dipole-quadrupole zero-damping function of the DFT-D3 method. |
| [`AGGAX`](https://vasp.at/wiki/AGGAX) | 1 | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the gradient correction in the GGA exchange functional. |
| [`ALDAX`](https://vasp.at/wiki/ALDAX) | 1 | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the LDA exchange functional or the LDA part of the GGA exchange functional. |
| [`ALPHA VDW`](https://vasp.at/wiki/ALPHA_VDW) | 1 | [real] | 0.94950 for IVDW_NL =3 or = 0.28248 for IVDW_NL =4 | Specify $\alpha$ in vdW-DF3-opt1/vdW-DF3-opt2. |
| [`AMGGAC`](https://vasp.at/wiki/AMGGAC) | 1 | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. an... | is a parameter that multiplies the meta-GGA correlation functional (available as of VASP.6.4.0). |
| [`AMGGAX`](https://vasp.at/wiki/AMGGAX) | 1 | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the meta-GGA exchange functional (available as of VASP.6.4.0). |
| [`AMIN`](https://vasp.at/wiki/AMIN) | 1 | [real] | min(0.1, AMIX , AMIX_MAG ) | specifies the minimal mixing parameter in Kerker's initial approximation to the charge-dielectric function used in the Broyden/Pulay mixing scheme (4, 1). |
| [`BANDGAP`](https://vasp.at/wiki/BANDGAP) | 1 | COMPACT WEIGHT KPOINT | COMPACT | determines the verbosity for reporting the bandgap to the OUTCAR file. Only the first character is significant. |
| [`BEXX`](https://vasp.at/wiki/BEXX) | 1 | [real] | 1 if LHFCALC =.TRUE. | specifies the fraction of short-range exact exchange in range-separated hybrid-functionals constructed with .TRUE. |
| [`BPARAM`](https://vasp.at/wiki/BPARAM) | 1 | [real] | 6.3 | The tag specifies the value of the parameter $b$ in the kernel of the nonlocal rVV10 correlation functional. |
| [`BSEHOLE`](https://vasp.at/wiki/BSEHOLE) | 1 | [real array] | — | sets the coordinates of the fixed hole of the exciton wavefunction |
| [`CH LSPEC`](https://vasp.at/wiki/CH_LSPEC) | 1 | [logical] | .FALSE. | This flag controls whether the dielecectric function using the supercell core-hole method is calculated or not. |
| [`CH NEDOS`](https://vasp.at/wiki/CH_NEDOS) | 1 | [integer] | 1000 | This tag specifies the number of frequency (energy) grid points on the x-axis in the calculation of the dielectric function in the supercell core-hole method. |
| [`CH SIGMA`](https://vasp.at/wiki/CH_SIGMA) | 1 | [real] | 0.3 | This tag specifies the width of the Gaussian broadening in eV of the imaginary dielectric function within the supercell core-hole method. |
| [`CHECKPOINT FD`](https://vasp.at/wiki/CHECKPOINT_FD) | 1 | CONTINUE RESET NONE SINGLE | RESET | Enables a finite differences calculation to be restarted or split up into displacements. |
| [`CLZ`](https://vasp.at/wiki/CLZ) | 1 | [real] | 0 | selects a fractional or the full electron charge for the core hole in the core-excitation calculations with 2. |
| [`CMBJ`](https://vasp.at/wiki/CMBJ) | 1 | [real (array)] | calculated self-consistently | defines the $c$ parameter in the MBJ potential. |
| [`CPARAM`](https://vasp.at/wiki/CPARAM) | 1 | [real] | 0.0093 | The tag allows to specify the value of the parameter $C$ in the kernel of the nonlocal rVV10 correlation functional. |
| [`CUTOFF MU`](https://vasp.at/wiki/CUTOFF_MU) | 1 | [real] ( [real] ) | 0.8 * Fermi level of a system with NUM_WANN orbitals occupied | specifies the energy cutoff $\mu$ in eV for the function specified by. |
| [`CUTOFF SIGMA`](https://vasp.at/wiki/CUTOFF_SIGMA) | 1 | [real] ( [real] ) | 0.1 | specifies the broadening $\sigma$ in eV for the cutoff function specified by. |
| [`CUTOFF TYPE`](https://vasp.at/wiki/CUTOFF_TYPE) | 1 | erfc gaussian fermi num_wann | erfc | chooses the type of cutoff function to be used before performing the singular-value decomposition (SVD) of the initial projections matrix. |
| [`DFTD4 MODEL`](https://vasp.at/wiki/DFTD4_MODEL) | 1 | [string] | D4 | defines the model in the DFT-D4 method. |
| [`DFTD4 XC`](https://vasp.at/wiki/DFTD4_XC) | 1 | [string] | The functional set by the GGA , METAGGA or XC tag. | sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D4 method implemented in the DFT-D4 package. |
| [`DIMER DIST`](https://vasp.at/wiki/DIMER_DIST) | 1 | [real] | 0.01 | The flag defines the step size for the numerical differentiation (in $\AA$) for the. |
| [`EFIELD`](https://vasp.at/wiki/EFIELD) | 1 | [real] | — | controls the magnitude of the applied electric force field. |
| [`EFIELD PEAD`](https://vasp.at/wiki/EFIELD_PEAD) | 1 | [real array] | 3*0.01 if LCALCEPS =.TRUE. = 3*0.0 else | specifies the homogeneous electric force field in the electric enthalpy functional used to compute the self-consistent response to finite electric fields. is... |
| [`EINT`](https://vasp.at/wiki/EINT) | 1 | [real1] [real2] [real1] | not set | sets the energy interval for bands contributing to the calculation of the partial charge density in eV. |
| [`ELPH DRIVER`](https://vasp.at/wiki/ELPH_DRIVER) | 1 | el mels | el | Chooses which driver to use for electron-phonon calculations. |
| [`ELPH IGNORE IMAG PHONONS`](https://vasp.at/wiki/ELPH_IGNORE_IMAG_PHONONS) | 1 | [logical] | .FALSE. | If enabled, VASP ignores imaginary phonon frequencies during electron-phonon calculations. |
| [`ELPH MODE`](https://vasp.at/wiki/ELPH_MODE) | 1 | [string] | — | Meta tag that selects reasonable defaults for electron-phonon calculations |
| [`ELPH NBANDS`](https://vasp.at/wiki/ELPH_NBANDS) | 1 | [integer] | NBANDS | Number of bands to compute on the dense k point grid for the electron-phonon driver |
| [`ELPH POT FFT MESH`](https://vasp.at/wiki/ELPH_POT_FFT_MESH) | 1 | [real real real] | — | Specifies the FFT mesh for mapping the electron-phonon potential to the primitive cell. |
| [`ELPH POT GENERATE`](https://vasp.at/wiki/ELPH_POT_GENERATE) | 1 | [logical] | False | Calculates the electron-phonon potential from finite atomic displacements. |
| [`ELPH POT LATTICE`](https://vasp.at/wiki/ELPH_POT_LATTICE) | 1 | [3x3 real] | — | Allows specifying an alternative primitive cell for the mapping of the electron-phonon potential. |
| [`ELPH PREPARE`](https://vasp.at/wiki/ELPH_PREPARE) | 1 | [logical] | .FALSE. | Writes the potential, the force-constants and other information related to electron-phonon interactions to the file. |
| [`ELPH RUN`](https://vasp.at/wiki/ELPH_RUN) | 1 | [logical] | .false. | Select whether to run and electron-phonon calculation. |
| [`ELPH SCATTERING APPROX`](https://vasp.at/wiki/ELPH_SCATTERING_APPROX) | 1 | [string] | SERTA MRTA_LAMBDA | Select which type of approximation is used to compute the electron scattering lifetimes due to electron-phonon coupling |
| [`ELPH SELFEN CARRIER DEN`](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN) | 1 | [real array] | 0.0 | List of additional carrier densities in units of $cm^{-3}$ at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN DELTA`](https://vasp.at/wiki/ELPH_SELFEN_DELTA) | 1 | [real array] | 0.01 | Complex imaginary shift to use when computing the self-energy due to electron-phonon coupling. |
| [`ELPH SELFEN GAPS`](https://vasp.at/wiki/ELPH_SELFEN_GAPS) | 1 | [logical] | .FALSE. | Find the direct and indirect gaps and the valence and conduction Kohn-Sham states that form it and select to compute their self-energy due to electron-phonon... |
| [`EMAX`](https://vasp.at/wiki/EMAX) | 1 | [real] | highest KS eigenvalue + \Delta | specifies the upper boundary of the energy range for the evaluation of the electronic density of states (DOS). |
| [`EMIN`](https://vasp.at/wiki/EMIN) | 1 | [real] | lowest KS eigenvalue - \Delta | specifies the lower boundary of the energy range for the evaluation of the electronic density of states (DOS). |
| [`ENCUTLR`](https://vasp.at/wiki/ENCUTLR) | 1 | [real] | 50 eV | Reciprocal space cutoff for the treatment of the long-range contribution. |
| [`ENINI`](https://vasp.at/wiki/ENINI) | 1 | [real] | ENCUT | controls the cutoff during the initial (steepest descent) phase for 48. |
| [`EPSILON`](https://vasp.at/wiki/EPSILON) | 1 | [real] | 1 | sets the dielectric constant of the medium. |
| [`EVENONLYGW`](https://vasp.at/wiki/EVENONLYGW) | 1 | [logical] | .FALSE. | allows to restrict the k-points in the evaluation of response functions (in) to even values. |
| [`FBIAS A`](https://vasp.at/wiki/FBIAS_A) | 1 | [real (array)] | — | Defines the step height for the bias potential in $eV$. |
| [`FBIAS D`](https://vasp.at/wiki/FBIAS_D) | 1 | [real (array)] | — | Sets the slope of the bias potential. |
| [`FBIAS R0`](https://vasp.at/wiki/FBIAS_R0) | 1 | [real (array)] | — | Defines the half-step position for the bias potential. |
| [`FINDIFF`](https://vasp.at/wiki/FINDIFF) | 1 | [integer] | 1 | Defines whether a forward (1) or a central (2) difference formula for the numerical differentiation to compute the curvature along the dimer direction is use... |
| [`FMP ACTIVE`](https://vasp.at/wiki/FMP_ACTIVE) | 1 | logical (aray) | NIONS * False | Select which atom types in the -file participate in swapping within the Müller-Plathe method. |
| [`FMP PERIOD`](https://vasp.at/wiki/FMP_PERIOD) | 1 | integer | 10 | Number of time steps between two swapping events in the Müller-Plathe method. |
| [`FMP SNUMBER`](https://vasp.at/wiki/FMP_SNUMBER) | 1 | integer | 10 | Number of slabs perpendicular to the temperature gradient in the Müller-Plathe method. |
| [`FMP SWAPNUM`](https://vasp.at/wiki/FMP_SWAPNUM) | 1 | integer | 1 | Number of pairs that are exchanged in a single swapping event in the Müller-Plathe method. |
| [`GAMMA VDW`](https://vasp.at/wiki/GAMMA_VDW) | 1 | [real] | 1.12 for IVDW_NL =3 or = 1.29 for IVDW_NL =4 | Specify $\gamma$ in vdW-DF3-opt1/vdW-DF3-opt2. |
| [`HFALPHA`](https://vasp.at/wiki/HFALPHA) | 1 | [real] | 6/sqrt( ENMAX )/(2π) if HFRCUT is 0 | sets the decay constant used in the method of Massida, Posternak, and Baldereschi, which is activated by 0. |
| [`HILLS W`](https://vasp.at/wiki/HILLS_W) | 1 | [Real] | 10^{-3} | specifies the width of the Gaussian hill (in units of the corresponding collective variable) used in metadynamics (in case VASP was compiled with -Dtbdyn). |
| [`I CONSTRAINED M`](https://vasp.at/wiki/I_CONSTRAINED_M) | 1 | 1 2 4 | none | switches on the constrained local moments approach. |
| [`IALGO`](https://vasp.at/wiki/IALGO) | 1 | -1 2-4 5-8 15-18 28 38 44-48 53-58 | 8 for VASP.4.4 and older = 38 else (if ALGO is not set) | selects the algorithm to optimize the orbitals. |
| [`IALL IN ONE`](https://vasp.at/wiki/IALL_IN_ONE) | 1 | — | 1 for LALL_IN_ONE =.TRUE. or NBANDS <0 = -1 for LALL_IN_ONE =.FALSE. | >0 enables the all-in-one mode for many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations\|[EV]GW0[R]]], GWR. |
| [`IBAND`](https://vasp.at/wiki/IBAND) | 1 | [integer array] | not set | sets a list of bands that contribute to calculating the partial charge density. |
| [`ICHIBARE`](https://vasp.at/wiki/ICHIBARE) | 1 | 1 2 3 | 1 | determines the order of the finite difference stencil used to calculate the magnetic susceptibility. |
| [`IEPSILON`](https://vasp.at/wiki/IEPSILON) | 1 | 1 2 3 4 | IEPSILON | determines along which Cartesian direction the E field is applied. |
| [`IMIX`](https://vasp.at/wiki/IMIX) | 1 | 0 1 2 4 | 4 | specifies the type of density mixing. |
| [`INCREM`](https://vasp.at/wiki/INCREM) | 1 | [real array] | 0 | controls the transformation velocity in the slow-growth approach (in case VASP was compiled with -Dtbdyn). |
| [`INIWAV`](https://vasp.at/wiki/INIWAV) | 1 | 0 1 | 1 | Specifies how to set up the initial orbitals in case. |
| [`INTERACTIVE`](https://vasp.at/wiki/INTERACTIVE) | 1 | [logical] | .FALSE. | enables an interactive mode in which a series of structures is piped into VASP via stdin. |
| [`IPEAD`](https://vasp.at/wiki/IPEAD) | 1 | 1 2 3 4 | 4 | specifies the order of the finite difference stencil used to compute the derivative of the cell-periodic part of the orbitals w.r.t. k, \|∇_{k}u_{nk}⟩ (.TRUE... |
| [`IRC MAXSTEP`](https://vasp.at/wiki/IRC_MAXSTEP) | 1 | real | 3.000 | Upper limit for the step size (in fs). |
| [`IRC MINSTEP`](https://vasp.at/wiki/IRC_MINSTEP) | 1 | real | 0.0250 | Lower limit for the step size (in fs). |
| [`IVDW NL`](https://vasp.at/wiki/IVDW_NL) | 1 | [integer] | 1 for a GGA = 2 for a METAGGA | allows to select the kernel of the nonlocal van der Waals part of a functional (available as of VASP.6.4.0). |
| [`KBLOCK`](https://vasp.at/wiki/KBLOCK) | 1 | [integer] | NSW | After * ionic steps the averaged pair-correlation function and DOS are written to the files and. More details can be found on the page describing the tag. |
| [`KPOINTS OPT NKBATCH`](https://vasp.at/wiki/KPOINTS_OPT_NKBATCH) | 1 | [integer] | Number of k-points in the irreducible Brillouin zone of the self-co... | determines the size of the batch of k-points for the KPOINTS_OPT driver. |
| [`KPUSE`](https://vasp.at/wiki/KPUSE) | 1 | [integer array] | not set | sets a list of k points that contribute to calculating the partial charge density. |
| [`LALL IN ONE`](https://vasp.at/wiki/LALL_IN_ONE) | 1 | .FALSE..TRUE. | .FALSE. for NBANDS >0 = .TRUE. for NBANDS <0 | .TRUE. enables the all-in-one mode for many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations\|[EV]GW0[R]]], GWR. |
| [`LAMBDA`](https://vasp.at/wiki/LAMBDA) | 1 | [real] | 0 | sets the weight with which the penalty terms of the constrained local moment approach enter into the total energy expression and the Hamiltonian. |
| [`LCHARGH5`](https://vasp.at/wiki/LCHARGH5) | 1 | [logical] | LH5 | Determines whether the charge densities are written to. |
| [`LDIAG`](https://vasp.at/wiki/LDIAG) | 1 | [logical] | .TRUE. | Determines whether a subspace diagonalization is performed within the algorithm selected by or. |
| [`LFINITE TEMPERATURE`](https://vasp.at/wiki/LFINITE_TEMPERATURE) | 1 | [logical] | .FALSE. | switches on the finite-temperature formalism of many-body perturbation theory for adiabatic-connection-fluctuation-dissipation-theorem (ACFDT)/GW calculations. |
| [`LH5`](https://vasp.at/wiki/LH5) | 1 | [logical] | .FALSE. | determines whether the output is written to the legacy files (,,) or the file. Hence, setting .TRUE. will suppress legacy file output all together. Whether o... |
| [`LHYPERFINE`](https://vasp.at/wiki/LHYPERFINE) | 1 | .TRUE..FALSE. | .FALSE. | compute the hyperfine tensors at the atomic sites (available as of vasp.5.3.2). |
| [`LIBXC1`](https://vasp.at/wiki/LIBXC1) | 1 | [string] or [integer] | — | specifies the exchange or exchange-correlation functional from the library of exchange-correlation functionals Libxc. |
| [`LIBXC2`](https://vasp.at/wiki/LIBXC2) | 1 | [string] or [integer] | — | specifies the correlation functional from the library of exchange-correlation functionals Libxc. can be used only if the functional specified with correspond... |
| [`LKPOINTS OPT`](https://vasp.at/wiki/LKPOINTS_OPT) | 1 | .TRUE..FALSE. | .TRUE. if KPOINTS_OPT file is present. | Enable reading the file. |
| [`LLRAUG`](https://vasp.at/wiki/LLRAUG) | 1 | .TRUE..FALSE. | .FALSE. | calculates the two-center contributions to the chemical shift tensor. |
| [`LMAXPAW`](https://vasp.at/wiki/LMAXPAW) | 1 | [integer] | 2 l max , where l max is the maximum angular quantum number of the ... | The maximum l-quantum number for the evaluation of the one-center terms on the radial grids in the PAW method. |
| [`LMONO`](https://vasp.at/wiki/LMONO) | 1 | .TRUE..FALSE. | .FALSE. | switches on monopole-monopole corrections for the total energy. |
| [`LPARD`](https://vasp.at/wiki/LPARD) | 1 | [logical] | .FALSE. | Determines whether partial (band and/or k-point-decomposed) charge densities are evaluated. |
| [`LPARDH5`](https://vasp.at/wiki/LPARDH5) | 1 | [logical] | .FALSE. | determines whether the partial charges are written to or. |
| [`LPHON POLAR`](https://vasp.at/wiki/LPHON_POLAR) | 1 | .TRUE..FALSE. | .FALSE. | includes dipole-dipole corrections in the computation of the phonon dispersion. For this mode, and must also be set. |
| [`LREAL`](https://vasp.at/wiki/LREAL) | 1 | .FALSE. Auto (or A) On (or O).TRUE. | .FALSE. | determines whether the projection operators are evaluated in real-space or in reciprocal space. |
| [`LRHFCALC`](https://vasp.at/wiki/LRHFCALC) | 1 | .TRUE..FALSE. | .FALSE. | Switch on the decomposition of the exchange for the hybrid functionals using full Hartree-Fock exchange at long range. |
| [`LRPAFORCE`](https://vasp.at/wiki/LRPAFORCE) | 1 | .TRUE..FALSE. | .FALSE. | .TRUE. calculates forces in the random-phase approximation (RPA). |
| [`LSCDM`](https://vasp.at/wiki/LSCDM) | 1 | .TRUE..FALSE. | .FALSE. | switches on the selected columns of the density matrix (SCDM) method. |
| [`LSELFENERGY`](https://vasp.at/wiki/LSELFENERGY) | 1 | [logical] | .FALSE. | Controls whether the frequency-dependent self-energy is calculated or not. |
| [`LSEPB`](https://vasp.at/wiki/LSEPB) | 1 | [logical] | .FALSE. | Specifies whether the partial charge density is summed up for all selected bands or separated and printed out in different files. |
| [`LSEPK`](https://vasp.at/wiki/LSEPK) | 1 | [logical] | .FALSE. | Specifies whether the partial charge density is summed up for all selected k points or separated and printed out in different files. |
| [`LSOSHIFT`](https://vasp.at/wiki/LSOSHIFT) | 1 | [logical] | LSORBIT | activates spin–orbit coupling (SOC) contributions to the calculated chemical shielding tensor in NMR. |
| [`LSPECTRAL`](https://vasp.at/wiki/LSPECTRAL) | 1 | .FALSE..TRUE. | .TRUE. if NOMEGA >2 | specifies to use the spectral method. |
| [`LSPECTRALGW`](https://vasp.at/wiki/LSPECTRALGW) | 1 | .FALSE..TRUE. | .FALSE. | specifies to use the spectral method for calculating the self-energy. |
| [`LSPIN VDW`](https://vasp.at/wiki/LSPIN_VDW) | 1 | [logical] | .FALSE. | .TRUE. switches on the use of the spin-polarized formulation for the nonlocal part of a van der Waals functional (available as of VASP.6.4.0). |
| [`LSPIRAL`](https://vasp.at/wiki/LSPIRAL) | 1 | .TRUE..FALSE. | .FALSE. | set .TRUE. to represent spin spirals by means of a generalized Bloch condition. |
| [`LSYNCH5`](https://vasp.at/wiki/LSYNCH5) | 1 | [logical] | .FALSE. | determines whether the output in is always synchronized with VASP while the calculation is running. |
| [`LTAU`](https://vasp.at/wiki/LTAU) | 1 | .True..False. | .False. = .True. if the XC functional depends on the kinetic energy... | Request evaluation of the kinetic energy density. |
| [`LTHOMAS`](https://vasp.at/wiki/LTHOMAS) | 1 | .TRUE..FALSE. | .FALSE. | selects a decomposition of the exchange functional based on Thomas-Fermi exponential screening. |
| [`LTSSURF`](https://vasp.at/wiki/LTSSURF) | 1 | .TRUE..FALSE. | .FALSE. | if set to.TRUE., the standard parametrization of the Tkatchenko-Scheffler method is replaced by the one designed to enable reliable modeling of structure and... |
| [`LUSE VDW`](https://vasp.at/wiki/LUSE_VDW) | 1 | [logical] | .FALSE. | .TRUE. switches on the use of a nonlocal vdW-DF functional. These functionals depend on the electron density at two points in space and model long-range van ... |
| [`LVACPOTAV`](https://vasp.at/wiki/LVACPOTAV) | 1 | .True..False. | .False. | Switch on determining the vacuum potential by averaging the local potential over a field-free region. |
| [`LVDWSCS`](https://vasp.at/wiki/LVDWSCS) | 1 | — | .TRUE. if IVDW =202 (MBD@rsSCS method) = .FALSE. otherwise | activates the. |
| [`LVGVAPPL`](https://vasp.at/wiki/LVGVAPPL) | 1 | .TRUE..FALSE. | .FALSE. | determines whether the vGv orbital magnetic susceptibility is applied in the calculation of the CSA tensor. |
| [`LVGVCALC`](https://vasp.at/wiki/LVGVCALC) | 1 | .TRUE..FALSE. | .TRUE. | switches on calculation of the vGv expression for the orbital magnetic susceptibility. |
| [`LWANNIER90`](https://vasp.at/wiki/LWANNIER90) | 1 | .TRUE..FALSE. | .FALSE. | .TRUE. switches on the interface between VASP and [http://www.wannier.org WANNIER90]. |
| [`LWANNIER90 RUN`](https://vasp.at/wiki/LWANNIER90_RUN) | 1 | .TRUE..FALSE. | .FALSE. | executes wannier_setup (see .TRUE.) and subsequently runs [http://www.wannier.org WANNIER90] in library mode (wannier_run). |
| [`LWAVEH5`](https://vasp.at/wiki/LWAVEH5) | 1 | [logical] | LH5 | Determines whether the wavefunctions are written to file at the end of a run. |
| [`LWRITE MMN AMN`](https://vasp.at/wiki/LWRITE_MMN_AMN) | 1 | .TRUE..FALSE. | .TRUE. if LWANNIER90 =.TRUE. = .FALSE. otherwise | .TRUE. tells the VASP2WANNIER90 interface to write the wannier90.mmn and wannier90.amn files. |
| [`LWRITE UNK`](https://vasp.at/wiki/LWRITE_UNK) | 1 | .TRUE..FALSE. | .FALSE. | decides whether the cell-periodic part of the relevant Bloch functions is written. |
| [`LWRITE WANPROJ`](https://vasp.at/wiki/LWRITE_WANPROJ) | 1 | [logical] | .FALSE. | determines whether the Wannier projection file is written. |
| [`LZEROZ`](https://vasp.at/wiki/LZEROZ) | 1 | .TRUE..FALSE. | .FALSE. | for .TRUE. the z-component of the spin-spiral magnetisation density will be forced to be and to remain zero. |
| [`LZORA`](https://vasp.at/wiki/LZORA) | 1 | [logical] | .False. | yields ZORA scalar-relativistic chemical shieldings in NMR. |
| [`MINROT`](https://vasp.at/wiki/MINROT) | 1 | [real] | 0.01 | The flag defines the value for which the dimer is rotated only if the predicted rotation angle is greater than (rad.) in the. |
| [`ML CDOUB`](https://vasp.at/wiki/ML_CDOUB) | 1 | [real] | 4.0 for ML_MODE = select = 2.0 else | This tag controls the criterion for "enforced" DFT calculations within the machine learning force field method. |
| [`ML CX`](https://vasp.at/wiki/ML_CX) | 1 | [real] | 0.0 | The parameter determines to which value the threshold () is updated within the machine learning force field methods. |
| [`ML DESC TYPE`](https://vasp.at/wiki/ML_DESC_TYPE) | 1 | [integer] | 0 | Selects the descriptor type of the three-body descriptor used in machine learning force fields. |
| [`ML EPS LOW`](https://vasp.at/wiki/ML_EPS_LOW) | 1 | [real] | 1E-11 for ML_MODE = SELECT, REFIT = 1E-9 else (vasp.6.3.0 default w... | Threshold for the CUR algorithm used in the sparsification of local reference configurations within the machine learning force fields. |
| [`ML GRACE MODEL`](https://vasp.at/wiki/ML_GRACE_MODEL) | 1 | [string] | ./SavedModel | String-based tag specifying the GRACE force field name or path. |
| [`ML IALGO LINREG`](https://vasp.at/wiki/ML_IALGO_LINREG) | 1 | [integer] | 4 if ML_MODE =refit = 1 otherwise | This tag determines the algorithm that is employed to solve the system of linear equations in the ridge regression method for machine learning. |
| [`ML LBASIS DISCARD`](https://vasp.at/wiki/ML_LBASIS_DISCARD) | 1 | [logical] | .TRUE. | Controls whether calculation is continued or stopped after the maximum number of local reference configurations for a given species is reached. |
| [`ML LIB`](https://vasp.at/wiki/ML_LIB) | 1 | [logical] | .TRUE. if compiled with VASPml library (precompiler flag -Dlibvaspm... | enables/disables the use of the VASPml C++ library for machine-learning features. |
| [`ML LMAX2`](https://vasp.at/wiki/ML_LMAX2) | 1 | [integer] | 3 for ML_LAFILT2 = .TRUE. = 6 else | This tag specifies the maximum angular momentum quantum number $L_\max$ of spherical harmonics used to expand atomic distributions within the machine learnin... |
| [`ML LSPARSDES`](https://vasp.at/wiki/ML_LSPARSDES) | 1 | [logical] | .FALSE. | Specifies whether angular-descriptor sparsification is enabled within the machine learning force field method. |
| [`ML MCONF`](https://vasp.at/wiki/ML_MCONF) | 1 | [integer] | see below | This tag sets the maximum number of structures stored in memory that are used for training in the machine learning force field method. |
| [`ML MCONF NEW`](https://vasp.at/wiki/ML_MCONF_NEW) | 1 | [integer] | 5 | This tag sets the number of configurations that are stored temporarily as candidates for the training data in the machine learning force field method. |
| [`ML MHIS`](https://vasp.at/wiki/ML_MHIS) | 1 | [integer] | 10 | This tag sets the number of estimated errors stored in memory to determine the threshold for error estimation in the machine learning force field method for ... |
| [`ML NMDINT`](https://vasp.at/wiki/ML_NMDINT) | 1 | [integer] | 1 for ML_MODE = SELECT = 10 else | Tag to control the minimum interval to get training samples in the machine learning force field method. |
| [`ML OUTPUT MODE`](https://vasp.at/wiki/ML_OUTPUT_MODE) | 1 | — | 0 if ML_MODE = run = 1 else | This tag allows to disable certain file output which helps to increase performance in molecular-dynamics simulations with machine-learned force fields in pre... |
| [`ML RDES SPARSDES`](https://vasp.at/wiki/ML_RDES_SPARSDES) | 1 | [real] | 0.5 | Sets the ratio of descriptors kept during angular-descriptor sparsification. |
| [`ML SCLC CTIFOR`](https://vasp.at/wiki/ML_SCLC_CTIFOR) | 1 | [real] | 0.6 | Sets fraction by which the error threshold for the maximum forces is lowered in the selection of local reference calculations. |
| [`ML SIGW0`](https://vasp.at/wiki/ML_SIGW0) | 1 | [real] | none Default: ML_SIGW0 = 1E-7 for ML_MODE = REFIT = 1.0 else | This flag sets the precision parameter $s_{\mathrm{w}}$ (see here for definition) for the fitting in the machine learning force field method. |
| [`ML SION1`](https://vasp.at/wiki/ML_SION1) | 1 | [real] | 0.5 | This tag specifies the width $\sigma_\text{atom}$ of the Gaussian functions used for broadening the atomic distributions of the radial descriptor $\rho^{(2)}... |
| [`ML W1`](https://vasp.at/wiki/ML_W1) | 1 | [real] | 0.1 | This tag defines the weight $\beta$ for the radial (and angular) descriptor within the machine learning force field method (see this section). |
| [`ML WTOTEN`](https://vasp.at/wiki/ML_WTOTEN) | 1 | [real] | 0.005 if ML_IWEIGHT =1 = 1.0 otherwise | Sets a scaling of the fitted potential energy. |
| [`ML WTSIF`](https://vasp.at/wiki/ML_WTSIF) | 1 | [real] | 5.0 if ML_IWEIGHT =1 = 1.0 otherwise | This tag sets the weight for the scaling of the stress in the training data within the machine learning force field method. |
| [`NATURALO`](https://vasp.at/wiki/NATURALO) | 1 | [integer] | 0; for low scaling GW type calculations the default is 4 | calculate RPA natural orbitals. |
| [`NBANDS WAVE`](https://vasp.at/wiki/NBANDS_WAVE) | 1 | [integer] | NBANDSGW for LALL_IN_ONE =.TRUE. and NBANDS <1 = NBANDS for LALL_IN... | specifies the number of bands written to in the all-in-one mode of many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calcul... |
| [`NBANDSEXACT`](https://vasp.at/wiki/NBANDSEXACT) | 1 | [integer] | -1 for LALL_IN_ONE =.FALSE. = maximum number of plane waves for LAL... | specifies the number of bands used in the all-in-one mode of many-body perturbation theory calculations. |
| [`NBMOD`](https://vasp.at/wiki/NBMOD) | 1 | -3 -2 -1 0 [positive integer] | n if IBAND is set and contains n values = -2 if EINT is set and IBA... | controls how bands are selected when computing partial charge densities. |
| [`NBSEBLOCKO`](https://vasp.at/wiki/NBSEBLOCKO) | 1 | [integer] | -1 | specifies the blocking factor for the occupied states when setting up the BSE Hamiltonian. |
| [`NBSEBLOCKV`](https://vasp.at/wiki/NBSEBLOCKV) | 1 | [integer] | -1 | specifies the blocking factor for the unoccupied states when setting up the BSE Hamiltonian. |
| [`NELMGW`](https://vasp.at/wiki/NELMGW) | 1 | [integer] | 1 | sets the number of self-consistent GW steps. Available as of 6.3.0. |
| [`NGYROMAG`](https://vasp.at/wiki/NGYROMAG) | 1 | [real array] | NTYP*1.0 | specifies the nuclear gyromagnetic ratios (in MHz, for H_{0} 1 T) for the atomic types on the file. |
| [`NMAXFOCKAE`](https://vasp.at/wiki/NMAXFOCKAE) | 1 | 12 | 1 | Sets the number of shape-restoring functions used for each angular momentum quantum number $L$ in shape restoration. |
| [`NOMEGA DUMP`](https://vasp.at/wiki/NOMEGA_DUMP) | 1 | [integer] | -1 Warning: Available as of version 6.3.2. | selects the imaginary frequency point of screened potential in low-scaling GW calculations that is written to file. |
| [`NSIM`](https://vasp.at/wiki/NSIM) | 1 | [integer] | 4 | sets the number of bands that are optimized simultaneously by the RMM-DIIS algorithm. This also controls for the blocked-Davidson at certain places how many ... |
| [`NUM WANN`](https://vasp.at/wiki/NUM_WANN) | 1 | [integer] | NBANDS | Controls the number of Wannier orbitals to be constructed. |
| [`ODDONLYGW`](https://vasp.at/wiki/ODDONLYGW) | 1 | [logical] | .FALSE. | allows to avoid the inclusion of the $\Gamma$ point in the evaluation of response functions (in). |
| [`OFIELD A`](https://vasp.at/wiki/OFIELD_A) | 1 | [real] | — | The tag sets the desired order parameter $Q_6$ in the Interface pinning method. |
| [`OFIELD KAPPA`](https://vasp.at/wiki/OFIELD_KAPPA) | 1 | [real] | — | The tag sets the strength of the bias potential in the Interface pinning method. |
| [`OFIELD Q6 FAR`](https://vasp.at/wiki/OFIELD_Q6_FAR) | 1 | [real] | — | sets the far fading distance for the computation of a continuous $Q_6$ parameter in the interface-pinning method. |
| [`OFIELD Q6 NEAR`](https://vasp.at/wiki/OFIELD_Q6_NEAR) | 1 | [real] | — | sets the near-fading distance (in $\AA$) for the computation of a continuous $Q_6$ parameter in the interface-pinning method. |
| [`OMEGAMIN`](https://vasp.at/wiki/OMEGAMIN) | 1 | [real] | minimum transition energy (0.05 for metals) | sets the minimum frequency in the frequency grid. |
| [`PARAM1`](https://vasp.at/wiki/PARAM1) | 1 | [real] | 0.1234 | $\mu$ for MK, $\beta$ for BO. |
| [`PARAM2`](https://vasp.at/wiki/PARAM2) | 1 | [real] | 1.0 | $\kappa$ for MK, or $\mu$ for BO. |
| [`PHON DOS`](https://vasp.at/wiki/PHON_DOS) | 1 | 0 1 2 | 0 | Select the approach to use when computing the phonon density-of-states (DOS). |
| [`PHON G CUTOFF`](https://vasp.at/wiki/PHON_G_CUTOFF) | 1 | [real] | 8.0 | sets the cutoff radius in reciprocal space used to determine the number of $\mathbf{G}$ vectors involved in the Ewald sum in polar phonon calculations. |
| [`PHON LBOSE`](https://vasp.at/wiki/PHON_LBOSE) | 1 | [logical] | .TRUE. | Determines whether structures in the sampling are created according to Bose-Einstein or Maxwell-Boltzmann statistics. |
| [`PHON LMC`](https://vasp.at/wiki/PHON_LMC) | 1 | [logical] | .FALSE. | Controls whether electron-phonon interactions from Monte-Carlo sampling are calculated or not. |
| [`PHON NEDOS`](https://vasp.at/wiki/PHON_NEDOS) | 1 | [integer] | 2000 | Sets the number of frequency points to compute the phonon density of states. |
| [`PHON NWRITE`](https://vasp.at/wiki/PHON_NWRITE) | 1 | [integer] | 1 | determines how much output is written to the file when computing the phonon dispersion .TRUE. |
| [`PHON SIGMA`](https://vasp.at/wiki/PHON_SIGMA) | 1 | [real] | 0.0005 eV | Set the width of the Gaussian function in eV to compute the phonon density of states. |
| [`PHON TLIST`](https://vasp.at/wiki/PHON_TLIST) | 1 | [real array] | none | Provides the list of temperatures for that the electron-phonon interaction using the ZG configuration is evaluated. |
| [`PLUGINS/LOCAL POTENTIAL`](https://vasp.at/wiki/PLUGINS/LOCAL_POTENTIAL) | 1 | .True..False. | .False. | calls the Python plugin for the local potential interface for each SCF step |
| [`PLUGINS/ML OUTBLOCK`](https://vasp.at/wiki/PLUGINS/ML_OUTBLOCK) | 1 | [integer] | 1 | Equivalent to for calculations run via plugins instead of using VASP internal force fields. |
| [`PLUGINS/ML OUTPUT MODE`](https://vasp.at/wiki/PLUGINS/ML_OUTPUT_MODE) | 1 | [integer] | 1 | Equivalent to for calculations run via plugins instead of using VASP internal force fields. |
| [`PLUGINS/NEIGHBOR CUTOFF`](https://vasp.at/wiki/PLUGINS/NEIGHBOR_CUTOFF) | 1 | [real] | — | determines the cutoff up to which the neighbor list is computed that is passed to the Python plugins. If not set, the neighbor list will be empty. |
| [`PLUGINS/OCCUPANCIES`](https://vasp.at/wiki/PLUGINS/OCCUPANCIES) | 1 | .True..False. | .False. | calls the Python plugin for the occupancies interface for each ionic relaxation step |
| [`PLUGINS/STRUCTURE`](https://vasp.at/wiki/PLUGINS/STRUCTURE) | 1 | .True..False. | .False. | calls the Python plugin for the structure interface for each ionic relaxation step |
| [`PMASS`](https://vasp.at/wiki/PMASS) | 1 | [Real] | 1000 | assigns a fictitious mass (in amu) to the lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with -Dtbdyn). |
| [`QSPIRAL`](https://vasp.at/wiki/QSPIRAL) | 1 | [real array] | 3*0.0 | the -tag specifies the spin spiral propagation vector. |
| [`QUAD EFG`](https://vasp.at/wiki/QUAD_EFG) | 1 | [real array] | NTYP*1.0 | nuclear quadrupole moment (in millbarn) for the atomic types on the file. |
| [`RANDOM GENERATOR`](https://vasp.at/wiki/RANDOM_GENERATOR) | 1 | default pcg_32 | RANDOM_GENERATOR | Specifies the random-number generator used to initialize the wavefunction (see) for electronic minimization, initialize atomic velocities for molecular dynam... |
| [`SAXIS`](https://vasp.at/wiki/SAXIS) | 1 | [real array] | (0, 0, 1) | Set the global spin-quantization axis w.r.t. Cartesian coordinates. |
| [`SCALEE`](https://vasp.at/wiki/SCALEE) | 1 | [real] | 1 | This tag specifies the coupling parameter of the energies and forces between a fully interacting system and a reference system. |
| [`SDFTD3 DAMPING`](https://vasp.at/wiki/SDFTD3_DAMPING) | 1 | zero rational mzero mrational optimizedpower | SDFTD3_DAMPING | sets the type of damping function in the DFT-D3 method implemented in the simple-DFT-D3 package. |
| [`SDFTD3 XC`](https://vasp.at/wiki/SDFTD3_XC) | 1 | [string] | The functional set by the GGA , METAGGA or XC tag. | sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D3 method implemented in the simple-DFT-D3 package. |
| [`SMEARINGS`](https://vasp.at/wiki/SMEARINGS) | 1 | [real array of length (2 *)] | not set | defines the smearing parameters for in the calculation of the partial occupancies. |
| [`SPRING K`](https://vasp.at/wiki/SPRING_K) | 1 | [real (array)] | — | Force constant for harmonic bias potential. |
| [`SPRING R0`](https://vasp.at/wiki/SPRING_R0) | 1 | [real (array)] | — | Position of the minimum for a harmonic bias potential. |
| [`SPRING V0`](https://vasp.at/wiki/SPRING_V0) | 1 | [real (array)] | 0 for all coordinates with status=8 in ICONST . | Rate at which the bias potential is shifted in $uc/fs$. |
| [`STEP MAX`](https://vasp.at/wiki/STEP_MAX) | 1 | [real] | 0.1 | The flag defines the trust radius (upper limit) for the optimization step (in $\AA$) in the. |
| [`STEP SIZE`](https://vasp.at/wiki/STEP_SIZE) | 1 | [real] | 0.01 | The flag defines the trial step size for the optimization step (in $\AA$) in the. |
| [`SYMPREC`](https://vasp.at/wiki/SYMPREC) | 1 | [real] | 10^{-5} | determines to which accuracy the positions in the file must be specified (as of VASP.4.4.4). |
| [`TILAMBDA`](https://vasp.at/wiki/TILAMBDA) | 1 | real | 0.0 | defines the coupling parameter $\lambda$ used in Thermodynamic integration using a Hessian reference. The value of $\lambda$ must be from the inverval $\lang... |
| [`TRANSPORT NEDOS`](https://vasp.at/wiki/TRANSPORT_NEDOS) | 1 | [integer] | 501 | Choose the number of points in the Gauss-Legendre integration grid for the computation of the Onsager coefficients, which in turn are used to compute the tra... |
| [`TRANSPORT RELAXATION TIME`](https://vasp.at/wiki/TRANSPORT_RELAXATION_TIME) | 1 | [real] | 1E-14 | Value of the constant relaxation time in unit of seconds. |
| [`VDW BETA`](https://vasp.at/wiki/VDW_BETA) | 1 | [real] | — | sets the offset for the damping radius or the power for the zero-damping component in the DFT-D3 methods implemented in the simple-DFT-D3 package. |
| [`VDW C6AU`](https://vasp.at/wiki/VDW_C6AU) | 1 | [real (array)] | — | defines the $C_6$ parameters ($\mathrm{Hartree}$ $\mathrm{bohr}^{6}$) for each species defined in the file. |
| [`VDW R0AU`](https://vasp.at/wiki/VDW_R0AU) | 1 | [real (array)] | — | defines the $R_0$ parameters (bohr) for each species defined in the file. |
| [`VELOCITY`](https://vasp.at/wiki/VELOCITY) | 1 | [logical] | .false. | Determines whether the ionic velocities are written to the file during an MD run. |
| [`WANNIER90 WIN`](https://vasp.at/wiki/WANNIER90_WIN) | 1 | [string] | None | sets the content of the wannier90.win file. |
| [`ZAB VDW`](https://vasp.at/wiki/ZAB_VDW) | 1 | [real] | -0.8491 | The tag specifies the value of the parameter $Z_{ab}$ in the kernel of the nonlocal vdW-DF functional of Dion et al. |

---

由 `fetch_incar_params.py` 自动生成（`--core-min` 可调核心阈值）。
每个标签的完整说明、用法示例见 [`tags/`](tags/)；程序读取建议用 [`common_tags.json`](common_tags.json) 或 [`incar_params.json`](incar_params.json)。
