# LIBMBD K GRID SHIFT

> 来源：[VASP Wiki · LIBMBD K GRID SHIFT](https://vasp.at/wiki/LIBMBD_K_GRID_SHIFT)

**说明**：sets the shift for the k-mesh of the collective oscillations defined in the methods available in the library libMBD of many-body dispersion methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD K GRID SHIFT` |
| 类型 | [real] |
| 默认值 | 0.5 (default in libMBD) |

## 官方文档

LIBMBD_K_GRID_SHIFT sets the shift for the k-mesh of the collective oscillations defined in the methods available in the library libMBD of many-body dispersion methods[[1]](https://vasp.at/wiki/#cite_note-libmbd_1-1)[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2)[[3]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-3).

---

LIBMBD_K_GRID_SHIFT allows to choose a shift for the k-mesh of the collective oscillations defined in the methods available in the library libMBD of many-body dispersion methods. The value is internally passed to the libMBD input **k_grid_shift** described at the page [[4]](https://vasp.at/wiki/#cite_note-libmbd_input-4).

> **Important**: This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

libMBD is a separate library package that has to be downloaded[[2]](https://vasp.at/wiki/#cite_note-libmbd_2-2) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD),
[LIBMBD_K_GRID](https://vasp.at/wiki/LIBMBD_K_GRID)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_K_GRID_SHIFT%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_1_1-0) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_2-1) [https://github.com/libmbd/](https://github.com/libmbd/)

- [↑](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_3-0) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_4-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
