# ELPH SELFEN GAPS

> 来源：[VASP Wiki · ELPH SELFEN GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

**说明**：Find the direct and indirect gaps and the valence and conduction Kohn-Sham states that form it and select to compute their self-energy due to electron-phonon coupling.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN GAPS` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Find the direct and indirect gaps and the valence and conduction Kohn-Sham states that form it and select to compute their self-energy due to electron-phonon coupling.

> **Mind**: Available as of VASP 6.5.0

---

This tag additionally activates the reporting of the value of the band-gap renormalization to the standard output, the [OUTCAR](https://vasp.at/wiki/OUTCAR) file

```
 $ grep -A7 'KS-QP gap (meV)' OUTCAR
```

and the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file under

```
 $ h5ls -r vaspout.h5 | grep gap_renorm
 /results/electron_phonon/electrons/self_energy_1/direct_gap_renorm
 /results/electron_phonon/electrons/self_energy_1/fundamental_gap_renorm`
```

This output is reported once for each [electron-phonon accumulator](https://vasp.at/wiki/Electron-phonon_accumulators).

If instead, the computation of the self-energy for a particular set of states is desired, those can be manually specified using a combination of [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS), [ELPH_SELFEN_IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT), [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START) and [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP).

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START)

- [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP)

---

分类：Electron-phonon_interactions、INCAR tag
