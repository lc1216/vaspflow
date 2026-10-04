# LIBMBD TS SR

> 来源：[VASP Wiki · LIBMBD TS SR](https://vasp.at/wiki/LIBMBD_TS_SR)

**说明**：sets the value of the scaling factor $s_R$ in the Tkatchenko-Scheffler method as implemented in the library libMBD of many-body dispersion methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBMBD TS SR` |
| 类型 | [real] |
| 默认值 | value that was determined for the exchange-correlation functional set with LIBMBD_XC |

## 官方文档

LIBMBD_TS_SR sets the value of the scaling factor ${ s_R }$ in the Tkatchenko-Scheffler method[[1]](https://vasp.at/wiki/#cite_note-tkatchenko:prl:09-1) as implemented in the library libMBD of many-body dispersion methods[[2]](https://vasp.at/wiki/#cite_note-libmbd_1-2)[[3]](https://vasp.at/wiki/#cite_note-libmbd_2-3)[[4]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-4).

---

LIBMBD_TS_SR allows to choose the value of the scaling factor ${ s_R }$ in the Tkatchenko-Scheffler method[[1]](https://vasp.at/wiki/#cite_note-tkatchenko:prl:09-1) as implemented in the library libMBD of many-body dispersion methods[[2]](https://vasp.at/wiki/#cite_note-libmbd_1-2)[[3]](https://vasp.at/wiki/#cite_note-libmbd_2-3)[[4]](https://vasp.at/wiki/#cite_note-hermann:jcp:2023-4). The value is internally passed to the libMBD input **ts_sr** described at the page [[5]](https://vasp.at/wiki/#cite_note-libmbd_input-5). LIBMBD_TS_SR is similar to the [VDW_SR](https://vasp.at/wiki/VDW_SR) tag that is used for the VASP implementation of the Tkatchenko-Scheffler method.


> **Important**: This feature is available from VASP.6.4.3 onwards that needs to be compiled with -DLIBMBD.

libMBD is a separate library package that has to be downloaded[[3]](https://vasp.at/wiki/#cite_note-libmbd_2-3) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DLIBMBD) and [links to the libraries](https://vasp.at/wiki/Makefile.include#LIBMBD_.28optional.29).

### Related tags and articles

[LIBMBD_METHOD](https://vasp.at/wiki/LIBMBD_METHOD),
[LIBMBD_XC](https://vasp.at/wiki/LIBMBD_XC),
[LIBMBD_TS_D](https://vasp.at/wiki/LIBMBD_TS_D),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBMBD_TS_SR%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-tkatchenko:prl:09_1-0) [b](https://vasp.at/wiki/#cite_ref-tkatchenko:prl:09_1-1) [A. Tkatchenko and M. Scheffler, Phys. Rev. Lett. **102**, 073005 (2009).](https://doi.org/10.1103/PhysRevLett.102.073005)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_1_2-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_1_2-1) [https://libmbd.github.io/](https://libmbd.github.io/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libmbd_2_3-0) [b](https://vasp.at/wiki/#cite_ref-libmbd_2_3-1) [c](https://vasp.at/wiki/#cite_ref-libmbd_2_3-2) [https://github.com/libmbd/](https://github.com/libmbd/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_4-0) [b](https://vasp.at/wiki/#cite_ref-hermann:jcp:2023_4-1) [J. Hermann, M. Stöhr, S. Góger, S. Chaudhuri, B. Aradi, R. J. Maurer, and A. Tkatchenko, *libMBD: A general-purpose package for scalable quantum many-body dispersion calculations*, J. Chem. Phys. **159**, 174802 (2023).](https://doi.org/10.1063/5.0170972)

- [↑](https://vasp.at/wiki/#cite_ref-libmbd_input_5-0) [https://libmbd.github.io/type/mbd_input_t.html](https://libmbd.github.io/type/mbd_input_t.html)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
