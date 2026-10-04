# ELPH TRANSPORT NEDOS PLOT

> 来源：[VASP Wiki · ELPH TRANSPORT NEDOS PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_NEDOS_PLOT)

**说明**：Specifies the number of energy points used to sample the transport distribution function for plotting.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH TRANSPORT NEDOS PLOT` |
| 类型 | [integer] |
| 默认值 | -1 |

## INCAR 用法示例

```text
$ h5ls -r vaspout.h5 | grep plot
 /results/electron_phonon/electrons/transport_1/energy_plot Dataset {501}
 /results/electron_phonon/electrons/transport_1/transport_function_plot Dataset {7, 1, 3, 3, 501}
```

## 官方文档

Specifies the number of energy points used to sample the [transport distribution function](https://vasp.at/wiki/Electronic_transport_coefficients#Transport_distribution_function) for plotting.

> **Mind**: Available as of VASP 6.5.0

---

This parameter defines the resolution of the energy grid used to compute and store the transport distribution function in [vaspout.h5](https://vasp.at/wiki/Vaspout.h5).
The transport function for plotting is evaluated on a linear energy grid of energies between [ELPH_TRANSPORT_EMIN_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN_PLOT) and [ELPH_TRANSPORT_EMAX_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX_PLOT) and with ELPH_TRANSPORT_NEDOS_PLOT points.
A higher value increases the energy resolution of the plotted transport quantities but also slightly increases the post-processing time.

The default value of -1 means that the transport function for plotting is not computed by default. If the number if positive (for example 501) then it corresponds to the number of points in the dataset:

```
 $ h5ls -r vaspout.h5 | grep plot
 /results/electron_phonon/electrons/transport_1/energy_plot Dataset {501}
 /results/electron_phonon/electrons/transport_1/transport_function_plot Dataset {7, 1, 3, 3, 501}
```

### Related tags and articles

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_TRANSPORT_EMIN_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN_PLOT)

- [ELPH_TRANSPORT_EMAX_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX_PLOT)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [TRANSPORT_RELAXATION_TIME](https://vasp.at/wiki/TRANSPORT_RELAXATION_TIME)

---

分类：Electron-phonon_interactions、INCAR tag
