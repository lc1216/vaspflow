# ELPH TRANSPORT EMIN PLOT

> 来源：[VASP Wiki · ELPH TRANSPORT EMIN PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN_PLOT)

**说明**：Specifies the minimum energy (in eV) to be considered when computing the transport distribution function for plotting.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH TRANSPORT EMIN PLOT` |
| 类型 | [real] |
| 默认值 | \min(\varepsilon_{n\mathbf{k}}) -5 |

## INCAR 用法示例

```text
$ h5ls -r vaspout.h5 | grep plot
 /results/electron_phonon/electrons/transport_1/energy_plot Dataset {501}
 /results/electron_phonon/electrons/transport_1/transport_function_plot Dataset {7, 1, 3, 3, 501}
```

## 官方文档

Specifies the minimum energy (in eV) to be considered when computing the [transport distribution function](https://vasp.at/wiki/Electronic_transport_coefficients#Transport_distribution_function) for plotting.

> **Mind**: Available as of VASP 6.5.0

---

By default, the lower energy limit is set to ${ \min(\varepsilon_{n\mathbf{k}}) }$ − 5 eV, where ${ \varepsilon_{n\mathbf{k}} }$ are the electronic eigenvalues computed in the k-point mesh defined by the [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH) file.
The transport function for plotting is evaluated on a linear energy grid of energies between ELPH_TRANSPORT_EMIN_PLOT and [ELPH_TRANSPORT_EMAX_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX_PLOT) and with [ELPH_TRANSPORT_NEDOS_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_NEDOS_PLOT) points.
The transport function for plotting is computed additionally to the one that is used to evaluate the [Onsager coefficients](https://vasp.at/wiki/Electronic_transport_coefficients#Onsager_coefficients) but allows choosing a different energy range, thus not compromising the accuracy of the transport calculations.

The transport function and corresponding energy grids are written to [vaspout.h5](https://vasp.at/wiki/Vaspout.h5).

```
 $ h5ls -r vaspout.h5 | grep plot
 /results/electron_phonon/electrons/transport_1/energy_plot Dataset {501}
 /results/electron_phonon/electrons/transport_1/transport_function_plot Dataset {7, 1, 3, 3, 501}
```

### Related tags and articles

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_TRANSPORT_EMAX_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX_PLOT)

- [ELPH_TRANSPORT_NEDOS_PLOT](https://vasp.at/wiki/ELPH_TRANSPORT_NEDOS_PLOT)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SCATTERING_APPROX](https://vasp.at/wiki/ELPH_SCATTERING_APPROX)

- [TRANSPORT_RELAXATION_TIME](https://vasp.at/wiki/TRANSPORT_RELAXATION_TIME)

---

分类：Electron-phonon_interactions、INCAR tag
