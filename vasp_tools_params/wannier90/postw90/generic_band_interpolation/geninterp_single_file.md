# geninterp_single_file

> 来源：[wannier90 · Generic Band Interpolation](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-geninterp_single_file)

| 字段 | 值 |
| --- | --- |
| 参数 | `geninterp_single_file` |
| 类型 | logical |
| 默认值 | true |

## 官方文档

Whether to write a single `seedname_geninterp.dat` file (all I/O is done
by the root node); or instead multiple files (one for each node) with
names `seedname_geninterp_NNNNN.dat`, where `NNNNN` is the node number.
See also the discussion in
Sec. `seedname_geninterp.dat` or `seedname_geninterp_NNNNN.dat`.

The default value is `true`.

- Jae-Mo Lihm. Comment on “ab initio calculation of the shift photocurrent by wannier interpolation”. *Phys. Rev. B*, 103:247101, Jun 2021. URL: https://link.aps.org/doi/10.1103/PhysRevB.103.247101, doi:10.1103/PhysRevB.103.247101. ↩↩↩

- J. R. Yates, X. Wang, D. Vanderbilt, and I. Souza. Spectral and fermi surface properties from wannier interpolation. *Phys. Rev. B*, 75:195121, 2007. ↩

- X. Wang, J. R. Yates, I. Souza, and D. Vanderbilt. Ab initio calculation of the anomalous hall conductivity by wannier interpolation. *Phys. Rev. B*, 74:195118, 2006. ↩

- T. Yusufaly, D. Vanderbilt, and S. Coh. Tight-Binding Formalism in the Context of the PythTB Package. \url http://physics.rutgers.edu/pythtb/formalism.html. ↩

- Julen Ibañez-Azpiroz, Stepan S. Tsirkin, and Ivo Souza. Ab initio calculation of the shift photocurrent by wannier interpolation. *Phys. Rev. B*, 97:245143, Jun 2018. URL: https://link.aps.org/doi/10.1103/PhysRevB.97.245143, doi:10.1103/PhysRevB.97.245143. ↩

    2026-09-16

    2024-02-16

var target=document.getElementById(location.hash.slice(1));target&&target.name&&(target.checked=target.name.startsWith("__tabbed_"))

  Back to top
