# FERDO

> 来源：[VASP Wiki · FERDO](https://vasp.at/wiki/FERDO)

**说明**：sets the occupancies of the states in the down-spin channel for -2 and 2.

| 字段 | 值 |
| --- | --- |
| 标签 | `FERDO` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

FERDO sets the occupancies of the states in the down-spin channel for [ISMEAR](https://vasp.at/wiki/ISMEAR)=-2 and [ISPIN](https://vasp.at/wiki/ISPIN)=2.

---

To set the occupancies, specify

```
```

The occupancies must be specified for all bands and k points. The band-index runs fastest. The occupancies must be between 0 and 1.
FERDO has the same format as [FERWE](https://vasp.at/wiki/FERWE), please consider the notes on that page when setting FERDO.

### Related tags and articles

[FERWE](https://vasp.at/wiki/FERWE),
[ISMEAR](https://vasp.at/wiki/ISMEAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22FERDO%22_incategory:%22Examples%22)

---

分类：Density of states、Electronic occupancy、INCAR tag
