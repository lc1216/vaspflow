# LIBMBD PARALLEL MODE

> 来源：[VASP Wiki · LIBMBD PARALLEL MODE](https://vasp.at/wiki/LIBMBD_PARALLEL_MODE)

**说明**：selects the parallelization scheme used in the library libMBD of many-body dispersion methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD PARALLEL MODE` |
| 类型 | auto kpoints atoms |
| 默认值 | auto (default in libMBD) |

## 官方文档

LIBMBD_PARALLEL_MODE selects the parallelization scheme used in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3).

---

LIBMBD_PARALLEL_MODE allows to choose the parallelization scheme used in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3). The value is internally passed to the libMBD input **parallel_mode** described at the page [[4]](https://vasp.at/wiki/#cite_note-libmbd_input-4).

> **Important**: • The LIBMBD_PARALLEL_MODE tag can be used only if libMBD was compiled with MPI parallelization enabled. • This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

libMBD is a separate library package that has to be downloaded[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_PARALLEL_MODE%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_1_1-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_1_1-1) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_2-1) [c](https://vasp.at/wiki/#cite_ref-libmbd_2_2-2) [https://github.com/libmbd/](https://github.com/libmbd/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-0) [b](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-1) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_4-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
