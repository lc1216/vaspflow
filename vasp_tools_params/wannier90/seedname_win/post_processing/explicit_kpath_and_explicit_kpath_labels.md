# explicit_kpath and explicit_kpath_labels

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#explicit_kpath-and-explicit_kpath_labels

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

If `explicit_kpath_labels` and `explicit_kpath` are present in the input,
the band interpolation code will use an explicitly provided list of k-points
specified by `explicit_kpath`, instead of using `bands_num_points` to automatically
generate a list of k-points:

Input file

```
begin explicit_kpath
  0.500000 0.500000 0.500000
  0.450000 0.450000 0.450000
  0.400000 0.400000 0.400000
...
end explicit_kpath
```

and

Input file

```
begin explicit_kpath_labels
  L 0.50000 0.50000 0.5000
  G 0.00000 0.00000 0.0000
  X 0.50000 0.00000 0.5000
...
end explicit_kpath_labels
```
