# CMBJ

> 来源：[VASP Wiki · CMBJ](https://vasp.at/wiki/CMBJ)

**说明**：defines the $c$ parameter in the MBJ potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `CMBJ` |
| 类型 | [real (array)] |
| 默认值 | calculated self-consistently |

## INCAR 用法示例

```text
CMBJ = c
```

```text
CMBJ = c_1 c_2 .. c_n
```

## 官方文档

defines the ${ c }$ parameter in the MBJ potential.

---

The CMBJ tag can be set in the following ways:

- Specify a constant that is used at every point of space ${ \mathbf{r} }$

```
```

- Specify one entry per atomic type

```
CMBJ = c_1 c_2 .. c_n
```

 where the order and number ${ n }$ is in accordance with atomic types in your [POSCAR](https://vasp.at/wiki/POSCAR) file. The MBJ exchange potential at a point ${ \mathbf{r} }$ will then be calculated using the parameter ${ c_{i} }$ belonging to the atomic species of the atomic site nearest to ${ \mathbf{r} }$.

If CMBJ is not set, ${ c }$ is calculated at each electronic step as the average of ${ \left\vert\nabla n\right\vert/n }$ in the unit cell, as explained in the description of the [METAGGA](https://vasp.at/wiki/METAGGA) tag.

### Related tags and articles

[METAGGA](https://vasp.at/wiki/METAGGA),
[CMBJA](https://vasp.at/wiki/CMBJA),
[CMBJB](https://vasp.at/wiki/CMBJB),
[CMBJE](https://vasp.at/wiki/CMBJE),
[SMBJ](https://vasp.at/wiki/SMBJ),
[RSMBJ](https://vasp.at/wiki/RSMBJ),
[LASPH](https://vasp.at/wiki/LASPH),
[LMAXTAU](https://vasp.at/wiki/LMAXTAU),
[LMIXTAU](https://vasp.at/wiki/LMIXTAU)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CMBJ%22_incategory:%22Examples%22)

### References

---

---

分类：Exchange-correlation functionals、INCAR tag
