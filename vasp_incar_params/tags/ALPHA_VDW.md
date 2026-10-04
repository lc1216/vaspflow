# ALPHA VDW

> 来源：[VASP Wiki · ALPHA VDW](https://vasp.at/wiki/ALPHA_VDW)

**说明**：Specify $\alpha$ in vdW-DF3-opt1/vdW-DF3-opt2.

| 字段 | 值 |
| --- | --- |
| 标签 | `ALPHA VDW` |
| 类型 | [real] |
| 默认值 | 0.94950 for IVDW_NL =3 or = 0.28248 for IVDW_NL =4 |
| 默认值条件 | for 3 or → 0.28248 |

## 官方文档

Specify ${ \alpha }$ in vdW-DF3-opt1/vdW-DF3-opt2.

---

The ALPHA_VDW tag allows to specify the value of the parameter ${ \alpha }$ in the kernel of the vdW-DF3-opt1/vdW-DF3-opt2 nonlocal van der Waals functionals.[[1]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-1)

### Related tags and articles

[GAMMA_VDW](https://vasp.at/wiki/GAMMA_VDW),
[PARAM1](https://vasp.at/wiki/PARAM1),
[PARAM2](https://vasp.at/wiki/PARAM2),
[Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ALPHA_VDW%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_1-0) [D. Chakraborty, K. Berland, and T. Thonhauser, *Next-Generation Nonlocal van der Waals Density Functional*, J. Chem. Theory Comput. **16**, 5893 (2020).](https://doi.org/10.1021/acs.jctc.0c00471)

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
