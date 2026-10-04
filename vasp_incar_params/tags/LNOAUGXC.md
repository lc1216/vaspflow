# LNOAUGXC

> 来源：[VASP Wiki · LNOAUGXC](https://vasp.at/wiki/LNOAUGXC)

**说明**：specifies if a functional is evaluated with a density that is augmented or not.

| 字段 | 值 |
| --- | --- |
| 标签 | `LNOAUGXC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LNOAUGXC specifies if a [METAGGA](https://vasp.at/wiki/METAGGA) functional is evaluated with a density that is augmented or not.

---

> **Deprecated**: The LNOAUGXC tag is obsolete and should not be used.

> **Mind**: This tag is available since VASP.6.5.0 and is a replacement of the compiler option -DnoAugXCmeta that was available until VASP.6.4.3.

The Kohn-Sham kinetic-energy density

${ \tau_{\sigma}=\frac{1}{2}\sum_{i}\nabla\psi_{i\sigma}^{*}\cdot\nabla\psi_{i\sigma} }$

should, in principle, be larger than the von Weizsäcker kinetic-energy density[[1]](https://vasp.at/wiki/#cite_note-kurth:ijqc:1999-1)

${ \tau_{\sigma}^{\textrm{W}}=\frac{\left\vert\nabla n_{\sigma}\right\vert^{2}}{8 n_{\sigma}}. }$


A violation of ${ \tau_{\sigma}^{\textrm{W}}<\tau_{\sigma} }$ can make the calculations unstable depending on the meta-GGA functional.

### Related tags and articles

[METAGGA](https://vasp.at/wiki/METAGGA),
[LTBOUNDLIBXC](https://vasp.at/wiki/LTBOUNDLIBXC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LNOAUGXC%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-kurth:ijqc:1999_1-0) [S. Kurth, J. P. Perdew, and P. Blaha, *Molecular and solid-state tests of density functional approximations: LSD, GGAs, and meta-GGAs*, Int. J. Quantum Chem. **75**, 889 (1999).](https://doi.org/10.1002/(SICI)1097-461X(1999)75:4/5%3C889::AID-QUA54%3E3.0.CO;2-8)

---

分类：Exchange-correlation functionals、INCAR tag、Projector-augmented-wave method
