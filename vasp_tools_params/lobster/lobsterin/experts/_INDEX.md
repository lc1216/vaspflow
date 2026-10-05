# For experts only

专家命令：只在明确知道后果时才用

来源：Lobster_Users_Guide_6.0.0.pdf §2.3

共 28 个关键词：

| 关键词 | 写在 lobsterin 里 | 默认值 | 说明 |
| --- | --- | --- | --- |
| [`basisRotation`](basisRotation.md) | `basisrotation` | — | This enables rotation of the basis functions, useful for orbital-resolved bonding analysis ( |
| [`autoRotate`](autoRotate.md) | `autorotate` | — | Engages a novel algorithm that spatially aligns all basis functions to the coordination polyhedra of eachatom individually. The rotation parameters ar |
| [`writeBasisFunctions`](writeBasisFunctions.md) | `writebasisfunctions` | — | If, for some reason,you want to take a look at the |
| [`printTotalSpilling`](printTotalSpilling.md) | `printtotalspilling` | — | This keyword will instruct LOBSTER to print the absolute total spilling next to the absolute charge spilling. |
| [`printPAWRealSpaceWavefunction kpoint`](printPAWRealSpaceWavefunction_kpoint.md) | `printpawrealspacewavefunction kpoint` | — | This keyword makes LOBSTER calculate the real- |
| [`printLCAORealSpaceWavefunction kpoint`](printLCAORealSpaceWavefunction_kpoint.md) | `printlcaorealspacewavefunction kpoint` | — | Thiscommandis analog toprintPAWRealSpace- |
| [`noFFTForVisualization`](noFFTForVisualization.md) | `nofftforvisualization` | — | Bydefault,the PAW wavefunction visualization |
| [`RMSp`](RMSp.md) | `rmsp` | — | Enables the calculation of the root-mean-square of |
| [`onlyReadVasprunxml`](onlyReadVasprunxml.md) | `onlyreadvasprunxml` | — | When operating on VASP input data, this keyword forces LOBSTER to read all values only from vasprun.xml, even if other files offer numerically more ac |
| [`noMemoryMappedFiles`](noMemoryMappedFiles.md) | `nomemorymappedfiles` | — | The binary file of the PAW wavefunctions can be cached by LOBSTER very |
| [`skipPAWOrthonormalityTest`](skipPAWOrthonormalityTest.md) | `skippaworthonormalitytest` | — | By default,LOBSTERchecks the bands at eachk- |
| [`doNotIgnoreExcessiveBands`](doNotIgnoreExcessiveBands.md) | `donotignoreexcessivebands` | — | If the PAW wavefunctions contain more bands than there are basis functions in the local basis, those ex-cessive bands are ignored by default. This key |
| [`doNotUseAbsoluteSpilling`](doNotUseAbsoluteSpilling.md) | `donotuseabsolutespilling` | — | Startingwith version 2.0.0,LOBSTER prints the ab- |
| [`skipReOrthonormalization`](skipReOrthonormalization.md) | `skipreorthonormalization` | — | By default, LOBSTER re-orthonormalizes the pro- |
| [`doNotOrthogonalizeBasis`](doNotOrthogonalizeBasis.md) | `donotorthogonalizebasis` | — | To yield pCOHP curves thatbestcompare to tradi- |
| [`forceV1HMatrix`](forceV1HMatrix.md) | `forcev1hmatrix` | — | In combination withdoNotOrthogonalizeBasis |
| [`useOriginalTetrahedronMethod`](useOriginalTetrahedronMethod.md) | `useoriginaltetrahedronmethod` | — | Whenemployingthe tetrahedron method,LOB- |
| [`useDecimalPlaces`](useDecimalPlaces.md) | `usedecimalplaces` | — | Bydefault,LOBSTER prints 5 decimal places to the |
| [`kSpaceCOHP`](kSpaceCOHP.md) | `kspacecohp` | — | Thiskeyword will make LOBSTER calculatek-de- |
| [`cobiBetween`](cobiBetween.md) | `cobibetween` | — | This keyword specifies thelist of atomscontributing |
| [`printMofeAtomWise`](printMofeAtomWise.md) | `printmofeatomwise` | — | In principle, MOFE contains all combinations of atomic and molecular orbitals in the molecule but |
| [`printMofeMoleculeWise`](printMofeMoleculeWise.md) | `printmofemoleculewise` | — | Same as above, but for a molecule-based MOFE. |
| [`writeAtomicOrbitals`](writeAtomicOrbitals.md) | `writeatomicorbitals` | — | Within the LCFO basis, only orbitals of fragments with more than one atom are printed out by default. |
| [`gridDensityForPrinting`](gridDensityForPrinting.md) | `griddensityforprinting` | — | LOBSTER uses a default of 0.05 Å for step sizein |
| [`useRecommendedBasisFunctions`](useRecommendedBasisFunctions.md) | `userecommendedbasisfunctions` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |
| [`loadProjectionFromFile`](loadProjectionFromFile.md) | `loadprojectionfromfile` | — | （手册正文补录）The se two keywords allow you to sav e the results of the projection or load them to do differently set up bonding analysis without recalculat |
| [`kpoint`](kpoint.md) | `kpoint` | — | （手册正文补录）This keyword makes LOBSTER calculate the real - space representation of the PAW wavefunction of a k-point specified by an integer following th |
| [`printLCAORealSpaceWavefunction`](printLCAORealSpaceWavefunction.md) | `printlcaorealspacewavefunction` | — | 手册 §2.2 的示例 input 中使用该关键词；语法见示例。 |

由 `fetch_lobster.py` 自动生成。
