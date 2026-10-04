# NGYROMAG

> 来源：[VASP Wiki · NGYROMAG](https://vasp.at/wiki/NGYROMAG)

**说明**：specifies the nuclear gyromagnetic ratios (in MHz, for H_{0} 1 T) for the atomic types on the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `NGYROMAG` |
| 类型 | [real array] |
| 默认值 | NTYP*1.0 |

## INCAR 用法示例

```text
NGYROMAG = gamma_1  gamma_2 ... gamma_N

where one should specify one number for each of the ''N'' species on the {{FILE|POSCAR}} file, i.e. if C, H, N, and O are listed as species in the {{FILE|POSCAR}} file, then there should be four numbers in {{TAG|NGYROMAG}}, regardless of how many total atoms there are.
```

## 官方文档

NGYROMAG specifies the nuclear gyromagnetic ratios (in MHz, for H0 = 1 T) for the atomic types on the [POTCAR](https://vasp.at/wiki/POTCAR) file.

---

By means of the NGYROMAG-tag one can specify the nuclear gyromagnetic ratio:

```
```

where one should specify one number for each of the *N* species on the [POSCAR](https://vasp.at/wiki/POSCAR) file, i.e. if C, H, N, and O are listed as species in the [POSCAR](https://vasp.at/wiki/POSCAR) file, then there should be four numbers in NGYROMAG, regardless of how many total atoms there are.

> **Important**: If one does not set NGYROMAG in the INCAR file, VASP assumes a factor of 1 for each species.

NGYROMAG is given in units of MHz/T, see Ref. [[1]](https://vasp.at/wiki/#cite_note-gyromag:web-1) for a table of different gyromagnetic ratios. A more extensive list is available on [[2]](https://vasp.at/wiki/#cite_note-gyromag:database:web-2) which converts isotopic magnetic moments from Ref. [[3]](https://vasp.at/wiki/#cite_note-gyromag:book:2019-3) and converts them using the definition of the gyromagnetic ratio defined in Ref. [[4]](https://vasp.at/wiki/#cite_note-tiesinga:revmodphys:2021-4).

### Related tags and articles

[LHYPERFINE](https://vasp.at/wiki/LHYPERFINE)

[Calculating the hyperfine coupling constant](https://vasp.at/wiki/Calculating_the_hyperfine_coupling_constant)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NGYROMAG%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-gyromag:web_1-0) [Gyromagnetic ratio, www.wikipedia.org (2025)](https://en.wikipedia.org/wiki/Gyromagnetic_ratio#For_a_nucleus)

- [↑](https://vasp.at/wiki/#cite_ref-gyromag:database:web_2-0) [Konstantin's gyromagnetic ratio table, https://www.kherb.io (2025)](https://www.kherb.io/docs/nmr_table.html)

- [↑](https://vasp.at/wiki/#cite_ref-gyromag:book:2019_3-0) [N. J. Stone, *TABLE OF RECOMMENDED NUCLEAR MAGNETIC DIPOLE MOMENTS: PART I, LONG-LIVED STATES*, (2019), p.13-43.](https://www-nds.iaea.org/publications/indc/indc-nds-0794.pdf)

- [↑](https://vasp.at/wiki/#cite_ref-tiesinga:revmodphys:2021_4-0) [E. Tiesinga, P. Mohr, P. Newell, and B. Taylor, *CODATA recommended values of the fundamental physical constants: 2018**, Rev. Mod. Phys. **93**, 025010 (2021).](https://doi.org/10.1103/RevModPhys.93.025010)

---

分类：INCAR tag、NMR
