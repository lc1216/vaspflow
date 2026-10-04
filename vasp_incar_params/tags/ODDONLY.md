# ODDONLY

> 来源：[VASP Wiki · ODDONLY](https://vasp.at/wiki/ODDONLY)

**说明**：.TRUE. selects a subset of k-points for the representation of the Fock exchange potential, with C_{1}=C_{2}=C_{3}=1, and n_{1}+n_{2}+n_{3} odd.

| 字段 | 值 |
| --- | --- |
| 标签 | `ODDONLY` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

One may restrict the sum over **q** in the [Fock exchange potential](https://vasp.at/wiki/Hybrid_functionals:_formalism) (or one of its short range counterparts) to a subset, {**qk**}, of the full (*N*1×*N*2×*N*3)  **k**-point set, {**k**}, for which the following holds

${
\mathbf{q_k} = \mathbf{b}_1 \frac{n_1 C_1}{N_1} + \mathbf{b}_2 \frac{n_2 C_2}{N_2}
+ \mathbf{b}_3 \frac{n_3 C_3}{N_3},\quad(n_i=0,..,N_i-1)
 }$

where **b**1,2,3 are the reciprocal lattice vectors of the primitive cell,
and *C*i is the integer grid reduction factor along reciprocal lattice direction
**b**i.

ODDONLY=.TRUE. selects a subset of **k**-points with *C*1=*C*2=*C*3=1, and *n*1+*n*2+*n*3 odd. It reduces the computational work load for HF type calculations by a factor two, but is only sensible for high symmetry cases (such as sc, fcc or bcc cells).

> **Warning**: there are circumstances under which NKRED and NKREDX,Y,Z should not be used!

### Related tags and articles

[NKRED](https://vasp.at/wiki/NKRED),
[NKREDX](https://vasp.at/wiki/NKREDX),
[NKREDY](https://vasp.at/wiki/NKREDY),
[NKREDZ](https://vasp.at/wiki/NKREDZ),
[EVENONLY](https://vasp.at/wiki/EVENONLY),
[downsampling](https://vasp.at/wiki/Downsampling_of_the_Hartree-Fock_operator)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ODDONLY%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、GW、Hybrid_functionals、INCAR tag、Many-body perturbation theory
