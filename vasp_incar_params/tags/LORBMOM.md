# LORBMOM

> 来源：[VASP Wiki · LORBMOM](https://vasp.at/wiki/LORBMOM)

**说明**：Specifies whether the orbital moments are written out. Only applicable in a calculation using.

| 字段 | 值 |
| --- | --- |
| 标签 | `LORBMOM` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

Specifies whether the orbital moments are written out. Only applicable in a calculation using [LSORBIT](https://vasp.at/wiki/LSORBIT) = True .

---

orbital angular moment within the PAW spheres, and write them to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. Look for

```
 orbital moment (x)
```

to find the orbital- and site-resolved table.

### Related tags and articles

[LSORBIT](https://vasp.at/wiki/LSORBIT),
[LORBIT](https://vasp.at/wiki/LORBIT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LORBMOM%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Magnetism、Spin-orbit coupling
