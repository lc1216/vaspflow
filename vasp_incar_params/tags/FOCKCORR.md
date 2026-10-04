# FOCKCORR

> 来源：[VASP Wiki · FOCKCORR](https://vasp.at/wiki/FOCKCORR)

**说明**：The tag determines how the Coulomb convergence corrections are applied.

| 字段 | 值 |
| --- | --- |
| 标签 | `FOCKCORR` |
| 类型 | 1 2 |
| 默认值 | 2 if LMAXFOCKAE >0 = 1 else |
| 默认值条件 | if >0 → 1 |

## 官方文档

The tag FOCKCORR determines how the Coulomb convergence corrections are applied.

---

The Coulomb potential in reciprocal space

${ V(G)=\frac{4\pi e^2}{G^2} }$

diverges for small G vectors.
To alleviate this issue and improve the convergence of the exact exchange integral with respect to supercell size (or k-point mesh density) different methods have been proposed: the auxiliary function methods[[1]](https://vasp.at/wiki/#cite_note-gygi:prb:86-1), probe-charge Ewald [[2]](https://vasp.at/wiki/#cite_note-massidda:prb:93-2) ([HFALPHA](https://vasp.at/wiki/HFALPHA)), and Coulomb truncation methods[[3]](https://vasp.at/wiki/#cite_note-spenceralavi:prb:08-3) ([HFRCUT](https://vasp.at/wiki/HFRCUT)).
These mostly involve modifying the Coulomb Kernel in a way that yields the same result as the unmodified kernel within the limit of large supercell sizes.


${
\Phi(\mathbf{G}) =
\left\{
    \begin{array}{lr}
        \frac{4\pi e^2}{\Omega} \frac{1}{G^2} & \mathbf{G} \neq 0\\
        \chi                              & \mathbf{G} = 0
    \end{array}
\right.
 }$

with ${ \chi }$ being the value of the correction and depends on whether [HFALPHA](https://vasp.at/wiki/HFALPHA) or [HFRCUT](https://vasp.at/wiki/HFRCUT) are set,
or by including the original orbital scaled by the convergence correction when FOCKCORR=2

${
\langle \mathbf{k}+\mathbf{G}' | V^\text{HF}_\text{x} | \mathbf{k}+\mathbf{G} \rangle =
- \sum_{m\mathbf{q}}f_{m\mathbf{q}}\sum_{\mathbf{G}''}
C^*_{m\mathbf{q}}(\mathbf{G}'-\mathbf{G}'') \Phi(\mathbf{k}-\mathbf{q}+\mathbf{G}'') C_{m\mathbf{q}}(\mathbf{G}-\mathbf{G}'')
 }$

${
\begin{aligned}
\langle \mathbf{k}+\mathbf{G}' |\hat{V}^\text{HF}_{\text{x}} | \psi_{\mathbf{k}n} \rangle
&=
- \sum_{m\mathbf{q}}f_{m\mathbf{q}}\sum_{\mathbf{G}''}
C^*_{m\mathbf{q}}(\mathbf{G}'-\mathbf{G}'') \Phi(\mathbf{k}-\mathbf{q}+\mathbf{G}'') C_{m\mathbf{q}}(\mathbf{G}-\mathbf{G}'')
C_{n\mathbf{k}}(\mathbf{G})\\
&=
-  \chi\sum_{m\mathbf{q}}f_{m\mathbf{q}}
 C_{m\mathbf{q}}(\mathbf{G})
\end{aligned}
 }$

For Hartree-Fock or hybrid functional calculations, either FOCKCORR=1 or FOCKCORR=2 can be used and should yield the same results when [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE)=-1 and there are no aliasing errors in the exact exchange (see [PRECFOCK](https://vasp.at/wiki/PRECFOCK) for more details).
For post-DFT methods such as ACDFT, GW, and BSE the FOCKCORR=2 should be used because the overlap densities are reconstructed in the plane-wave grid (see [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE) tag).

Note that in the case FOCKCORR=2 the corrections are only applied to orbitals in the ${ \mathbf{q} }$ regular grid used to describe the exact exchange potential so this method cannot be used to compute band structures where this potential is applied to orbitals ${ n\mathbf{k} }$ not in the ${ m\mathbf{q} }$ set.

> **Warning**: FOCKCORR=2 should not be used when computing the band structure along a path with the 0-weight scheme or KPOINTS_OPT

In previous versions of VASP,
FOCKCORR=1 was used when [ALGO](https://vasp.at/wiki/ALGO)=Normal; [LFOCKACE](https://vasp.at/wiki/LFOCKACE)=.FALSE. and
FOCKCORR=2 when [ALGO](https://vasp.at/wiki/ALGO)=All or [ALGO](https://vasp.at/wiki/ALGO)=Normal; [LFOCKACE](https://vasp.at/wiki/LFOCKACE)=.TRUE. .

> **Mind**: Only available as of VASP 6.3.1.

### Related tags and articles

[HFRCUT](https://vasp.at/wiki/HFRCUT),
[HFALPHA](https://vasp.at/wiki/HFALPHA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HFRCUT%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-gygi:prb:86_1-0) [F. Gygi and A. Baldereschi, Phys. Rev. B **34**, 4405(R) (1986).](https://doi.org/10.1103/PhysRevB.34.4405)

- [↑](https://vasp.at/wiki/#cite_ref-massidda:prb:93_2-0) [S. Massidda, M. Posternak, and A. Baldereschi, Phys. Rev. B **48**, 5058 (1993).](https://doi.org/10.1103/PhysRevB.48.5058)

- [↑](https://vasp.at/wiki/#cite_ref-spenceralavi:prb:08_3-0) [J. Spencer and A. Alavi, Phys. Phys. Rev. B **77**, 193110 (2008).](https://doi.org/10.1103/PhysRevB.77.193110)

---

分类：Hybrid_functionals、INCAR tag
