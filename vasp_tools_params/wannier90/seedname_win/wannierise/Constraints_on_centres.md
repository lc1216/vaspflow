# Constraints on centres

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#constraints-on-centres

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

If `slwf_constrain=true`, then by default the centres to which the
`slwf_num` objective Wannier function centres are constrained are given
by the first `slwf_num` rows of the `projections` block.

Optionally, the `slwf_centres` block may be used to define alternative
target centres for some or all of the `slwf_num` objective Wannier
functions.

The block below shows an example of how to set the constraints:

Input file

```
begin slwf_centres
   2  0.0   0.0  0.0
   4  0.25  0.0  0.0
end slwf_centres
```

- The first line sets the constraint for the centre of objective WF
    number 2 (as defined by the order of WFs in the `projections` block)
    to (0.0, 0.0, 0.0) in fractional coordinates.

- The second line sets the constraint for the centre of objective WF
    number 4 (as defined by the order of WFs in the `projections` block)
    to (0.25, 0.0, 0.0) in fractional coordinates.

- The target centres of all other objective Wannier functions remain
    as the centres given in the corresponding rows of the `projections`
    block.
