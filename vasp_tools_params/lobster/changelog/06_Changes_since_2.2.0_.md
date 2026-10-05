# Changes since 2.2.0:

- fixed: a VASP routine adding eigenvalues and occupation numbers could result in a race condition if run in parallel
- fixed: a QE routine had a problem reading one
- letter atom symbols in AFM setups
- fixed: a QE routine calculating unit
- cell volumes could result in negative values causing NaN output
- improved fatband feature by allowing multiple calculations in a single go. Furthermore, only k
- points associated with the path of the bandstructure are printed
