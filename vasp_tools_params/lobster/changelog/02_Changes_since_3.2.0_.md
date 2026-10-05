# Changes since 3.2.0:

- algorithmic changes in all chemical
- bonding routines to accommodate time
- reversal symmetry which speeds up the projection by an average factor of two
- required files for VASP simplified
- modified the format of bandOverlaps.lobster so that the spin indices follow the regular convention, (1&2) instead of (0&1)
- added the “to” coordinate points in 3D wavefunctions files
- added cartesian coordinates of k
- points in kspaceCOHP files
- added a progress bar for DOS, COOP, and COHP in lobsterout
- new: “around” keyword to further filter cohpGenerator
- fixed: a bug in writing real
- space matrices causing the output to be identity matrices all the time unless the keyword “doNotOrthogonalizeBasis” is used
- fixed: bugs causing an error in reading QE pseudopotential files with double quotes from the input file
- fixed: bugs causing an error in reading parameters in QE > 6.0
- fixed: a bug causing an error when a user chose Bunge for elements with Z > 54; LOBSTER now automatically switches from Bunge to Koga in this case
- fixed: bugs causing PAW and LCAO wavefunctions not symmetric when printed
