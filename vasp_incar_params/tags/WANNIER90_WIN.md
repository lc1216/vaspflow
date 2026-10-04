# WANNIER90 WIN

> 来源：[VASP Wiki · WANNIER90 WIN](https://vasp.at/wiki/WANNIER90_WIN)

**说明**：sets the content of the wannier90.win file.

| 字段 | 值 |
| --- | --- |
| 标签 | `WANNIER90 WIN` |
| 类型 | [string] |
| 默认值 | None |

## 官方文档

WANNIER90_WIN sets the content of the **wannier90.win** file.

---

The WANNIER90_WIN tag is a multiline string, where the content of the **wannier90.win** file can be specified. For instance,

```
exclude_bands 17-64

Begin Projections
Si:sp3
End Projections

# Disentanglement
dis_win_min = -7
dis_win_max = 16
dis_num_iter = 100

guiding_centres = true
"
```

Additionally, the value of some [Wannier90 tags](https://github.com/wannier-developers/wannier90/raw/v3.1.0/doc/compiled_docs/user_guide.pdf)  is set automatically based on the VASP calculation, e.g., *kpoints*, *atoms*, *unit_cell*, *mp_grid*, *spinors*, *num_bands*, *num_wann*.

Available as of VASP 6.2.0.

### Related tags and articles

[NUM_WANN](https://vasp.at/wiki/NUM_WANN),
[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22WANNIER90_WIN%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Wannier functions
