# ADDGRID

> 来源：[VASP Wiki · ADDGRID](https://vasp.at/wiki/ADDGRID)

**说明**：determines whether an additional support grid is used for the evaluation of the augmentation charges.

| 字段 | 值 |
| --- | --- |
| 标签 | `ADDGRID` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

ADDGRID determines whether an additional support grid is used for the evaluation of the augmentation charges.

---


> **Important**: If there is any contribution in the density or potential at the highest Fourier component ${ G }$ of the conventional fine grid (given by NGXF×NGYF×NGZF), then Fourier interpolation to twice the grid density leads to oscillations in real space. These oscillations correspond to the largest wave vector ${  G_{cut}  }$ i.e. ${ e^{i G_{cut} r} }$. In real space, the charge density or potential will therefore alternate between positive and negative values on the ultra-fine grid, in particular, in regions where the density or potential are small. The terminus techniques is "termination wiggles". Although this is a somewhat oversimplified presentation, it is fairly straightforward to derive more rigorous results in 1D. The upshot is that Fourier-interpolation can lead to termination wiggles with oscillations ${ e^{i G_{cut} r} }$ in the interpolated potential (where ${  G_{cut} }$ corresponds to the largest Fourier components on the fine grid). Fourier smoothing, which is in essence used for the augmentation densities, is generally less problematic, but it can also result in negative density in real space. Therefore, we recommend performing careful tests, on whether ADDGRID works as desired; please do not use this tag as default in all your calculations!

### Related tags and articles

[PREC](https://vasp.at/wiki/PREC),
[NGX](https://vasp.at/wiki/NGX),
[NGY](https://vasp.at/wiki/NGY),
[NGZ](https://vasp.at/wiki/NGZ),
[NGXF](https://vasp.at/wiki/NGXF),
[NGYF](https://vasp.at/wiki/NGYF),
[NGZF](https://vasp.at/wiki/NGZF),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENAUG](https://vasp.at/wiki/ENAUG),
[ENMAX](https://vasp.at/wiki/ENMAX),
[PRECFOCK](https://vasp.at/wiki/PRECFOCK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ADDGRID%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
