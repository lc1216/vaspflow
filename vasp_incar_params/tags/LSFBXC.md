# LSFBXC

> 来源：[VASP Wiki · LSFBXC](https://vasp.at/wiki/LSFBXC)

**说明**：Removes sources and drains from the exchange-correlation B field.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSFBXC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

Removes sources and drains from the exchange-correlation B field.

---


Moore et al. implemented the same feature in a parallel work[[2]](https://vasp.at/wiki/#cite_note-guy:patch:2024-2)[[3]](https://vasp.at/wiki/#cite_note-guy:arxiv:2024-3) and performed more extensive applications. Whether the two implementations are identical has not been tested, and no publication is associated with the present implementation (by Marie-Therese Huebsch) using LSFBXC.

### Related tags and articles

[XC](https://vasp.at/wiki/XC), [GGA](https://vasp.at/wiki/GGA)

### References

- [↑](https://vasp.at/wiki/#cite_ref-sharma:jctc:2018_1-0) [Sharma, S., Gross, E. K. U., Sanna, A., and Dewhurst, J. K., *Source-free exchange-correlation magnetic fields in density functional theory*, J. Chem. Theory Comput., **14**, 1247-1253 (2018).](https://doi.org/10.1021/acs.jctc.7b01049)

- [↑](https://vasp.at/wiki/#cite_ref-guy:patch:2024_2-0) [Source free Bxc field patch by Moore et al.](https://github.com/guycmoore/source_free_Bxc_VASP)

- [↑](https://vasp.at/wiki/#cite_ref-guy:arxiv:2024_3-0) [Moore, G. C., Horton, M. K., Kaplan, A. D., Ashour, O. A., Griffin, S. M., Persson, K. A. *Noncollinear ground states of solids with a source-free exchange correlation functional*, Phys. Rev. B, **111**, 094417 (2025).](https://doi.org/10.1103/PhysRevB.111.094417)

---

分类：Exchange-correlation functionals、INCAR tag、Magnetism
