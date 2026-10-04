# NELECT

> 来源：[VASP Wiki · NELECT](https://vasp.at/wiki/NELECT)

**说明**：sets the number of electrons.

| 字段 | 值 |
| --- | --- |
| 标签 | `NELECT` |
| 类型 | [real] |
| 默认值 | number of valence electrons |

## 官方文档

NELECT sets the number of electrons.

---

> **Warning**: Unless you would like to perform a charged calculation, you should not set this line.

The number of electrons is determined automatically from the [POTCAR](https://vasp.at/wiki/POTCAR) (ZVAL of the element) and [POSCAR](https://vasp.at/wiki/POSCAR) file (number of the atoms of the respective atom type) assuming the cell is charge-neutral.
If the number of electrons is not compatible with the number derived from the valence and the number of atoms a homogeneous background charge is assumed.

### Charged calculations

> **Warning**: Using the NELECT tag without the use of an appropriate correction leads to a very slow convergence of energies with respect to the size L of the supercell.

The required first-order correction to the energy caused by an excess charge is given by

${ \frac{e^2q^2\alpha}{L\epsilon} }$

where *q* is the net charge of the system, α
the Madelung constant of a point charge *q* placed in a homogeneous background charge *-q*, and ε
the dielectric constant of the system.
For atoms or molecules surrounded by vacuum, ε takes on the vacuum value ε=1.
VASP can automatically correct this leading error, see [Electrostatic corrections](https://vasp.at/wiki/Electrostatic_corrections) for further information.
It is important to emphasize that the total energy cannot be corrected for charged slabs, since a charged slab results in an electrostatic potential that grows with the distance from the slab.
This non-convergence of the potential is a result of the interaction between the charged slab and the compensating background.
A practical consequence of this non-convergence is that the total energy depends linearly on the width of the vacuum.

> **Warning**: Presently, no simple a posteriori correction scheme is implemented in VASP for slab calculations. Total energies from charged slab calculations must be used with care. In certain cases, relative energies between two charged surface calculations may be useful

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[EPSILON](https://vasp.at/wiki/EPSILON),
[DIPOL](https://vasp.at/wiki/DIPOL),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[EFIELD](https://vasp.at/wiki/EFIELD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NELECT%22_incategory:%22Examples%22)

---

分类：Electronic occupancy、Electrostatics、INCAR tag
