# NKRED

> 来源：[VASP Wiki · NKRED](https://vasp.at/wiki/NKRED)

**说明**：specifies an uniform reduction factor for the q-point grid representation of the exact exchange potential and the correlation part in GW calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `NKRED` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

NKRED specifies an uniform reduction factor for the **q**-point grid representation of the exact exchange potential and the correlation part in GW calculations.

---

One may restrict the sum over **q** in the [Fock exchange potential](https://vasp.at/wiki/Hybrid_functionals:_formalism) (or one of its short range counterparts) to a subset, {**qk**}, of the full (*N*1×*N*2×*N*3)  **k**-point set, {**k**}, for which the following holds

${
\mathbf{q_k} = \mathbf{b}_1 \frac{n_1 C_1}{N_1} + \mathbf{b}_2 \frac{n_2 C_2}{N_2}
+ \mathbf{b}_3 \frac{n_3 C_3}{N_3},\quad(n_i=0,..,N_i-1)
 }$

where **b**1,2,3 are the reciprocal lattice vectors of the primitive cell,
and *C*i is the integer grid reduction factor along reciprocal lattice direction
**b**i. This leads to a reduction in the computational workload by a factor:

${
\frac{1}{C_1 C_2 C_3}
 }$

In case one sets NKRED, the grid reduction factors will be uniformly set to *C*1=*C*2=*C*3=NKRED. If one wants to specify separate grid reduction factors for *C*1, *C*2, and *C*3 one should use *C*1=[NKREDX](https://vasp.at/wiki/NKREDX), *C*2=[NKREDY](https://vasp.at/wiki/NKREDY), and *C*3=[NKREDZ](https://vasp.at/wiki/NKREDZ), respectively.

This flag also applies to GW and RPA calculations with a similar speedup. In GW and RPA type calculations,
analogously to hybrid functional calculations the outermost loop over the momentum transfer **q**
is reduced to a subgrid specified by the NKRED parameters.

> **Warning**: there are circumstances under which NKRED and NKREDX,Y,Z should not be used!

### Related tags and articles

[NKREDX](https://vasp.at/wiki/NKREDX),
[NKREDY](https://vasp.at/wiki/NKREDY),
[NKREDZ](https://vasp.at/wiki/NKREDZ),
[EVENONLY](https://vasp.at/wiki/EVENONLY),
[ODDONLY](https://vasp.at/wiki/ODDONLY),
[downsampling](https://vasp.at/wiki/Downsampling_of_the_Hartree-Fock_operator)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NKRED%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、GW、Hybrid_functionals、INCAR tag、Many-body perturbation theory
