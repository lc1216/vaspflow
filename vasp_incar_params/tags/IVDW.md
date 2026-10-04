# IVDW

> 来源：[VASP Wiki · IVDW](https://vasp.at/wiki/IVDW)

**说明**：specifies a vdW dispersion term of the atom-pairwise or many-body type.

| 字段 | 值 |
| --- | --- |
| 标签 | `IVDW` |
| 类型 | [integer] |
| 默认值 | 0 (no correction) |

## 官方文档

IVDW specifies a vdW dispersion term of the atom-pairwise or many-body type.

---

### Available vdW atom-pairwise and many-body methods

With all methods listed below, a dispersion correction is added to the total energy, but also to the atomic forces and stress tensor, such that lattice relaxations, molecular dynamics, and vibrational analysis (via finite differences) can be performed. Note, however, that these correction schemes are currently not available for phonon calculations based on [density functional perturbation theory](https://vasp.at/wiki/Phonons:_Theory#Density_functional_perturbation_theory).

| --- | --- | --- |
| 1 or 10 | pairwise | DFT-D2 method of Grimme.[1] Available as of VASP.5.2.11. |
| 11 | pairwise | DFT-D3 method of Grimme with zero-damping function.[2] Available as of VASP.5.3.4. |
| 12 | pairwise | DFT-D3 method with Becke-Johnson damping function.[3] Available as of VASP.5.3.4. |
| 15 | pairwise | DFT-D3 methods available in the simple-DFT-D3 library.[4][5][6] Available as of VASP.6.6.0 as external package. |
| 13 | pairwise | DFT-D4 method.[7][8][9] Available as of VASP.6.2 as external package. |
| 3 | pairwise | DFT-ulg[10] method. Available as of VASP.5.3.5. |
| 4 | pairwise | dDsC dispersion correction[11][12] method. Available as of VASP.5.4.1. |
| 2 or 20 | pairwise | Tkatchenko-Scheffler method.[13] Available as of VASP.5.3.3. |
| 21 | pairwise | Tkatchenko-Scheffler method with iterative Hirshfeld partitioning.[14][15] Available as of VASP.5.3.5. |
| 202 | many-body | Many-body dispersion energy method (MBD@rsSCS).[16][17] Available as of VASP.5.4.1. |
| 263 | many-body | Many-body dispersion energy with fractionally ionic model for polarizability method (MBD@rSC/FI).[18][19] Available as of VASP.6.1.0. |
| 14 | pairwise and many-body | One of the methods available in the library libMBD of many-body dispersion methods.[20][21][22] Available as of VASP.6.4.3 as external package. |

> **Mind**: • The libMBD implementations (IVDW=14) of the Tkatchenko-Scheffler methods and their MBD extensions are much faster (analytical calculation of the forces) than the VASP implementations (numerical calculation of the forces). Therefore, it is strongly recommended to use the libMBD implementation if available. • The parameter LVDW used in previous versions of VASP (5.2.11 and later) to activate the DFT-D2 method is now obsolete. If LVDW=.TRUE. is defined, IVDW is automatically set to 1 (unless IVDW is specified in INCAR).

### Related tags and articles

[DFT-D2](https://vasp.at/wiki/DFT-D2),
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[DFT-D4](https://vasp.at/wiki/DFT-D4),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Self-consistent screening in Tkatchenko-Scheffler method](https://vasp.at/wiki/Self-consistent_screening_in_Tkatchenko-Scheffler_method),
[Tkatchenko-Scheffler method with iterative Hirshfeld partitioning](https://vasp.at/wiki/Tkatchenko-Scheffler_method_with_iterative_Hirshfeld_partitioning),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy),
[Many-body dispersion energy with fractionally ionic model for polarizability](https://vasp.at/wiki/Many-body_dispersion_energy_with_fractionally_ionic_model_for_polarizability),
[DFT-ulg](https://vasp.at/wiki/DFT-ulg),
[dDsC dispersion correction](https://vasp.at/wiki/DDsC_dispersion_correction),
[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD)

See also the alternative vdW-DF functionals: [LUSE_VDW](https://vasp.at/wiki/LUSE_VDW), [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals).

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IVDW%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-grimme:jcc:06_1-0) [S. Grimme, J. Comput. Chem. **27**, 1787 (2006).](https://doi.org/10.1002/jcc.20495)

- [↑](https://vasp.at/wiki/#cite_ref-grimme:jcp:10_2-0) [S. Grimme, J. Antony, S. Ehrlich, and S. Krieg, J. Chem. Phys. **132**, 154104 (2010).](https://doi.org/10.1063/1.3382344)

- [↑](https://vasp.at/wiki/#cite_ref-grimme:jcc:11_3-0) [S. Grimme, S. Ehrlich, and L. Goerigk, J. Comput. Chem. **32**, 1456 (2011).](https://doi.org/10.1002/jcc.21759)

- [↑](https://vasp.at/wiki/#cite_ref-ehlert:joss:2024_4-0) [S. Ehlert, *Simple dft-d3: library first implementation of the d3 dispersion correction*, J. Open Source Softw. **9**, 7169 (2024).](https://doi.org/10.21105/joss.07169)

- [↑](https://vasp.at/wiki/#cite_ref-sdftd3_1_5-0) [https://dftd3.readthedocs.io](https://dftd3.readthedocs.io/)

- [↑](https://vasp.at/wiki/#cite_ref-sdftd3_2_6-0) [https://github.com/dftd3](https://github.com/dftd3/)

- [↑](https://vasp.at/wiki/#cite_ref-caldeweyher:jcp:2019_7-0) [E. Caldeweyher, S. Ehlert, A. Hansen, H. Neugebauer, S. Spicher, C. Bannwarth, and S. Grimme, J. Chem. Phys. **150**, 154122 (2019).](https://doi.org/10.1063/1.5090222)

- [↑](https://vasp.at/wiki/#cite_ref-dftd4_1_8-0) [https://dftd4.readthedocs.io](https://dftd4.readthedocs.io/)

- [↑](https://vasp.at/wiki/#cite_ref-dftd4_2_9-0) [https://github.com/dftd4](https://github.com/dftd4/)

- [↑](https://vasp.at/wiki/#cite_ref-kim:jpcl:2012_10-0) [H. Kim, J.-M. Choi, and W. A. Goddard, III, J. Phys. Chem. Lett. **3**, 360 (2012).](https://doi.org/10.1021/jz2016395)

- [↑](https://vasp.at/wiki/#cite_ref-steinmann:jcp:11_11-0) [S. N. Steinmann and C. Corminboeuf, J. Chem. Phys. **134**, 044117 (2011).](https://doi.org/10.1063/1.3545985)

- [↑](https://vasp.at/wiki/#cite_ref-steinmann:jctc:11_12-0) [S. N. Steinmann and C. Corminboeuf, J. Chem. Theory Comput. **7**, 3567 (2011).](https://doi.org/10.1021/ct200602x)

- [↑](https://vasp.at/wiki/#cite_ref-tkatchenko:prl:09_13-0) [A. Tkatchenko and M. Scheffler, Phys. Rev. Lett. **102**, 073005 (2009).](https://doi.org/10.1103/PhysRevLett.102.073005)

- [↑](https://vasp.at/wiki/#cite_ref-bucko:jctc:13_14-0) [T. Bučko, S. Lebègue, J. Hafner, and J. G. Ángyán, J. Chem. Theory Comput. **9**, 4293 (2013)](https://doi.org/10.1021/ct400694h)

- [↑](https://vasp.at/wiki/#cite_ref-bucko:jcp:14_15-0) [T. Bučko, S. Lebègue, J. G. Ángyán, and J. Hafner, J. Chem. Phys. **141**, 034114 (2014).](https://doi.org/10.1063/1.4890003)

- [↑](https://vasp.at/wiki/#cite_ref-tkatchenko:prl:12_16-0) [A. Tkatchenko, R. A. DiStasio, Jr., R. Car, and M. Scheffler, Phys. Rev. Lett. **108**, 236402 (2012).](https://doi.org/10.1103/PhysRevLett.108.236402)

- [↑](https://vasp.at/wiki/#cite_ref-ambrosetti:jcp:14_17-0) [A. Ambrosetti, A. M. Reilly, and R. A. DiStasio Jr., J. Chem. Phys. **140**, 018A508 (2014).](https://doi.org/10.1063/1.4865104)

- [↑](https://vasp.at/wiki/#cite_ref-gould:jctc:2016_a_18-0) [T. Gould and T. Bučko, *C6 Coefficients and Dipole Polarizabilities for All Atoms and Many Ions in Rows 1–6 of the Periodic Table*, J. Chem. Theory Comput. **12**, 3603 (2016).](https://doi.org/10.1021/acs.jctc.6b00361)

- [↑](https://vasp.at/wiki/#cite_ref-gould:jctc:2016_b_19-0) [T. Gould, S. Lebègue, J. G. Ángyán, and T. Bučko, *A Fractionally Ionic Approach to Polarizability and van der Waals Many-Body Dispersion Calculations*, J. Chem. Theory Comput. **12**, 5920 (2016).](https://doi.org/10.1021/acs.jctc.6b00925)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_1_20-0) [https://libmbd.github.io/](https://libmbd.github.io/)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_2_21-0) [https://github.com/libmbd/](https://github.com/libmbd/)

- [↑](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_22-0) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
