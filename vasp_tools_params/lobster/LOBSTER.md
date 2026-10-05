# LOBSTER 参数与文件总表

`lobsterin` 关键词 **61** 个（Standard commands 33 个 + For experts only 28 个），输出文件 **33** 个；另有 FAQ 53 条、CHANGELOG 13 段。

## 最简用法（手册 §2.1）

手册原文：*通常默认参数就够了，你一般只需要设能量窗口、局域基组、以及要做 COHP 分析的原子对*。

```text
COHPStartEnergy -10
COHPEndEnergy 5
includeOrbitals s p d
!basisFunctions Ga 4
!cohpGenerator from 1.4 to 1.5 type Ga type Sr
cohpBetween atom 1 atom 10
!molecule atom 1 atom 2 atom 3
cell 1 0 0
```

## Standard commands（33 个关键词）

标准命令：日常分析最常改的这些（都可选，不写就用默认）

| 关键词 | 写在 lobsterin 里 | 默认值 | 官方资料使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`basisSet`](lobsterin/standard/basisSet.md) | `basisset` | — | — | If you wish to override the basis set selected by default, you may do so with this keyword. It currently supports |
| [`cohpBetween`](lobsterin/standard/cohpBetween.md) | `cohpbetween` | — | 2 | This repeatable keyword selects a pair of two atoms for bonding analysis; seelobsterin |
| [`orbitalWise`](lobsterin/standard/orbitalWise.md) | `orbitalwise` | — | 3 | Appending this keyword after thecohpBetweenor |
| [`COHPStartEnergy`](lobsterin/standard/COHPStartEnergy.md) | `cohpstartenergy` | — | 1 | Energy in eV where bonding analysis (pDOS, pCOOP and |
| [`COHPEndEnergy`](lobsterin/standard/COHPEndEnergy.md) | `cohpendenergy` | — | — | Energy in eV where bonding analysis (pDOS, pCOOP and pCOHP) stops, relative to the Fermi level. |
| [`COHPSteps`](lobsterin/standard/COHPSteps.md) | `cohpsteps` | — | — | The number of energy increments for yourbonding analysis; |
| [`forceEnergyRange`](lobsterin/standard/forceEnergyRange.md) | `forceenergyrange` | — | — | LOBSTER automatically adjuststhe energy boundaries |
| [`writeDOV`](lobsterin/standard/writeDOV.md) | `writedov` | — | — | This generates the Density of Valences (DOV) which closely resembles the DOS but only includes density from |
| [`skipDOS`](lobsterin/standard/skipDOS.md) | `skipdos` | — | — | If, for some reason, you do not want thedensity-of-states, |
| [`skipCOOP`](lobsterin/standard/skipCOOP.md) | `skipcoop` | — | — | Similar toskipDOS, this keywordwill make LOBSTER skipthe calculation and not write pCOOP and IpCOOP to disk. |
| [`skipCOHP`](lobsterin/standard/skipCOHP.md) | `skipcohp` | — | — | Similar toskipDOS, this keywordwill make LOBSTER |
| [`skipCOBI`](lobsterin/standard/skipCOBI.md) | `skipcobi` | — | — | Similar toskipDOS, this keywordwill make LOBSTER |
| [`skipPopulationAnalysis`](lobsterin/standard/skipPopulationAnalysis.md) | `skippopulationanalysis` | — | — | Since the Mulliken and Löwdin population analysis is done by default and the results are written into the file CHARGE.lobster, it can be sk… |
| [`skipGrossPopulation`](lobsterin/standard/skipGrossPopulation.md) | `skipgrosspopulation` | — | — | The orbitalwise Mulliken and Löwdin gross population for every atom are written into a file namedGROSSPOP.lobster |
| [`skipMadelungEnergy`](lobsterin/standard/skipMadelungEnergy.md) | `skipmadelungenergy` | — | — | The electrostatic energies and site-potentials are written into |
| [`skipCar`](lobsterin/standard/skipCar.md) | `skipcar` | — | — | If, for some reason, you are not interested in the energy-re- |
| [`skipOxidationScores`](lobsterin/standard/skipOxidationScores.md) | `skipoxidationscores` | — | — | Since the calculation of theab initooxidationscoresisdone |
| [`skipValences`](lobsterin/standard/skipValences.md) | `skipvalences` | — | — | The calculation of theab initovalences is also done by de- |
| [`skipProjection`](lobsterin/standard/skipProjection.md) | `skipprojection` | — | — | If, for some reason, you just want to deal with the PAW part this keyword will make LOBSTER stop the calculation be-fore the projection. Th… |
| [`printLmosOnAtoms`](lobsterin/standard/printLmosOnAtoms.md) | `printlmosonatoms` | — | 1 | Followed by indices of targeted atoms, this keyword will calculate embedded localized molecular orbitals as formu- |
| [`printSomos`](lobsterin/standard/printSomos.md) | `printsomos` | — | — | Calculates single-occupancymolecular orbitals within the |
| [`skipMOFE`](lobsterin/standard/skipMOFE.md) | `skipmofe` | — | — | This skipsthe calculationof the molecular orbital formation |
| [`skipMolecularOrbitals`](lobsterin/standard/skipMolecularOrbitals.md) | `skipmolecularorbitals` | — | — | This skipsgenerationof thecube files containing themolec- |
| [`basisFunctions`](lobsterin/standard/basisFunctions.md) | `basisfunctions` | — | 2 | （手册正文补录）This repeatable keyword lets you specify the employed basis functions for each element; see lobsterin file for syntax. |
| [`includeOrbitals`](lobsterin/standard/includeOrbitals.md) | `includeorbitals` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`gaussianSmearingWidth`](lobsterin/standard/gaussianSmearingWidth.md) | `gaussiansmearingwidth` | 0.2 eV | 1 | （手册正文补录）If using Gaussian broadening for energy integration (equiv-alent to ISMEAR = 0 in VASP), you may here select the smearing width in … |
| [`pbeVaspFit2015`](lobsterin/standard/pbeVaspFit2015.md) | `pbevaspfit2015` | — | 2 | （手册正文补录）(up to Lr; yes, that is Z = 103). |
| [`cohpGenerator`](lobsterin/standard/cohpGenerator.md) | `cohpgenerator` | — | 2 | （手册正文补录）from 1.4 to 1.5 type Ga type Sr |
| [`molecule`](lobsterin/standard/molecule.md) | `molecule` | — | 4 | （手册正文补录）keyword is defined, in the lobsterin file, bonds involving molecules can be defined using: cohpbetween frag 1 frag 2 or cohpbetween… |
| [`cell`](lobsterin/standard/cell.md) | `cell` | — | 1 | （手册正文补录）the corre-sponding translation vector can be added by the keyword  cell ” like this: molecule atom 1 atom 2 atom 3 cell 1 0 0 If t… |
| [`writeDOSTotal`](lobsterin/standard/writeDOSTotal.md) | `writedostotal` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`writeDOSSite`](lobsterin/standard/writeDOSSite.md) | `writedossite` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`writeDOSSiteTotal`](lobsterin/standard/writeDOSSiteTotal.md) | `writedossitetotal` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |

## For experts only（28 个关键词）

专家命令：只在明确知道后果时才用

| 关键词 | 写在 lobsterin 里 | 默认值 | 官方资料使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`basisRotation`](lobsterin/experts/basisRotation.md) | `basisrotation` | — | — | This enables rotation of the basis functions, useful for orbital-resolved bonding analysis ( |
| [`autoRotate`](lobsterin/experts/autoRotate.md) | `autorotate` | — | — | Engages a novel algorithm that spatially aligns all basis functions to the coordination polyhedra of eachatom individually. The rotation pa… |
| [`writeBasisFunctions`](lobsterin/experts/writeBasisFunctions.md) | `writebasisfunctions` | — | — | If, for some reason,you want to take a look at the |
| [`printTotalSpilling`](lobsterin/experts/printTotalSpilling.md) | `printtotalspilling` | — | — | This keyword will instruct LOBSTER to print the absolute total spilling next to the absolute charge spilling. |
| [`printPAWRealSpaceWavefunction kpoint`](lobsterin/experts/printPAWRealSpaceWavefunction_kpoint.md) | `printpawrealspacewavefunction kpoint` | — | — | This keyword makes LOBSTER calculate the real- |
| [`printLCAORealSpaceWavefunction kpoint`](lobsterin/experts/printLCAORealSpaceWavefunction_kpoint.md) | `printlcaorealspacewavefunction kpoint` | — | — | Thiscommandis analog toprintPAWRealSpace- |
| [`noFFTForVisualization`](lobsterin/experts/noFFTForVisualization.md) | `nofftforvisualization` | — | — | Bydefault,the PAW wavefunction visualization |
| [`RMSp`](lobsterin/experts/RMSp.md) | `rmsp` | — | — | Enables the calculation of the root-mean-square of |
| [`onlyReadVasprunxml`](lobsterin/experts/onlyReadVasprunxml.md) | `onlyreadvasprunxml` | — | — | When operating on VASP input data, this keyword forces LOBSTER to read all values only from vasprun.xml, even if other files offer numerica… |
| [`noMemoryMappedFiles`](lobsterin/experts/noMemoryMappedFiles.md) | `nomemorymappedfiles` | — | — | The binary file of the PAW wavefunctions can be cached by LOBSTER very |
| [`skipPAWOrthonormalityTest`](lobsterin/experts/skipPAWOrthonormalityTest.md) | `skippaworthonormalitytest` | — | — | By default,LOBSTERchecks the bands at eachk- |
| [`doNotIgnoreExcessiveBands`](lobsterin/experts/doNotIgnoreExcessiveBands.md) | `donotignoreexcessivebands` | — | — | If the PAW wavefunctions contain more bands than there are basis functions in the local basis, those ex-cessive bands are ignored by defaul… |
| [`doNotUseAbsoluteSpilling`](lobsterin/experts/doNotUseAbsoluteSpilling.md) | `donotuseabsolutespilling` | — | — | Startingwith version 2.0.0,LOBSTER prints the ab- |
| [`skipReOrthonormalization`](lobsterin/experts/skipReOrthonormalization.md) | `skipreorthonormalization` | — | — | By default, LOBSTER re-orthonormalizes the pro- |
| [`doNotOrthogonalizeBasis`](lobsterin/experts/doNotOrthogonalizeBasis.md) | `donotorthogonalizebasis` | — | — | To yield pCOHP curves thatbestcompare to tradi- |
| [`forceV1HMatrix`](lobsterin/experts/forceV1HMatrix.md) | `forcev1hmatrix` | — | — | In combination withdoNotOrthogonalizeBasis |
| [`useOriginalTetrahedronMethod`](lobsterin/experts/useOriginalTetrahedronMethod.md) | `useoriginaltetrahedronmethod` | — | — | Whenemployingthe tetrahedron method,LOB- |
| [`useDecimalPlaces`](lobsterin/experts/useDecimalPlaces.md) | `usedecimalplaces` | — | — | Bydefault,LOBSTER prints 5 decimal places to the |
| [`kSpaceCOHP`](lobsterin/experts/kSpaceCOHP.md) | `kspacecohp` | — | — | Thiskeyword will make LOBSTER calculatek-de- |
| [`cobiBetween`](lobsterin/experts/cobiBetween.md) | `cobibetween` | — | — | This keyword specifies thelist of atomscontributing |
| [`printMofeAtomWise`](lobsterin/experts/printMofeAtomWise.md) | `printmofeatomwise` | — | — | In principle, MOFE contains all combinations of atomic and molecular orbitals in the molecule but |
| [`printMofeMoleculeWise`](lobsterin/experts/printMofeMoleculeWise.md) | `printmofemoleculewise` | — | — | Same as above, but for a molecule-based MOFE. |
| [`writeAtomicOrbitals`](lobsterin/experts/writeAtomicOrbitals.md) | `writeatomicorbitals` | — | — | Within the LCFO basis, only orbitals of fragments with more than one atom are printed out by default. |
| [`gridDensityForPrinting`](lobsterin/experts/gridDensityForPrinting.md) | `griddensityforprinting` | — | — | LOBSTER uses a default of 0.05 Å for step sizein |
| [`useRecommendedBasisFunctions`](lobsterin/experts/useRecommendedBasisFunctions.md) | `userecommendedbasisfunctions` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`loadProjectionFromFile`](lobsterin/experts/loadProjectionFromFile.md) | `loadprojectionfromfile` | — | 1 | （手册正文补录）The se two keywords allow you to sav e the results of the projection or load them to do differently set up bonding analysis without… |
| [`kpoint`](lobsterin/experts/kpoint.md) | `kpoint` | — | — | （手册正文补录）This keyword makes LOBSTER calculate the real - space representation of the PAW wavefunction of a k-point specified by an integer f… |
| [`printLCAORealSpaceWavefunction`](lobsterin/experts/printLCAORealSpaceWavefunction.md) | `printlcaorealspacewavefunction` | — | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |

## 输出文件（33 个）

| 文件 | 说明 |
| --- | --- |
| [`DOSCAR.lobster`](output_files/DOSCAR.lobster.md) | : this file contains the orbital-projected electronic DOS and their sum. |
| [`DOSCAR.LSO.lobster`](output_files/DOSCAR.LSO.lobster.md) | : same as above, but calculated from the orthonormalized LCAO basis.  x COHPCAR.lobster : file that contains the pCOHPs as requested in the lobsterin file. |
| [`COHPCAR.lobster`](output_files/COHPCAR.lobster.md) | : file that contains the pCOHPs as requested in the lobsterin file. |
| [`COOPCAR.lobster`](output_files/COOPCAR.lobster.md) | : same as above, just for pCOOP and its integral (IpCOOP).  x COBICAR.lobster : same as above, just for COBI and its integral (ICOBI). |
| [`COBICAR.lobster`](output_files/COBICAR.lobster.md) | : same as above, just for COBI and its integral (ICOBI). |
| [`ICOHPLIST.lobster`](output_files/ICOHPLIST.lobster.md) | : gives you a list of the particular IpCOHP values, integrated up to the Fermi level, for each atom–atom interaction you specified. |
| [`ICOOPLIST.lobster`](output_files/ICOOPLIST.lobster.md) | : same as above, just for IpCOOP.  x ICOBILIST.lobster : same as above, just for ICOBI. |
| [`ICOBILIST.lobster`](output_files/ICOBILIST.lobster.md) | : same as above, just for ICOBI. |
| [`DOSCAR.LCFO.lobster`](output_files/DOSCAR.LCFO.lobster.md) | , COHPCAR.LCFO.lobster , COBICAR.LCFO.lobster , ICOHPLIST.LCFO.lobster , ICOBILIST.LCFO.lobster , GROSSPOP.LCFO.lobster , CHARGE.LCFO.lobster: The same as above, but for  |
| [`COHPCAR.LCFO.lobster`](output_files/COHPCAR.LCFO.lobster.md) | , COBICAR.LCFO.lobster , ICOHPLIST.LCFO.lobster , ICOBILIST.LCFO.lobster , GROSSPOP.LCFO.lobster , CHARGE.LCFO.lobster: The same as above, but for the LCFO basis set desc |
| [`COBICAR.LCFO.lobster`](output_files/COBICAR.LCFO.lobster.md) | , ICOHPLIST.LCFO.lobster , ICOBILIST.LCFO.lobster , GROSSPOP.LCFO.lobster , CHARGE.LCFO.lobster: The same as above, but for the LCFO basis set described in P. |
| [`ICOHPLIST.LCFO.lobster`](output_files/ICOHPLIST.LCFO.lobster.md) | , ICOBILIST.LCFO.lobster , GROSSPOP.LCFO.lobster , CHARGE.LCFO.lobster: The same as above, but for the LCFO basis set described in P. |
| [`ICOBILIST.LCFO.lobster`](output_files/ICOBILIST.LCFO.lobster.md) | , GROSSPOP.LCFO.lobster , CHARGE.LCFO.lobster: The same as above, but for the LCFO basis set described in P. |
| [`GROSSPOP.LCFO.lobster`](output_files/GROSSPOP.LCFO.lobster.md) | , CHARGE.LCFO.lobster: The same as above, but for the LCFO basis set described in P. |
| [`CHARGE.LCFO.lobster`](output_files/CHARGE.LCFO.lobster.md) | : The same as above, but for the LCFO basis set described in P. |
| [`BWDF.lobster`](output_files/BWDF.lobster.md) | : this optional file lists the distance in column 1 and the according BWDF values in column 2. |
| [`FATBAND_AX_B.lobster`](output_files/FATBAND_AX_B.lobster.md) | : the output is initiated by a commentary line, stating the projected element and orbital as well as the number of bands. |
| [`DensityOfEnergy.lobster`](output_files/DensityOfEnergy.lobster.md) | : this is also an optional file containing the density-of-energy, DOE. |
| [`CHARGE.lobster`](output_files/CHARGE.lobster.md) | : this default file lists the charges from Mulliken and Löwdin population analyses as Mulliken charge and Loewdin charge for every atom and also gives the total charge as |
| [`GROSSPOP.lobster`](output_files/GROSSPOP.lobster.md) | : this default file lists the Mulliken ( Mulliken GP ) and Löwdin gross orbital population ( Loewdin GP ) for every atom and gives the total atomic gross population as a  |
| [`OxidationScores.lobster`](output_files/OxidationScores.lobster.md) | : this is a newly added default output file written in the beginning of the LOBSTER run. |
| [`Valences.lobster`](output_files/Valences.lobster.md) | : this newly added default file contains the valences for each atom as well as the associated orbital valences. |
| [`DOSCAR.DOV.lobster`](output_files/DOSCAR.DOV.lobster.md) | : if the lobsterin file contains the writeDOV keyword, this file is written. |
| [`SitePotentials.lobster`](output_files/SitePotentials.lobster.md) | : this file contains the electrostatic site-potential (in V) for every atom as calculated from Mulliken and Löwdin charges. |
| [`MadelungEnergies.lobster`](output_files/MadelungEnergies.lobster.md) | : this file contains the total electrostatic (Madelung) energies (in eV) for each entered Ewald splitting parameter as calculated from Mulliken and Löwdin charges. |
| [`KspaceCOHPBandX.lobster`](output_files/KspaceCOHPBandX.lobster.md) | : these optional files list k-resolved COHP for considered bands. |
| [`NcICOBILIST.lobster`](output_files/NcICOBILIST.lobster.md) | : This file contains the ICOBI for all two-center as well as multicenter COBI interactions and consists of four columns. - Column 1: interaction index. - Column 2: number |
| [`LCFO_Fragments.lobster`](output_files/LCFO_Fragments.lobster.md) | : contains fractional coordinates of the atoms corresponding to the fragments used for the LCFO basis set.  x AxBy.Symmetry.lobster : contains the symmetry information of |
| [`AxBy.Symmetry.lobster`](output_files/AxBy.Symmetry.lobster.md) | : contains the symmetry information of a manually defined molecule. |
| [`AxBy.MO_Diagram.lobster`](output_files/AxBy.MO_Diagram.lobster.md) | : contains the information needed to construct an MO diagram for the molecule. |
| [`MOFECAR.lobster`](output_files/MOFECAR.lobster.md) | : if the lobsterin file contains manually defined molecules using the molecule keyword, this file is written out. |
| [`CAR.lobster`](output_files/CAR.lobster.md) | file.  x IMOFELIST.lobster : This file contains the integrated molecular orbital formation energies within the LCFO basis set. |
| [`IMOFELIST.lobster`](output_files/IMOFELIST.lobster.md) | : This file contains the integrated molecular orbital formation energies within the LCFO basis set. |

## LOBSTER 读入的 PAW 侧文件

- `CONTCAR`
- `DOSCAR`
- `IBZKPT`
- `INCAR`
- `KPOINTS`
- `OUTCAR`
- `POSCAR`
- `POTCAR`
- `WAVECAR`
- `vasprun.xml`

## FAQ（53 条，摘要）

完整问答见 [`faq/`](faq/_INDEX.md)。

1. **Where can I download LOBSTER?** —— G o to http://www.cohp.de and click the Download tab !…
2. **I haveaproblem downloading LOBSTER fromthe website, what** —— should I do? Try a different browser. Please also check your download folder to avoid downloading dozens of LOBSTER exec…
3. **WillI be informed ifthenew versionof LOBSTERis released?** —— If you gave us a correct email address the first time you downloaded LOBSTER, we will automatically inform you about a n…
4. **How largeisthe WAVECAR file that LOBSTER can handle?** —— Theoretically LOBSTER could process files of any size. I n reality, however, LOBSTER is still subject to the limitation …
5. **The trick to generate the full k-mesh in VASP with the non-** —— collinear setup and interrupting the calculating with Ctrl - C is a bit cumbersome, is there a better way to do it? Sinc…
6. **The orbital I set up in lobsterindoesn’t exist in thebasis Bunge,** —— what should I do? You may want to check if the orbital is available in other bases, such as Koga or pbeVaspFit2015. Star…
7. **Can I use LOBSTER with DFT data fromWien2k?** —— No t directly, because Wien2k is an FLAPW code, not a plane - wave code. P lease refer to the LOBSTER manual and the d e…
8. **Once in a while, I use the good-ol’ #$€%& electronic-structure** —— code to model a molecule (a surface, etc.), can LOBSTER help me in analyzing the results? In principle, yes ! Starting w…
9. **I need to run LOBSTER several times for the same system but with different setups, is there an efficient way to do that?** —— Yes, certainly there is. Use the keyword saveProjectionToFile and loadProjectionFromFile to save and load your projectio…
10. **Is it possible to calculate the total number of electrons(gross** —— Mulliken population) associated to an atom with LOBSTER? Yes, eventually it is. In earlier versions of LOBSTER, such dat…
11. **What aretheseMulliken and Löwdin charges? Are they** —— somehow related to Bader charges? Good question! When plane - wave electronic - structure data could not be exactly proj…
12. **I set up some“background electrons”in my VASP calculation.** —— Will LOBSTER be able to include these electrons in the LOBSTER result? Certainly! I n principle, the projection done in …
13. **Iam tryingto get COOPorCOHPor COBIbetweena metal atom** —— and a non - atomic orbital in some weird compound. Is there is a way to includ e a non - atomic orbital in lobster? N o,…
14. **Is it possible to calculate theprojection of the subset of the** —— PAW - based states? N o, currently there's no way to do that. That kind of calculations can be done with a so - called W…
15. **Is it possible to project to molecular instead of atomic orbitals?** —— Yes, you can! Starting with LOBSTER 5.0, this highly useful tool has been implemented, just look for the printLmosOnAtom…

（其余 38 条见 [`faq/_INDEX.md`](faq/_INDEX.md)）

## 版本变更（13 段）

完整内容见 [`changelog/`](changelog/_INDEX.md)。

- **Changes since 4.0.0:**（8 条变更）
- **Changes since 3.2.0:**（16 条变更）
- **Changes since 3.1.0:**（8 条变更）
- **Changes since 3.0.0:**（7 条变更）
- **Changes since 2.2.1:**（8 条变更）
- **Changes since 2.2.0:**（7 条变更）
- **Changes since 2.1.0:**（16 条变更）
- **Changes since 2.0.0:**（18 条变更）

## 数据来源

- `Lobster_Users_Guide_6.0.0.pdf` —— 用户手册（关键词、输出文件）
- `Lobster_FAQ_6.0.0.pdf` —— FAQ
- `CHANGELOG.pdf` —— 版本变更
- `Wang 等 - 2025 - LOPOSTER ...pdf` —— 论文

---

由 `fetch_lobster.py` 自动生成。
