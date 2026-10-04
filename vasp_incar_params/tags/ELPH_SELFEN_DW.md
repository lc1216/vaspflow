# ELPH SELFEN DW

> 来源：[VASP Wiki · ELPH SELFEN DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

**说明**：Controls whether the Debye-Waller contribution is included in the calculation of the phonon-induced electron self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN DW` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## INCAR 用法示例

```text
/results/electron_phonon/electrons/self_energy_1/selfen_dw
```

## 官方文档

Controls whether the Debye-Waller contribution is included in the calculation of the phonon-induced electron self-energy.

> **Mind**: Available as of VASP 6.5.0

---

The phonon-induced electron self-energy has two contributions at second order in perturbation theory, the Fan-Migdal self-energy and the real-valued Debye-Waller self-energy.
ELPH_SELFEN_DW controls the computation of the latter, while the former can be computed via [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN).

The result is reported individually for each self-energy accumulator in the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file as

```
/results/electron_phonon/electrons/self_energy_1/selfen_dw
```

> **Mind**: The Debye-Waller self-energy is computed using the rigid-ion approximation[1].

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

### References

- [↑](https://vasp.at/wiki/#cite_ref-giustino:rmp:2017_1-0) [F. Giustino, *Electron-phonon interactions from first principles*, Rev. Mod. Phys. **89**, 015003 (2017).](https://doi.org/10.1103/RevModPhys.89.015003)

---

分类：Electron-phonon_interactions、INCAR tag
