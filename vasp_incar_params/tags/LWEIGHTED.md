# LWEIGHTED

> 来源：[VASP Wiki · LWEIGHTED](https://vasp.at/wiki/LWEIGHTED)

**说明**：selects the weighted-cRPA method.

| 字段 | 值 |
| --- | --- |
| 标签 | `LWEIGHTED` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LWEIGHTED selects the [weighted-cRPA method](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Weighted-cRPA_method_(w-cRPA)).

---

Selects the cRPA method of Sasioglu, Friedrich and Blügel[[1]](https://vasp.at/wiki/#cite_note-sasioglu:prb:83-1) where the following screening contribution is subtracted from the full RPA polarizability:

${ \tilde  \chi^\sigma_{{\bf G,G}'}({\bf q},i\omega)\approx
\frac 1{N_k}\sum_{nn'{\bf k}}
\frac{
f_{n\bf k}-f_{n'\bf k-q}
}{
\epsilon_{n{\bf k}} -  \epsilon_{n'\bf k-q} - i \omega
}
p_{n\bf k }^{\sigma}
p_{n'\bf k-p }^{\sigma'}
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

### Related tags and articles

[LDISENTANGLED](https://vasp.at/wiki/LDISENTANGLED),
[LSCRPA](https://vasp.at/wiki/LSCRPA),
[ALGO](https://vasp.at/wiki/ALGO)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LWEIGHTED%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-sasioglu:prb:83_1-0) [E. Sasioglu, C. Friedrich, and S. Blügel, Phys. Rev. B **83**, 121101 (2011).](https://doi.org/10.1103/PhysRevB.83.121101)

---

分类：Constrained-random-phase approximation、INCAR_tag
