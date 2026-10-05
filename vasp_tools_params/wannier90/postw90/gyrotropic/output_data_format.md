# output data format

> 来源：https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#output-data-format

_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_

The calculated tensors are written as functions of Fermi level $E_F$
(first column) and frequency $\omega$ (second column). If the tensor
does not denend on $\omega$, the second column is filled by zeros. Data
is grouped in blocks of the same $\omega$ separated by two blank lines.
In case of natural optical activity the columns 3 to 11 contain the
independent components of $\gamma_{abc}$ (antisymmetric in $ab$): $yzx$,
$zxy$ ,$xyz$, $yzy$, $yzz$, $zxz$, $xyy$, $xyx$ and $zxx$. For tensors
$C_{ab}$, $D_{ab}$, $\widetilde D_{ab}$, $K_{ab}$ the symmetric and
antisymmetric components are writted. Thus, the columns 3 to 11 are
marked as $xx$, $yy$, $zz$, $xy$, $xz$, $yz$, $x$, $y$, $z$, which
correspond ,e.g., for $D_{ab}$ to $D_{xx}$, $D_{yy}$, $D_{zz}$,
$(D_{xy}+D_{yx})/2$, $(D_{xz}+D_{zx})/2$, $(D_{yz}+D_{zy})/2$,
$(D_{yz}-D_{zy})/2$, $(D_{zx}-D_{xz})/2$, $(D_{xy}-D_{yx})/2$
