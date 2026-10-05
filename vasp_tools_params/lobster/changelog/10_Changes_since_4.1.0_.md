# Changes since 4.1.0:

- added output file POSCAR.lobster containing the atomistic structure
- in POSCAR file format
- added support for Quantum ESPRESSOs hdf5 file format output (Linux
- only)
- changed evaluation of ICOOP/ICOHP/ICOBI to fully analytic calculation,
- not relying on the chosen energy range
- new: polarization obtained from Mulliken and Löwdin charges
- new: flexible STO basis input to add arbitrary basis functions
- new: generic electronic-structure input to support various electronicstructure codes (Linux only)
- fixed: bug causing incorrect electronic-structure projection when
- starting from newer VASP POTCAR file formats
