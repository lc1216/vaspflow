# LSOSHIFT

> 来源：[VASP Wiki · LSOSHIFT](https://vasp.at/wiki/LSOSHIFT)

**说明**：activates spin–orbit coupling (SOC) contributions to the calculated chemical shielding tensor in NMR.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSOSHIFT` |
| 类型 | [logical] |
| 默认值 | LSORBIT |

## 官方文档

---

`LSOSHIFT = .True.` allows accounting for spin-orbit coupling (SOC) for the computation of [nuclear magnetic resonance](https://vasp.at/wiki/Category:NMR) (NMR) chemical shielding tensors within linear response theory ([LCHIMAG](https://vasp.at/wiki/LCHIMAG)). SOC contributions are essential for accurate shielding predictions for heavy elements where spin–orbit effects influence the induced magnetic responses.

The relativistic effects are included on the level of the spin-orbit zeroth-order regular approximation (ZORA) [[1]](https://vasp.at/wiki/#cite_note-lenthe:jcp:1993-1) employing the gauge-including projector augmented waves (GIPAW) approach. The implementation and benchmarks are presented by Speelman et al.[[2]](https://vasp.at/wiki/#cite_note-speelman:jcp:2025-2). These calculations require the executable `vasp_ncl`.

> **Warning**: We do not recommend using `LZORA = T` and `LSOSHIFT = T` together, since it gives worse results, although being formally correct.[2]

> **Mind**: This tag is only supported as of VASP.6.6.0.

### Related tags and articles

[LSORBIT](https://vasp.at/wiki/LSORBIT), [LCHIMAG](https://vasp.at/wiki/LCHIMAG), [LZORA](https://vasp.at/wiki/LZORA)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22_LSOSHIFT_%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-lenthe:jcp:1993_1-0) [E. van Lenthe, E. J. Baerends, and J. G. Snijders, *Relativistic regular two-component Hamiltonians*, J. Chem. Phys. **99**, 4597 (1993).](https://doi.org/10.1063/1.466059)

- ↑ [a](https://vasp.at/wiki/#cite_ref-speelman:jcp:2025_2-0) [b](https://vasp.at/wiki/#cite_ref-speelman:jcp:2025_2-1) [T. Speelman, M.-T. Huebsch, R.W.A. Havenith, M. Marsman, G.A. de Wijs, *NMR chemical shielding for solid-state systems using spin-orbit coupled ZORA GIPAW*, J. Chem. Phys. **163**, 104115 (2025).](https://doi.org/10.1063/5.0278794)

---

分类：INCAR tag、Magnetism、NMR、Noncollinear magnetism、Spin-orbit coupling
