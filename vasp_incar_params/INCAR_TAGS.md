# VASP INCAR 标签总表

数据来源：VASP Wiki [`Category:INCAR_tag`](https://vasp.at/wiki/Category:INCAR_tag)（共 613 个标签）。
由 `fetch_incar_params.py` 自动生成，每个标签的完整说明见 [`tags/`](tags/)。

| 标签 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| [`ADDGRID`](tags/ADDGRID.md) | .TRUE..FALSE. | .FALSE. | determines whether an additional support grid is used for the evaluation of the augmentation charges. |
| [`AEXX`](tags/AEXX.md) | [real] | 0.25 if LHFCALC =.TRUE. .AND. LRHFCALC =.FALSE. = 1 if LRHFCALC =.TRUE. = 0 if LHFCALC =.FALSE. | specifies the fraction of exact exchange in a Hartree-Fock-type/hybrid-functional calculation. |
| [`AGGAC`](tags/AGGAC.md) | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. and AEXX = 1.0 | is a parameter that multiplies the gradient correction in the GGA correlation functional. |
| [`AGGAX`](tags/AGGAX.md) | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the gradient correction in the GGA exchange functional. |
| [`ALDAC`](tags/ALDAC.md) | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. and AEXX = 1.0 | is a parameter that multiplies the LDA correlation functional or the LDA part of the GGA correlation functional. |
| [`ALDAX`](tags/ALDAX.md) | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the LDA exchange functional or the LDA part of the GGA exchange functional. |
| [`ALGO`](tags/ALGO.md) | [string] | Normal | Selects the electronic-minimization algorithm and/or the many-body method: Electronic minimization (ground state) |
| [`ALPHA VDW`](tags/ALPHA_VDW.md) | [real] | 0.94950 for IVDW_NL =3 or = 0.28248 for IVDW_NL =4 | Specify $\alpha$ in vdW-DF3-opt1/vdW-DF3-opt2. |
| [`AMGGAC`](tags/AMGGAC.md) | [real] | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. and AEXX = 1.0 | is a parameter that multiplies the meta-GGA correlation functional (available as of VASP.6.4.0). |
| [`AMGGAX`](tags/AMGGAX.md) | [real] | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. | is a parameter that multiplies the meta-GGA exchange functional (available as of VASP.6.4.0). |
| [`AMIN`](tags/AMIN.md) | [real] | min(0.1, AMIX , AMIX_MAG ) | specifies the minimal mixing parameter in Kerker's initial approximation to the charge-dielectric function used in the Broyden/Pulay mixing scheme (4, 1). |
| [`AMIX`](tags/AMIX.md) | [real] | 0.8 if ISPIN =1 and one uses US-PPs = 0.4 if ISPIN =2 and one uses US-PPs = 0.4 if one uses PAW datasets | specifies the linear mixing parameter. |
| [`AMIX MAG`](tags/AMIX_MAG.md) | [real] | 1.6 | Linear mixing parameter for the magnetization density. |
| [`ANDERSEN PROB`](tags/ANDERSEN_PROB.md) | 0≤[real]≤1 | 0 | sets the collision probability for the Anderson thermostat (in case VASP was compiled with -Dtbdyn). |
| [`ANTIRES`](tags/ANTIRES.md) | 0 1 2 | 0 | determines whether the Tamm-Dancoff approximation is used or not. |
| [`APACO`](tags/APACO.md) | [real] | 10 | sets the maximum distance in the evaluation of the pair-correlation function (in Å). |
| [`BANDGAP`](tags/BANDGAP.md) | COMPACT WEIGHT KPOINT | COMPACT | determines the verbosity for reporting the bandgap to the OUTCAR file. Only the first character is significant. |
| [`BEXT`](tags/BEXT.md) | [real] ( [real] [real] ) | 0.0 if ISPIN =2 = 3*0.0 if LNONCOLLINEAR =.TRUE. = N/A else | Specifies an external magnetic field in eV. |
| [`BEXX`](tags/BEXX.md) | [real] | 1 if LHFCALC =.TRUE. | specifies the fraction of short-range exact exchange in range-separated hybrid-functionals constructed with .TRUE. |
| [`BMIX`](tags/BMIX.md) | [real] | 1.0 | sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1). |
| [`BMIX MAG`](tags/BMIX_MAG.md) | [real] | 1.0 | Sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1) for the magnetization density. |
| [`BPARAM`](tags/BPARAM.md) | [real] | 6.3 | The tag specifies the value of the parameter $b$ in the kernel of the nonlocal rVV10 correlation functional. |
| [`BSEELECTRON`](tags/BSEELECTRON.md) | [real array] | — | sets the coordinates of the fixed electron of the exciton wavefunction |
| [`BSEHOLE`](tags/BSEHOLE.md) | [real array] | — | sets the coordinates of the fixed hole of the exciton wavefunction |
| [`BSEPREC`](tags/BSEPREC.md) | Low Medium High Accurate | Medium | Determines the precision of the time-evolution algorithm, where it controls the timestep and the number of steps, and the precision of the Lanczos algorithms, where it sets the convergence threshold for the dielectric... |
| [`CH AMPLIFICATION`](tags/CH_AMPLIFICATION.md) | [real] | 1.0 | This tag is used to scale (amplify) the calculated dielectric function within the supercell core-hole method and the BSE+GW method for core electrons. |
| [`CH LSPEC`](tags/CH_LSPEC.md) | [logical] | .FALSE. | This flag controls whether the dielecectric function using the supercell core-hole method is calculated or not. |
| [`CH NEDOS`](tags/CH_NEDOS.md) | [integer] | 1000 | This tag specifies the number of frequency (energy) grid points on the x-axis in the calculation of the dielectric function in the supercell core-hole method. |
| [`CH SIGMA`](tags/CH_SIGMA.md) | [real] | 0.3 | This tag specifies the width of the Gaussian broadening in eV of the imaginary dielectric function within the supercell core-hole method. |
| [`CHECKPOINT FD`](tags/CHECKPOINT_FD.md) | CONTINUE RESET NONE SINGLE | RESET | Enables a finite differences calculation to be restarted or split up into displacements. |
| [`CLL`](tags/CLL.md) | [integer] | 0 | selects the angular quantum number $l$ of the excited core electron when using >0. |
| [`CLN`](tags/CLN.md) | [integer] | 1 | selects the main quantum number $n$ of the excited core electron when using >0. |
| [`CLNT`](tags/CLNT.md) | [integer] | 1 | selects the type of the excited atoms in XAS calculations with >0. |
| [`CLZ`](tags/CLZ.md) | [real] | 0 | selects a fractional or the full electron charge for the core hole in the core-excitation calculations with 2. |
| [`CMBJ`](tags/CMBJ.md) | [real (array)] | calculated self-consistently | defines the $c$ parameter in the MBJ potential. |
| [`CMBJA`](tags/CMBJA.md) | [real] | −0.012 if METAGGA =MBJ = 0.488 if METAGGA =LMBJ | sets the $\alpha$ parameter in the MBJ and LMBJ potentials. |
| [`CMBJB`](tags/CMBJB.md) | [real] | 1.023 if METAGGA =MBJ = 0.5 if METAGGA =LMBJ | sets the $\beta$ parameter in the MBJ and LMBJ potentials. |
| [`CMBJE`](tags/CMBJE.md) | [real] | 0.5 | sets the $e$ parameter in the MBJ and local MBJ potentials. |
| [`CPARAM`](tags/CPARAM.md) | [real] | 0.0093 | The tag allows to specify the value of the parameter $C$ in the kernel of the nonlocal rVV10 correlation functional. |
| [`CSHIFT`](tags/CSHIFT.md) | [real] | 0.1 for LOPTICS = OMEGAMAX *1.3 / max( NOMEGA ,40) for GW calculations = 0.1 for BSE calculations / Casida TDDFT calculations = 0.1 for Time Evolution TDDFT calculations | sets a Lorentzian broadening in eV of the dielectric tensor via the complex shift η in the Kramers-Kronig transformation of the response function. |
| [`CUTOFF MU`](tags/CUTOFF_MU.md) | [real] ( [real] ) | 0.8 * Fermi level of a system with NUM_WANN orbitals occupied | specifies the energy cutoff $\mu$ in eV for the function specified by. |
| [`CUTOFF SIGMA`](tags/CUTOFF_SIGMA.md) | [real] ( [real] ) | 0.1 | specifies the broadening $\sigma$ in eV for the cutoff function specified by. |
| [`CUTOFF TYPE`](tags/CUTOFF_TYPE.md) | erfc gaussian fermi num_wann | erfc | chooses the type of cutoff function to be used before performing the singular-value decomposition (SVD) of the initial projections matrix. |
| [`DEG THRESHOLD`](tags/DEG_THRESHOLD.md) | [real] | $2 \times 10^{-3}$ | specifies whether two eigenvalues should be treated as degenerate during clustering of orbitals in the linear response code. is specified in units of eV. |
| [`DEPER`](tags/DEPER.md) | [real] | 0.3 | specifies a relative stopping criterion for the optimization of an eigenvalue. |
| [`DFTD4 MODEL`](tags/DFTD4_MODEL.md) | [string] | D4 | defines the model in the DFT-D4 method. |
| [`DFTD4 XC`](tags/DFTD4_XC.md) | [string] | The functional set by the GGA , METAGGA or XC tag. | sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D4 method implemented in the DFT-D4 package. |
| [`DIMER DIST`](tags/DIMER_DIST.md) | [real] | 0.01 | The flag defines the step size for the numerical differentiation (in $\AA$) for the. |
| [`DIPOL`](tags/DIPOL.md) | [real array] | — | specifies the center of the cell in direct lattice coordinates with respect to which the total dipole-moment in the cell is calculated. |
| [`DQ`](tags/DQ.md) | [real] | 0.001 | step size for the finite difference k-space derivative in the linear response calculation of chemical shifts. |
| [`EBREAK`](tags/EBREAK.md) | [real] | EDIFF / NBANDS /4 | specifies an absolute stopping criterion for the optimization of an eigenvalue. |
| [`EDIFF`](tags/EDIFF.md) | [real] | 10^{-4} | specifies the global break condition for the electronic SC-loop. is specified in units of eV. |
| [`EDIFFG`](tags/EDIFFG.md) | [real] | EDIFF ×10 | defines the break condition for the ionic relaxation loop. |
| [`EFERMI`](tags/EFERMI.md) | MIDGAP LEGACY [real] | LEGACY | Defines how the Fermi energy is calculated in VASP. It is recommended to use EFERMI MIDGAP. |
| [`EFERMI NEDOS`](tags/EFERMI_NEDOS.md) | [integer] | 21 | Number of Gauss–Legendre integration points used to evaluate the Fermi–Dirac distribution and determine the Fermi level at finite temperature using the tetrahedron method only with. |
| [`EFIELD`](tags/EFIELD.md) | [real] | — | controls the magnitude of the applied electric force field. |
| [`EFIELD PEAD`](tags/EFIELD_PEAD.md) | [real array] | 3*0.01 if LCALCEPS =.TRUE. = 3*0.0 else | specifies the homogeneous electric force field in the electric enthalpy functional used to compute the self-consistent response to finite electric fields. is specified in units of eV/Å. |
| [`EFOR`](tags/EFOR.md) | [real array] | 3 * NIONS * 0.0 | sets external forces in eV/Å on each atom in the cartesian x-, y-, and z-directions. The order of the ions is equivalent to the order in the file, and for each ion, x-, y-, and z-components have to be given. |
| [`EINT`](tags/EINT.md) | [real1] [real2] [real1] | not set | sets the energy interval for bands contributing to the calculation of the partial charge density in eV. |
| [`ELPH DECOMPOSE`](tags/ELPH_DECOMPOSE.md) | [string] | VDPR | Chooses which contributions to include in the computation of the electron-phonon matrix elements. |
| [`ELPH DRIVER`](tags/ELPH_DRIVER.md) | el mels | el | Chooses which driver to use for electron-phonon calculations. |
| [`ELPH FERMI NEDOS`](tags/ELPH_FERMI_NEDOS.md) | [integer] | 501 | Number of Gauss–Legendre integration points used to evaluate the Fermi–Dirac distribution and determine the electronic Fermi level at finite temperature in the context of electron–phonon (el–ph) coupling calculations. |
| [`ELPH IGNORE IMAG PHONONS`](tags/ELPH_IGNORE_IMAG_PHONONS.md) | [logical] | .FALSE. | If enabled, VASP ignores imaginary phonon frequencies during electron-phonon calculations. |
| [`ELPH ISMEAR`](tags/ELPH_ISMEAR.md) | -15 -14 -5 -4 -1 0 [integer]>0 | 0 | Chooses the smearing method to determine the fermi level and chemical potential before an electron-phonon calculation. |
| [`ELPH KSPACING`](tags/ELPH_KSPACING.md) | [real] | 0.5 | The tag determines the k point mesh if the file is not present. |
| [`ELPH LR`](tags/ELPH_LR.md) | [integer] | 1 | Controls the treatment of the long-range part of the electron-phonon potential. |
| [`ELPH MODE`](tags/ELPH_MODE.md) | [string] | — | Meta tag that selects reasonable defaults for electron-phonon calculations |
| [`ELPH NBANDS`](tags/ELPH_NBANDS.md) | [integer] | NBANDS | Number of bands to compute on the dense k point grid for the electron-phonon driver |
| [`ELPH NBANDS SUM`](tags/ELPH_NBANDS_SUM.md) | [integer array] | ELPH_NBANDS | Number of intermediate states to include in the computation of the phonon-induced electron self-energy. |
| [`ELPH POT FFT MESH`](tags/ELPH_POT_FFT_MESH.md) | [real real real] | — | Specifies the FFT mesh for mapping the electron-phonon potential to the primitive cell. |
| [`ELPH POT GENERATE`](tags/ELPH_POT_GENERATE.md) | [logical] | False | Calculates the electron-phonon potential from finite atomic displacements. |
| [`ELPH POT LATTICE`](tags/ELPH_POT_LATTICE.md) | [3x3 real] | — | Allows specifying an alternative primitive cell for the mapping of the electron-phonon potential. |
| [`ELPH PREPARE`](tags/ELPH_PREPARE.md) | [logical] | .FALSE. | Writes the potential, the force-constants and other information related to electron-phonon interactions to the file. |
| [`ELPH RUN`](tags/ELPH_RUN.md) | [logical] | .false. | Select whether to run and electron-phonon calculation. |
| [`ELPH SCATTERING APPROX`](tags/ELPH_SCATTERING_APPROX.md) | [string] | SERTA MRTA_LAMBDA | Select which type of approximation is used to compute the electron scattering lifetimes due to electron-phonon coupling |
| [`ELPH SELFEN BAND START`](tags/ELPH_SELFEN_BAND_START.md) | [real] | 1 | Compute the electron self-energy due to electron-phonon coupling only for bands with indices starting from. |
| [`ELPH SELFEN BAND START KP`](tags/ELPH_SELFEN_BAND_START_KP.md) | [integer] | -1 | Index of the first $k'$ band included in the electron self-energy sum; -1 uses all bands, and -2 activates automatic determination based on energy conservation. |
| [`ELPH SELFEN BAND STOP`](tags/ELPH_SELFEN_BAND_STOP.md) | [real] | ELPH_NBANDS | Compute the electron self-energy due to electron-phonon coupling only for bands with indices until. |
| [`ELPH SELFEN BAND STOP KP`](tags/ELPH_SELFEN_BAND_STOP_KP.md) | [integer] | -1 | Index of the last $k'$ band included in the electron self-energy sum; -1 uses all bands up to, and -2 activates automatic determination based on energy conservation. |
| [`ELPH SELFEN BROAD TOL`](tags/ELPH_SELFEN_BROAD_TOL.md) | [real] | 1e-6 | defines the fraction of the total weight of the broadening function (derived from the imaginary part of the electron self-energy) that is excluded when setting the energy window beyond which the delta function is cons... |
| [`ELPH SELFEN CARRIER DEN`](tags/ELPH_SELFEN_CARRIER_DEN.md) | [real array] | 0.0 | List of additional carrier densities in units of $cm^{-3}$ at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN CARRIER DEN RANGE`](tags/ELPH_SELFEN_CARRIER_DEN_RANGE.md) | [real array] | — | List of carrier density ranges in logarithmic scale (in $cm^{-3}$) at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN CARRIER PER CELL`](tags/ELPH_SELFEN_CARRIER_PER_CELL.md) | [real array] | 0.0 | List of additional number of carriers for which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN DELTA`](tags/ELPH_SELFEN_DELTA.md) | [real array] | 0.01 | Complex imaginary shift to use when computing the self-energy due to electron-phonon coupling. |
| [`ELPH SELFEN DW`](tags/ELPH_SELFEN_DW.md) | [logical] | .FALSE. | Controls whether the Debye-Waller contribution is included in the calculation of the phonon-induced electron self-energy. |
| [`ELPH SELFEN ENERGY WINDOW`](tags/ELPH_SELFEN_ENERGY_WINDOW.md) | [real, real] | 0.0 0.0 | Specifies the energy window (in eV) around the band edges within which the electron-phonon self-energy is computed. |
| [`ELPH SELFEN FAN`](tags/ELPH_SELFEN_FAN.md) | [logical] | .FALSE. | Controls whether the Fan-Migdal contribution is included in the calculation of the phonon-induced electron self-energy. |
| [`ELPH SELFEN G SKIP`](tags/ELPH_SELFEN_G_SKIP.md) | [logical] | .FALSE. | Skip the computation of the electron-phonon matrix elements and instead assume their numerical value is 1. |
| [`ELPH SELFEN GAPS`](tags/ELPH_SELFEN_GAPS.md) | [logical] | .FALSE. | Find the direct and indirect gaps and the valence and conduction Kohn-Sham states that form it and select to compute their self-energy due to electron-phonon coupling. |
| [`ELPH SELFEN IKPT`](tags/ELPH_SELFEN_IKPT.md) | [real array] | All k-points | Compute the electron self-energy due to electron-phonon for a list of k-points specified by their index in the irreducible Brillouin zone generated from. |
| [`ELPH SELFEN IMAG SKIP`](tags/ELPH_SELFEN_IMAG_SKIP.md) | [logical] | .FALSE. | Use the tetrahedron method to skip the computation of electron-phonon matrix elements for which the energy-conserving delta functions are zero. |
| [`ELPH SELFEN KPTS`](tags/ELPH_SELFEN_KPTS.md) | [real array] | All k-points | Computes the electron self-energy due to electron-phonon for a list of k-points specified by their fractional coordinates. |
| [`ELPH SELFEN MU`](tags/ELPH_SELFEN_MU.md) | [real array] | 0.0 | List of chemical potentials at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN MU RANGE`](tags/ELPH_SELFEN_MU_RANGE.md) | [real array] | — | List of the range of chemical potentials (in eV) at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN NW`](tags/ELPH_SELFEN_NW.md) | [integer] | 1 | Number of energies to use when computing the phonon-induced electron self-energy. |
| [`ELPH SELFEN STATIC`](tags/ELPH_SELFEN_STATIC.md) | [logical] | .FALSE. | Activates the adiabatic approximation for the phonon-induced electron self-energy. |
| [`ELPH SELFEN TEMPS`](tags/ELPH_SELFEN_TEMPS.md) | [real array] | 0 100 200 300 400 500 | List of temperatures for which to compute the electron self-energy due to electron-phonon coupling. |
| [`ELPH SELFEN TEMPS RANGE`](tags/ELPH_SELFEN_TEMPS_RANGE.md) | [real array] | — | The range of temperatures (in K) at which to compute the phonon-mediated electron self-energy and transport coefficients. |
| [`ELPH SELFEN WRANGE`](tags/ELPH_SELFEN_WRANGE.md) | [real] | 0 | Together with specifies the energy window in which to evaluate the phonon-induced electron self-energy. |
| [`ELPH TRANSPORT`](tags/ELPH_TRANSPORT.md) | [logical] | .FALSE. | Activates transport calculation involving electron-phonon coupling |
| [`ELPH TRANSPORT DFERMI TOL`](tags/ELPH_TRANSPORT_DFERMI_TOL.md) | [real] | 1e-6 | choose the fraction of the integral weight of the derivative of the Fermi–Dirac distribution that is excluded when defining the energy window for the Onsager coefficients. Must be between 0 and 1, and is only used whe... |
| [`ELPH TRANSPORT DRIVER`](tags/ELPH_TRANSPORT_DRIVER.md) | [integer] | 2 | choose method to compute the Onsager coefficients, which are then used to compute the transport coefficients. |
| [`ELPH TRANSPORT EMAX`](tags/ELPH_TRANSPORT_EMAX.md) | [real] | — | Upper bound of the energy window in which states are considered for transport calculations. |
| [`ELPH TRANSPORT EMAX PLOT`](tags/ELPH_TRANSPORT_EMAX_PLOT.md) | [real] | \max(\varepsilon_{n\mathbf{k}}) +5 | Specifies the maximum energy (in eV) to be considered when computing the transport distribution function for plotting. |
| [`ELPH TRANSPORT EMIN`](tags/ELPH_TRANSPORT_EMIN.md) | [real] | — | Lower bound of the energy window in which states are considered for transport calculations. |
| [`ELPH TRANSPORT EMIN PLOT`](tags/ELPH_TRANSPORT_EMIN_PLOT.md) | [real] | \min(\varepsilon_{n\mathbf{k}}) -5 | Specifies the minimum energy (in eV) to be considered when computing the transport distribution function for plotting. |
| [`ELPH TRANSPORT NEDOS PLOT`](tags/ELPH_TRANSPORT_NEDOS_PLOT.md) | [integer] | -1 | Specifies the number of energy points used to sample the transport distribution function for plotting. |
| [`ELPH USEBLAS`](tags/ELPH_USEBLAS.md) | [logical] | .TRUE. | Toggles the use of BLAS routines for computing electron-phonon matrix elements. |
| [`ELPH USERECIP`](tags/ELPH_USERECIP.md) | logical | .FALSE. | Computes electron-phonon matrix elements in reciprocal space instead of real space. |
| [`ELPH WF CACHE MB`](tags/ELPH_WF_CACHE_MB.md) | real | 1000 | Maximum memory (in MB) allocated for caching wavefunctions during electron-phonon matrix element calculations. |
| [`ELPH WF CACHE PREFILL`](tags/ELPH_WF_CACHE_PREFILL.md) | logical | .TRUE. | Pre-fills the wavefunction cache before the main electron-phonon loop begins. |
| [`ELPH WF COMM OPT`](tags/ELPH_WF_COMM_OPT.md) | [integer] | 0 | Selects the MPI communication pattern used to exchange orbitals between different MPI ranks. |
| [`ELPH WF REDISTRIBUTE`](tags/ELPH_WF_REDISTRIBUTE.md) | [logical] | .FALSE. | After computing the electronic states, they are redistributed among the CPUs such that the workload to compute the electron self-energy is similar among the different CPUs. |
| [`ELPH WRITE HDF5VEL`](tags/ELPH_WRITE_HDF5VEL.md) | [logical] | .FALSE. | If set, writes the electron group velocities to the file. |
| [`ELPH WRITE TEXTVEL`](tags/ELPH_WRITE_TEXTVEL.md) | [logical] | .FALSE. | If set, writes the electron group velocities to a human-readable text file. |
| [`EMAX`](tags/EMAX.md) | [real] | highest KS eigenvalue + \Delta | specifies the upper boundary of the energy range for the evaluation of the electronic density of states (DOS). |
| [`EMIN`](tags/EMIN.md) | [real] | lowest KS eigenvalue - \Delta | specifies the lower boundary of the energy range for the evaluation of the electronic density of states (DOS). |
| [`ENAUG`](tags/ENAUG.md) | [real] | largest EAUG read from the POTCAR file | Specifies the cutoff energy of the plane-wave representation of the augmentation charges in eV. |
| [`ENCUT`](tags/ENCUT.md) | [real] | largest ENMAX in the POTCAR file | specifies the energy cutoff for the plane-wave basis set in eV. |
| [`ENCUTFOCK`](tags/ENCUTFOCK.md) | [real] | none | The tag sets the energy cutoff that determines the FFT grids used by the Hartree-Fock routines. |
| [`ENCUTGW`](tags/ENCUTGW.md) | [real] | 2/3 ENCUT | The tag sets the energy cutoff for the response function. It controls the basis set for the response functions in exactly the same manner as does for the orbitals. |
| [`ENCUTGWSOFT`](tags/ENCUTGWSOFT.md) | [real] | ENCUTGW \times 0.8 for ALGO = ACFDT = ENCUTGW \times 0.8 as of VASP.6.3 = ENCUTGW else Important: For vasp.6.3 and later releases ENCUTGWSOFT always defaults to ENCUTGW \times 0.8 . Descprition: The flag ENCUTGWSOFT s... | Descprition: The flag sets the energy cutoff for the response function, such that it allows to truncate the Coulomb kernel slowly between the energy specified by and using a cosine window function. |
| [`ENCUTLR`](tags/ENCUTLR.md) | [real] | 50 eV | Reciprocal space cutoff for the treatment of the long-range contribution. |
| [`ENINI`](tags/ENINI.md) | [real] | ENCUT | controls the cutoff during the initial (steepest descent) phase for 48. |
| [`EPSILON`](tags/EPSILON.md) | [real] | 1 | sets the dielectric constant of the medium. |
| [`ESTOP`](tags/ESTOP.md) | [real] | 0.05 | specifies the stop condition for stochastic MP2. |
| [`EVENONLY`](tags/EVENONLY.md) | .TRUE..FALSE. | .FALSE. | .TRUE. selects a subset of k-points for the representation of the Fock exchange potential, with C_{1}=C_{2}=C_{3}=1, and n_{1}+n_{2}+n_{3} even. |
| [`EVENONLYGW`](tags/EVENONLYGW.md) | [logical] | .FALSE. | allows to restrict the k-points in the evaluation of response functions (in) to even values. |
| [`EWALD CUTOFF`](tags/EWALD_CUTOFF.md) | [real] | 4.0 | sets the unified cutoff radius for the Ewald summation of the electrostatic interaction. It controls both the number of cells that contribute (in real space) as well as the number of G-vectors that are considered (in ... |
| [`FBIAS A`](tags/FBIAS_A.md) | [real (array)] | — | Defines the step height for the bias potential in $eV$. |
| [`FBIAS D`](tags/FBIAS_D.md) | [real (array)] | — | Sets the slope of the bias potential. |
| [`FBIAS R0`](tags/FBIAS_R0.md) | [real (array)] | — | Defines the half-step position for the bias potential. |
| [`FERDO`](tags/FERDO.md) | [real array] | — | sets the occupancies of the states in the down-spin channel for -2 and 2. |
| [`FERWE`](tags/FERWE.md) | [real array] | — | sets the occupancies of the states for -2. |
| [`FINDIFF`](tags/FINDIFF.md) | [integer] | 1 | Defines whether a forward (1) or a central (2) difference formula for the numerical differentiation to compute the curvature along the dimer direction is used in the improved dimer method. |
| [`FMP ACTIVE`](tags/FMP_ACTIVE.md) | logical (aray) | NIONS * False | Select which atom types in the -file participate in swapping within the Müller-Plathe method. |
| [`FMP DIRECTION`](tags/FMP_DIRECTION.md) | 1 2 3 | 3 | Index of the lattice vector $\mathbf{a}_i$ along which the temperature gradient is created in the (Müller-Plathe method). |
| [`FMP PERIOD`](tags/FMP_PERIOD.md) | integer | 10 | Number of time steps between two swapping events in the Müller-Plathe method. |
| [`FMP SNUMBER`](tags/FMP_SNUMBER.md) | integer | 10 | Number of slabs perpendicular to the temperature gradient in the Müller-Plathe method. |
| [`FMP SWAPNUM`](tags/FMP_SWAPNUM.md) | integer | 1 | Number of pairs that are exchanged in a single swapping event in the Müller-Plathe method. |
| [`FOCKCORR`](tags/FOCKCORR.md) | 1 2 | 2 if LMAXFOCKAE >0 = 1 else | The tag determines how the Coulomb convergence corrections are applied. |
| [`GAMMA VDW`](tags/GAMMA_VDW.md) | [real] | 1.12 for IVDW_NL =3 or = 1.29 for IVDW_NL =4 | Specify $\gamma$ in vdW-DF3-opt1/vdW-DF3-opt2. |
| [`GGA`](tags/GGA.md) | [string] | The functional specified by LEXCH in the POTCAR if METAGGA and XC are also not specified. | Selects a LDA or GGA exchange-correlation functional. |
| [`GGA COMPAT`](tags/GGA_COMPAT.md) | .TRUE..FALSE. | .TRUE. | If set to .FALSE., this tag restores the full lattice symmetry for gradient-corrected functionals. |
| [`HFALPHA`](tags/HFALPHA.md) | [real] | 6/sqrt( ENMAX )/(2π) if HFRCUT is 0 | sets the decay constant used in the method of Massida, Posternak, and Baldereschi, which is activated by 0. |
| [`HFLMAX`](tags/HFLMAX.md) | [integer] | 4 | To be compatible w.r.t. old releases, VASP also reads the flag to the same effect as. |
| [`HFRCUT`](tags/HFRCUT.md) | [real] | 0 | specifies how the Coulomb kernel is approximated at G=0 when the Fock energy and the exchange potential are evaluated. |
| [`HFSCREEN`](tags/HFSCREEN.md) | [real] | 0 (none) | (in Å^{-1}) specifies the range-separation parameter in range-separated hybrid functionals. |
| [`HILLS BIN`](tags/HILLS_BIN.md) | [Integer] | NSW | sets the number of steps after which the bias potential is updated in a metadynamics run (in case VASP was compiled with -Dtbdyn). |
| [`HILLS H`](tags/HILLS_H.md) | [Real] | 10^{-3} | specifies the height of the Gaussian hill (in eV) used in metadynamics (in case VASP was compiled with -Dtbdyn). |
| [`HILLS W`](tags/HILLS_W.md) | [Real] | 10^{-3} | specifies the width of the Gaussian hill (in units of the corresponding collective variable) used in metadynamics (in case VASP was compiled with -Dtbdyn). |
| [`HITOLER`](tags/HITOLER.md) | [real] | 5\times10^{-5} | specifies the convergence parameter for the iterative Hirschfeld partitioning in the Tkatchenko-Scheffler method. |
| [`I CONSTRAINED M`](tags/I_CONSTRAINED_M.md) | 1 2 4 | none | switches on the constrained local moments approach. |
| [`IALGO`](tags/IALGO.md) | -1 2-4 5-8 15-18 28 38 44-48 53-58 | 8 for VASP.4.4 and older = 38 else (if ALGO is not set) | selects the algorithm to optimize the orbitals. |
| [`IALL IN ONE`](tags/IALL_IN_ONE.md) | — | 1 for LALL_IN_ONE =.TRUE. or NBANDS <0 = -1 for LALL_IN_ONE =.FALSE. | >0 enables the all-in-one mode for many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations\|[EV]GW0[R]]], GWR. |
| [`IBAND`](tags/IBAND.md) | [integer array] | not set | sets a list of bands that contribute to calculating the partial charge density. |
| [`IBRION`](tags/IBRION.md) | -1 0 1 2 3 5 6 7 8 11 12 40 44 | -1 for NSW =−1 or 0 = 0 else | determines how the crystal structure changes during the calculation: no update |
| [`IBSE`](tags/IBSE.md) | 0 1 2 3 | 2 | can be used to select the algorithm for solving the Bethe-Salpeter or Casida equation. |
| [`ICHARG`](tags/ICHARG.md) | 0 1 2 4 5 | 2 if ISTART =0 = 0 else | determines how VASP constructs the initial charge density. |
| [`ICHIBARE`](tags/ICHIBARE.md) | 1 2 3 | 1 | determines the order of the finite difference stencil used to calculate the magnetic susceptibility. |
| [`ICORELEVEL`](tags/ICORELEVEL.md) | 0 1 2 | 0 | controls whether the core energies are explicitly calculated or not and how they are calculated. |
| [`IDIPOL`](tags/IDIPOL.md) | 1 2 3 4 | IDIPOL | switches on monopole/dipole and quadrupole corrections to the total energy in a specific direction (1-3) or all directions (4). If the system is charged, monopole corrections are also calculated. |
| [`IEPSILON`](tags/IEPSILON.md) | 1 2 3 4 | IEPSILON | determines along which Cartesian direction the E field is applied. |
| [`IFC ASR`](tags/IFC_ASR.md) | [integer] | 1 | If positive, enforces the acoustic sum rule on the interatomic force constants during an electron-phonon calculation. |
| [`IFC LR`](tags/IFC_LR.md) | [integer] | 1 | Controls the treatment of the long-range part of the interatomic force constants during electron-phonon calculations. |
| [`IGPAR`](tags/IGPAR.md) | 1 2 3 | IGPAR | This tag specifies the socalled parallel or $\mathbf{G}_{\parallel}$ direction in the integration over the reciprocal space unit cell needed for. |
| [`IMAGE 1`](tags/IMAGE_1.md) | block construct | None | Group settings for calculations using. |
| [`IMAGES`](tags/IMAGES.md) | [integer] | 0 | Defines the number of VASP calculations in separate directories, (e.g., 01, 02, 03, etc.) for nudged elastic band calculations, parallel tempering, and thermodynamic integration. |
| [`IMIX`](tags/IMIX.md) | 0 1 2 4 | 4 | specifies the type of density mixing. |
| [`INCREM`](tags/INCREM.md) | [real array] | 0 | controls the transformation velocity in the slow-growth approach (in case VASP was compiled with -Dtbdyn). |
| [`INIMIX`](tags/INIMIX.md) | 0 1 2 | 1 | Determines the functional form of the initial mixing matrix in the Broyden scheme (4). |
| [`INIWAV`](tags/INIWAV.md) | 0 1 | 1 | Specifies how to set up the initial orbitals in case. |
| [`INMRPRINT`](tags/INMRPRINT.md) | -1 0 1 | 0 | Determines the verbosity of the NMR output. |
| [`INTERACTIVE`](tags/INTERACTIVE.md) | [logical] | .FALSE. | enables an interactive mode in which a series of structures is piped into VASP via stdin. |
| [`IPEAD`](tags/IPEAD.md) | 1 2 3 4 | 4 | specifies the order of the finite difference stencil used to compute the derivative of the cell-periodic part of the orbitals w.r.t. k, \|∇_{k}u_{nk}⟩ (.TRUE.), and the derivative of the polarization w.r.t. the orbita... |
| [`IRC DELTA0`](tags/IRC_DELTA0.md) | real | 0.0015 | Defines the tolerance factor $\Delta_0$ in Å used in the. |
| [`IRC DIRECTION`](tags/IRC_DIRECTION.md) | -1 1 | 1 | Defines the direction of the initial displacement of the initial transition-state structure in IRC calculations. |
| [`IRC MAXSTEP`](tags/IRC_MAXSTEP.md) | real | 3.000 | Upper limit for the step size (in fs). |
| [`IRC MINSTEP`](tags/IRC_MINSTEP.md) | real | 0.0250 | Lower limit for the step size (in fs). |
| [`IRC STOP`](tags/IRC_STOP.md) | integer | 20 | Sets the number of steps in which the energy must monotonously increase before an IRC calculation terminates. |
| [`IRC VNORM0`](tags/IRC_VNORM0.md) | real | 0.002 | The constant velocity vector (in Å/fs) in an IRC calculation. |
| [`ISEARCH`](tags/ISEARCH.md) | 0 1 | 0 | Controls the line-search algorithm used during the direct minimization of the electronic structure (). |
| [`ISIF`](tags/ISIF.md) | 0 1 2 3 4 5 6 7 8 | 0 for IBRION = 0 (molecular dynamics) or LHFCALC = .TRUE. (hybrid functionals) = 2 else | Determines if the stress tensor is calculated and which ionic degrees of freedom are varied. |
| [`ISMEAR`](tags/ISMEAR.md) | -15 -14 -5 -4 -3 -2 -1 0 [integer]>0 | 1 | determines how the partial occupancies f_{nk} are set for each orbital. determines the width of the smearing in eV. |
| [`ISPIN`](tags/ISPIN.md) | 1 2 | 1 | specifies whether a calculation is performed with or without spin polarization. |
| [`ISTART`](tags/ISTART.md) | 0 1 2 3 | 1 if a WAVECAR file exists = 0 else | determines whether or not to read the file. |
| [`ISYM`](tags/ISYM.md) | -1 0 1 2 3 | 1 if VASP runs with USPPs = 3 if LHFCALC =.TRUE. = 2 else | determines the way VASP treats symmetry. |
| [`IVDW`](tags/IVDW.md) | [integer] | 0 (no correction) | specifies a vdW dispersion term of the atom-pairwise or many-body type. |
| [`IVDW NL`](tags/IVDW_NL.md) | [integer] | 1 for a GGA = 2 for a METAGGA | allows to select the kernel of the nonlocal van der Waals part of a functional (available as of VASP.6.4.0). |
| [`IWAVPR`](tags/IWAVPR.md) | 0 1 2 3 10 11 12 13 | 12 if IBRION =0 (MD) and 11 (relaxation, on-the-fly machine learning MD) = 0 else (static calculation) | determines how orbitals and/or charge densities are extrapolated from one ionic configuration to the next configuration. |
| [`K MULTIPLY`](tags/K_MULTIPLY.md) | [integer array] | -1 -1 -1 if not set in INCAR | sets the per-direction k-point grid multiplier for downsampling from a denser |
| [`KBLOCK`](tags/KBLOCK.md) | [integer] | NSW | After * ionic steps the averaged pair-correlation function and DOS are written to the files and. More details can be found on the page describing the tag. |
| [`KERNEL TRUNCATION/FACTOR`](tags/KERNEL_TRUNCATION_FACTOR.md) | real | $\sqrt{3}$ if KERNEL_TRUNCATION/IDIMENSIONALITY = 0 = 1 if KERNEL_TRUNCATION/IDIMENSIONALITY = 2 | Determines the spatial extent of the truncated Coulomb interaction relative to the computational cell dimension along the truncation direction. |
| [`KERNEL TRUNCATION/IDIMENSIONALITY`](tags/KERNEL_TRUNCATION_IDIMENSIONALITY.md) | 0 2 3 | 3 | Specifies the boundary condition used to compute the hartree and ionic potential. |
| [`KERNEL TRUNCATION/IPAD`](tags/KERNEL_TRUNCATION_IPAD.md) | integer | 3 if KERNEL_TRUNCATION/IDIMENSIONALITY = 0 = 2 if KERNEL_TRUNCATION/IDIMENSIONALITY = 2 | controls the padding strategy used for the Coulomb kernel truncation in reciprocal space. Padding defines how much additional empty space is introduced around the charge density before applying truncation. This affect... |
| [`KERNEL TRUNCATION/ISURFACE`](tags/KERNEL_TRUNCATION_ISURFACE.md) | 1 2 3 | KERNEL_TRUNCATION/ISURFACE | Specifies the non-periodic dimension when performing calculations with the Coulomb-kernel-truncation method for 2D materials. |
| [`KERNEL TRUNCATION/LCOARSEN`](tags/KERNEL_TRUNCATION_LCOARSEN.md) | .True..False. | .False. | Coarsen the charge density before padding to speed up the computation of the local potential in the Coulomb-kernel-truncation method. |
| [`KERNEL TRUNCATION/LTRUNCATE`](tags/KERNEL_TRUNCATION_LTRUNCATE.md) | .True..False. | .False. | Truncates the Coulomb kernel to remove electrostatic interactions along non-periodic dimensions. |
| [`KGAMMA`](tags/KGAMMA.md) | [logical] | .TRUE. | Whether the automatically generated k-point mesh is centered at the $\Gamma$ point. |
| [`KPAR`](tags/KPAR.md) | [integer] | 1 | determines the number of k-points that are to be treated in parallel (available as of VASP.5.3.2). Also, is used as parallelization tag for Laplace transformed MP2 calculations. |
| [`KPOINT BSE`](tags/KPOINT_BSE.md) | [integer] (optionally [integer],[integer],[integer]) | — | specifies the k-point index at which VASP calculates the dielectric matrix. |
| [`KPOINTS OPT MODE`](tags/KPOINTS_OPT_MODE.md) | 0 1 2 | 1 | Selects which diagonalization algorithm to use for the optional k-points driver |
| [`KPOINTS OPT NKBATCH`](tags/KPOINTS_OPT_NKBATCH.md) | [integer] | Number of k-points in the irreducible Brillouin zone of the self-consistent calculation. | determines the size of the batch of k-points for the KPOINTS_OPT driver. |
| [`KPUSE`](tags/KPUSE.md) | [integer array] | not set | sets a list of k points that contribute to calculating the partial charge density. |
| [`KSPACING`](tags/KSPACING.md) | [real] | 0.5 | Spacing between k points in automatically generated mesh if the file is not present. |
| [`KSPACING OPT`](tags/KSPACING_OPT.md) | [real] | 0.5 | Spacing between k points in the automatically generated mesh for the driver if the file is not present. |
| [`LADDER`](tags/LADDER.md) | [logical] | .NOT. LRPA | Controls whether the ladder diagrams are included in the calculation. Note that the default for and therefore LADDER is somewhat convoluted; so better to always double-check the file whether VASP behaves as expected. ... |
| [`LAECHG`](tags/LAECHG.md) | .TRUE..FALSE. | .FALSE. | when .TRUE. the all-electron charge density will be reconstructed explicitly and written to files. |
| [`LALL IN ONE`](tags/LALL_IN_ONE.md) | .FALSE..TRUE. | .FALSE. for NBANDS >0 = .TRUE. for NBANDS <0 | .TRUE. enables the all-in-one mode for many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations\|[EV]GW0[R]]], GWR. |
| [`LAMBDA`](tags/LAMBDA.md) | [real] | 0 | sets the weight with which the penalty terms of the constrained local moment approach enter into the total energy expression and the Hamiltonian. |
| [`LANCZOSTHR`](tags/LANCZOSTHR.md) | [real] | 10^{-3} | is used by the BSE Lanczos algorithm to stop the iterative procedure, once the dielectric function has reached numerical convergence. |
| [`LANGEVIN GAMMA`](tags/LANGEVIN_GAMMA.md) | [Real array] | NTYP×0 | specifies the friction coefficients (in ps^{-1}) for atomic degrees-of-freedom when using a Langevin thermostat (in case VASP was compiled with -Dtbdyn). |
| [`LANGEVIN GAMMA L`](tags/LANGEVIN_GAMMA_L.md) | [Real] | 0 | specifies the friction coefficient (in ps^{-1}) for lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with -Dtbdyn). |
| [`LASPH`](tags/LASPH.md) | .TRUE..FALSE. | .FALSE. | include non-spherical contributions related to the gradient of the density in the PAW spheres. |
| [`LASYNC`](tags/LASYNC.md) | [logical] | .FALSE. | Controls the overlap in communication. |
| [`LATTICE CONSTRAINTS`](tags/LATTICE_CONSTRAINTS.md) | [logical][logical][logical] | — | Sets three boolean to selectively allow changes in the lattice vectors. |
| [`LBERRY`](tags/LBERRY.md) | [logical] | .FALSE. | This tag is used in the the evaluation of the Berry phase expression for the electronic polarization of an insulating system. |
| [`LBLUEOUT`](tags/LBLUEOUT.md) | .TRUE..FALSE. | .FALSE. | for .TRUE., VASP writes output for the free-energy gradient calculation to the file (in case VASP was compiled with -Dtbdyn). |
| [`LBONE`](tags/LBONE.md) | .TRUE..FALSE. | .FALSE. | adds the small B-component to the chemical shift tensor. |
| [`LCALCEPS`](tags/LCALCEPS.md) | .TRUE..FALSE. | .FALSE. | for .TRUE. the macroscopic ion-clamped static dielectric tensor, Born effective charge tensors, and the ion-clamped piezoelectric tensor of the system are determined from the response to finite electric fields. |
| [`LCALCPOL`](tags/LCALCPOL.md) | .TRUE..FALSE. | .FALSE. | .TRUE. switches on the evaluation of the Berry phase expressions for the macroscopic electronic polarization in accordance with the so-called Modern Theory of Polarization. |
| [`LCHARG`](tags/LCHARG.md) | [logical] | .True. | Determines whether the charge density is written. |
| [`LCHARGH5`](tags/LCHARGH5.md) | [logical] | LH5 | Determines whether the charge densities are written to. |
| [`LCHIMAG`](tags/LCHIMAG.md) | .TRUE..FALSE. | .FALSE. | Calculate the chemical shifts and magnetic susceptibility within linear response theory. |
| [`LCORR`](tags/LCORR.md) | [logical] | .TRUE. | Controls whether Harris corrections are calculated or not. |
| [`LDAU`](tags/LDAU.md) | .TRUE..FALSE. | .FALSE. | .TRUE. switches on DFT+U. |
| [`LDAUJ`](tags/LDAUJ.md) | [real array] | NTYP*0.0 | Sets the effective on-site exchange interactions (eV). |
| [`LDAUL`](tags/LDAUL.md) | [integer array] | NTYP*2 | specifies the $l$-quantum number for which the on-site interaction is added. |
| [`LDAUPRINT`](tags/LDAUPRINT.md) | 0 1 | 0 | controls the verbosity of a DFT+U calculation. |
| [`LDAUTYPE`](tags/LDAUTYPE.md) | 1 2 4 | 2 | specifies the DFT+U variant that will be used. |
| [`LDAUU`](tags/LDAUU.md) | [real array] | NTYP*0.0 | Sets the effective on-site Coulomb interactions (eV). |
| [`LDIAG`](tags/LDIAG.md) | [logical] | .TRUE. | Determines whether a subspace diagonalization is performed within the algorithm selected by or. |
| [`LDIPOL`](tags/LDIPOL.md) | .TRUE..FALSE. | .FALSE. | switches on corrections to the potential and forces. Can be applied for charged molecules and slabs or any system possessing a net dipole moment. |
| [`LDISENTANGLED`](tags/LDISENTANGLED.md) | [logical] | .FALSE. | Selects the disentanglement-cRPA method. |
| [`LDMATRIX`](tags/LDMATRIX.md) | .TRUE..FALSE. | .FALSE. | Computes the zero-field splitting (ZFS) matrix. |
| [`LDOWNSAMPLE`](tags/LDOWNSAMPLE.md) | [logical] | .FALSE. | selects a sub-grid of k-points defined in from |
| [`LEFG`](tags/LEFG.md) | .TRUE..FALSE. | .FALSE. | The computes the electric field gradient (EFG) at positions of the atomic nuclei. |
| [`LELF`](tags/LELF.md) | .TRUE..FALSE. | .FALSE. | determines whether to create an file or not. |
| [`LEPSILON`](tags/LEPSILON.md) | .TRUE..FALSE. | .FALSE. | .TRUE. determines the static dielectric matrix, ion-clamped piezoelectric tensor, and the Born effective charges using density functional perturbation theory. |
| [`LFINITE TEMPERATURE`](tags/LFINITE_TEMPERATURE.md) | [logical] | .FALSE. | switches on the finite-temperature formalism of many-body perturbation theory for adiabatic-connection-fluctuation-dissipation-theorem (ACFDT)/GW calculations. |
| [`LFOCKACE`](tags/LFOCKACE.md) | .TRUE..FALSE. | .TRUE. Default: LFOCKACE = .TRUE. for VASP.6 = N/A for VASP.5.X and older | determines whether the Adaptively Compressed Exchange Operator is used. |
| [`LFOCKAEDFT`](tags/LFOCKAEDFT.md) | [logical] | False most calculations = True optimized-potential methods with shape restoration active | Use the same charge augmentation for the Hartree and DFT exchange-correlation part as is used in the Fock exchange and the many-body methods beyond DFT, such as RPA and MP2. |
| [`LFOCKSTD`](tags/LFOCKSTD.md) | [logical] | False | Evaluate the exact exchange in RPA and GW calculations fully consistent with the standard treatment in HF calculations. |
| [`LFXC`](tags/LFXC.md) | .TRUE..FALSE. | .FALSE. | enables the (semi-)local exchange-correlation kernel in Casida and time-evolution TDDFT calculations. |
| [`LH5`](tags/LH5.md) | [logical] | .FALSE. | determines whether the output is written to the legacy files (,,) or the file. Hence, setting .TRUE. will suppress legacy file output all together. Whether or not the charge density or wave functions are written to is... |
| [`LHARTREE`](tags/LHARTREE.md) | [logical] | .TRUE. | Controls whether the bubble diagrams are included in the calculation. |
| [`LHFCALC`](tags/LHFCALC.md) | .TRUE..FALSE. | .FALSE. | specifies whether a Hartree-Fock/DFT hybrid functional type calculation is performed. |
| [`LHYPERFINE`](tags/LHYPERFINE.md) | .TRUE..FALSE. | .FALSE. | compute the hyperfine tensors at the atomic sites (available as of vasp.5.3.2). |
| [`LIBMBD ALPHA`](tags/LIBMBD_ALPHA.md) | [real array] | — | defines the free-atom polarizabilities $\alpha_{0}$ (bohr$^{3}$) used in the Tkatchenko-Scheffler and Many-body dispersion energy methods as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD C6AU`](tags/LIBMBD_C6AU.md) | [real array] | — | defines the free-atom $C_6$ parameters ($\mathrm{Hartree}$ $\mathrm{bohr}^{6}$) used in the Tkatchenko-Scheffler and Many-body dispersion energy methods as implemented in the library libMBD of many-body dispersion met... |
| [`LIBMBD K GRID`](tags/LIBMBD_K_GRID.md) | [array of three integers] | determined in libMBD according to the cell shape | sets the k-mesh of the collective oscillations defined in the methods available in the library libMBD of many-body dispersion methods. |
| [`LIBMBD K GRID SHIFT`](tags/LIBMBD_K_GRID_SHIFT.md) | [real] | 0.5 (default in libMBD) | sets the shift for the k-mesh of the collective oscillations defined in the methods available in the library libMBD of many-body dispersion methods. |
| [`LIBMBD MBD A`](tags/LIBMBD_MBD_A.md) | [real] | 6.0 | sets the value of the damping parameter $a$ in the many-body methods as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD MBD BETA`](tags/LIBMBD_MBD_BETA.md) | [real] | value that was determined for the exchange-correlation functional set with LIBMBD_XC | sets the value of the scaling factor $\beta$ (usually denoted $s_R$) in the many-body methods as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD METHOD`](tags/LIBMBD_METHOD.md) | [string] | mbd-rsscs (default in libMBD) | selects one of the methods available in the library libMBD of many-body dispersion methods. Only used when. |
| [`LIBMBD N OMEGA GRID`](tags/LIBMBD_N_OMEGA_GRID.md) | [integer] | 15 (default in libMBD) | sets the number of points on the grid of imaginary frequencies used in the library libMBD of many-body dispersion methods. |
| [`LIBMBD PARALLEL MODE`](tags/LIBMBD_PARALLEL_MODE.md) | auto kpoints atoms | auto (default in libMBD) | selects the parallelization scheme used in the library libMBD of many-body dispersion methods. |
| [`LIBMBD R0AU`](tags/LIBMBD_R0AU.md) | [real array] | — | defines the free-atom $R_0$ parameters (bohr) used in the Tkatchenko-Scheffler and Many-body dispersion energy methods as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD TS D`](tags/LIBMBD_TS_D.md) | [real] | 20 | sets the value of the damping parameter $d$ in the Tkatchenko-Scheffler method as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD TS SR`](tags/LIBMBD_TS_SR.md) | [real] | value that was determined for the exchange-correlation functional set with LIBMBD_XC | sets the value of the scaling factor $s_R$ in the Tkatchenko-Scheffler method as implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD VDW PARAMS KIND`](tags/LIBMBD_VDW_PARAMS_KIND.md) | ts tssurf | ts (default in libMBD) | sets the type of free-atom van der Waals parameters that are used for the methods implemented in the library libMBD of many-body dispersion methods. |
| [`LIBMBD XC`](tags/LIBMBD_XC.md) | pbe pbe0 hse blyp b3lyp revpbe am05 none | The functional set by the GGA , METAGGA or XC tag | sets the exchange-correlation functional for the setting of damping parameters used in the methods available in the library libMBD of many-body dispersion methods. |
| [`LIBXC1`](tags/LIBXC1.md) | [string] or [integer] | — | specifies the exchange or exchange-correlation functional from the library of exchange-correlation functionals Libxc. |
| [`LIBXC1 Pn`](tags/LIBXC1_Pn.md) | [real] | — | , where $n=1, 2, \ldots$ allows to specify the values of the parameters of the functional implemented in Libxc that is called with. |
| [`LIBXC2`](tags/LIBXC2.md) | [string] or [integer] | — | specifies the correlation functional from the library of exchange-correlation functionals Libxc. can be used only if the functional specified with corresponds to only exchange and not to exchange and correlation. |
| [`LIBXC2 Pn`](tags/LIBXC2_Pn.md) | [real] | — | , where $n=1, 2, \ldots$ allows to specify the values of the parameters of the functional implemented in Libxc that is called with. |
| [`LKPOINTS OPT`](tags/LKPOINTS_OPT.md) | .TRUE..FALSE. | .TRUE. if KPOINTS_OPT file is present. | Enable reading the file. |
| [`LKPOINTS WAN`](tags/LKPOINTS_WAN.md) | .TRUE..FALSE. | .TRUE. if KPOINTS_WAN file is present. | controlls whether VASP reads the file. |
| [`LKPROJ`](tags/LKPROJ.md) | .TRUE..FALSE. | .FALSE. | switches on the k-point projection scheme. |
| [`LLRAUG`](tags/LLRAUG.md) | .TRUE..FALSE. | .FALSE. | calculates the two-center contributions to the chemical shift tensor. |
| [`LMAXFOCK`](tags/LMAXFOCK.md) | [integer] | 4 | sets the maximum angular momentum quantum number L for the augmentation of charge densities in Hartree-Fock type routines. |
| [`LMAXFOCKAE`](tags/LMAXFOCKAE.md) | [integer] | -1 DFT, Hartree-Fock = 4 post-DFT methods | Sets the maximum angular momentum quantum number $L$ up to which the all-electron charge density is restored on the plane-wave grid by shape restoration. |
| [`LMAXMIX`](tags/LMAXMIX.md) | [integer] | 2 | controls up to which l-quantum number the one-center PAW charge densities are passed through the charge density mixer and written to the file. |
| [`LMAXPAW`](tags/LMAXPAW.md) | [integer] | 2 l max , where l max is the maximum angular quantum number of the PAW partial waves in the POTCAR file. | The maximum l-quantum number for the evaluation of the one-center terms on the radial grids in the PAW method. |
| [`LMAXTAU`](tags/LMAXTAU.md) | [integer] | 6 if LASPH =.TRUE. = 0 else | is the maximum l-quantum number included in the PAW one-center expansion of the kinetic energy density. |
| [`LMIXTAU`](tags/LMIXTAU.md) | .TRUE..FALSE. | .FALSE. | send the kinetic-energy density through the density mixer as well. |
| [`LMODELHF`](tags/LMODELHF.md) | .TRUE..FALSE. | .FALSE. | selects dielectric-dependent range-separated hybrid functionals with and for the exact Hartree-Fock exchange at long- and short-range, respectively. |
| [`LMONO`](tags/LMONO.md) | .TRUE..FALSE. | .FALSE. | switches on monopole-monopole corrections for the total energy. |
| [`LMP2LT`](tags/LMP2LT.md) | .FALSE..TRUE. | .FALSE. | selects a Laplace transformed MP2 algorithm. |
| [`LNABLA`](tags/LNABLA.md) | .TRUE..FALSE. | .FALSE. | .TRUE. evaluates the transversal expression for the frequency dependent dielectric matrix. |
| [`LNICSALL`](tags/LNICSALL.md) | .TRUE..FALSE. | .FALSE. | .TRUE. calculates the NICS at the positions on the fine FFT grid x x. |
| [`LNMR SYM RED`](tags/LNMR_SYM_RED.md) | .TRUE..FALSE. | .FALSE. | discard symmetry operations that are not consistent with the way k-space derivatives are calculated in the linear-response calculations of chemical shifts. |
| [`LNMRCAR`](tags/LNMRCAR.md) | .TRUE..FALSE. | .TRUE. | Write the file for EFG calculations and chemical shielding calculations. |
| [`LNMRLEG`](tags/LNMRLEG.md) | .TRUE..FALSE. | .FALSE. Mind: Available as of VASP 6.6.0 | controls whether VASP prints NMR properties to according to the old format (pre-version 6.6.0). |
| [`LNMRSHIELD`](tags/LNMRSHIELD.md) | .TRUE..FALSE. | .TRUE. | controls whether the shielding or shift is printed. |
| [`LNOAUGXC`](tags/LNOAUGXC.md) | .TRUE..FALSE. | .FALSE. | specifies if a functional is evaluated with a density that is augmented or not. |
| [`LNONCOLLINEAR`](tags/LNONCOLLINEAR.md) | .True..False. | .False. = .True. if spin-orbit coupling is included ( LSORBIT =.True.) | Switch on noncollinear magnetic calculations. |
| [`LOCPROJ`](tags/LOCPROJ.md) | : | None | The tag specifies local functions on which the orbitals are projected. These projections are written to the file, LOCPROJ file, and file. |
| [`LOPTICS`](tags/LOPTICS.md) | .TRUE..FALSE. | .FALSE. | .TRUE. calculates the frequency dependent dielectric matrix after the electronic ground state has been determined. |
| [`LORBIT`](tags/LORBIT.md) | 0 1 2 5 10 11 12 | 0 | Selects a projection method onto local quantum numbers ($lm$) and writes / file. |
| [`LORBMOM`](tags/LORBMOM.md) | .TRUE..FALSE. | .FALSE. | Specifies whether the orbital moments are written out. Only applicable in a calculation using. |
| [`LPARD`](tags/LPARD.md) | [logical] | .FALSE. | Determines whether partial (band and/or k-point-decomposed) charge densities are evaluated. |
| [`LPARDH5`](tags/LPARDH5.md) | [logical] | .FALSE. | determines whether the partial charges are written to or. |
| [`LPEAD`](tags/LPEAD.md) | .TRUE..FALSE | .FALSE. | for .TRUE., the derivative of the cell-periodic part of the orbitals w.r.t. k, \|∇_{k}u_{nk}⟩, is calculated using finite differences ("perturbation expansion after discretization" (PEAD)). |
| [`LPHON DISPERSION`](tags/LPHON_DISPERSION.md) | .TRUE..FALSE. | .FALSE. | requests the calculation of the phonon dispersion along the q-point path supplied in file (same format as). |
| [`LPHON POLAR`](tags/LPHON_POLAR.md) | .TRUE..FALSE. | .FALSE. | includes dipole-dipole corrections in the computation of the phonon dispersion. For this mode, and must also be set. |
| [`LPHON READ FORCE CONSTANTS`](tags/LPHON_READ_FORCE_CONSTANTS.md) | .TRUE..FALSE. | .FALSE. | read the force constants from a vaspin.h5 file containing the force constants computed with a previous VASP run. |
| [`LPLANE`](tags/LPLANE.md) | [logical] | .TRUE. | switches on the plane-wise data distribution in real space. |
| [`LPOSNICS`](tags/LPOSNICS.md) | .TRUE..FALSE. | .TRUE. if POSNICS file is present. | controls if VASP reads the file. |
| [`LREAL`](tags/LREAL.md) | .FALSE. Auto (or A) On (or O).TRUE. | .FALSE. | determines whether the projection operators are evaluated in real-space or in reciprocal space. |
| [`LRHFCALC`](tags/LRHFCALC.md) | .TRUE..FALSE. | .FALSE. | Switch on the decomposition of the exchange for the hybrid functionals using full Hartree-Fock exchange at long range. |
| [`LRPA`](tags/LRPA.md) | .TRUE..FALSE. | .FALSE. | .TRUE. includes local field effect on the Hartree level only. |
| [`LRPAFORCE`](tags/LRPAFORCE.md) | .TRUE..FALSE. | .FALSE. | .TRUE. calculates forces in the random-phase approximation (RPA). |
| [`LSCAAWARE`](tags/LSCAAWARE.md) | [logical] | .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) = .FALSE. otherwise | controls the distribution of the Hamilton matrix. |
| [`LSCALAPACK`](tags/LSCALAPACK.md) | [logical] | .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) = .FALSE. otherwise | controls the use of scaLAPACK. |
| [`LSCALER0`](tags/LSCALER0.md) | .TRUE..FALSE. | .TRUE. | decides whether to re-scale the van der Waals radii $R_{0}$ (.TRUE.) or not. |
| [`LSCALU`](tags/LSCALU.md) | [logical] | .FALSE. | switches on the parallel LU decomposition (using scaLAPACK) in the orthonormalization of the wave functions. |
| [`LSCDM`](tags/LSCDM.md) | .TRUE..FALSE. | .FALSE. | switches on the selected columns of the density matrix (SCDM) method. |
| [`LSCK`](tags/LSCK.md) | [logical] | .FALSE. Important: Up to vasp.6.2, the default was LSCK = .TRUE. | .True. switches on the squeezed Coulomb kernel. If is set to.TRUE., the squeezed Coulomb kernel is used instead of the cosine window : |
| [`LSCRPA`](tags/LSCRPA.md) | [logical] | .FALSE. | selects the spectral-cRPA method. |
| [`LSCSGRAD`](tags/LSCSGRAD.md) | .TRUE..FALSE. | .TRUE. | decides whether to compute gradients in the calculation of the MBD dispersion energy or the SCS contribution. |
| [`LSELFENERGY`](tags/LSELFENERGY.md) | [logical] | .FALSE. | Controls whether the frequency-dependent self-energy is calculated or not. |
| [`LSEPB`](tags/LSEPB.md) | [logical] | .FALSE. | Specifies whether the partial charge density is summed up for all selected bands or separated and printed out in different files. |
| [`LSEPK`](tags/LSEPK.md) | [logical] | .FALSE. | Specifies whether the partial charge density is summed up for all selected k points or separated and printed out in different files. |
| [`LSFBXC`](tags/LSFBXC.md) | .TRUE..FALSE. | .FALSE. | Removes sources and drains from the exchange-correlation B field. |
| [`LSINGLES`](tags/LSINGLES.md) | .TRUE..FALSE. | .FALSE. | Switch on singles contribution to correlation energy for GW algorithms. |
| [`LSMP2LT`](tags/LSMP2LT.md) | .FALSE..TRUE. | .FALSE. | selects a stochastic Laplace transformed MP2 algorithm. |
| [`LSORBIT`](tags/LSORBIT.md) | .TRUE..FALSE. | .FALSE. | Switch on spin-orbit coupling. |
| [`LSOSHIFT`](tags/LSOSHIFT.md) | [logical] | LSORBIT | activates spin–orbit coupling (SOC) contributions to the calculated chemical shielding tensor in NMR. |
| [`LSPECTRAL`](tags/LSPECTRAL.md) | .FALSE..TRUE. | .TRUE. if NOMEGA >2 | specifies to use the spectral method. |
| [`LSPECTRALGW`](tags/LSPECTRALGW.md) | .FALSE..TRUE. | .FALSE. | specifies to use the spectral method for calculating the self-energy. |
| [`LSPIN VDW`](tags/LSPIN_VDW.md) | [logical] | .FALSE. | .TRUE. switches on the use of the spin-polarized formulation for the nonlocal part of a van der Waals functional (available as of VASP.6.4.0). |
| [`LSPIRAL`](tags/LSPIRAL.md) | .TRUE..FALSE. | .FALSE. | set .TRUE. to represent spin spirals by means of a generalized Bloch condition. |
| [`LSUBROT`](tags/LSUBROT.md) | .FALSE..TRUE. | SUBROT = .FALSE. | This flag can be set for hybrid functionals (HF-type calculations). determines whether an optimal rotation matrix between the occupied and unoccupied block is sought, when a direct optimization of the energy functiona... |
| [`LSYNCH5`](tags/LSYNCH5.md) | [logical] | .FALSE. | determines whether the output in is always synchronized with VASP while the calculation is running. |
| [`LTAU`](tags/LTAU.md) | .True..False. | .False. = .True. if the XC functional depends on the kinetic energy density (see metaGGAs ). | Request evaluation of the kinetic energy density. |
| [`LTBOUNDLIBXC`](tags/LTBOUNDLIBXC.md) | .TRUE..FALSE. | .FALSE. | specifies whether or not the lower bound for the Kohn-Sham kinetic-energy density $\tau_{\sigma}$ ($\tau_{\sigma}^{\textrm{W}}<\tau_{\sigma}$) is enforced before $\tau_{\sigma}$ is used in a functional from Libxc. |
| [`LTEMPER`](tags/LTEMPER.md) | [logical] | .FALSE. | specified whether parallel tempering is used. The flag must be used in combination with. |
| [`LTHOMAS`](tags/LTHOMAS.md) | .TRUE..FALSE. | .FALSE. | selects a decomposition of the exchange functional based on Thomas-Fermi exponential screening. |
| [`LTRIPLET`](tags/LTRIPLET.md) | .TRUE..FALSE. | .FALSE. | selects a triplet ansatz for Bethe-Salpeter-equations (BSE) calculations. This is synonymous to .FALSE. |
| [`LTSSURF`](tags/LTSSURF.md) | .TRUE..FALSE. | .FALSE. | if set to.TRUE., the standard parametrization of the Tkatchenko-Scheffler method is replaced by the one designed to enable reliable modeling of structure and stability for a broad class of organic molecules adsorbed o... |
| [`LTWO CENTRE`](tags/LTWO_CENTRE.md) | [logical] | .FALSE. | calculates off-center Coulomb integrals. |
| [`LUSE VDW`](tags/LUSE_VDW.md) | [logical] | .FALSE. | .TRUE. switches on the use of a nonlocal vdW-DF functional. These functionals depend on the electron density at two points in space and model long-range van der Waals (dispersion) correlation effects. |
| [`LUSENCCL`](tags/LUSENCCL.md) | [logical] | .TRUE. | allows deactivating the NVIDIA Collective Communications Library (NCCL) during runtime when the code was compiled with the -DUSENCCL option. Category:INCAR tagCategory:PerformanceCategory:Parallelization |
| [`LVACPOTAV`](tags/LVACPOTAV.md) | .True..False. | .False. | Switch on determining the vacuum potential by averaging the local potential over a field-free region. |
| [`LVDW EWALD`](tags/LVDW_EWALD.md) | logical | .FALSE. | decides whether the lattice summation in $E_{disp}$ expression by means of Ewald's summation is computed. |
| [`LVDW ONECELL`](tags/LVDW_ONECELL.md) | [logical][logical][logical] | .FALSE. .FALSE. .FALSE. | can be used to disable vdW interaction with mirror image in X Y Z direction. This is advisable for molecular calculations in the gas phase. In all other cases, use the default. |
| [`LVDWEXPANSION`](tags/LVDWEXPANSION.md) | .TRUE..FALSE. | .FALSE. | decides whether to write the two- to six- body contributions to MBD dispersion energy in the file. |
| [`LVDWSCS`](tags/LVDWSCS.md) | — | .TRUE. if IVDW =202 (MBD@rsSCS method) = .FALSE. otherwise | activates the. |
| [`LVGVAPPL`](tags/LVGVAPPL.md) | .TRUE..FALSE. | .FALSE. | determines whether the vGv orbital magnetic susceptibility is applied in the calculation of the CSA tensor. |
| [`LVGVCALC`](tags/LVGVCALC.md) | .TRUE..FALSE. | .TRUE. | switches on calculation of the vGv expression for the orbital magnetic susceptibility. |
| [`LVHAR`](tags/LVHAR.md) | [logical] | .FALSE. | Determines whether the local potential $V_{\text{ionic}}(\mathbf{r}) +V_{\text{hartree}}(\mathbf{r})$ (in eV) is written to the file. |
| [`LVTOT`](tags/LVTOT.md) | [logical] | .FALSE. | Determines whether the total local potential $V_{\text{LOCPOT}}(\mathbf{r})$ (in eV) is written to the file. |
| [`LWANNIER90`](tags/LWANNIER90.md) | .TRUE..FALSE. | .FALSE. | .TRUE. switches on the interface between VASP and [http://www.wannier.org WANNIER90]. |
| [`LWANNIER90 RUN`](tags/LWANNIER90_RUN.md) | .TRUE..FALSE. | .FALSE. | executes wannier_setup (see .TRUE.) and subsequently runs [http://www.wannier.org WANNIER90] in library mode (wannier_run). |
| [`LWAVE`](tags/LWAVE.md) | [logical] | .TRUE. | Determines whether the wavefunctions are written at the end of a run. |
| [`LWAVEH5`](tags/LWAVEH5.md) | [logical] | LH5 | Determines whether the wavefunctions are written to file at the end of a run. |
| [`LWEIGHTED`](tags/LWEIGHTED.md) | [logical] | .FALSE. | selects the weighted-cRPA method. |
| [`LWRITE MMN AMN`](tags/LWRITE_MMN_AMN.md) | .TRUE..FALSE. | .TRUE. if LWANNIER90 =.TRUE. = .FALSE. otherwise | .TRUE. tells the VASP2WANNIER90 interface to write the wannier90.mmn and wannier90.amn files. |
| [`LWRITE SPN`](tags/LWRITE_SPN.md) | .TRUE..FALSE. | .FALSE. | Write wannier90.spn file for noncollinear calculations. |
| [`LWRITE UNK`](tags/LWRITE_UNK.md) | .TRUE..FALSE. | .FALSE. | decides whether the cell-periodic part of the relevant Bloch functions is written. |
| [`LWRITE WANPROJ`](tags/LWRITE_WANPROJ.md) | [logical] | .FALSE. | determines whether the Wannier projection file is written. |
| [`LWRT AUGMENTED DENSITY`](tags/LWRT_AUGMENTED_DENSITY.md) | .TRUE..FALSE. | .TRUE. | Switch for to write without augmentation (compensation charge=0). |
| [`LZEROZ`](tags/LZEROZ.md) | .TRUE..FALSE. | .FALSE. | for .TRUE. the z-component of the spin-spiral magnetisation density will be forced to be and to remain zero. |
| [`LZORA`](tags/LZORA.md) | [logical] | .False. | yields ZORA scalar-relativistic chemical shieldings in NMR. |
| [`M CONSTR`](tags/M_CONSTR.md) | [real array] | 3*NIONS*0.0 | specifies the desired local magnetic moment (size and/or direction) for the constrained local moments approach. |
| [`MAGMOM`](tags/MAGMOM.md) | [real array] | NIONS * 1.0 for ISPIN =2 = 3 * NIONS * 1.0 for noncollinear magnetic systems ( LNONCOLLINEAR =.TRUE.) | Initial magnetic moment for each atom if no magnetization density is present. Considered when symmetry is determined. |
| [`MAXDIS`](tags/MAXDIS.md) | [real] | 0.0 (switched off) | This tag sets the maximum distance that an atom is allowed to travel (in Angstrom) between two ab-initio steps before the charge density is reset to atomic an atomic charge density. |
| [`MAXMEM`](tags/MAXMEM.md) | [integer] | 2800 (VASP.5.4.4. and older), automatically set as of VASP.6 | specifies the maximum memory one MPI rank will attempt to allocate (in MByte). Since, the default varies somewhat between VASP versions, it is safer to set this flag manually. … |
| [`MAXMIX`](tags/MAXMIX.md) | [integer] | -45 | specifies the maximum number of steps stored in the Broyden mixer (4). |
| [`MDALGO`](tags/MDALGO.md) | 0 1 2 3 4 5 11 21 13 | 0 | Specifies the thermostat and lattice dynamics for molecular-dynamics calculations (in case). |
| [`METAGGA`](tags/METAGGA.md) | [string] | The functional specified by LEXCH in the POTCAR if GGA and XC are also not specified. | Selects a meta-GGA exchange-correlation functional. |
| [`MINROT`](tags/MINROT.md) | [real] | 0.01 | The flag defines the value for which the dimer is rotated only if the predicted rotation angle is greater than (rad.) in the. |
| [`MIXPRE`](tags/MIXPRE.md) | 0 1 2 3 | 1 | specifies the metric in the Broyden mixing scheme(4). |
| [`ML AFILT2`](tags/ML_AFILT2.md) | [real] | 0.002 | This tag sets the filtering parameter for the angular filtering for in the machine learning force field method. |
| [`ML CALGO`](tags/ML_CALGO.md) | [integer] | 0 | Chooses error estimation type for on-the-fly training or reselection of local referenc configurations. |
| [`ML CDOUB`](tags/ML_CDOUB.md) | [real] | 4.0 for ML_MODE = select = 2.0 else | This tag controls the criterion for "enforced" DFT calculations within the machine learning force field method. |
| [`ML CSIG`](tags/ML_CSIG.md) | [real] | 0.4 | Parameter used in the automatic determination of threshold for error estimation in the machine learning force field method. |
| [`ML CSLOPE`](tags/ML_CSLOPE.md) | [real] | 0.2 | Parameter used in the automatic determination of threshold for error estimation in the machine learning force field method. |
| [`ML CTIFOR`](tags/ML_CTIFOR.md) | — | 0.002 if ML_CALGO = 0 = 0.02 if ML_CALGO = 1 | This flag sets the threshold for the error estimation in the machine learning force field method. |
| [`ML CX`](tags/ML_CX.md) | [real] | 0.0 | The parameter determines to which value the threshold () is updated within the machine learning force field methods. |
| [`ML DESC TYPE`](tags/ML_DESC_TYPE.md) | [integer] | 0 | Selects the descriptor type of the three-body descriptor used in machine learning force fields. |
| [`ML EATOM REF`](tags/ML_EATOM_REF.md) | [real array] | 0.0 | Reference total energies of isolated atoms used in the machine learning force field method. |
| [`ML EMPPOT RCUT`](tags/ML_EMPPOT_RCUT.md) | [real] | 0.0 | Sets the cutoff radius for the empirical potentials. |
| [`ML EPS LOW`](tags/ML_EPS_LOW.md) | [real] | 1E-11 for ML_MODE = SELECT, REFIT = 1E-9 else (vasp.6.3.0 default was 1E-10, see comments below) | Threshold for the CUR algorithm used in the sparsification of local reference configurations within the machine learning force fields. |
| [`ML EPS REG`](tags/ML_EPS_REG.md) | [real] | 1E-15 | Initial value for the threshold of the eigenvalues of the covariance matrix in the evidence approximation. |
| [`ML ESTBLOCK`](tags/ML_ESTBLOCK.md) | [integer] | ML_OUTBLOCK | Calculation and output frequency of error estimates for RUN computations. |
| [`ML GRACE MODEL`](tags/ML_GRACE_MODEL.md) | [string] | ./SavedModel | String-based tag specifying the GRACE force field name or path. |
| [`ML IAFILT2`](tags/ML_IAFILT2.md) | [integer] | 2 | This tag specifies the type of angular filtering used in the machine learning force field method. |
| [`ML IALGO LINREG`](tags/ML_IALGO_LINREG.md) | [integer] | 4 if ML_MODE =refit = 1 otherwise | This tag determines the algorithm that is employed to solve the system of linear equations in the ridge regression method for machine learning. |
| [`ML ICOUPLE`](tags/ML_ICOUPLE.md) | [integer array] | — | This tag specifies the atoms where the coupling parameter is introduced to calculate the chemical potential within the machine learning force field method. |
| [`ML ICRITERIA`](tags/ML_ICRITERIA.md) | [integer] | 3 if ML_MODE = SELECT and ML_CALGO = 0 = 1 if ML_MODE != SELECT and ML_CALGO = 0 = 0 if ML_CALGO = 1 | Decides how the error threshold () is updated within the machine learning force field method. determines whether a first-principles calculation is performed. |
| [`ML IREG`](tags/ML_IREG.md) | [integer] | 2 | This tag specifies whether the regularization parameters are kept constant or not in the machine learning force field method. |
| [`ML ISCALE TOTEN`](tags/ML_ISCALE_TOTEN.md) | [integer] | 2 | This tag specifies how to scale the energy data in the machine learning force field method. |
| [`ML ISTART`](tags/ML_ISTART.md) | [integer] | 0 Warning: This tag is deprecated and we advise to use ML_MODE instead. | This tag selects the mode of operation (e.g. start from scratch, prediction-only,...) of the machine learning force fields method. |
| [`ML IWEIGHT`](tags/ML_IWEIGHT.md) | [integer] | 3 | This tag controls which procedure is used for normalizing and weighting the energies, forces, and stresses in the machine learning force field method. |
| [`ML LAFILT2`](tags/ML_LAFILT2.md) | [logical] | .TRUE. | This tag specifies whether angular filtering is applied or not within the machine learning force field method. |
| [`ML LBASIS DISCARD`](tags/ML_LBASIS_DISCARD.md) | [logical] | .TRUE. | Controls whether calculation is continued or stopped after the maximum number of local reference configurations for a given species is reached. |
| [`ML LCOUPLE`](tags/ML_LCOUPLE.md) | [logical] | .TRUE. if ML_LEMPPOT =.TRUE. = .FALSE. otherwise | This tag specifies whether thermodynamic integration is activated in order to calculate the chemical potentials within the machine learning force field method. |
| [`ML LEATOM`](tags/ML_LEATOM.md) | [logical] | .FALSE. | This term specifies whether the total atomic energy is written out or not. |
| [`ML LEMPPOT`](tags/ML_LEMPPOT.md) | [logical] | .FALSE. | Enables the use of auxiliary empirical potentials for thermodynamic integration using. |
| [`ML LERR`](tags/ML_LERR.md) | [logical] | .TRUE. Warning: This tag is deprecated and is replaced by ML_IERR . | Decides whether the Bayesian error estimates are calculated and written out or not. |
| [`ML LFAST`](tags/ML_LFAST.md) | [logical] | .TRUE. for ML_MODE = refit = .FALSE. else | This tag switches on the descriptors for refitting in the fast execution mode within machine learning force fields. This tag is usually switched on by and doesn't need to be set explicitely. |
| [`ML LHEAT`](tags/ML_LHEAT.md) | [logical] | .FALSE. | This tag specifies whether the heat flux is calculated or not in the machine learning force field method. |
| [`ML LIB`](tags/ML_LIB.md) | [logical] | .TRUE. if compiled with VASPml library (precompiler flag -Dlibvaspml ) = .FALSE. else | enables/disables the use of the VASPml C++ library for machine-learning features. |
| [`ML LMAX2`](tags/ML_LMAX2.md) | [integer] | 3 for ML_LAFILT2 = .TRUE. = 6 else | This tag specifies the maximum angular momentum quantum number $L_\max$ of spherical harmonics used to expand atomic distributions within the machine learning force field method. |
| [`ML LMLFF`](tags/ML_LMLFF.md) | [logical] | .FALSE. | Main control tag which enables/disables the use of machine learning force fields. |
| [`ML LSPARSDES`](tags/ML_LSPARSDES.md) | [logical] | .FALSE. | Specifies whether angular-descriptor sparsification is enabled within the machine learning force field method. |
| [`ML LUSE NAMES`](tags/ML_LUSE_NAMES.md) | [logical] | .FALSE. | Decides whether training structures are additionally subdivided into groups internally due to their structure name. |
| [`ML MB`](tags/ML_MB.md) | [integer] | see below | This tag sets the maximum number of local reference configurations (i.e. basis functions in the kernel) in the machine learning force field method. |
| [`ML MB MIN`](tags/ML_MB_MIN.md) | [integer] | 3 | sets the minimum number of local reference configurations required for generation of a machine-learned force field. |
| [`ML MCONF`](tags/ML_MCONF.md) | [integer] | see below | This tag sets the maximum number of structures stored in memory that are used for training in the machine learning force field method. |
| [`ML MCONF NEW`](tags/ML_MCONF_NEW.md) | [integer] | 5 | This tag sets the number of configurations that are stored temporarily as candidates for the training data in the machine learning force field method. |
| [`ML MHIS`](tags/ML_MHIS.md) | [integer] | 10 | This tag sets the number of estimated errors stored in memory to determine the threshold for error estimation in the machine learning force field method for 1. For 2, the history length is 50 x (or hard coded to 400). |
| [`ML MODE`](tags/ML_MODE.md) | train select refit refitbayesian run delta none | none | String-based tag selecting operation mode for machine learning force fields. |
| [`ML MOPOT DM`](tags/ML_MOPOT_DM.md) | [real] | 1.0 | Specifies the well depth of the Morse potentials used as auxiliary potentials in thermodynamic integration (). |
| [`ML MOPOT IJM`](tags/ML_MOPOT_IJM.md) | [integer array] | none | Specifies the list of Morse potential pairs used as auxiliary potentials in thermodynamic integration (). |
| [`ML MOPOT NM`](tags/ML_MOPOT_NM.md) | [integer] | 0 | Specifies the number of Morse-potential pairs used as auxiliary potentials in thermodynamic integration (). |
| [`ML MOPOT RKM`](tags/ML_MOPOT_RKM.md) | [real] | 1.0 | Specifies the width parameter of the Morse potentials used as auxiliary potentials in thermodynamic integration (). |
| [`ML MOPOT RM`](tags/ML_MOPOT_RM.md) | [real] | 1.0 | Specifies the equilibrium bond distance of the Morse potentials used as auxiliary potentials in thermodynamic integration (). |
| [`ML MRB1`](tags/ML_MRB1.md) | [integer] | 12 | This tag sets the number $N_\text{R}^0$ of radial basis functions used to expand the radial descriptor $\rho^{(2)}_i(r)$ within the machine learning force field method. |
| [`ML MRB2`](tags/ML_MRB2.md) | [integer] | 8 | This tag sets the number $N_\text{R}^l$ (for all $l$) of radial basis functions used to expand the angular descriptor within the machine learning force field method. |
| [`ML NATOM COUPLED`](tags/ML_NATOM_COUPLED.md) | [integer] | 0 | This tag specifies the number of atoms for which a coupling parameter is introduced to calculate the chemical potential within the machine learning force field method. |
| [`ML NCSHMEM`](tags/ML_NCSHMEM.md) | [integer] | komplex see below VASP.6.6.0 or higher = Number of available ranks per computational node else | Specifies the number of MPI ranks that share a single shared memory segment. |
| [`ML NHYP`](tags/ML_NHYP.md) | [integer] | 4 | This tag specifies the polynomial power $\zeta$ of the kernel within the machine learning force field method (see this section). |
| [`ML NMDINT`](tags/ML_NMDINT.md) | [integer] | 1 for ML_MODE = SELECT = 10 else | Tag to control the minimum interval to get training samples in the machine learning force field method. |
| [`ML NRANK SPARSDES`](tags/ML_NRANK_SPARSDES.md) | [integer] | 5 | This tag sets the number of highest eigenvalues to which the correlation is measured within the angular descriptor sparsification (within the machine learning force field method). |
| [`ML OUTBLOCK`](tags/ML_OUTBLOCK.md) | [integer] | 1 if 0<= VCAIMAGES <=1 and ML_LMLFF =.FALSE. in one of the two images = 10 else | Output distance in number of steps for molecular-dynamics simulations with machine-learned force fields in prediction-only mode (). |
| [`ML OUTPUT MODE`](tags/ML_OUTPUT_MODE.md) | — | 0 if ML_MODE = run = 1 else | This tag allows to disable certain file output which helps to increase performance in molecular-dynamics simulations with machine-learned force fields in prediction-only mode (). |
| [`ML RCOUPLE`](tags/ML_RCOUPLE.md) | [real] | 0.0 if ML_LEMPPOT =.TRUE. = 1.0 otherwise | This tag specifies the value of the coupling parameter for the calculation of the chemical potential within the machine learning force field method. |
| [`ML RCUT1`](tags/ML_RCUT1.md) | [real] | 8.0 | Sets the cutoff radius $R_\text{cut}$ for the radial descriptor $\rho^{(2)}_i(r)$ in $\AA$. |
| [`ML RCUT2`](tags/ML_RCUT2.md) | [real] | 5.0 | This flag sets the cutoff radius $R_\text{cut}$ for the angular descriptor $\rho^{(3)}_i(r)$ in the machine learning force field method. The unit of the cut-off radius is $\AA$. |
| [`ML RDES SPARSDES`](tags/ML_RDES_SPARSDES.md) | [real] | 0.5 | Sets the ratio of descriptors kept during angular-descriptor sparsification. |
| [`ML SCLC CTIFOR`](tags/ML_SCLC_CTIFOR.md) | [real] | 0.6 | Sets fraction by which the error threshold for the maximum forces is lowered in the selection of local reference calculations. |
| [`ML SIGV0`](tags/ML_SIGV0.md) | [real] | 1.0 | This flag sets the noise parameter $s_{\mathrm{v}}$ (see here for definition) for the fitting in the machine learning force field method. |
| [`ML SIGW0`](tags/ML_SIGW0.md) | [real] | none Default: ML_SIGW0 = 1E-7 for ML_MODE = REFIT = 1.0 else | This flag sets the precision parameter $s_{\mathrm{w}}$ (see here for definition) for the fitting in the machine learning force field method. |
| [`ML SION1`](tags/ML_SION1.md) | [real] | 0.5 | This tag specifies the width $\sigma_\text{atom}$ of the Gaussian functions used for broadening the atomic distributions of the radial descriptor $\rho^{(2)}_i(r)$ within the machine learning force field method. |
| [`ML SION2`](tags/ML_SION2.md) | [real] | ML_SION1 | This tag specifies the width $\sigma_\text{atom}$ of the Gaussian functions used for broadening the atomic distributions of the angular descriptor $\rho^{(3)}_i(r)$ within the machine learning force field method. |
| [`ML SRPOT B0`](tags/ML_SRPOT_B0.md) | [real] | 1.0 | Specifies the height of a soft repulsive exponential potential used as an auxiliary potential in thermodynamic integration (). |
| [`ML SRPOT N0`](tags/ML_SRPOT_N0.md) | [integer] | 10 | Specifies the exponent of a soft repulsive exponential potential used as an auxiliary potential in thermodynamic integration (). |
| [`ML SRPOT S0`](tags/ML_SRPOT_S0.md) | [real] | 2.0 | Specifies the broadening of a soft repulsive exponential potential used as an auxiliary potential in thermodynamic integration (). |
| [`ML TYPE`](tags/ML_TYPE.md) | kernel vasp grace | kernel | String-based tag selecting type of machine-learned force field to use. |
| [`ML W1`](tags/ML_W1.md) | [real] | 0.1 | This tag defines the weight $\beta$ for the radial (and angular) descriptor within the machine learning force field method (see this section). |
| [`ML WTIFOR`](tags/ML_WTIFOR.md) | [real] | 0.05 if ML_IWEIGHT =1 = 1.0 otherwise | This tag sets the weight for the scaling of the forces in the training data within the machine learning force field method. |
| [`ML WTOTEN`](tags/ML_WTOTEN.md) | [real] | 0.005 if ML_IWEIGHT =1 = 1.0 otherwise | Sets a scaling of the fitted potential energy. |
| [`ML WTSIF`](tags/ML_WTSIF.md) | [real] | 5.0 if ML_IWEIGHT =1 = 1.0 otherwise | This tag sets the weight for the scaling of the stress in the training data within the machine learning force field method. |
| [`MSDGW F`](tags/MSDGW_F.md) | [real] | -1 | A positive value of triggers the mixed stochastic-deterministic compression algorithm of Altman and co-workers. |
| [`NATURALO`](tags/NATURALO.md) | [integer] | 0; for low scaling GW type calculations the default is 4 | calculate RPA natural orbitals. |
| [`NBANDS`](tags/NBANDS.md) | [integer] | \max \left( \frac{1}{2}\operatorname{nint} \left(N_{\mathrm{elect}} + 2\right) + \max\left(\frac{1}{2}N_{\mathrm{ions}}, 3\right), \operatorname{int}\left(\frac{3}{5} N_{\mathrm{elect}}\right) \right) N_{\mathrm{elect... | specifies the total number of KS or QP orbitals in the calculation. |
| [`NBANDS WAVE`](tags/NBANDS_WAVE.md) | [integer] | NBANDSGW for LALL_IN_ONE =.TRUE. and NBANDS <1 = NBANDS for LALL_IN_ONE =.TRUE. and NBANDS >0 = NBANDSEXACT for LALL_IN_ONE =.FALSE. and NBANDS <1 = NBANDS for LALL_IN_ONE =.FALSE. and NBANDS >0 | specifies the number of bands written to in the all-in-one mode of many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations\|[EV]GW0[R]]], GWR. |
| [`NBANDSEXACT`](tags/NBANDSEXACT.md) | [integer] | -1 for LALL_IN_ONE =.FALSE. = maximum number of plane waves for LALL_IN_ONE =.TRUE. | specifies the number of bands used in the all-in-one mode of many-body perturbation theory calculations. |
| [`NBANDSGW`](tags/NBANDSGW.md) | [integer] | twice the number of occupied states | The flag determines how many QP energies are calculated and updated in GW type calculations. |
| [`NBANDSO`](tags/NBANDSO.md) | [integer] | number of occupied orbitals | determines how many occupied orbitals are included in the Casida/BSE calculations or time propagation (TIMEEV. |
| [`NBANDSV`](tags/NBANDSV.md) | [integer] | — | determines how many unoccupied orbitals are included in the Casida/BSE calculations or timepropagation. |
| [`NBLK`](tags/NBLK.md) | [integer] | -1 VASP.4.6 = 256 in VASP.5.2, if dfast | determines the blocking factor in many BLAS level 3 routines. |
| [`NBLOCK`](tags/NBLOCK.md) | [integer] | 1 | After ionic steps the pair-correlation function and the DOS are calculated and the ionic configuration is written to the -file. |
| [`NBLOCK FOCK`](tags/NBLOCK_FOCK.md) | [integer] | 64 CPU build = 32 GPU build (OpenACC/OpenMP offload)) = OMP_NUM_THREADS CPU build that is compiled with OpenMP support and threading is active ( OMP_NUM_THREADS > 1) | Sets the number of orbitals that are processed simultaneously when computing the action of the Fock potential. |
| [`NBMOD`](tags/NBMOD.md) | -3 -2 -1 0 [positive integer] | n if IBAND is set and contains n values = -2 if EINT is set and IBAND is not set = -1 if neither EINT nor IBAND are set | controls how bands are selected when computing partial charge densities. |
| [`NBSEBLOCKO`](tags/NBSEBLOCKO.md) | [integer] | -1 | specifies the blocking factor for the occupied states when setting up the BSE Hamiltonian. |
| [`NBSEBLOCKV`](tags/NBSEBLOCKV.md) | [integer] | -1 | specifies the blocking factor for the unoccupied states when setting up the BSE Hamiltonian. |
| [`NBSEEIG`](tags/NBSEEIG.md) | [integer] | 0 | sets the number of BSE eigenvectors written to the file. If or is set, exciton wavefunctions are written to the.XX files. |
| [`NCORE`](tags/NCORE.md) | [integer] | 1 | controls how many MPI ranks collaborate on a single band, parallelizing the FFTs for that band. |
| [`NCORE IN IMAGE1`](tags/NCORE_IN_IMAGE1.md) | [integer] | 0 | This tag specifies the number of cores in the first image. |
| [`NCRPA BANDS`](tags/NCRPA_BANDS.md) | [integer array] | — | Controls which bands are excluded in the constrained random-phase approximation. Check also. |
| [`NEDOS`](tags/NEDOS.md) | [integer] | 301 | Number of grid points for the electronic density of states (DOS) and dielectric function. |
| [`NELECT`](tags/NELECT.md) | [real] | number of valence electrons | sets the number of electrons. |
| [`NELM`](tags/NELM.md) | [integer] | 60 | sets the maximum number of electronic SC (self-consistency) steps. |
| [`NELMDL`](tags/NELMDL.md) | [integer] | -12 if ISTART =0, INIWAV =1, and IALGO =48 or IALGO =50 = 0 if WAVECAR is present = -5 else | specifies the number of non-self-consistent steps at the beginning. |
| [`NELMGW`](tags/NELMGW.md) | [integer] | 1 | sets the number of self-consistent GW steps. Available as of 6.3.0. |
| [`NELMIN`](tags/NELMIN.md) | [integer] | 2 | specifies the minimum number of electronic self-consistency steps. |
| [`NFREE`](tags/NFREE.md) | [integer] | 1 if IBRION =2 = 0 else | depending on, specifies the number of remembered steps in the history of ionic convergence runs, or the number of ionic displacements in frozen phonon calculations. |
| [`NGX`](tags/NGX.md) | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the first lattice vector. |
| [`NGXF`](tags/NGXF.md) | [integer] | set in accordance with PREC , NGX , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the first lattice vector. |
| [`NGY`](tags/NGY.md) | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the second lattice vector. |
| [`NGYF`](tags/NGYF.md) | [integer] | set in accordance with PREC , NGY , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the second lattice vector. |
| [`NGYROMAG`](tags/NGYROMAG.md) | [real array] | NTYP*1.0 | specifies the nuclear gyromagnetic ratios (in MHz, for H_{0} 1 T) for the atomic types on the file. |
| [`NGZ`](tags/NGZ.md) | [integer] | set in accordance with PREC and ENCUT | sets the number of grid points in the FFT grid along the third lattice vector. |
| [`NGZF`](tags/NGZF.md) | [integer] | set in accordance with PREC , NGZ , ENCUT and ENAUG | sets the number of grid points in the "fine" FFT grid along the first lattice vector. |
| [`NHC NCHAINS`](tags/NHC_NCHAINS.md) | [integer] | 0 | Length of the Nosé-Hoover chain. |
| [`NHC NRESPA`](tags/NHC_NRESPA.md) | [integer] | 1 | The number of subdivisions of the integration step used in propagation of thermostat variables in the Nosé-Hoover chain thermostat. |
| [`NHC NS`](tags/NHC_NS.md) | [integer] 1 \| 3 \| 7 | 1 | The number of subdivisions of each RESPA step used in the integration step used in propagation of thermostat variables in the Nosé-Hoover chain thermostat. |
| [`NICS`](tags/NICS.md) | — | — | The file contains the NMR nucleus-independent chemical shielding (NICS) in ppm. It is written if .TRUE. is set and no is present. … |
| [`NKRED`](tags/NKRED.md) | [integer] | 1 | specifies an uniform reduction factor for the q-point grid representation of the exact exchange potential and the correlation part in GW calculations. |
| [`NKREDX`](tags/NKREDX.md) | [integer] | 1 | specifies a reduction factor for the q-point grid representation of the exact exchange potential along reciprocal space direction b_{1}. |
| [`NKREDY`](tags/NKREDY.md) | [integer] | 1 | specifies a reduction factor for the q-point grid representation of the exact exchange potential along reciprocal space direction b_{2}. |
| [`NKREDZ`](tags/NKREDZ.md) | [integer] | 1 | specifies a reduction factor for the q-point grid representation of the exact exchange potential along reciprocal space direction b_{3}. |
| [`NLSPLINE`](tags/NLSPLINE.md) | .TRUE..FALSE. | .FALSE. | construct the PAW projectors in reciprocal space using spline interpolation so that they are k-differentiable. |
| [`NMAXFOCKAE`](tags/NMAXFOCKAE.md) | 12 | 1 | Sets the number of shape-restoring functions used for each angular momentum quantum number $L$ in shape restoration. |
| [`NMRCAR.magres`](tags/NMRCAR.magres.md) | — | — | The file is writte when calculating the chemical shieldings or calculating the electric field gradient if (default). The file format followes the [https://www.ccpnc.ac.uk/docs/magres Magres format] in order to allow e... |
| [`NOMEGA`](tags/NOMEGA.md) | [integer] | 100 for GW calculations = 12 for ACFDT calculations | specifies the number of (imaginary) frequency and imaginary time grid points. |
| [`NOMEGA DUMP`](tags/NOMEGA_DUMP.md) | [integer] | -1 Warning: Available as of version 6.3.2. | selects the imaginary frequency point of screened potential in low-scaling GW calculations that is written to file. |
| [`NOMEGAPAR`](tags/NOMEGAPAR.md) | [integer] | NOMEGA used in low scaling GW and RPA/ACFDT calculations. | available as of VASP.6, specifies the number of processor groups sharing the same imaginary frequency grid points. |
| [`NOMEGAR`](tags/NOMEGAR.md) | [integer] | NOMEGA for GW calculations = 0 for ACFDT calculations | specifies the number of frequency grid points along the real axis. |
| [`NPACO`](tags/NPACO.md) | [integer] | 256 | sets the number of slots in the pair-correlation function written to. |
| [`NPAR`](tags/NPAR.md) | [integer] | available ranks | determines the number of bands that are treated in parallel. This is a legacy tag; use instead. |
| [`NPPSTR`](tags/NPPSTR.md) | [integer] | — | specifies the number of k-points on the strings in the direction. |
| [`NRMM`](tags/NRMM.md) | [integer] | 4 | Maximum number of iterative steps for RMM-DIIS (4X) or Davidson algorithms (3X). |
| [`NSIM`](tags/NSIM.md) | [integer] | 4 | sets the number of bands that are optimized simultaneously by the RMM-DIIS algorithm. This also controls for the blocked-Davidson at certain places how many orbitals are worked on simultaneously as well as in the calc... |
| [`NSTORB`](tags/NSTORB.md) | [integer] | -1 | specifies the number of stochastic orbitals per cycle in the stochastic MP2 algorithm. |
| [`NSUBSYS`](tags/NSUBSYS.md) | [integer array] | — | defines the atomic subsystems in calculations with multiple Anderson thermostats (in case VASP was compiled with -Dtbdyn). |
| [`NSW`](tags/NSW.md) | [integer] | 0 | sets the maximum number of ionic steps. |
| [`NTARGET STATES`](tags/NTARGET_STATES.md) | [integer array] | — | Controls which Wannier states are excluded in constrained random-phase approximation. Check also. |
| [`NTAUPAR`](tags/NTAUPAR.md) | [integer] | depends on MAXMEM used in low scaling GW and RPA/ACFDT calculations. | available as of VASP.6, specifies the number of MPI groups sharing same imaginary time grid points. The default value of NTAUPAR is set to the largest possible value supported on the compute nodes to speed up the GW o... |
| [`NTEMPER`](tags/NTEMPER.md) | [integer] | 200 | specifies how often temperature swaps are attempted during parallel tempering. The flag must be used in combination with and. 0, allows to perform several completely independent calculations. |
| [`NUCIND`](tags/NUCIND.md) | .TRUE..FALSE. | .FALSE. | Allows the nucleus-independent chemical shielding (NICS) to be calculated. |
| [`NUM WANN`](tags/NUM_WANN.md) | [integer] | NBANDS | Controls the number of Wannier orbitals to be constructed. |
| [`NUPDOWN`](tags/NUPDOWN.md) | [positive real] | not set | Sets the difference between the number of electrons in the up and down spin components. |
| [`NWRITE`](tags/NWRITE.md) | 0 1 2 3 4 | 2 | This tag determines how much will be written to the file ('verbosity tag'). |
| [`ODDONLY`](tags/ODDONLY.md) | .TRUE..FALSE. | .FALSE. | .TRUE. selects a subset of k-points for the representation of the Fock exchange potential, with C_{1}=C_{2}=C_{3}=1, and n_{1}+n_{2}+n_{3} odd. |
| [`ODDONLYGW`](tags/ODDONLYGW.md) | [logical] | .FALSE. | allows to avoid the inclusion of the $\Gamma$ point in the evaluation of response functions (in). |
| [`OFIELD A`](tags/OFIELD_A.md) | [real] | — | The tag sets the desired order parameter $Q_6$ in the Interface pinning method. |
| [`OFIELD KAPPA`](tags/OFIELD_KAPPA.md) | [real] | — | The tag sets the strength of the bias potential in the Interface pinning method. |
| [`OFIELD Q6 FAR`](tags/OFIELD_Q6_FAR.md) | [real] | — | sets the far fading distance for the computation of a continuous $Q_6$ parameter in the interface-pinning method. |
| [`OFIELD Q6 NEAR`](tags/OFIELD_Q6_NEAR.md) | [real] | — | sets the near-fading distance (in $\AA$) for the computation of a continuous $Q_6$ parameter in the interface-pinning method. |
| [`OMEGAMAX`](tags/OMEGAMAX.md) | [real] | outermost node in dielectric function \epsilon(\omega) /1.3 | specifies the maximum frequency for the dense part of the frequency grid for GW calculations (old GW code, does not apply to GWR). For CRPA calculations, is the frequency point of the interaction. For BSE calculations... |
| [`OMEGAMIN`](tags/OMEGAMIN.md) | [real] | minimum transition energy (0.05 for metals) | sets the minimum frequency in the frequency grid. |
| [`OMEGATL`](tags/OMEGATL.md) | [real] | 10 × outermost node in dielectric function \epsilon(\omega) | specifies the maximum frequency for the coarse part of the frequency grid. |
| [`PARAM1`](tags/PARAM1.md) | [real] | 0.1234 | $\mu$ for MK, $\beta$ for BO. |
| [`PARAM2`](tags/PARAM2.md) | [real] | 1.0 | $\kappa$ for MK, or $\mu$ for BO. |
| [`PFLAT`](tags/PFLAT.md) | [logical] | — | Control flag for the output of the profiling routines. |
| [`PHON BORN CHARGES`](tags/PHON_BORN_CHARGES.md) | [3x3xNIONS real] | None | sets the Born effective charges to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when .TRUE. |
| [`PHON DIELECTRIC`](tags/PHON_DIELECTRIC.md) | [3x3 real] | None | sets the static dielectric tensor to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when .TRUE. |
| [`PHON DOS`](tags/PHON_DOS.md) | 0 1 2 | 0 | Select the approach to use when computing the phonon density-of-states (DOS). |
| [`PHON G CUTOFF`](tags/PHON_G_CUTOFF.md) | [real] | 8.0 | sets the cutoff radius in reciprocal space used to determine the number of $\mathbf{G}$ vectors involved in the Ewald sum in polar phonon calculations. |
| [`PHON LBOSE`](tags/PHON_LBOSE.md) | [logical] | .TRUE. | Determines whether structures in the sampling are created according to Bose-Einstein or Maxwell-Boltzmann statistics. |
| [`PHON LMC`](tags/PHON_LMC.md) | [logical] | .FALSE. | Controls whether electron-phonon interactions from Monte-Carlo sampling are calculated or not. |
| [`PHON NEDOS`](tags/PHON_NEDOS.md) | [integer] | 2000 | Sets the number of frequency points to compute the phonon density of states. |
| [`PHON NSTRUCT`](tags/PHON_NSTRUCT.md) | [integer] | none | Sets the number of structures for electron-phonon interactions from Monte-Carlo (MC) sampling. |
| [`PHON NWRITE`](tags/PHON_NWRITE.md) | [integer] | 1 | determines how much output is written to the file when computing the phonon dispersion .TRUE. |
| [`PHON SIGMA`](tags/PHON_SIGMA.md) | [real] | 0.0005 eV | Set the width of the Gaussian function in eV to compute the phonon density of states. |
| [`PHON TLIST`](tags/PHON_TLIST.md) | [real array] | none | Provides the list of temperatures for that the electron-phonon interaction using the ZG configuration is evaluated. |
| [`PLEVEL`](tags/PLEVEL.md) | [integer] | — | Control tag for the output of the profiling routines. |
| [`PLUGINS/FORCE AND STRESS`](tags/PLUGINS_FORCE_AND_STRESS.md) | .True..False. | .False. | calls the Python plugin for the force and stress interface for each ionic relaxation step |
| [`PLUGINS/LOCAL POTENTIAL`](tags/PLUGINS_LOCAL_POTENTIAL.md) | .True..False. | .False. | calls the Python plugin for the local potential interface for each SCF step |
| [`PLUGINS/MACHINE LEARNING`](tags/PLUGINS_MACHINE_LEARNING.md) | .True..False. | .False. | calls the Python plugin for the machine learning interface for each ionic relaxation step |
| [`PLUGINS/ML MODE`](tags/PLUGINS_ML_MODE.md) | none run | none | String-based tag selecting operation mode for running plugins. |
| [`PLUGINS/ML OUTBLOCK`](tags/PLUGINS_ML_OUTBLOCK.md) | [integer] | 1 | Equivalent to for calculations run via plugins instead of using VASP internal force fields. |
| [`PLUGINS/ML OUTPUT MODE`](tags/PLUGINS_ML_OUTPUT_MODE.md) | [integer] | 1 | Equivalent to for calculations run via plugins instead of using VASP internal force fields. |
| [`PLUGINS/NEIGHBOR CUTOFF`](tags/PLUGINS_NEIGHBOR_CUTOFF.md) | [real] | — | determines the cutoff up to which the neighbor list is computed that is passed to the Python plugins. If not set, the neighbor list will be empty. |
| [`PLUGINS/OCCUPANCIES`](tags/PLUGINS_OCCUPANCIES.md) | .True..False. | .False. | calls the Python plugin for the occupancies interface for each ionic relaxation step |
| [`PLUGINS/STRUCTURE`](tags/PLUGINS_STRUCTURE.md) | .True..False. | .False. | calls the Python plugin for the structure interface for each ionic relaxation step |
| [`PMASS`](tags/PMASS.md) | [Real] | 1000 | assigns a fictitious mass (in amu) to the lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with -Dtbdyn). |
| [`POMASS`](tags/POMASS.md) | [real array] | values read from POTCAR | Array of masses of the atoms in atomic units. |
| [`POSNICS`](tags/POSNICS.md) | — | — | The file is an input file that defines the positions to calculate the NMR nucleus-independent chemical shielding (NICS). If it is present in the directory running the job, it will be used by default, though it can be ... |
| [`POTIM`](tags/POTIM.md) | [real] | none, must be set if IBRION = 0 (MD) = 0.5 if IBRION = 1, 2, and 3 (ionic relaxation), and 5 (up to VASP.4.6) = 0.015 if IBRION =5, and 6 (as of VASP.5.1) | sets the time step in molecular dynamics or the step width in ionic relaxations. |
| [`PREC`](tags/PREC.md) | Normal Single SingleN Accurate Low Medium High | Medium for VASP.4.X = Normal since VASP.5.X | specifies the "precision" mode. |
| [`PRECFOCK`](tags/PRECFOCK.md) | Normal Accurate Fast Medium Single Low | Fast for RPAR calculations = Single if PREC =Single or SingleN = Normal else | controls the FFT grids used in the exact exchange routines (Hartree-Fock and hybrid functionals). |
| [`Profiling`](tags/Profiling.md) | — | — | In the most recent version of VASP, profiling routines were added to all important routines in VASP. … |
| [`PROUTINE`](tags/PROUTINE.md) | [integer] | — | Control flag for the output of the profiling routines. |
| [`PSTRESS`](tags/PSTRESS.md) | [real] | 0 | Sets the external pressure in kB or adds corrections to the stress tensor. |
| [`PSUBSYS`](tags/PSUBSYS.md) | [real array] | — | sets the collision probabilities for the atoms in each atomic subsystem in calculations with multiple Anderson thermostats (in case VASP was compiled with -Dtbdyn). |
| [`PTHRESHOLD`](tags/PTHRESHOLD.md) | [real] | — | Control flag for the output of the profiling routines. |
| [`QMAXFOCKAE`](tags/QMAXFOCKAE.md) | [real array] | 0 | Sets the wave vector at which the local augmentation charges are fitted to restore the all-electron charge density on the plane-wave grid. |
| [`QSPIRAL`](tags/QSPIRAL.md) | [real array] | 3*0.0 | the -tag specifies the spin spiral propagation vector. |
| [`QUAD EFG`](tags/QUAD_EFG.md) | [real array] | NTYP*1.0 | nuclear quadrupole moment (in millbarn) for the atomic types on the file. |
| [`RANDOM GENERATOR`](tags/RANDOM_GENERATOR.md) | default pcg_32 | RANDOM_GENERATOR | Specifies the random-number generator used to initialize the wavefunction (see) for electronic minimization, initialize atomic velocities for molecular dynamics, etc. |
| [`RANDOM SEED`](tags/RANDOM_SEED.md) | [integer][integer][integer] | based on the system clock | specifies the seed of the random-number generator (compile VASP with -Dtbdyn). |
| [`ROPT`](tags/ROPT.md) | [real array], one entry for each species on the POTCAR file | -5E-4 if LREAL =Auto and PREC =Normal = -5E-4 if LREAL =Auto and PREC =Single or SingleN = -2.5E-4 if LREAL =Auto and PREC =Accurate = -0.01 if LREAL =Auto and PREC =Low = -0.002 if LREAL =Auto and PREC =Medium = -4E-... | determines how accurately the projectors are represented in real space. With On, the real space projectors are optimized using an algorithm proposed by King-Smith et al. … |
| [`RSMBJ`](tags/RSMBJ.md) | [real] | 7 | sets the $r_{s}^{\mathrm{th}}$ parameter (in bohr) in the LMBJ potential. |
| [`RWIGS`](tags/RWIGS.md) | [real array] | -1 | specifies the Wigner-Seitz radius (in $\AA$) for each atom type. |
| [`SAXIS`](tags/SAXIS.md) | [real array] | (0, 0, 1) | Set the global spin-quantization axis w.r.t. Cartesian coordinates. |
| [`SCALEE`](tags/SCALEE.md) | [real] | 1 | This tag specifies the coupling parameter of the energies and forces between a fully interacting system and a reference system. |
| [`SCISSOR`](tags/SCISSOR.md) | [real] | 0 | specifies the shift for the scissor operator in eV. |
| [`SCSRAD`](tags/SCSRAD.md) | [real] | 120 | defines the cutoff radius (in $\AA$) used in the calculation of $\tau_{ij}$ within the Tkatchenko-Scheffler method. |
| [`SDFTD3 DAMPING`](tags/SDFTD3_DAMPING.md) | zero rational mzero mrational optimizedpower | SDFTD3_DAMPING | sets the type of damping function in the DFT-D3 method implemented in the simple-DFT-D3 package. |
| [`SDFTD3 XC`](tags/SDFTD3_XC.md) | [string] | The functional set by the GGA , METAGGA or XC tag. | sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D3 method implemented in the simple-DFT-D3 package. |
| [`SHAKEMAXITER`](tags/SHAKEMAXITER.md) | [Integer] | 1000 | specifies the maximum number of iterations in the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`SHAKETOL`](tags/SHAKETOL.md) | [Real] | 10^{-5} | specifies the tolerance for the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`SHAKETOLSOFT`](tags/SHAKETOLSOFT.md) | [Real] | SHAKETOL | specifies the soft tolerance for the SHAKE algorithm (in case VASP was compiled with -Dtbdyn). |
| [`SIGMA`](tags/SIGMA.md) | [real] | 0.2 | specifies the width of the smearing in eV. |
| [`SMASS`](tags/SMASS.md) | -3 -2 -1 [real] ≥ 0 | -3 | controls the velocities during an ab-initio molecular-dynamics run. |
| [`SMBJ`](tags/SMBJ.md) | [real] | 2 | sets the $\sigma$ parameter (in $\AA$) in the LMBJ potential. |
| [`SMEARINGS`](tags/SMEARINGS.md) | [real array of length (2 *)] | not set | defines the smearing parameters for in the calculation of the partial occupancies. |
| [`SPRING`](tags/SPRING.md) | [integer] | -5 | gives the spring constant between the images as used in the elastic band method. |
| [`SPRING K`](tags/SPRING_K.md) | [real (array)] | — | Force constant for harmonic bias potential. |
| [`SPRING R0`](tags/SPRING_R0.md) | [real (array)] | — | Position of the minimum for a harmonic bias potential. |
| [`SPRING V0`](tags/SPRING_V0.md) | [real (array)] | 0 for all coordinates with status=8 in ICONST . | Rate at which the bias potential is shifted in $uc/fs$. |
| [`STEP MAX`](tags/STEP_MAX.md) | [real] | 0.1 | The flag defines the trust radius (upper limit) for the optimization step (in $\AA$) in the. |
| [`STEP SIZE`](tags/STEP_SIZE.md) | [real] | 0.01 | The flag defines the trial step size for the optimization step (in $\AA$) in the. |
| [`STOP ON`](tags/STOP_ON.md) | ErrorAlert | Error | defines if the code should stop on errors only or also on alerts. |
| [`SYMPREC`](tags/SYMPREC.md) | [real] | 10^{-5} | determines to which accuracy the positions in the file must be specified (as of VASP.4.4.4). |
| [`SYSTEM`](tags/SYSTEM.md) | [string] | unknown system | The "title string" defined by is for the user only and should help the user to identify what he/she wants to do with this specific input file. |
| [`TEBEG`](tags/TEBEG.md) | [real] | 0 | sets the starting temperature (in K) for an ab-initio molecular dynamics run (0) and other routines (e.g.). |
| [`TEEND`](tags/TEEND.md) | [real] | TEBEG | sets the final temperature (in K) for an ab-initio molecular-dynamics run. |
| [`TILAMBDA`](tags/TILAMBDA.md) | real | 0.0 | defines the coupling parameter $\lambda$ used in Thermodynamic integration using a Hessian reference. The value of $\lambda$ must be from the inverval $\langle 0, 1 \rangle$. |
| [`TIME`](tags/TIME.md) | [real] | 0.4 | controls the time step for 5X and for the initial (steepest descent) phase of 4X. |
| [`TRANSPORT NEDOS`](tags/TRANSPORT_NEDOS.md) | [integer] | 501 | Choose the number of points in the Gauss-Legendre integration grid for the computation of the Onsager coefficients, which in turn are used to compute the transport coefficients. |
| [`TRANSPORT RELAXATION TIME`](tags/TRANSPORT_RELAXATION_TIME.md) | [real] | 1E-14 | Value of the constant relaxation time in unit of seconds. |
| [`TSUBSYS`](tags/TSUBSYS.md) | [real array] | — | sets the temperatures for the atomic subsystems in calculations with multiple Anderson thermostats (in case VASP was compiled with -Dtbdyn). |
| [`VACPOTFLAT`](tags/VACPOTFLAT.md) | [real] | 0.1 | Maximum permissible 2D-averaged electric field for a region considered to be field-free in eV/Å. |
| [`VALUE MAX`](tags/VALUE_MAX.md) | [real array] | — | sets the upper limits for the monitoring of geometric parameters (in case VASP was compiled with -Dtbdyn). |
| [`VALUE MIN`](tags/VALUE_MIN.md) | [real array] | — | sets the lower limits for the monitoring of geometric parameters (in case VASP was compiled with -Dtbdyn). |
| [`VCA`](tags/VCA.md) | [real array] | read from the POTCAR file | is short for the virtual crystal approximation; the tag allows to "weight" each species found in the POTCAR file. |
| [`VCAIMAGES`](tags/VCAIMAGES.md) | [real] | -1 | The tag allows to perform thermodynamic integrations (TI); it defines the coupling parameter λ. |
| [`VCUTOFF`](tags/VCUTOFF.md) | [real] | 1.1 ENCUTGW | The parameter sets the energy cutoff for bare Coulomb matrix elements and controls the basis set for the bare Coulomb interaction. |
| [`VDW A1`](tags/VDW_A1.md) | [real] | — | sets the scaling $a_{1}$ of the critical radii in the rational Becke-Johnson damping function of the DFT-D3 and DFT-D4 methods. |
| [`VDW A2`](tags/VDW_A2.md) | [real] | — | sets the offset $a_{2}$ of the critical radii in the rational Becke-Johnson damping function of the DFT-D3 and DFT-D4 methods. |
| [`VDW ALPHA`](tags/VDW_ALPHA.md) | [real (array)] | — | defines the polarizability $\alpha_{0}$ (bohr$^{3}$) for each species defined in the file. |
| [`VDW BETA`](tags/VDW_BETA.md) | [real] | — | sets the offset for the damping radius or the power for the zero-damping component in the DFT-D3 methods implemented in the simple-DFT-D3 package. |
| [`VDW C6`](tags/VDW_C6.md) | [real (array)] | — | defines the $C_6$ parameters ($\mathrm{Jnm}^{6}\mathrm{mol}^{-1}$) for each species defined in the file. |
| [`VDW C6AU`](tags/VDW_C6AU.md) | [real (array)] | — | defines the $C_6$ parameters ($\mathrm{Hartree}$ $\mathrm{bohr}^{6}$) for each species defined in the file. |
| [`VDW CNRADIUS`](tags/VDW_CNRADIUS.md) | [real] | 21.17 if IVDW =11, 12 or 15 = 15.88 if IVDW =13 | (in Å) sets the coordination number cutoff of the DFT-D3 and DFT-D4 methods. |
| [`VDW D`](tags/VDW_D.md) | [real] | 20 for DFT-D2 and Tkatchenko-Scheffler = 0.6966 for DFT-ulg = 6 for Many-body dispersion energy | defines the damping parameter $d$. |
| [`VDW R0`](tags/VDW_R0.md) | [real (array)] | — | defines the $R_0$ parameters ($\AA$) for each species defined in the file. |
| [`VDW R0AU`](tags/VDW_R0AU.md) | [real (array)] | — | defines the $R_0$ parameters (bohr) for each species defined in the file. |
| [`VDW RADIUS`](tags/VDW_RADIUS.md) | [real] | 50 if IVDW =1, 2, 3, 4, or 21 = 50.20 if IVDW =11, 12, or 15 = 31.75 if IVDW =13 | (in Å) sets the two-body interaction cutoff in van der Waals methods. |
| [`VDW S6`](tags/VDW_S6.md) | [real] | — | sets a parameter in the damping function of van der Waals methods. |
| [`VDW S8`](tags/VDW_S8.md) | [real] | — | sets the scaling $s_{8}$ of the dipole-quadrupole dispersion of the DFT-D3 and DFT-D4 methods. |
| [`VDW S9`](tags/VDW_S9.md) | [real] | 1 if IVDW =13 (DFT-D4 package) = 0 if IVDW =15 (simple DFT-D3 package) = 0 if IVDW =11 or 12 ( cannot be changed ) | sets the contribution of the three-body term to the dispersion energy. |
| [`VDW SR`](tags/VDW_SR.md) | [real] | — | sets a parameter in the damping function of van der Waals methods. |
| [`VDW SR8`](tags/VDW_SR8.md) | [real] | — | sets the radii scaling $s_{r,8}$ in the dipole-quadrupole zero-damping function of the DFT-D3 method. |
| [`VELOCITY`](tags/VELOCITY.md) | [logical] | .false. | Determines whether the ionic velocities are written to the file during an MD run. |
| [`VOSKOWN`](tags/VOSKOWN.md) | 0 1 | 0 | Determines whether Vosko-Wilk-Nusair interpolation is used or not. |
| [`WANNIER90 WIN`](tags/WANNIER90_WIN.md) | [string] | None | sets the content of the wannier90.win file. |
| [`WC`](tags/WC.md) | [real] | 1000. | specifies the weight factor for each step in Broyden mixing scheme (4). |
| [`WEIMIN`](tags/WEIMIN.md) | [real] | 0.001 for IBRION ≥0 = 0 for IBRION =−1 | specifies the maximum weight for a band to be considered empty. |
| [`WRT DENSITY`](tags/WRT_DENSITY.md) | string | None | Select which densities associated to the local potential are written as a post-processing step. |
| [`WRT NMRCUR`](tags/WRT_NMRCUR.md) | 0 1 2 3 4 | 0 | Allows to write the NMR current response in atomic units to file. |
| [`WRT POTENTIAL`](tags/WRT_POTENTIAL.md) | string | None | Select which component of the local potential to be written as a post-processing step. |
| [`XC`](tags/XC.md) | Combination of functionals | GGA if the GGA tag is used = METAGGA if the METAGGA tag is used = The functional specified by LEXCH in the POTCAR file if neither GGA nor METAGGA is used | Specifies a combination of exchange-correlation functionals. |
| [`XC C`](tags/XC_C.md) | [real array] | 1.0*NXC | Multiplication factors for the components of the functional given by the tag. |
| [`XCm Pn`](tags/XCm_Pn.md) | [real] | — | , where $m=1, 2, \ldots$ and $n=1, 2, \ldots$ allows to modify the parameters in a semilocal functional. |
| [`ZAB VDW`](tags/ZAB_VDW.md) | [real] | -0.8491 | The tag specifies the value of the parameter $Z_{ab}$ in the kernel of the nonlocal vdW-DF functional of Dion et al. |
