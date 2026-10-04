# LIBMBD METHOD

> 来源：[VASP Wiki · LIBMBD METHOD](https://vasp.at/wiki/LIBMBD_METHOD)

**说明**：selects one of the methods available in the library libMBD of many-body dispersion methods. Only used when.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD METHOD` |
| 类型 | [string] |
| 默认值 | mbd-rsscs (default in libMBD) |

## 官方文档

LIBMBD_METHOD selects one of the methods available in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3). Only used when `IVDW = 14`.

---

LIBMBD_METHOD can be set to a label (string) corresponding to one of the methods listed on the libMBD website (see **method** at the page [[4]](https://vasp.at/wiki/#cite_note-libmbd_input-4)).

> **Mind**: Note that the use of the mbd-nl method[5] is currently not possible, since the associated atomic polarizabilities and semilocal functional are currently not implemented in VASP.

> **Important**: This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

> **Warning**: • There is a severe bug in VASP.6.5.1 and previous versions: during a geometry relaxation, the new atomic positions and cell parameters are not passed to libMBD. See known issue 55 for a patch. • It is recommended to compile libMBD without ScaLAPACK/MPI, otherwise nudged elastic bands (NEB) calculations will not run properly and produce wrong results.

libMBD is a separate library package that has to be downloaded[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_XC](https://vasp.at/wiki/LIBMBD_XC),
[LIBMBD_TS_D](https://vasp.at/wiki/LIBMBD_TS_D),
[LIBMBD_TS_SR](https://vasp.at/wiki/LIBMBD_TS_SR),
[LIBMBD_MBD_A](https://vasp.at/wiki/LIBMBD_MBD_A),
[LIBMBD_MBD_BETA](https://vasp.at/wiki/LIBMBD_MBD_BETA),
[LIBMBD_VDW_PARAMS_KIND](https://vasp.at/wiki/LIBMBD_VDW_PARAMS_KIND),
[LIBMBD_ALPHA](https://vasp.at/wiki/LIBMBD_ALPHA),
[LIBMBD_C6AU](https://vasp.at/wiki/LIBMBD_C6AU),
[LIBMBD_R0AU](https://vasp.at/wiki/LIBMBD_R0AU),
[LIBMBD_N_OMEGA_GRID](https://vasp.at/wiki/LIBMBD_N_OMEGA_GRID),
[LIBMBD_K_GRID](https://vasp.at/wiki/LIBMBD_K_GRID),
[LIBMBD_K_GRID_SHIFT](https://vasp.at/wiki/LIBMBD_K_GRID_SHIFT),
[LIBMBD_PARALLEL_MODE](https://vasp.at/wiki/LIBMBD_PARALLEL_MODE),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_METHOD%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_1_1-0) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_2-1) [https://github.com/libmbd/](https://github.com/libmbd/)

- [↑](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-0) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_4-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

- [↑](https://vasp.at/wiki/#cite_ref-hermann:prl:2020_5-0) [J. Hermann and A. Tkatchenko, *Density Functional Model for van der Waals Interactions: Unifying Many-Body Atomic Approaches with Nonlocal Functionals*, Phys. Rev. Lett. **124**, 146401 (2020).](https://doi.org/10.1103/PhysRevLett.124.146401)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
