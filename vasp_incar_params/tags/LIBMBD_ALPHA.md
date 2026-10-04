# LIBMBD ALPHA

> 来源：[VASP Wiki · LIBMBD ALPHA](https://vasp.at/wiki/LIBMBD_ALPHA)

**说明**：defines the free-atom polarizabilities $\alpha_{0}$ (bohr$^{3}$) used in the Tkatchenko-Scheffler and Many-body dispersion energy methods as implemented in the library libMBD of many-body dispersion methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD ALPHA` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

LIBMBD_ALPHA defines the free-atom polarizabilities ${ \alpha_{0} }$ (bohr${ ^{3} }$) used in the [Tkatchenko-Scheffler](https://vasp.at/wiki/Tkatchenko-Scheffler_method) and [Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy) methods as implemented in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3).

---

LIBMBD_ALPHA allows to set values for the free-atom polarizabilities ${ \alpha_{0} }$ (bohr${ ^{3} }$) used in the [Tkatchenko-Scheffler](https://vasp.at/wiki/Tkatchenko-Scheffler_method) and [Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy) methods as implemented in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3). For each atom listed in the [POSCAR](https://vasp.at/wiki/POSCAR) file, a value has to be provided. The values are internally passed to the first column of the libMBD input **free_values** described at the page [[4]](https://vasp.at/wiki/#cite_note-libmbd_input-4).

> **Important**: This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

libMBD is a separate library package that has to be downloaded[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD),
[LIBMBD_C6AU](https://vasp.at/wiki/LIBMBD_C6AU),
[LIBMBD_R0AU](https://vasp.at/wiki/LIBMBD_R0AU),
[Tkatchenko-Scheffler](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_ALPHA%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_1_1-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_1_1-1) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_2-1) [c](https://vasp.at/wiki/#cite_ref-libmbd_2_2-2) [https://github.com/libmbd/](https://github.com/libmbd/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-0) [b](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-1) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_4-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
