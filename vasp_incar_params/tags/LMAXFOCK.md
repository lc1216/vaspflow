# LMAXFOCK

> 来源：[VASP Wiki · LMAXFOCK](https://vasp.at/wiki/LMAXFOCK)

**说明**：sets the maximum angular momentum quantum number L for the augmentation of charge densities in Hartree-Fock type routines.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMAXFOCK` |
| 类型 | [integer] |
| 默认值 | 4 |

## 官方文档

LMAXFOCK sets the maximum angular momentum quantum number *L* for the augmentation of charge densities in Hartree-Fock type routines.

---

In the [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism), the difference between the charge density of the all-electron partial waves ${ \phi_\beta }$ and
the pseudo partial waves ${ \tilde \phi_\beta }$

${
Q_{\alpha\beta}({\mathbf r})= \phi^*_\alpha({\mathbf r})\phi_\beta({\mathbf r})  - \tilde \phi^*_\alpha({\mathbf r})\tilde \phi_\beta({\mathbf r})
 }$

is usually treated on spherical grids centered at each atom
(one-center terms inside the PAW spheres, see [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism)). To describe long range electrostatic effects, the *moments* of the differences of the all-electron and pseudo charge density
also need to be added on the plane wave grid (compensation density, see [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism)).
These compensation charges exactly restore the moments of the all-electron density on the plane wave
grid. For the charge densities used in the Hartree and DFT term,
the augmentation is done exactly up to the maximum *L* quantum number required by the POTCAR files,
whereas for the Fock exchange, for reasons of efficiency,
the augmentation on the plane wave grid is controlled by LMAXFOCK.

Specifically, when the  exchange energy is evaluated

${
E_{\mathrm{x}}= -\frac{e^2}{2}\sum_{n\mathbf{k},m\mathbf{q}}
f_{n\mathbf{k}} f_{m\mathbf{q}} \times
\int\int d^3\mathbf{r} d^3\mathbf{r}'
\frac{\psi_{n\mathbf{k}}^{*}(\mathbf{r})\psi_{m\mathbf{q}}^{*}(\mathbf{r}')
\psi_{n\mathbf{k}}(\mathbf{r}')\psi_{m\mathbf{q}}(\mathbf{r})}
{\vert \mathbf{r}-\mathbf{r}' \vert}
 }$

the overlap density ${  \psi_{n\mathbf{k}}^{*}(\mathbf{r})\psi_{m\mathbf{q}}(\mathbf{r})  }$
between two Bloch orbitals needs to be calculated on the plane wave grid (see [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism)). The tag LMAXFOCK
controls up to which *L* quantum number, the compensation charge ${ \widehat{n}(\mathbf{r}) }$ is calculated on the plane wave grid (compared [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism) compensation charge):

${
  \widehat{n}(\mathbf{r}) = \sum_{\alpha,\beta,LM} \widehat{Q}_{\alpha,\beta}^{LM}(\mathbf{r})\,
              \langle \widetilde{\psi}_{nk} | \widetilde{p}_{\alpha} \rangle
              \langle \widetilde{p}_{\beta} | \widetilde{\psi}_{mk} \rangle.
 }$


To be compatible w.r.t. old releases, VASP also reads the flag [HFLMAX](https://vasp.at/wiki/HFLMAX) to the same effect as LMAXFOCK.

### Related tags and articles

[HFLMAX](https://vasp.at/wiki/HFLMAX),
[LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LMAXFOCK%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
