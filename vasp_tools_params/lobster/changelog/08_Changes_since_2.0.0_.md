# Changes since 2.0.0:

- new: saving projection results to a binary file for later reuse
- new: automatic alignment of individual basis functions
- new: fatband feature
- new: RMSp feature
- new: BWDF can be weighted with integrated pCOHPs as well
- new: writing transfer, overlap, coefficient and Hamiltonian matrices to file 4
- new: real
- space Hamiltonian and Overlap matrix calculation
- new: wavefunction plotting feature
- fixed: calling COHPGenerator with default parameters did not find any interactions
- fixed: unit cells defined using negative values led to wrong bond lengths
- fixed: typos in f
- orbital basis rotation matrix
- improved vectorization
- improved memory management for projectors
- updated build
- toolchain (GCC 5.4.0, Eigen 3.3.0
- beta2, boost 1.61), use LTO
