# LPEAD

> 来源：[VASP Wiki · LPEAD](https://vasp.at/wiki/LPEAD)

**说明**：for .TRUE., the derivative of the cell-periodic part of the orbitals w.r.t. k, |∇_{k}u_{nk}⟩, is calculated using finite differences ("perturbation expansion after discretization" (PEAD)).

| 字段 | 值 |
| --- | --- |
| 标签 | `LPEAD` |
| 类型 | .TRUE..FALSE |
| 默认值 | .FALSE. |

## 官方文档

---

The derivative of the cell-periodic part of the orbitals w.r.t. **k**, **k**, |∇**k**un**k**⟩, may be written as:

${
|\mathbf{\nabla_{k}} \tilde{u}_{n\mathbf{k}} \rangle =
\sum_{n\neq n'}
\frac{| \tilde{u}_{n'\mathbf{k}} \rangle \langle \tilde{u}_{n'\mathbf{k}} |
\frac{\partial\left[H(\mathbf{k})-\epsilon_{n\mathbf{k}}S(\mathbf{k})\right]}{\partial \mathbf{k}}
| \tilde{u}_{n\mathbf{k}} \rangle}{\epsilon_{n\mathbf{k}}-\epsilon_{n'\mathbf{k}}}
 }$

where H(**k**) and S(**k**) are the Hamiltonian and overlap operator for the cell-periodic part of the orbitals, and the sum over *n*´ must include a sufficiently large number of unoccupied states.

It may also be found as the solution to the following linear Sternheimer equation (see [LEPSILON](https://vasp.at/wiki/LEPSILON)):

${
\left[H(\mathbf{k})-\epsilon_{n\mathbf{k}}S(\mathbf{k})\right]
|\mathbf{\nabla_{k}} \tilde{u}_{n\mathbf{k}} \rangle
=-\frac{\partial\left[H(\mathbf{k})-\epsilon_{n\mathbf{k}}S(\mathbf{k})\right]}
{\partial \mathbf{k}}|\tilde{u}_{n\mathbf{k}} \rangle
 }$

Alternatively one may compute ${ \nabla_{\mathbf{k}} \tilde{u}_{n\mathbf{k}} }$ from finite differences (LPEAD=.TRUE.):

${
\frac{\partial | \tilde{u}_{n\mathbf{k}_j} \rangle}{\partial k}=
\frac{ie}{2\Delta k} \sum^N_{m=1}
\left[ | \tilde{u}_{m\mathbf{k}_{j+1}} \rangle
S^{-1}_{mn}(\mathbf{k}_j,\mathbf{k}_{j+1})\rangle -
| \tilde{u}_{m\mathbf{k}_{j-1}} \rangle
S^{-1}_{mn}(\mathbf{k}_j,\mathbf{k}_{j-1})\rangle\right]
 }$

where *m* runs over the *N* occupied bands of the system, Δ*k*=**k**j+1-**k**j, and

${
S_{nm}(\mathbf{k}_j,\mathbf{k}_{j+1})=
\langle \tilde{u}_{n\mathbf{k}_{j}}| \tilde{u}_{m\mathbf{k}_{j+1}}\rangle
 }$.

As mentioned in the context of [the self-consistent response to finite electric fields](https://vasp.at/wiki/Berry_phases_and_finite_electric_fields#Self-consistent_response_to_finite_electric_fields) one may derive analoguous expressions for |∇**k**un**k**⟩ using higher-order finite difference approximations.

When LPEAD=.TRUE., VASP will compute |∇**k**un**k**⟩ using the aforementioned finite difference scheme. The order of the finite difference approximation can be specified by means of the [IPEAD](https://vasp.at/wiki/IPEAD)-tag (default: [IPEAD](https://vasp.at/wiki/IPEAD)=4).

These tags may be used in combination with [LOPTICS](https://vasp.at/wiki/LOPTICS)=.TRUE. and [LEPSILON](https://vasp.at/wiki/LEPSILON)=.TRUE..

---

- N.B. Please note that LPEAD = .TRUE. **is not supported for metallic systems**.

### Related tags and articles

[IPEAD](https://vasp.at/wiki/IPEAD),
[LEPSILON](https://vasp.at/wiki/LEPSILON),
[LOPTICS](https://vasp.at/wiki/LOPTICS),
[LCALCEPS](https://vasp.at/wiki/LCALCEPS),
[EFIELD_PEAD](https://vasp.at/wiki/EFIELD_PEAD),
[Berry phases and finite electric fields](https://vasp.at/wiki/Berry_phases_and_finite_electric_fields)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPEAD%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-nunes:prb:01_1-0) [R. W. Nunes and X. Gonze, Phys. Rev. B 63, 155107 (2001).](http://link.aps.org/doi/10.1103/PhysRevB.63.155107)

- [↑](https://vasp.at/wiki/#cite_ref-souza:prl:02_2-0) [I. Souza, J. Íñiguez, and D. Vanderbilt, Phys. Rev. Lett. 89, 117602 (2002).](http://link.aps.org/doi/10.1103/PhysRevLett.89.117602)

---

---

---

分类：Berry phases、Dielectric properties、INCAR tag、Linear response
