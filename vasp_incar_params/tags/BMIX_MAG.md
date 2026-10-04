# BMIX MAG

> 来源：[VASP Wiki · BMIX MAG](https://vasp.at/wiki/BMIX_MAG)

**说明**：Sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1) for the magnetization density.

| 字段 | 值 |
| --- | --- |
| 标签 | `BMIX MAG` |
| 类型 | [real] |
| 默认值 | 1.0 |

## 官方文档

Sets the cutoff wave vector for Kerker mixing scheme ([IMIX](https://vasp.at/wiki/IMIX)=1 and/or [INIMIX](https://vasp.at/wiki/INIMIX)=1) for the magnetization density [[1]](https://vasp.at/wiki/#cite_note-kerker:prb:1981-1).

---

The default mixing parameters for spinpolarized calculations are:


These settings are consistent with an (initial) spin enhancement factor of 4, which is usually a reasonable approximation.

There are only a few other parameter combinitions which can be tried, if convergence turns out to be very slow. In particular, for slabs, magnetic systems and insulating systems (e.g. molecules and clusters), an initial "linear mixing" can result in faster convergence than the Kerker model function [[1]](https://vasp.at/wiki/#cite_note-kerker:prb:1981-1). One can therefore try to use the following setting

```
AMIX     = 0.2
BMIX     = 0.0001 ! almost zero, but 0 will crash some versions
AMIX_MAG = 0.8
BMIX_MAG = 0.0001 ! almost zero, but 0 will crash some versions
```

**Mind**: For spinpolarized calculations the defaults for the mixing parameters [AMIX](https://vasp.at/wiki/AMIX) and [BMIX](https://vasp.at/wiki/BMIX) are different than for the non-spinpolarized case.

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22BMIX_MAG%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-kerker:prb:1981_1-0) [b](https://vasp.at/wiki/#cite_ref-kerker:prb:1981_1-1) [G. P. Kerker, *Efficient iteration scheme for self-consistent pseudopotential calculations*, Phys. Rev. B **23**, 3082 (1981).](https://doi.org/10.1103/PhysRevB.23.3082)

---

分类：Density mixing、INCAR tag、Magnetism
