# LWANNIER90 RUN

> 来源：[VASP Wiki · LWANNIER90 RUN](https://vasp.at/wiki/LWANNIER90_RUN)

**说明**：executes wannier_setup (see .TRUE.) and subsequently runs [http://www.wannier.org WANNIER90] in library mode (wannier_run).

| 字段 | 值 |
| --- | --- |
| 标签 | `LWANNIER90 RUN` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LWANNIER90_RUN executes wannier_setup (see [LWANNIER90](https://vasp.at/wiki/LWANNIER90)=.TRUE.) and subsequently runs [WANNIER90](http://www.wannier.org) in library mode (wannier_run).

---

For details on the execution of wannier_setup in VASP, see the description of the [LWANNIER90](https://vasp.at/wiki/LWANNIER90)-tag.
For information on the many tags one may set in the [wannier90.win](https://vasp.at/wiki/index.php?title=Wannier90.win&action=edit&redlink=1) file to control the execution of WANNIER90 (be it standalone or in library mode) we refer to the [WANNIER90 manual](http://www.wannier.org/doc/user_guide.pdf).

**Mind**: when running WANNIER90 in library mode, the [wannier90.mmn](https://vasp.at/wiki/index.php?title=Wannier90.mmn&action=edit&redlink=1) and [wannier90.amn](https://vasp.at/wiki/index.php?title=Wannier90.amn&action=edit&redlink=1) files are not written. The information these files normally contain is passed on to wannier_run internally. If you want these files to be written anyway, for instance to be able to run WANNIER90 standalone later on, one should add

```
LWRITE_MMN_AMN=.TRUE.
```

to the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWRITE_MMN_AMN](https://vasp.at/wiki/LWRITE_MMN_AMN),
[LWRITE_UNK](https://vasp.at/wiki/LWRITE_UNK),
[NUM_WANN](https://vasp.at/wiki/NUM_WANN),
[LWRITE_SPN](https://vasp.at/wiki/LWRITE_SPN),
[WANNIER90_WIN](https://vasp.at/wiki/WANNIER90_WIN),
[LWRITE_WANPROJ](https://vasp.at/wiki/LWRITE_WANPROJ),
[WANPROJ](https://vasp.at/wiki/WANPROJ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LWANNIER90_RUN%22_incategory:%22Examples%22)

---

---

分类：Constrained-random-phase approximation、INCAR tag、Wannier functions
