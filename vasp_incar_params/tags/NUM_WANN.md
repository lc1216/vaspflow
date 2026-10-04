# NUM WANN

> 来源：[VASP Wiki · NUM WANN](https://vasp.at/wiki/NUM_WANN)

**说明**：Controls the number of Wannier orbitals to be constructed.

| 字段 | 值 |
| --- | --- |
| 标签 | `NUM WANN` |
| 类型 | [integer] |
| 默认值 | NBANDS |

## 官方文档

Controls the number of Wannier orbitals to be constructed.

---

This tag is used to determine the number of Wannier orbitals to be constructed in the [SCDM method](https://vasp.at/wiki/Category:Wannier_functions#Selected_columns_of_the_density_matrix_(SCDM)).

Since VASP 6.2.0, NUM_WANN also determines the number of Wannier orbitals to be used with wannier90.
Note that the `num_wann` value written to the `wannier90.win` file is always the value of NUM_WANN known by vasp.

When using [LOCPROJ](https://vasp.at/wiki/LOCPROJ) for Wannierization, it is not necessary to set NUM_WANN.
In this case, the number of Wannier orbitals is automatically set equal to the number of local functions.

### Related tags and articles

[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LSCDM](https://vasp.at/wiki/LSCDM),
[CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE)

---

---

分类：Constrained-random-phase approximation、INCAR tag、Wannier functions
