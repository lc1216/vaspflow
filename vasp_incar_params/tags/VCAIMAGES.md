# VCAIMAGES

> 来源：[VASP Wiki · VCAIMAGES](https://vasp.at/wiki/VCAIMAGES)

**说明**：The tag allows to perform thermodynamic integrations (TI); it defines the coupling parameter λ.

| 字段 | 值 |
| --- | --- |
| 标签 | `VCAIMAGES` |
| 类型 | [real] |
| 默认值 | -1 |

## 官方文档

The tag VCAIMAGES allows to perform thermodynamic integrations (TI); it defines the coupling parameter λ.

---

VCAIMAGES allows two molecular dynamics (MD) simulations to be performed with e.g. different [POTCAR](https://vasp.at/wiki/POTCAR) or [KPOINTS](https://vasp.at/wiki/KPOINTS) files or different exchange-correlation functionals, and averages the energies and forces between the two calculations. This is known as thermodynamic integration (TI) [[1]](https://vasp.at/wiki/#cite_note-dorner:PRL:2018-1).

The tag VCAIMAGES internally splits the available nodes into two groups, and each group then performs an independent VASP calculation (this implies VCAIMAGES only works in the MPI version). This behavior is implemented in the same way as the [nudged elastic band method](https://vasp.at/wiki/Nudged_elastic_bands) (NEB) described under the tag [IMAGES](https://vasp.at/wiki/IMAGES). As opposed to NEB, only two images are created ([IMAGES](https://vasp.at/wiki/IMAGES)=2 is set internally). The two calculations are performed in subdirectories `01` and `02` (`00` and `03` are not required, in contrast to NEB).

- [1 Description of reading a writing during the calculation](https://vasp.at/wiki/#Description_of_reading_a_writing_during_the_calculation)

- [2 Finding the energies](https://vasp.at/wiki/#Finding_the_energies)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

#### Description of reading a writing during the calculation

The two calculations are performed essentially independently in subdirectories `01` and `02`. The forces, energies, and the stress tensor of the two calculations are averaged according to the coupling parameter supplied by VCAIMAGES. Specifically, the value supplied in the tag VCAIMAGES determines the weight of the calculations performed in subdirectory `01`. The weight of the second image is 1-VCAIMAGES. After self-consistency has been reach for both calculations, the energies and forces are averaged, affecting the final total energy as well as the forces. This ensures that the trajectories for the two MD simulations are identical.

> **Important**: Make sure that the initial POSCAR is identical in both subdirectories.

#### Finding the energies

The averaged energies can be found in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file after the lines
`ENERGY OF THE ELECTRON-ION-THERMOSTAT SYSTEM (eV)`, as well as in the file [OSZICAR](https://vasp.at/wiki/OSZICAR)
(in the lines writing the free energy `F=`). This can make looking for the energies of the individual calculation awkward. You can find these under `FREE ENERGIE OF THE ION-ELECTRON SYSTEM (eV)` in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file for a DFT calculation (They are under `ML FREE ENERGIE OF THE ION-ELECTRON SYSTEM (eV)` for a machine-learned force field (MLFF)).

> **Important**: In some cases it might be desirable to use a different number of cores for the first image and the second image. E.g., when the thermodynamic integration is performed from a coarse to a dense k-point grid, or from a cheap to an expensive exchange-correlation functional. To set the number of cores in the first image the tag NCORE_IN_IMAGE1 has to be set. The second image then contains the remaining cores.

The usage of this tag is also explained in the supplementary information of reference [[1]](https://vasp.at/wiki/#cite_note-dorner:PRL:2018-1).

### Related tags and articles

[NCORE_IN_IMAGE1](https://vasp.at/wiki/NCORE_IN_IMAGE1), [SCALEE](https://vasp.at/wiki/SCALEE), [IMAGES](https://vasp.at/wiki/IMAGES), [Thermodynamic integration calculations](https://vasp.at/wiki/Thermodynamic_integration_calculations)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-dorner:PRL:2018_1-0) [b](https://vasp.at/wiki/#cite_ref-dorner:PRL:2018_1-1) [F. Dorner, Z. Sukurma, C. Dellago, and G. Kresse, Phys. Rev. Lett. **121**, 195701 (2018).](https://doi.org/10.1103/PhysRevLett.121.195701)

---

分类：Advanced molecular-dynamics sampling、INCAR tag
