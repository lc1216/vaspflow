# LDISENTANGLED

> 来源：[VASP Wiki · LDISENTANGLED](https://vasp.at/wiki/LDISENTANGLED)

**说明**：Selects the disentanglement-cRPA method.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDISENTANGLED` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Selects the [disentanglement-cRPA method](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Disentanglement-cRPA_method_(d-cRPA)).

---

Selects the cRPA method of Miyake, Aryasetiawan, and Imada[[1]](https://vasp.at/wiki/#cite_note-miyake:prb:80-1). Following screening is subtracted from the full RPA polarizability:

${ \tilde  \chi^\sigma_{{\bf G,G}'}({\bf q},i\omega)=
\frac 1{N_k}\sum_{\bf k}\sum_{nn'\in{\cal T}}
\frac{
f_{n\bf k}-f_{n'\bf k-q}
}{
\tilde\epsilon_{n{\bf k}} -  \tilde\epsilon_{n'\bf k-q} - i \omega
}
\langle
\tilde u_{n {\bf k  }}^{\sigma  }
|e^{-i \bf (G+q) r}|
\tilde u_{n'{\bf k-q}}^{ \sigma' }
\rangle
\langle
\tilde u_{n' {\bf k-q}}^{\sigma' }
|e^{-i \bf (G'-q)r'} |
\tilde u_{n{\bf k  }}^{ \sigma  }
\rangle
 }$,

where ${ \tilde \epsilon_{n\bf k}^\sigma }$ is the disentangled band structure.

### Related tags and articles

[LWEIGHTED](https://vasp.at/wiki/LWEIGHTED),
[LSCRPA](https://vasp.at/wiki/LSCRPA),
[ALGO](https://vasp.at/wiki/ALGO)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LDISENTANGLED%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-miyake:prb:80_1-0) [T. Miyake, F. Aryasetiawan, and M. Imada, Phys. Rev. B **80**, 155134 (2009).](https://doi.org/10.1103/PhysRevB.80.155134)

---

分类：Constrained-random-phase approximation、INCAR_tag
