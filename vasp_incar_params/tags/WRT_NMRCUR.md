# WRT NMRCUR

> 来源：[VASP Wiki · WRT NMRCUR](https://vasp.at/wiki/WRT_NMRCUR)

**说明**：Allows to write the NMR current response in atomic units to file.

| 字段 | 值 |
| --- | --- |
| 标签 | `WRT NMRCUR` |
| 类型 | 0 1 2 3 4 |
| 默认值 | 0 |

## 官方文档

Allows to write the [NMR](https://vasp.at/wiki/Category:NMR) current response in atomic units to file.

> **Mind**: Available as of VASP 6.6.0

---

In conjunction with `LCHIMAG = True`, WRT_NMRCUR allows to write the current response on the fine grid [NGXF](https://vasp.at/wiki/NGXF) x [NGYF](https://vasp.at/wiki/NGYF) x [NGZF](https://vasp.at/wiki/NGZF) in atomic units (hartree bohr${ ^{-2} }$) to an external magnetic field within [linear response NMR](https://vasp.at/wiki/Category:NMR).

> **Important**: The fine FFT grid is only the plane-wave contribution to the current response; the one-center diamagnetic and paramagnetic contributions are calculated on radial grids and not the fine FFT grid. This does not affect the chemical shieldings, which include the contribution from all three parts.

The output is written to [NMRCURBX](https://vasp.at/wiki/NMRCURBX), [NMRCURBY](https://vasp.at/wiki/NMRCURBY), and/or [NMRCURBZ](https://vasp.at/wiki/NMRCURBZ) depending on the selected direction of the perturbing ${ \mathbf{B} }$ field:


- `WRT_NMRCUR = 1`: ${ B_x }$

- `WRT_NMRCUR = 2`: ${ B_y }$

- `WRT_NMRCUR = 3`: ${ B_z }$

- `WRT_NMRCUR = 4`: all three directions of ${ \mathbf{B}=(B_x,B_y,B_z)^T }$

It is also written to [vaspout.h5](https://vasp.at/wiki/Vaspout.h5), if compiled with [HDF5 support](https://vasp.at/wiki/Makefile.include#Customize). You can find the data groups

```
 /results/nmrcurbx        Group
 /results/nmrcurbx/grid   Dataset {3}
 /results/nmrcurbx/structure Group
 /results/nmrcurbx/structure/position Group
 /results/nmrcurbx/structure/position/direct_coordinates Dataset {SCALAR}
 /results/nmrcurbx/structure/position/ion_sha256 Dataset {1}
 /results/nmrcurbx/structure/position/ion_types Dataset {1}
 /results/nmrcurbx/structure/position/lattice_vectors Dataset {3, 3}
 /results/nmrcurbx/structure/position/number_ion_types Dataset {1}
 /results/nmrcurbx/structure/position/position_ions Dataset {2, 3}
 /results/nmrcurbx/structure/position/scale Dataset {SCALAR}
 /results/nmrcurbx/structure/position/system Dataset {SCALAR}
 /results/nmrcurbx/values Dataset {3, 24, 24, 24}
```

and use [py4vasp](https://vasp.at/py4vasp/latest/index.html) to access these, e.g., using

```
import py4vasp as pv
calc = pv.Calculation.from_path(".")
calc.current_density.to_contour("NMR(x)", a=0.5) + calc.current_density.to_quiver("NMR(x)", a=0.5)
```

to select the current response triggered by ${ B_x }$. It will result in a contour plot showing the magnitude of the current density and a quiver plot with the projected current in the selected plane. The plane is selected as a fraction ${ x }$ of the lattice vector. Here, `x=0.5` along ${ \mathbf{a} }$. For the other lattice vectors use `b=x` or `c=x`.

> **Warning**: For bulk calculations you must switch off the use of symmetry. In other words, set `ISYM <= 0` if there is more than a single k point at zero (the Γ point).

> **Tip**: Consider switching on current augmentation (`LLRAUG = True`).

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG), [LLRAUG](https://vasp.at/wiki/LLRAUG), [NMRCURBX](https://vasp.at/wiki/NMRCURBX)

---

分类：INCAR tag、NMR
