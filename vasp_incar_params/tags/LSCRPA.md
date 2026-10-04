# LSCRPA

> 来源：[VASP Wiki · LSCRPA](https://vasp.at/wiki/LSCRPA)

**说明**：selects the spectral-cRPA method.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCRPA` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LSCRPA selects the [spectral-cRPA method](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Spectral-cRPA_method_(s-cRPA)).

---

> **Mind**: Available as of VASP 6.6.0

In constrained random-phase approximation (cRPA) calculations, the target polarizability ${ \tilde\chi }$ is computed from the eigenspectrum of the target-space projectors as follows

${ \tilde  \chi^\sigma_{{\bf G,G}'}({\bf q},i\omega)\approx
\frac 1{N_k}\sum_{nn'{\bf k}}
\frac{
f_{n\bf k}-f_{n'\bf k-q}
}{
\epsilon_{n{\bf k}} -  \epsilon_{n'\bf k-q} - i \omega
}
\theta_{n\bf k }^{\sigma}
\theta_{n'\bf k-p }^{\sigma'}
\langle
u_{n {\bf k  }}^{\sigma  }
|e^{-i \bf (G+q) r}|
u_{n'{\bf k-q}}^{ \sigma' }
\rangle
\langle
u_{n' {\bf k-q}}^{\sigma' }
|e^{-i \bf (G'-q)r'} |
u_{n'{\bf k  }}^{ \sigma  }
\rangle
 }$

Here ${ \theta_{n{\bf k}}^\sigma }$ are the eigenvalues of the [correlated projectors](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Projector-cRPA_method_(p-cRPA))

${
P_{mn}^{\sigma({\bf k})} =  \sum_{i\in \cal T} T_{i m}^{*\sigma({\bf k})} T_{i n}^{\sigma({\bf k})}
 }$

ordered according to their leverage scores. The s-cRPA method results in larger effective interactions compared to [w-cRPA](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Weighted-cRPA_method_(w-cRPA)) or the [projector-cRPA method](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Projector-cRPA_method_(p-cRPA)) and conserves the number of electrons.[[1]](https://vasp.at/wiki/#cite_note-kaltak:prb:2025-1)

### Related tags and articles

[LDISENTANGLED](https://vasp.at/wiki/LDISENTANGLED),
[LWEIGHTED](https://vasp.at/wiki/LWEIGHTED),
[ALGO](https://vasp.at/wiki/ALGO)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LSCRPA%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-kaltak:prb:2025_1-0) [M. Kaltak, A. Hampel, M. Schlipf, I. R. Reddy, B. Kim and G. Kresse, Phys. Rev. B **112**, 245102 (2025).](https://doi.org/10.1103/m3gh-g6r6)

---

分类：Constrained-random-phase approximation、INCAR_tag
