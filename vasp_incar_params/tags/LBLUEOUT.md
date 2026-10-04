# LBLUEOUT

> 来源：[VASP Wiki · LBLUEOUT](https://vasp.at/wiki/LBLUEOUT)

**说明**：for .TRUE., VASP writes output for the free-energy gradient calculation to the file (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `LBLUEOUT` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

If LBLUEOUT=.TRUE., the information needed to compute the free-energy gradient is written in the [REPORT](https://vasp.at/wiki/REPORT) file after each molecular-dynamics step ([MDALGO](https://vasp.at/wiki/MDALGO)=1 | 2), check the lines after the header:

```
>Blue_moon
       lambda         |z|^(-1/2)      GkT           |z|^(-1/2)*(lambda+GkT)
```

For the theory of the blue-moon ensemble we refer to [here](https://vasp.at/wiki/Blue-moon_ensemble).

### Related tags and articles

[IBRION](https://vasp.at/wiki/IBRION), [MDALGO](https://vasp.at/wiki/MDALGO), [ICONST](https://vasp.at/wiki/ICONST), [Blue-moon ensemble](https://vasp.at/wiki/Blue-moon_ensemble), [Slow-growth approach](https://vasp.at/wiki/Slow-growth_approach)

[Constrained molecular dynamics](https://vasp.at/wiki/Constrained_molecular_dynamics)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LBLUEOUT%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
