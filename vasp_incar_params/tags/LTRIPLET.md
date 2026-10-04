# LTRIPLET

> 来源：[VASP Wiki · LTRIPLET](https://vasp.at/wiki/LTRIPLET)

**说明**：selects a triplet ansatz for Bethe-Salpeter-equations (BSE) calculations. This is synonymous to .FALSE.

| 字段 | 值 |
| --- | --- |
| 标签 | `LTRIPLET` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LTRIPLET selects a triplet ansatz for [Bethe-Salpeter-equations](https://vasp.at/wiki/Category:Bethe-Salpeter_equations) (BSE) calculations. This is synonymous to  [LHARTREE](https://vasp.at/wiki/LHARTREE) = .FALSE.

---


If LTRIPLET=.TRUE., VASP assumes that an *up* electron is removed from the ground-state determinant and placed as a *down* electron into a previously unoccupied orbital (spin flip). This ansatz corresponds to a triplet state as it has a net spin of one. Without spin-orbit coupling ([LSORBIT](https://vasp.at/wiki/LSORBIT) = .FALSE.), the transition probability from the singlet ground state to the triplet solutions will be exactly zero. These excitations correspond to dark, potentially long-lived triplet excitons. However, VASP calculates the transition probabilities incorrectly, by assuming that a spin-flip excitation has the same transition probabilities as a usual singlet excitation.
The reported transition probabilities ("optical transitions" in [vasprun.xml](https://vasp.at/wiki/Vasprun.xml)) are hence incorrect; they should be all zero. Likewise, the contributions to the dielectric function are zero for triplet excitations,
and incorrectly reported in the [vasprun.xml](https://vasp.at/wiki/Vasprun.xml) file.

If a non-magnetic material is calculated using [ISPIN](https://vasp.at/wiki/ISPIN)=2 for both the groundstate and BSE calculation, and a usual BSE calculation is performed ([LHARTREE](https://vasp.at/wiki/LHARTREE)=.TRUE.; LTRIPLET = .FALSE.), all
singlet transitions as well as one set of the triplet excitations (those with ${  m_S=0 }$ ) are calculated. All triplet transitions will have zero transition probabilities. If LTRIPLET = .TRUE. is set for the BSE calculation, the other two sets of triplet excitations (those with ${  m_S=1 }$ and ${  m_S=-1 }$) are determined. Note that as for [ISPIN](https://vasp.at/wiki/ISPIN)=1 for [ISPIN](https://vasp.at/wiki/ISPIN)=2 and  LTRIPLET = .FALSE., incorrect non-zero transition probabilities are reported in the [vasprun.xml](https://vasp.at/wiki/Vasprun.xml) file (they should be all exactly zero, since the underlying pair states fed into the BSE can not be excited by light).

To obtain meaningful transition probabilities for the singlet and triplet excitations, include spin-orbit coupling by setting [LSORBIT](https://vasp.at/wiki/LSORBIT) = .TRUE. in the [INCAR](https://vasp.at/wiki/INCAR) file throughout the calculation, i.e., for the ground-state and BSE calculation.  In this case, the singlet and all three sets of triplet excitations are calculated simultaneously, and proper transition probabilities are assigned to each transition. Small transition probabilities might be observed even for triplet excitations as a result of spin-orbit coupling. LTRIPLET = .TRUE. should not be used for calculations including spin-orbit coupling.

> **Warning**: LTRIPLET=.TRUE. has not been extensively tested in combination with spin-polarized ground states (ISPIN=2).

> **Warning**: We are not sure whether the BSEFATBAND approach can be combined with the LTRIPLET tag.

### Related tags and articles

[LHARTREE](https://vasp.at/wiki/LHARTREE),
[ISPIN](https://vasp.at/wiki/ISPIN),
[LSORBIT](https://vasp.at/wiki/LSORBIT),
[BSE calculations](https://vasp.at/wiki/BSE_calculations)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LTRIPLET%22_incategory:%22Examples%22)

### References

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
