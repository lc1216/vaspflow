# LCHIMAG

> 来源：[VASP Wiki · LCHIMAG](https://vasp.at/wiki/LCHIMAG)

**说明**：Calculate the chemical shifts and magnetic susceptibility within linear response theory.

| 字段 | 值 |
| --- | --- |
| 标签 | `LCHIMAG` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## INCAR 用法示例

```text
-------------------------------------------------------------
  ORBITAL MAGNETIC SUSCEPTIBILITY, excluding core contribution
 -------------------------------------------------------------
  Approximate magnetic susceptibility, pGv (10^-6 cm^3/mole)
     1        -70.928534         -0.000000          0.000000
     2         -0.000000        -70.928534          0.000000
     3          0.000000          0.000000        -70.928534
 -------------------------------------------------------------
  Approximate magnetic susceptibility, vGv (10^-6 cm^3/mole)
     1        -63.412095         -0.000000          0.000000
     2         -0.000000        -63.412095          0.000000
     3          0.000000          0.000000        -63.412095

         principal value                      axis
       (10^-6 cm^3/mole)           x,          y,          z
      --------------------------------------------------------
              -63.412095      0.1652     -0.9863      0.0000
              -63.412095     -0.9863     -0.1652      0.0000
              -63.412095      0.0000      0.0000      1.0000
 -------------------------------------------------------------
```

```text
Core NMR properties

  typ  El   Core shift (ppm)
 ----------------------------
    1  C     -200.5098801
 ----------------------------

  Core contribution to magnetic susceptibility:     -0.31  10^-6 cm^3/mole
 --------------------------------------------------------------------------
```

```text
---------------------------------------------------------------------------------
    CSA tensor (J. Mason, Solid State Nucl. Magn. Reson. 2, 285 (1993))
   ---------------------------------------------------------------------------------
               EXCLUDING G=0 CONTRIBUTION             INCLUDING G=0 CONTRIBUTION
           -----------------------------------   -----------------------------------
    ATOM    ISO_SHIFT        SPAN        SKEW     ISO_SHIFT        SPAN        SKEW
   ---------------------------------------------------------------------------------
    (absolute, valence only)
       1    4598.8125      0.0000      0.0000     4589.9696      0.0000      0.0000
       2     291.5486      0.0000      0.0000      282.7058      0.0000      0.0000
       3     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
       4     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
       5     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
   ---------------------------------------------------------------------------------
    (absolute, valence and core)
       1   -6536.1417      0.0000      0.0000    -6547.9848      0.0000      0.0000
       2   -5706.3864      0.0000      0.0000    -5718.2296      0.0000      0.0000
       3   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
       4   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
       5   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
   ---------------------------------------------------------------------------------
    IF SPAN.EQ.0, THEN SKEW IS ILL-DEFINED
   ---------------------------------------------------------------------------------
```

## 官方文档

Calculate the chemical shifts and magnetic susceptibility within linear response theory.

---


See also [WRT_NMRCUR](https://vasp.at/wiki/WRT_NMRCUR) to write the currents and [NUCIND](https://vasp.at/wiki/NUCIND) to compute the nucleus-independent chemical shielding (NICS).

> **Warning**: This method only works for non-metallic systems, i.e., that have a finite bandgap.

Follow these guides for [calculating the chemical shieldings](https://vasp.at/wiki/Calculating_the_chemical_shieldings) and [calculating the magnetic susceptibility](https://vasp.at/wiki/Calculating_the_magnetic_susceptibility).

- [1 Definitions](https://vasp.at/wiki/#Definitions)

- [2 Output](https://vasp.at/wiki/#Output)

- [2.1 Magnetic susceptibility](https://vasp.at/wiki/#Magnetic_susceptibility)

- [2.2 Chemical shielding](https://vasp.at/wiki/#Chemical_shielding)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

### Definitions

The chemical shielding tensor is defined as:

${
\sigma_{ij}(\mathbf{R}) = - \frac{ \partial B^{\mathrm{in}}_i(\mathbf{R})}{ \partial B^{\mathrm{ext}}_j}
 }$

Here ${ \mathbf{R} }$ denotes the atomic nuclear site, ${ i }$ and ${ j }$ denote Cartesian indices, ${ \mathbf{B}^{\mathrm{ext}} }$ an applied DC external magnetic field and ${ \mathbf{B}^{\mathrm{in}}(\mathbf{R}) }$ the induced magnetic field at the nucleus.

NMR experiments yield information on the shielding relative to a reference compound:

${
\delta_{ij}(\mathbf{R}) = \sigma_{ij}^{\mathrm{ref}} - \sigma_{ij}(\mathbf{R})
 }$

Here, ${ \sigma_{ij}^{\mathrm{ref}} }$ is the isotropic shielding of the nucleus in the reference compound.  ${ \delta_{ij}(\mathbf{R}) }$ is the chemical shift tensor. In order to compare numerical results with the experimental data, one usually considers a series of compounds and references them to the experimental series.

VASP calculates chemical "shifts" for non-metallic crystalline systems using the linear response method of Yates, Pickard, and Mauri [[2]](https://vasp.at/wiki/#cite_note-pickard:prb:2001-2)[[3]](https://vasp.at/wiki/#cite_note-yates:prb:2007-3).

The isotropic chemical "shift" ${ \sigma_{iso} }$, span ${ \Omega }$, and skew ${ \kappa }$ are also reported, according to the following  Herzfeld-Berger convention [[4]](https://vasp.at/wiki/#cite_note-mason:ssn:1993-4):

${
\sigma_{iso} = (\sigma_{11} + \sigma_{22} + \sigma_{33})/3
 }$

${
\Omega = \sigma_{33} - \sigma_{11}
 }$

${
\kappa = 3(\sigma_{iso} - \sigma_{22})/\Omega.
 }$

The orbital magnetic susceptibility ${ \chi }$ is calculated according to a finite-differences approach:

${
\chi_{\textrm{bare}} = \lim_{q\to0} \frac{F(q) 2F(q) + F(-q)}{q^2}
 }$

where ${ F_{ij}(q)=(2-\delta_{ij})Q_{ij}(q) }$.

*Qij* is approximated in two ways. The so-called *pGv*-approximation is used by default [[3]](https://vasp.at/wiki/#cite_note-yates:prb:2007-3), where *p* is momentum, *v* is velocity, and *G* is a Green's function. An alternative approach, the *vGv*-approximation is also used to calculate an alternative susceptibility since VASP 6.4.0 [[5]](https://vasp.at/wiki/#cite_note-avezac:prb:2007-5). *Q* is defined for the *pGv*-approximation as:

${
Q(q) = - \frac{1}{c^2 N_k V_c} \sum_{i=x,y,z} \sum_{o,\textbf{k}} \textrm{Re}[\langle \bar{u}^{(0)}_{o,\textbf{k}} | \hat{\textbf{u}}_i \times (-i \nabla + \textbf{k})  \times \mathcal{G}_{\textbf{k} + \textbf{q}_i}(\epsilon_{o,\textbf{k}}) \hat{\textbf{u}}_i \times \textbf{v}_{\textbf{k} + \textbf{q}_i, \textbf{k}}(\epsilon_{o,\textbf{k}}) | \bar{u}^{(0)}_{o,\textbf{k}} \rangle]
 }$

and for the *vGv*-approximation as:

${
Q(q) = - \frac{1}{c^2 N_k V_c} \sum_{i=x,y,z} \sum_{o,\textbf{k}} \textrm{Re}[\langle \bar{u}^{(0)}_{o,\textbf{k}} | \hat{\textbf{u}}_i \times \textbf{v}_{\textbf{k} + \textbf{q}_i, \textbf{k}}(\epsilon_{o,\textbf{k}})  \times \mathcal{G}_{\textbf{k} + \textbf{q}_i}(\epsilon_{o,\textbf{k}}) \hat{\textbf{u}}_i \times \textbf{v}_{\textbf{k} + \textbf{q}_i, \textbf{k}}(\epsilon_{o,\textbf{k}}) | \bar{u}^{(0)}_{o,\textbf{k}} \rangle]
 }$.

### Output

The isotropic chemical shieldings are printed towards the end of the [OUTCAR](https://vasp.at/wiki/OUTCAR) file, after the self-consistent calculation has finished. The chemical shift tensors both before and after space group symmetrization. These are the absolute tensors for the infinite lattice, excluding core contributions. They can be searched for under the `UNSYMMETRIZED TENSORS` and `SYMMETRIZED TENSORS` after `Absolute Chemical Shift tensors`. Additionally, the magnetic susceptibility is printed shortly after and found under `ORBITAL MAGNETIC SUSCEPTIBILITY`.

#### Magnetic susceptibility

The magnetic susceptibility is found at the start of the `ORBITAL MAGNETIC SUSCEPTIBILITY, excluding core contribution`. The magnetic susceptibility is split into that obtained by the *pGv*-approximation and obtained by the *vGv*-approximation:

```
-------------------------------------------------------------
  ORBITAL MAGNETIC SUSCEPTIBILITY, excluding core contribution
 -------------------------------------------------------------
  Approximate magnetic susceptibility, pGv (10^-6 cm^3/mole)
     1        -70.928534         -0.000000          0.000000
     2         -0.000000        -70.928534          0.000000
     3          0.000000          0.000000        -70.928534
 -------------------------------------------------------------
  Approximate magnetic susceptibility, vGv (10^-6 cm^3/mole)
     1        -63.412095         -0.000000          0.000000
     2         -0.000000        -63.412095          0.000000
     3          0.000000          0.000000        -63.412095

         principal value                      axis
       (10^-6 cm^3/mole)           x,          y,          z
      --------------------------------------------------------
              -63.412095      0.1652     -0.9863      0.0000
              -63.412095     -0.9863     -0.1652      0.0000
              -63.412095      0.0000      0.0000      1.0000
 -------------------------------------------------------------
```

#### Chemical shielding

To obtain the full absolute tensors requires adding both the ${ \mathbf{G=0} }$ contribution (cf. `G=0 CONTRIBUTION TO CHEMICAL SHIFT`) and the contributions due to the core electrons. The latter consists of contributions for each chemical species separately (depending on [POTCAR](https://vasp.at/wiki/POTCAR)) and a global ${ \mathbf{G=0} }$ susceptibility contribution.

The reference shift experienced by the core is given first:

```
  Core NMR properties

  typ  El   Core shift (ppm)
 ----------------------------
    1  C     -200.5098801
 ----------------------------

  Core contribution to magnetic susceptibility:     -0.31  10^-6 cm^3/mole
 --------------------------------------------------------------------------
```

> **Important**: The isotropic chemical shift ${ \delta_{\mathrm{iso}}\mathrm{[VASP]} }$ (ISO_SHIFT) is the negative of the isotropic shielding. To make it a real shift one should add the reference shielding.

Next, the tensor is processed and its chemical shielding anisotropy (CSA) characteristics are printed in the [OUTCAR](https://vasp.at/wiki/OUTCAR). The tensor is symmetrized (${ \sigma_{ij} = \sigma_{ji} }$ is enforced) and diagonalized. From the three diagonal values the isotropic chemical "shift" ${ \delta_{\mathrm{iso}}\mathrm{[VASP]} }$, span ${ \Omega }$, and skew ${ \kappa }$ are calculated and printed see Ref. [[4]](https://vasp.at/wiki/#cite_note-mason:ssn:1993-4) for unambiguous definitions. Note that ${ \kappa }$ is ill-defined if ${ \Omega = 0 }$. Units are ppm, except for the skew. A typical output is given below:

> **Mind**: As of VASP 6.6.0, the following is legacy format (cf. LNMRLEG).

```

   ---------------------------------------------------------------------------------
    CSA tensor (J. Mason, Solid State Nucl. Magn. Reson. 2, 285 (1993))
   ---------------------------------------------------------------------------------
               EXCLUDING G=0 CONTRIBUTION             INCLUDING G=0 CONTRIBUTION
           -----------------------------------   -----------------------------------
    ATOM    ISO_SHIFT        SPAN        SKEW     ISO_SHIFT        SPAN        SKEW
   ---------------------------------------------------------------------------------
    (absolute, valence only)
       1    4598.8125      0.0000      0.0000     4589.9696      0.0000      0.0000
       2     291.5486      0.0000      0.0000      282.7058      0.0000      0.0000
       3     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
       4     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
       5     736.5979    344.8803      1.0000      727.7550    344.8803      1.0000
   ---------------------------------------------------------------------------------
    (absolute, valence and core)
       1   -6536.1417      0.0000      0.0000    -6547.9848      0.0000      0.0000
       2   -5706.3864      0.0000      0.0000    -5718.2296      0.0000      0.0000
       3   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
       4   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
       5   -2369.4015    344.8803      1.0000    -2381.2446    344.8803      1.0000
   ---------------------------------------------------------------------------------
    IF SPAN.EQ.0, THEN SKEW IS ILL-DEFINED
   ---------------------------------------------------------------------------------
```

The isotropic chemical shielding for each atom, excluding and including G=0 contributions, as well as the span and skew (descriptions of asymmetry), follow. Finally, core contributions are taken into account for the `ISO_SHIFT`, `SPAN`, and `SKEW`.

> **Important**: • The columns excluding the ${ \mathbf{G=0} }$ contribution are useful for supercell calculations on molecules, and for crystals under magic angle spinning (MAS) [6][7][8]. • The columns including the ${ \mathbf{G=0} }$ contribution are for static crystals. • The upper block gives the shielding due to only the electrons included in the SCF calculation. • The lower block has the contributions due to the frozen PAW cores added. These core contributions are rigid [9]. They depend on POTCAR and are isotropic, i.e. affect neither SPAN nor SKEW.

As of VASP.6.6.0, in [OUTCAR](https://vasp.at/wiki/OUTCAR) a summary of the tensors per ion is also printed. This is done both excluding and including the **G**=0 contribution.
The summary starts with, for each ion, its number, the isotropic shielding, the shielding tensor and the symmetrized shielding tensor.
Next the principal components and the principal axes are printed (from the symmetrized tensor).
They are ordered following Mason [[4]](https://vasp.at/wiki/#cite_note-mason:ssn:1993-4), i.e. σ11 22 33.
Finally a line is printed with (again) the isotropic shielding σiso, the span Ω & skew κ (Herzfeld-Berger, Mason sections 2.2 and 2.3) and the shielding anisotropy Δ & asymmetry η (Haeberlen, Mason section 2.6).

```
 ---------------------------------------------------------------------------------------
  CSA tensor (J. Mason, Solid State Nucl. Magn. Reson. 2, 285 (1993))
  for chemical shielding  (including the isotropic core contribution)

  BDIR labels direction of applied magnetic field (i.e. B0)
  For BDIR==1, B0 along x-axis, etc.
  Induced field listed along cartesian directions for each BDIR
 ---------------------------------------------------------------------------------------
                 EXCLUDING G=0 CONTRIBUTION             INCLUDING G=0 CONTRIBUTION
            ------------------------------------   ------------------------------------
  ion  BDIR            X           Y           Z              X           Y           Z
          (   iso_shield        span        skew) (  iso_shield        span        skew)
 ---------------------------------------------------------------------------------------
    1     1     142.5256     -0.0000      0.0000       229.8645     -0.0000      0.0000
          2      -0.0000    142.5256      0.0000        -0.0000    229.8645     -0.0000
          3      -0.0000      0.0000    142.5256        -0.0000      0.0000    229.8645
          (     142.5256      0.0000      0.0000) (    229.8645      0.0000      0.0000)

    2     1     142.5256     -0.0000      0.0000       229.8645     -0.0000      0.0000
          2      -0.0000    142.5256      0.0000        -0.0000    229.8645     -0.0000
          3      -0.0000      0.0000    142.5256        -0.0000      0.0000    229.8645
          (     142.5256      0.0000      0.0000) (    229.8645      0.0000      0.0000)
 ---------------------------------------------------------------------------------------
  IF SPAN.EQ.0, THEN SKEW IS ILL-DEFINED
 ---------------------------------------------------------------------------------------
```

### Related tags and articles

[DQ](https://vasp.at/wiki/DQ),
[ICHIBARE](https://vasp.at/wiki/ICHIBARE),
[LNMR_SYM_RED](https://vasp.at/wiki/LNMR_SYM_RED),
[NLSPLINE](https://vasp.at/wiki/NLSPLINE),
[LLRAUG](https://vasp.at/wiki/LLRAUG),
[LBONE](https://vasp.at/wiki/LBONE),
[LVGVCALC](https://vasp.at/wiki/LVGVCALC),
[LVGVAPPL](https://vasp.at/wiki/LVGVAPPL),
[NUCIND](https://vasp.at/wiki/NUCIND)

[Calculating the chemical shieldings](https://vasp.at/wiki/Calculating_the_chemical_shieldings), [Calculating the magnetic susceptibility](https://vasp.at/wiki/Calculating_the_magnetic_susceptibility)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LCHIMAG%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-dewijs:laskowski:jcp:2017_1-0) [G. A. de Wijs, R. Laskowski, P. Blaha, R. W. A. Havenith, G. Kresse, and M. Marsman, *NMR shieldings from density functional perturbation theory: GIPAW versus all-electron calculations*, J. Chem. Phys. **146**, 064115 (2017).](https://doi.org/10.1063/1.4975122)

- ↑ [a](https://vasp.at/wiki/#cite_ref-pickard:prb:2001_2-0) [b](https://vasp.at/wiki/#cite_ref-pickard:prb:2001_2-1) [C. J. Pickard and F. Mauri, *All-electron magnetic response with pseudopotentials: NMR chemical shifts*, Phys. Rev. B **63**, 245101 (2001).](https://doi.org/10.1103/PhysRevB.63.245101)

- ↑ [a](https://vasp.at/wiki/#cite_ref-yates:prb:2007_3-0) [b](https://vasp.at/wiki/#cite_ref-yates:prb:2007_3-1) [c](https://vasp.at/wiki/#cite_ref-yates:prb:2007_3-2) [J. R. Yates, C. J. Pickard, and F. Mauri, *Calculation of NMR chemical shifts for extended systems using ultrasoft pseudopotentials*, Phys. Rev. B **76**, 024401 (2007).](https://doi.org/10.1103/PhysRevB.76.024401)

- ↑ [a](https://vasp.at/wiki/#cite_ref-mason:ssn:1993_4-0) [b](https://vasp.at/wiki/#cite_ref-mason:ssn:1993_4-1) [c](https://vasp.at/wiki/#cite_ref-mason:ssn:1993_4-2) [J. Mason, *Conventions for the reporting of nuclear magnetic shielding (or shift) tensors suggested by participants in the NATO ARW on NMR shielding constants at the University of Maryland, College Park, July 1992*, Solid State Nucl. Magn. Reson. **2**, 285 (1993).](https://doi.org/10.1016/0926-2040(93)90010-K)

- [↑](https://vasp.at/wiki/#cite_ref-avezac:prb:2007_5-0) [M. d'Avezac, N. Marzari, and F. Mauri, *Spin and orbital magnetic response in metals: Susceptibility and NMR shifts*, Phys. Rev. B **76**, 165122 (2007).](https://doi.org/10.1103/PhysRevB.76.165122)

- [↑](https://vasp.at/wiki/#cite_ref-garroway:jmr:1969_6-0) [A. Garroway, *Magic-angle sample spinning of liquids*, J. Magn. Reson. **49**, 168 (1969).](https://doi.org/10.1016/0022-2364(82)90308-0)

- [↑](https://vasp.at/wiki/#cite_ref-hoffman:jmr:2006_7-0) [R. Hoffman, *Measurement of magnetic susceptibility and calculation of shape factor of NMR samples*, J. Magn. Reson. **178**, 237 (2006).](https://doi.org/10.1016/j.jmr.2005.09.009)

- [↑](https://vasp.at/wiki/#cite_ref-zwanziger:prb:2023_8-0) [J. W. Zwanziger, M. Torrent, X. Gonze, *Orbital magnetism and chemical shielding in the projector augmented-wave formalism*, Phys. Rev. B **107**, 165157 (2023).](https://doi.org/10.1103/PhysRevB.107.165157)

- [↑](https://vasp.at/wiki/#cite_ref-gregor:jcp:1999_9-0) [T. Gregor, F. Mauri, and R. Car, *A comparison of methods for the calculation of NMR chemical shifts*, J. Chem. Phys. **111**, 1815 (1999).](https://doi.org/10.1063/1.479451)

---

分类：INCAR tag、NMR
