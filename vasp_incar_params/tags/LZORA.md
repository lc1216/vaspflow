# LZORA

> 来源：[VASP Wiki · LZORA](https://vasp.at/wiki/LZORA)

**说明**：yields ZORA scalar-relativistic chemical shieldings in NMR.

| 字段 | 值 |
| --- | --- |
| 标签 | `LZORA` |
| 类型 | [logical] |
| 默认值 | .False. |

## 官方文档

---

The zeroth-order regular approximation (ZORA)[[1]](https://vasp.at/wiki/#cite_note-lenthe:jcp:1993-1) is a way to approximate the fully relativistic Dirac equation while keeping a two-component formalism. It captures relativistic effects without solving the full four-component Dirac equation. ZORA can be used in two flavors: scalar-relativistic ZORA (no spin dependence) and spin–orbit ZORA (includes spin-orbit coupling explicitly).

`LZORA = .True.` allows accounting for the ZORA K factor in the computation of [nuclear magnetic resonance](https://vasp.at/wiki/Category:NMR) (NMR) chemical shielding tensors within linear response theory ([LCHIMAG](https://vasp.at/wiki/LCHIMAG)) on the level of the scalar-relativistic ZORA. Scalar ZORA calculations can be executed using `vasp_std`.

> **Warning**: We do not recommend using `LZORA = T` and `LSOSHIFT = T` together, since it gives worse results, although being formally correct.[2]

> **Mind**: This tag is only supported as of VASP.6.6.0.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG), [LSOSHIFT](https://vasp.at/wiki/LSOSHIFT)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LZORA%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-lenthe:jcp:1993_1-0) [E. van Lenthe, E. J. Baerends, and J. G. Snijders, *Relativistic regular two-component Hamiltonians*, J. Chem. Phys. **99**, 4597 (1993).](https://doi.org/10.1063/1.466059)

- [↑](https://vasp.at/wiki/#cite_ref-speelman:jcp:2025_2-0) [T. Speelman, M.-T. Huebsch, R.W.A. Havenith, M. Marsman, G.A. de Wijs, *NMR chemical shielding for solid-state systems using spin-orbit coupled ZORA GIPAW*, J. Chem. Phys. **163**, 104115 (2025).](https://doi.org/10.1063/5.0278794)

---

分类：INCAR tag、Magnetism、NMR、Spin-orbit coupling
