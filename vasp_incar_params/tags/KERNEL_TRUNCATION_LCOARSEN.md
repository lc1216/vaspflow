# KERNEL TRUNCATION/LCOARSEN

> 来源：[VASP Wiki · KERNEL TRUNCATION/LCOARSEN](https://vasp.at/wiki/KERNEL_TRUNCATION/LCOARSEN)

**说明**：Coarsen the charge density before padding to speed up the computation of the local potential in the Coulomb-kernel-truncation method.

| 字段 | 值 |
| --- | --- |
| 标签 | `KERNEL TRUNCATION/LCOARSEN` |
| 类型 | .True..False. |
| 默认值 | .False. |

## 官方文档

Coarsen the charge density before padding to speed up the computation of the local potential in the Coulomb-kernel-truncation method.

---

The Coulomb-kernel-truncation method ([KERNEL_TRUNCATION/LTRUNCATE](https://vasp.at/wiki/KERNEL_TRUNCATION/LTRUNCATE)) modifies the electrostatic potential to remove spurious interactions between periodic images in systems with reduced dimensionality (e.g. molecules or surfaces).

- The full electrostatic potential is first computed under standard 3D periodic boundary conditions.

- A coarse representation of the charge density on a reduced [FFT-grid](https://vasp.at/wiki/Energy_cutoff_and_FFT_meshes) which is constructed by retaining only the long-wavelength (low-|G|) components responsible for long-range interactions.

- The truncated Coulomb kernel is applied only to this coarse density using a padded grid (see [KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD)).

- The final potential is obtained by subtracting the long-range periodic contribution and replacing it with the correctly truncated one.

This procedure exploits the fact that [long-range electrostatics](https://vasp.at/wiki/Electrostatics) depends only on low-frequency components of the charge density, allowing the expensive padded FFTs to be performed on a much smaller grid with minimal loss of accuracy.

> **Mind**: If `KERNEL_TRUNCATION/LTRUNCATE = F`, all other KERNEL_TRUNCATION tags including KERNEL_TRUNCATION/LCOARSEN are ignored.

### Related tags and articles

[KERNEL_TRUNCATION/LTRUNCATE](https://vasp.at/wiki/KERNEL_TRUNCATION/LTRUNCATE),
[KERNEL_TRUNCATION/IDIMENSIONALITY](https://vasp.at/wiki/KERNEL_TRUNCATION/IDIMENSIONALITY),
[KERNEL_TRUNCATION/ISURFACE](https://vasp.at/wiki/KERNEL_TRUNCATION/ISURFACE),
[KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD),
[KERNEL_TRUNCATION/FACTOR](https://vasp.at/wiki/KERNEL_TRUNCATION/FACTOR)

---

分类：2D materials、Electrostatics、INCAR tag
