# CUTOFF MU

> 来源：[VASP Wiki · CUTOFF MU](https://vasp.at/wiki/CUTOFF_MU)

**说明**：specifies the energy cutoff $\mu$ in eV for the function specified by.

| 字段 | 值 |
| --- | --- |
| 标签 | `CUTOFF MU` |
| 类型 | [real] ( [real] ) |
| 默认值 | 0.8 * Fermi level of a system with NUM_WANN orbitals occupied |

## 官方文档

CUTOFF_MU specifies the energy cutoff ${ \mu }$ in eV for the function specified by CUTOFF_MU.

---

The value ${ \mu }$ of CUTOFF_MU corresponds to the energy cutoff of the cutoff function used to obtain Wannier functions with the
[one-shot method](https://vasp.at/wiki/Wannier_functions#One-shot_single_value_decomposition_(SVD)).
The meaning of ${ \mu }$ depends on the [CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE) tag.

For spin-polarized calculations (`ISPIN = 2`), two values can be specified for CUTOFF_MU, one for each spin channel.
If only a single value is specified, it will be used for both spin channels.

The default value is computed by first determining the Fermi level
of the system if it had [NUM_WANN](https://vasp.at/wiki/NUM_WANN) orbitals occupied and multiplying by 0.8. This gives reasonable freedom to determine the unitary transformation ${ U_{mn\mathbf{k}} }$ from Bloch states to Wannier functions.

> **Tip**: Careful tuning of this parameter is required to obtain a good Wannierization.

### Related tags and articles

[CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE),
[CUTOFF_SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA),
[LSCDM](https://vasp.at/wiki/LSCDM),
[LOCPROJ](https://vasp.at/wiki/LOCPROJ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CUTOFF_MU%22_incategory:%22Examples%22)

---

分类：INCAR tag、Wannier functions
