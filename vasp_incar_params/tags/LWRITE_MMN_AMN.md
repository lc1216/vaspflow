# LWRITE MMN AMN

> 来源：[VASP Wiki · LWRITE MMN AMN](https://vasp.at/wiki/LWRITE_MMN_AMN)

**说明**：.TRUE. tells the VASP2WANNIER90 interface to write the wannier90.mmn and wannier90.amn files.

| 字段 | 值 |
| --- | --- |
| 标签 | `LWRITE MMN AMN` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .TRUE. if LWANNIER90 =.TRUE. = .FALSE. otherwise |
| 默认值条件 | if.TRUE. → .FALSE. |

## 官方文档

---

When running WANNIER90 in library mode ([LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN)=.TRUE.), the **wannier90.mmn** and **wannier90.amn** files are not written. The information these files normally contain is passed on to wannier_run internally. If you want these files to be written anyway, for instance, to be able to run WANNIER90 standalone later on, set LWRITE_MMN_AMN=.TRUE. in the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LWRITE_MMN_AMN%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Wannier functions
