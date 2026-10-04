# QUAD EFG

> 来源：[VASP Wiki · QUAD EFG](https://vasp.at/wiki/QUAD_EFG)

**说明**：nuclear quadrupole moment (in millbarn) for the atomic types on the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `QUAD EFG` |
| 类型 | [real array] |
| 默认值 | NTYP*1.0 |

## INCAR 用法示例

```text
QUAD_EFG = 146.6 33.27 0.0

<sup>27</sup>Al is the stable isotope of Al with a natural abundance of 100% and ''Q''=146.6.
```

## 官方文档

nuclear quadrupole moment (in millbarn) for the atomic types on the [POTCAR](https://vasp.at/wiki/POTCAR) file.

---

Setting the QUAD_EFG tag allows the conversion of the *V*zz (see [LEFG](https://vasp.at/wiki/LEFG)) values into the quadrupole coupling constants *C*q often encountered in NMR literature.
The conversion formula is as follows (*Q* is the element and isotope specific quadrupole moment):

${
C_q = \frac{e Q V_{zz}}{h}.
 }$

> **Tip**: Several definitions of ${  C_q }$ are used in the NMR community.

The QUAD_EFG tag specifies the nuclear quadrupole moment in millibarns for each atomic species, in the same
order as in the [POTCAR](https://vasp.at/wiki/POTCAR) file. The output *C*q is in MHz. An online compilation of nuclear quadrupole moments can be found online in a database [[1]](https://vasp.at/wiki/#cite_note-pyykko:web-1) or in Ref. [[2]](https://vasp.at/wiki/#cite_note-pyykko:molphys:2008-2) (updated numbers in Ref. [[3]](https://vasp.at/wiki/#cite_note-pyykko:molphys:2017-3)).

Suppose a solid contains Al, C, and Si, then the QUAD_EFG tag could read:

```
```

27Al is the stable isotope of Al with a natural abundance of 100% and *Q*=146.6.
The stable isotopes 12C and 13C are not quadrupolar nuclei, however, the radioactive
11C is. It has *Q*=33.27. For Si, all stable isotopes have I≤1/2, making it redundant to calculate a *C*q. No moments are known for the other isotopes.

> **Important**: For heavy nuclei inaccuracies are to be expected because of an incomplete treatment of relativistic effects.

### Related tags and articles

[LEFG](https://vasp.at/wiki/LEFG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22QUAD_EFG%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-pyykko:web_1-0) [Year-2008 Nuclear Quadrupole Moments, https://www.chem.helsinki.fi (2025)](http://www.chem.helsinki.fi/~pyykko/Q2008.pdf)

- [↑](https://vasp.at/wiki/#cite_ref-pyykko:molphys:2008_2-0) [P. Pyykkö, *Year-2008 nuclear quadrupole moments*, Mol. Phys. **106**, 1965-1974 (2008).](https://doi.org/10.1080/00268970802018367)

- [↑](https://vasp.at/wiki/#cite_ref-pyykko:molphys:2017_3-0) [P. Pyykkö, *Year-2017 nuclear quadrupole moments*, Mol. Phys. **116**, 1328-1338 (2018).](https://doi.org/10.1080/00268976.2018.1426131)

---

分类：INCAR tag、NMR
