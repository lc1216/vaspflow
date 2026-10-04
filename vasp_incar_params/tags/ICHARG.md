# ICHARG

> 来源：[VASP Wiki · ICHARG](https://vasp.at/wiki/ICHARG)

**说明**：determines how VASP constructs the initial charge density.

| 字段 | 值 |
| --- | --- |
| 标签 | `ICHARG` |
| 类型 | 0 1 2 4 5 |
| 默认值 | 2 if ISTART =0 = 0 else |
| 默认值条件 | if 0 → 0 |

## 官方文档

ICHARG determines how VASP constructs the *initial* charge density.

---


Calculate the charge density from initial wave functions.

If [ISTART](https://vasp.at/wiki/ISTART) is *internally reset* due to an invalid [WAVECAR](https://vasp.at/wiki/WAVECAR) file, ICHARG will be set to ICHARG=2.

> **Warning**: This may cause convergence problems for some systems.

- ICHARG=1

Read the charge density from [CHGCAR](https://vasp.at/wiki/CHGCAR) file, and extrapolate from the old positions (on [CHGCAR](https://vasp.at/wiki/CHGCAR)) to the new positions using a linear combination of atomic charge densities.

In the [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism), there is, however, one important point to keep in mind: For the on-site densities (that is, the densities within the PAW sphere), only l-decomposed charge densities up to [LMAXMIX](https://vasp.at/wiki/LMAXMIX) are written. Upon restart, the energies might, therefore, differ slightly from the fully converged energies. The discrepancies can be large for the DFT+U method. In this case, one might need to increase [LMAXMIX](https://vasp.at/wiki/LMAXMIX) to 4 (d-elements) or even 6 (f-elements).

When [METAGGA](https://vasp.at/wiki/METAGGA) is performed VASP also reads the [TAUCAR](https://vasp.at/wiki/TAUCAR) file if present. The kinetic energy density from [TAUCAR](https://vasp.at/wiki/TAUCAR) is used to initialize meta-GGA calculations. Warning: if no [TAUCAR](https://vasp.at/wiki/TAUCAR) file is present, VASP will start with an empty kinetic energy density that is updated upon the first charge density update after the [NELMDL](https://vasp.at/wiki/NELMDL) delay phase.

> **Tip**: To improve convergence and reduce the number of electronic steps, it is recommended to set ICHARG = 1 when starting calculations repeatedly with small changes in the input parameters.

- ICHARG=2

Take superposition of atomic charge densities.

- ICHARG=4

Read potential from file [POT](https://vasp.at/wiki/POT). The local potential on the file [POT](https://vasp.at/wiki/POT) is written by the optimized-effective-potential methods (OEP), if the flag [LVTOT](https://vasp.at/wiki/LVTOT)=.TRUE. is supplied in the [INCAR](https://vasp.at/wiki/INCAR) file. Supported as of VASP.5.1.

- ICHARG=5

External charge-density-update mode to read in and add an external correction to the Kohn-Sham (KS) occupations in every SCF step of the [electronic minimization](https://vasp.at/wiki/Electronic_minimization). The initialization of the charge density is done as in ICHARG=1, and after [NELMDL](https://vasp.at/wiki/NELMDL) steps VASP reads the occupations from a user-supplied text file [GAMMA](https://vasp.at/wiki/GAMMA) (or [vaspgamma.h5](https://vasp.at/wiki/Vaspgamma.h5) if compiled with [HDF5 support](https://vasp.at/wiki/Category:HDF5_support)) for each k point in each SCF step. The procedure described in Ref.[[1]](https://vasp.at/wiki/#cite_note-schueler:jpcm:30-1) Eq. (30)-(32) is then used to construct a new charge density from the combined occupations (KS occupations + [GAMMA](https://vasp.at/wiki/GAMMA) file), from which the next KS potential is constructed. The [DFT workflow](https://vasp.at/wiki/Electronic_minimization) continues after a user-supplied [vasp.lock](https://vasp.at/wiki/Vasp.lock) file is read. Additionally, with ICHARG=5 after each SCF step VASP writes out all with [LOCPROJ](https://vasp.at/wiki/LOCPROJ) defined wave function projections. The ICHARG=5 mode can be used with an external code that modifies the occupations, and requires extra output after each SCF step. The TRIQS software package[[2]](https://vasp.at/wiki/#cite_note-parcollet:cpc:196-2) makes use of it to perform charge self-consistent DFT plus dynamical mean field theory (DMFT) calculations[[3]](https://vasp.at/wiki/#cite_note-merkel:joss:7-3)[[4]](https://vasp.at/wiki/#cite_note-aichhorn:cpc:204-4). See the [DFT+DMFT](https://vasp.at/wiki/DFT%2BDMFT_calculations) howto page for a tutorial.

- ICHARG=10

non-selfconsistent calculations: Adding 10 to the value of ICHARG, e.g., ICHARG=11 or 12 (or the less convenient value 10) means that the charge density will be kept constant during the *entire electronic minimization*.

There are several reasons why to keep the charge density constant:

- ICHARG=11

To obtain the eigenvalues (for band-structure plots) or the density of states (DOS) of a given charge density read from [CHGCAR](https://vasp.at/wiki/CHGCAR). The self-consistent [CHGCAR](https://vasp.at/wiki/CHGCAR) file must be determined beforehand by a fully self-consistent calculation with a k-point grid spanning the entire Brillouin zone.

- ICHARG=12

Non-self-consistent calculations for a superposition of atomic charge densities. This is in the spirit of the non-self-consistent [Harris-Foulkes functional](https://vasp.at/wiki/Harris-Foulkes_functional). The stress and the forces calculated by VASP are correct, and it is possible to perform an ab-initio MD for the non-selfconsistent [Harris-Foulkes functional](https://vasp.at/wiki/Harris-Foulkes_functional).

> **Tip**: If ICHARG is set to 11 or 12, it is strongly recommended to set LMAXMIX to twice the maximum l-quantum number in the pseudopotentials. Thus, for s and p elements LMAXMIX should be set to 2, for d elements LMAXMIX should be set to 4, and for f elements LMAXMIX should be set to 6.

The initial charge density is of importance in the following cases:

- If ICHARG≥10 the charge density remains constant during the run.

- For all algorithms except [IALGO](https://vasp.at/wiki/IALGO)=5X the initial charge density is used to set up the initial Hamiltonian that is used in the first few non-selfconsistent steps, c.f., [NELMDL](https://vasp.at/wiki/NELMDL) tag.

### Related tags and articles

[Restart and output files cheat sheet](https://vasp.at/wiki/Restart_and_output_files_cheat_sheet)

[CHGCAR](https://vasp.at/wiki/CHGCAR), [TAUCAR](https://vasp.at/wiki/TAUCAR), [ISTART](https://vasp.at/wiki/ISTART), [LCHARG](https://vasp.at/wiki/LCHARG), [LMAXMIX](https://vasp.at/wiki/LMAXMIX), [NELMDL](https://vasp.at/wiki/NELMDL), [INIWAV](https://vasp.at/wiki/INIWAV), [GAMMA](https://vasp.at/wiki/GAMMA), [vaspgamma.h5](https://vasp.at/wiki/Vaspgamma.h5)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ICHARG%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-schueler:jpcm:30_1-0) [M. Schüler, O. E. Peil, G. J. Kraberger, R. Pordzik, M. Marsman, G. Kresse, T. O. Wehling, and M. Aichhorn, Journal of Physics: Condensed Matter **30**, 475901 (2018).](https://doi.org/10.1088/1361-648X/aae80a)

- [↑](https://vasp.at/wiki/#cite_ref-parcollet:cpc:196_2-0) [O. Parcollet, M. Ferrero, T. Ayral, H. Hafermann, I. Krivenko, L. Messio and P. Seth, Computer Physics Communications **196**, 398 (2015).](http://dx.doi.org/10.1016/j.cpc.2015.04.023)

- [↑](https://vasp.at/wiki/#cite_ref-merkel:joss:7_3-0) [M. E. Merkel, A. Carta, S. Beck and Alexander Hampel, Journal of Open Source Software **7**, 77 (2022).](https://doi.org/10.21105/joss.04623)

- [↑](https://vasp.at/wiki/#cite_ref-aichhorn:cpc:204_4-0) [M. Aichhorn, L. Pourovskii, P. Seth, V. Vildosola, M. Zingl, O. E. Peil, X. Deng, J. Mravlje, G. J. Kraberger, C. Martins, M. Ferrero, O. Parcollet, Computer Physics Communications **204**, 200 (2016).](https://doi.org/10.1016/j.cpc.2016.03.014)

---

分类：Charge density、Electronic ground-state properties、Electronic minimization、Electronic occupancy、INCAR tag
