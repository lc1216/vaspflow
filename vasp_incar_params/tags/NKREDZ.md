# NKREDZ

> 来源：[VASP Wiki · NKREDZ](https://vasp.at/wiki/NKREDZ)

**说明**：specifies a reduction factor for the q-point grid representation of the exact exchange potential along reciprocal space direction b_{3}.

| 字段 | 值 |
| --- | --- |
| 标签 | `NKREDZ` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

NKREDZ specifies a reduction factor for the **q**-point grid representation of the exact exchange potential along reciprocal space direction **b**3.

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

In case one sets [NKRED](https://vasp.at/wiki/NKRED), the grid reduction factors will be uniformly set to *C*1=*C*2=*C*3=[NKRED](https://vasp.at/wiki/NKRED). If one wants to specify separate grid reduction factors for *C*1, *C*2, and *C*3 one should use *C*1=[NKREDX](https://vasp.at/wiki/NKREDX), *C*2=[NKREDY](https://vasp.at/wiki/NKREDY), and *C*3=NKREDZ, respectively.

> **Warning**: there are circumstances under which NKRED and NKREDX,Y,Z should not be used!

### Related tags and articles

[NKRED](https://vasp.at/wiki/NKRED),
[NKREDX](https://vasp.at/wiki/NKREDX),
[NKREDY](https://vasp.at/wiki/NKREDY),
[EVENONLY](https://vasp.at/wiki/EVENONLY),
[ODDONLY](https://vasp.at/wiki/ODDONLY),
[downsampling](https://vasp.at/wiki/Downsampling_of_the_Hartree-Fock_operator)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NKREDZ%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
