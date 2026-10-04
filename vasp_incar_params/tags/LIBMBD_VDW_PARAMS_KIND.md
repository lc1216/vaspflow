# LIBMBD VDW PARAMS KIND

> 来源：[VASP Wiki · LIBMBD VDW PARAMS KIND](https://vasp.at/wiki/LIBMBD_VDW_PARAMS_KIND)

**说明**：sets the type of free-atom van der Waals parameters that are used for the methods implemented in the library libMBD of many-body dispersion methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD VDW PARAMS KIND` |
| 类型 | ts tssurf |
| 默认值 | ts (default in libMBD) |

## 官方文档

LIBMBD_VDW_PARAMS_KIND sets the type of free-atom van der Waals parameters that are used for the methods implemented in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3).

---


> **Important**: This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

libMBD is a separate library package that has to be downloaded[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_VDW_PARAMS_KIND%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_1_1-0) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_2-1) [https://github.com/libmbd/](https://github.com/libmbd/)

- [↑](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-0) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-tkatchenko:prl:09_4-0) [A. Tkatchenko and M. Scheffler, Phys. Rev. Lett. **102**, 073005 (2009).](https://doi.org/10.1103/PhysRevLett.102.073005)

- [↑](https://vasp.at/wiki/#cite_ref-ruiz:prb:2016_5-0) [V. G. Ruiz, W. Liu, and A. Tkatchenko, *Density-functional theory with screened van der Waals interactions applied to atomic and molecular adsorbates on close-packed and non-close-packed surfaces*, Phys. Rev. B *93*, 035118 (2016)](https://doi.org/10.1103/PhysRevB.93.035118)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_6-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
