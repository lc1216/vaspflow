# LPLANE

> 来源：[VASP Wiki · LPLANE](https://vasp.at/wiki/LPLANE)

**说明**：switches on the plane-wise data distribution in real space.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPLANE` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## INCAR 用法示例

```text
LPLANE = .TRUE.
NCORE  = number of cores per node (e.g. 4 or 8)
LSCALU = .FALSE.
NSIM   = 4
```

```text
LPLANE = .TRUE.
NCORE  = 1
LSCALU = .FALSE.
NSIM   = 4
```

```text
LPLANE = .FALSE.
NPAR   = sqrt(number of cores)
NSIM   = 1
```

## 官方文档

LPLANE switches on the plane-wise data distribution in real space.

---

Any combination of [NPAR](https://vasp.at/wiki/NPAR) and LPLANE can be used.

Generally, LPLANE=.TRUE. reduces the communication band width during the FFT's, but at the same time it unfortunately worsens the load balancing on massively parallel machines.
LPLANE=.TRUE. should only be used if [NGZ](https://vasp.at/wiki/NGZ) is at least 3×(number of nodes)/[NPAR](https://vasp.at/wiki/NPAR), and optimal load balancing is achieved if [NGZ](https://vasp.at/wiki/NGZ)=*n*×[NPAR](https://vasp.at/wiki/NPAR), where *n* is an arbitrary integer.

If LPLANE=.TRUE. and if the real space projector functions ([LREAL](https://vasp.at/wiki/LREAL)=.TRUE. or ON or AUTO) are used, it might be necessary to check the lines following

```
real space projector functions
 total allocation   :
 max/ min on nodes  :
```

The max/ min values should not differ too much, otherwise the load balancing might worsen as well.

The optimum settings for [NPAR](https://vasp.at/wiki/NPAR) and LPLANE depend strongly on the type of machine you are using.
Some recommended setups:

- LINUX cluster linked by Infiniband, modern multicore machines:

On a LINUX cluster with multicore machines linked by a fast network we recommend to set

```
LPLANE = .TRUE.
NCORE  = number of cores per node (e.g. 4 or 8)
LSCALU = .FALSE.
NSIM   = 4
```

If very many nodes are used, it might be necessary to set LPLANE=.FALSE., but usually this offers very little advantage. For long runs (*e.g.* molecular dynamics), we recommend to optimize [NPAR](https://vasp.at/wiki/NPAR) by trying short runs for different settings.

- LINUX cluster linked by 1 Gbit Ethernet, and LINUX clusters with single cores:

On a LINUX cluster linked by a relatively slow network, LPLANE must be set to .TRUE., and the [NPAR](https://vasp.at/wiki/NPAR) flag should be equal to the number of cores:

```
LPLANE = .TRUE.
NCORE  = 1
LSCALU = .FALSE.
NSIM   = 4
```

Mind that you need at least a 100 Mbit full duplex network, with a fast switch offering at least 2 Gbit switch capacity to find usefull speedups. Multi-core machines should be always linked by an Infiniband, since Gbit is too slow for multi-core machines.

- Massively parallel machines (Cray, Blue Gene):

On many massively parallel machines one is forced to use a huge number of cores. In this case load balancing problems and problems with the communication bandwidth are likely to be experienced. In addition the local memory is fairly small on some massively parallel machines; too small keep the real space projectors in the cache with any setting. Therefore, we recommend to set [NPAR](https://vasp.at/wiki/NPAR) on these machines to √*# of cores* (explicit timing can be helpful to find the optimum value). The use of LPLANE=.TRUE. is only recommended if the number of nodes is significantly smaller than [NGX](https://vasp.at/wiki/NGX), [NGY](https://vasp.at/wiki/NGY) and [NGZ](https://vasp.at/wiki/NGZ).

In summary, the following setting is recommended

```
LPLANE = .FALSE.
NPAR   = sqrt(number of cores)
NSIM   = 1
```

### Related tags and articles

[NPAR](https://vasp.at/wiki/NPAR),
[NCORE](https://vasp.at/wiki/NCORE),
[LSCALU](https://vasp.at/wiki/LSCALU),
[NSIM](https://vasp.at/wiki/NSIM),
[KPAR](https://vasp.at/wiki/KPAR),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPLANE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
