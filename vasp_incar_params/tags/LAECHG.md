# LAECHG

> 来源：[VASP Wiki · LAECHG](https://vasp.at/wiki/LAECHG)

**说明**：when .TRUE. the all-electron charge density will be reconstructed explicitly and written to files.

| 字段 | 值 |
| --- | --- |
| 标签 | `LAECHG` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

If LAECHG=.TRUE. is set VASP will reconstruct the *all-electron* charge density on the so-called "fine" FFT-grid.
This "fine" FFT-grid consists of [NGXF](https://vasp.at/wiki/NGXF)×[NGYF](https://vasp.at/wiki/NGYF)×[NGZF](https://vasp.at/wiki/NGZF) points in real space (*i.e.*, the grid that is used to represent the augmented pseudo charge densities of the USPP and PAW methods).

In fact, for LAECHG=.TRUE., VASP will reconstruct three distinct *all-electron* densities:

- the core density.

- the proto-atomic valence density (overlapping atomic charge densities).

- the self-consistent valence density.

These are written to the files [AECCAR0](https://vasp.at/wiki/index.php?title=AECCAR0&action=edit&redlink=1), [AECCAR1](https://vasp.at/wiki/index.php?title=AECCAR1&action=edit&redlink=1), and [AECCAR2](https://vasp.at/wiki/index.php?title=AECCAR2&action=edit&redlink=1), respectively.
The first two of these files are written at the start of the run, whereas the last is written at the end after self-consistency has been reached.

**N.B.:** In the language of the [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism) an "all-electron" density does **not** refer to the *density of all electrons*, instead it denotes a density that includes all the nodal features near the nucleus associated with the *true* (as opposed to the *pseudized*) one-electron orbitals.
Within the PAW method, the *all-electron* density arising from the one-electron pseudo orbitals ${ \{ \widetilde{\psi}_{n\mathbf{k}} \} }$ is given by:

${
n(\mathbf{r})=
\sum_{n{\mathbf{k}}} f_{n{\mathbf{k}}}
\langle \widetilde{\psi}_{n\mathbf{k}}| \mathbf{r}\rangle\langle  \mathbf{r}| \widetilde{\psi}_{n\mathbf{k}} \rangle +
\sum_{\alpha, \beta}
(
  \phi^\ast_\alpha(\mathbf{r})
  \phi_\beta (\mathbf{r})
 -
  \widetilde{\phi}^\ast_\alpha(\mathbf{r})
  \widetilde{\phi}_\beta (\mathbf{r})
)
\sum_{n{\mathbf{k}}} f_{n{\mathbf{k}}}
\langle\widetilde{\psi}_{n\mathbf{k}}|\widetilde{p}_\alpha\rangle
\langle\widetilde{p}_\beta| \widetilde{\psi}_{n\mathbf{k}}\rangle
 }$

Normally one does not attempt to reconstruct *all-electron* densities explicitly since the second term on the right-hand side varies rapidly near the nuclei and is too costly to expand in-plane waves (see the bit about [augmentation and compensation charges](https://vasp.at/wiki/Projector-augmented-wave_formalism)). For LAECHG=.TRUE., however, this reconstruction is exactly the thing that is done.

### Related tags and articles

[AECCAR0](https://vasp.at/wiki/index.php?title=AECCAR0&action=edit&redlink=1), [AECCAR1](https://vasp.at/wiki/index.php?title=AECCAR1&action=edit&redlink=1), [AECCAR2](https://vasp.at/wiki/index.php?title=AECCAR2&action=edit&redlink=1)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LAECHG%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag、Projector-augmented-wave method
