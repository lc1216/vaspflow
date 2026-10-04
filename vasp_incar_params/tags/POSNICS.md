# POSNICS

> 来源：[VASP Wiki · POSNICS](https://vasp.at/wiki/POSNICS)

**说明**：The file is an input file that defines the positions to calculate the NMR nucleus-independent chemical shielding (NICS). If it is present in the directory running the job, it will be used by default, though it can be made explicit using. …

| 字段 | 值 |
| --- | --- |
| 标签 | `POSNICS` |
| 类型 | — |
| 默认值 | — |

## INCAR 用法示例

```text
10000
0.0 0.0 0.5
0.0 0.01 0.5
0.0 0.02 0.5
...
0.99 0.97 0.5
0.99 0.98 0.5
0.99 0.99 0.5
```

## 官方文档

> **Mind**: Available as of VASP 6.6.0

The POSNICS file is an input file that defines the positions to calculate the NMR nucleus-independent chemical shielding (NICS). If it is present in the directory running the job, it will be used by default, though it can be made explicit using `LPOSNICS = True`. The first line defines the number of NICS positions, followed by the positions of the NICS in direct coordinates, i.e., as fractions of the lattice parameters ${ {\vec a}_1, {\vec a}_2 }$ and ${ {\vec a}_3 }$:

```
10000
0.0 0.0 0.5
0.0 0.01 0.5
0.0 0.02 0.5
...
0.99 0.97 0.5
0.99 0.98 0.5
0.99 0.99 0.5
```

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG), [NUCIND](https://vasp.at/wiki/NUCIND), [LPOSNICS](https://vasp.at/wiki/LPOSNICS)

---

分类：INCAR tag、NMR
