# Changes since 5.0.0:

- new: Linear Combination of Fragment Orbitals (LCFO) method:
- Canonical molecular orbitals as cube files
- MO diagrams for fragment orbitals
- DOS, COHP, COBI, Löwdin, fatband analyses for fragment orbitals
- Molecular orbital formation energy (MOFE) as a new method to quantify energetic contributions of atomic orbitals to molecular orbitals
- new: added function to write electron density of atomic orbitals
- polarized calculations.
- new: skipCar keyword
- new: made analytical calculation of integrated COOP, COHP and COBI list files as default
- fixed: output of writeBasisFunctions to be consistent with custom basis
- fixed: added OpenMP parallelization to basis set rotation
- fixed: added keyword useDecimalPlaces to CHARGE.lobster
- compatibility with visualization programs that support the VASP file format
- fixed: reduced memory consumption of potential reconstruction routine used in embedded localized molecular orbital feature
- fixed: average COOP, COHP, and COBI in orbitalwise calculations are now consistently defined as atom wise averages
