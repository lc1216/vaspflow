# Standard commands

标准命令：日常分析最常改的这些（都可选，不写就用默认）

来源：Lobster_Users_Guide_6.0.0.pdf §2.3

共 33 个关键词：

| 关键词 | 写在 lobsterin 里 | 默认值 | 说明 |
| --- | --- | --- | --- |
| [`basisSet`](basisSet.md) | `basisset` | — | If you wish to override the basis set selected by default, you may do so with this keyword. It currently supports |
| [`cohpBetween`](cohpBetween.md) | `cohpbetween` | — | This repeatable keyword selects a pair of two atoms for bonding analysis; seelobsterin |
| [`orbitalWise`](orbitalWise.md) | `orbitalwise` | — | Appending this keyword after thecohpBetweenor |
| [`COHPStartEnergy`](COHPStartEnergy.md) | `cohpstartenergy` | — | Energy in eV where bonding analysis (pDOS, pCOOP and |
| [`COHPEndEnergy`](COHPEndEnergy.md) | `cohpendenergy` | — | Energy in eV where bonding analysis (pDOS, pCOOP and pCOHP) stops, relative to the Fermi level. |
| [`COHPSteps`](COHPSteps.md) | `cohpsteps` | — | The number of energy increments for yourbonding analysis; |
| [`forceEnergyRange`](forceEnergyRange.md) | `forceenergyrange` | — | LOBSTER automatically adjuststhe energy boundaries |
| [`writeDOV`](writeDOV.md) | `writedov` | — | This generates the Density of Valences (DOV) which closely resembles the DOS but only includes density from |
| [`skipDOS`](skipDOS.md) | `skipdos` | — | If, for some reason, you do not want thedensity-of-states, |
| [`skipCOOP`](skipCOOP.md) | `skipcoop` | — | Similar toskipDOS, this keywordwill make LOBSTER skipthe calculation and not write pCOOP and IpCOOP to disk. |
| [`skipCOHP`](skipCOHP.md) | `skipcohp` | — | Similar toskipDOS, this keywordwill make LOBSTER |
| [`skipCOBI`](skipCOBI.md) | `skipcobi` | — | Similar toskipDOS, this keywordwill make LOBSTER |
| [`skipPopulationAnalysis`](skipPopulationAnalysis.md) | `skippopulationanalysis` | — | Since the Mulliken and Löwdin population analysis is done by default and the results are written into the file CHARGE.lobster, it can be skipped with  |
| [`skipGrossPopulation`](skipGrossPopulation.md) | `skipgrosspopulation` | — | The orbitalwise Mulliken and Löwdin gross population for every atom are written into a file namedGROSSPOP.lobster |
| [`skipMadelungEnergy`](skipMadelungEnergy.md) | `skipmadelungenergy` | — | The electrostatic energies and site-potentials are written into |
| [`skipCar`](skipCar.md) | `skipcar` | — | If, for some reason, you are not interested in the energy-re- |
| [`skipOxidationScores`](skipOxidationScores.md) | `skipoxidationscores` | — | Since the calculation of theab initooxidationscoresisdone |
| [`skipValences`](skipValences.md) | `skipvalences` | — | The calculation of theab initovalences is also done by de- |
| [`skipProjection`](skipProjection.md) | `skipprojection` | — | If, for some reason, you just want to deal with the PAW part this keyword will make LOBSTER stop the calculation be-fore the projection. This can be u |
| [`printLmosOnAtoms`](printLmosOnAtoms.md) | `printlmosonatoms` | — | Followed by indices of targeted atoms, this keyword will calculate embedded localized molecular orbitals as formu- |
| [`printSomos`](printSomos.md) | `printsomos` | — | Calculates single-occupancymolecular orbitals within the |
| [`skipMOFE`](skipMOFE.md) | `skipmofe` | — | This skipsthe calculationof the molecular orbital formation |
| [`skipMolecularOrbitals`](skipMolecularOrbitals.md) | `skipmolecularorbitals` | — | This skipsgenerationof thecube files containing themolec- |
| [`basisFunctions`](basisFunctions.md) | `basisfunctions` | — | （手册正文补录）This repeatable keyword lets you specify the employed basis functions for each element; see lobsterin file for syntax. |
| [`includeOrbitals`](includeOrbitals.md) | `includeorbitals` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`gaussianSmearingWidth`](gaussianSmearingWidth.md) | `gaussiansmearingwidth` | 0.2 eV | （手册正文补录）If using Gaussian broadening for energy integration (equiv-alent to ISMEAR = 0 in VASP), you may here select the smearing width in eV. |
| [`pbeVaspFit2015`](pbeVaspFit2015.md) | `pbevaspfit2015` | — | （手册正文补录）(up to Lr; yes, that is Z = 103). |
| [`cohpGenerator`](cohpGenerator.md) | `cohpgenerator` | — | （手册正文补录）from 1.4 to 1.5 type Ga type Sr |
| [`molecule`](molecule.md) | `molecule` | — | （手册正文补录）keyword is defined, in the lobsterin file, bonds involving molecules can be defined using: cohpbetween frag 1 frag 2 or cohpbetween frag 1 ato |
| [`cell`](cell.md) | `cell` | — | （手册正文补录）the corre-sponding translation vector can be added by the keyword  cell ” like this: molecule atom 1 atom 2 atom 3 cell 1 0 0 If this keyword |
| [`writeDOSTotal`](writeDOSTotal.md) | `writedostotal` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`writeDOSSite`](writeDOSSite.md) | `writedossite` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`writeDOSSiteTotal`](writeDOSSiteTotal.md) | `writedossitetotal` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |

由 `fetch_lobster.py` 自动生成。
