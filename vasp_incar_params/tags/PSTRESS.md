# PSTRESS

> 来源：[VASP Wiki · PSTRESS](https://vasp.at/wiki/PSTRESS)

**说明**：Sets the external pressure in kB or adds corrections to the stress tensor.

| 字段 | 值 |
| --- | --- |
| 标签 | `PSTRESS` |
| 类型 | [real] |
| 默认值 | 0 |

## 官方文档

Sets the external pressure in kB or adds corrections to the stress tensor.

---

The unit of PSTRESS is kB.

During [ionic minimization](https://vasp.at/wiki/Ionic_minimization), an energy term ${  E= V \times \mathrm{PSTRESS}  }$ is added to the total energy and the value of  PSTRESS is subtracted from  the diagonals of the stress tensor. This allows to perform structure optimization at a specific external pressure.

In [molecular-dynamics calculations](https://vasp.at/wiki/Molecular_dynamics) within the [NpT ensemble](https://vasp.at/wiki/NpT_ensemble), PSTRESS controls the target pressure for the Parinello-Rahman[[1]](https://vasp.at/wiki/#cite_note-parrinello:prl:1980-1)[[2]](https://vasp.at/wiki/#cite_note-parrinello:jap:1981-2) barostat.

Generally, if a negative value is supplied, the system is under effective tensile strain and during relaxations (or molecular dynamics simulations) the volume
will increase. If a positive value is supplied, the system is under compressive strain; this will decrease the volume during relaxations and molecular dynamics simulations.

PSTRESS can also be used to correct errors caused by the Pulay stress, i.e., errors in the calculated stress tensor caused by the incomplete plane wave basis set. To correct for Pulay-stress errors, set PSTRESS to the negative value of the Pulay stress. The Pulay stress is computed by taking the difference between the external pressure at the desired cutoff and a very large energy cutoff (check the  lines 'external pressure' in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file and calculate
pressure at cutoff you want to use ${  -   }$ pressure at large cutoff; this must be a negative value). Before using this tag in this manner, please read the following section carefully: [Volume relaxation](https://vasp.at/wiki/Volume_relaxation).

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PSTRESS%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:prl:1980_1-0) [M. Parrinello and A. Rahman, Phys. Rev. Lett. **45**, 1196 (1980).](https://doi.org/10.1103/PhysRevLett.45.1196)

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:jap:1981_2-0) [M. Parrinello and A. Rahman, J. Appl. Phys. **52**, 7182 (1981).](https://doi.org/10.1063/1.328693)

---

分类：Ensembles、Forces、INCAR tag、Ionic minimization、Molecular dynamics
