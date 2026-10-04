# LTBOUNDLIBXC

> 来源：[VASP Wiki · LTBOUNDLIBXC](https://vasp.at/wiki/LTBOUNDLIBXC)

**说明**：specifies whether or not the lower bound for the Kohn-Sham kinetic-energy density $\tau_{\sigma}$ ($\tau_{\sigma}^{\textrm{W}}<\tau_{\sigma}$) is enforced before $\tau_{\sigma}$ is used in a functional from Libxc.

| 字段 | 值 |
| --- | --- |
| 标签 | `LTBOUNDLIBXC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LTBOUNDLIBXC specifies whether or not the lower bound for the Kohn-Sham kinetic-energy density ${ \tau_{\sigma} }$ (${ \tau_{\sigma}^{\textrm{W}}<\tau_{\sigma} }$) is enforced before ${ \tau_{\sigma} }$ is used in a [METAGGA](https://vasp.at/wiki/METAGGA) functional from Libxc.

---

The Kohn-Sham kinetic-energy density

${ \tau_{\sigma}=\frac{1}{2}\sum_{i}\nabla\psi_{i\sigma}^{*}\cdot\nabla\psi_{i\sigma} }$

should, in principle, be larger than the von Weizsäcker kinetic-energy density[[1]](https://vasp.at/wiki/#cite_note-kurth:ijqc:1999-1)

${ \tau_{\sigma}^{\textrm{W}}=\frac{\left\vert\nabla n_{\sigma}\right\vert^{2}}{8 n_{\sigma}}. }$


However, according to tests, for some of the most common meta-GGA functionals like SCAN[[2]](https://vasp.at/wiki/#cite_note-sun:prl:15-2), a violation of the lower bound is technically not a problem. Furthermore, it has been observed that applying ${ \tau_{\sigma}=\max(\tau_{\sigma},\tau_{\sigma}^{\mathrm{W}}) }$ may possibly lead to very inaccurate forces and stress tensor. Therefore, by default LTBOUNDLIBXC=.FALSE. and Libxc should be compiled  with the option `--disable-fhc` has explained [here](https://vasp.at/wiki/Makefile.include#Libxc_.28optional.29).

Thus, the recommendation is to set LTBOUNDLIBXC=.TRUE. only in the case convergence shows an erratic behavior. If this choice is made, then the forces and stress tensor should be carefully monitored if a geometry optimization is done.

### Related tags and articles

[LIBXC1](https://vasp.at/wiki/LIBXC1),
[LIBXC2](https://vasp.at/wiki/LIBXC2),
[METAGGA](https://vasp.at/wiki/METAGGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LTBOUNDLIBXC%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-kurth:ijqc:1999_1-0) [S. Kurth, J. P. Perdew, and P. Blaha, *Molecular and solid-state tests of density functional approximations: LSD, GGAs, and meta-GGAs*, Int. J. Quantum Chem. **75**, 889 (1999).](https://doi.org/10.1002/(SICI)1097-461X(1999)75:4/5%3C889::AID-QUA54%3E3.0.CO;2-8)

- [↑](https://vasp.at/wiki/#cite_ref-sun:prl:15_2-0) [J. Sun, A. Ruzsinszky, and J. P. Perdew, Phys. Rev. Lett. **115**, 036402 (2015).](https://doi.org/10.1103/PhysRevLett.115.036402)

---

---

分类：Exchange-correlation functionals、INCAR tag
