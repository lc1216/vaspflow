# WC

> 来源：[VASP Wiki · WC](https://vasp.at/wiki/WC)

**说明**：specifies the weight factor for each step in Broyden mixing scheme (4).

| 字段 | 值 |
| --- | --- |
| 标签 | `WC` |
| 类型 | [real] |
| 默认值 | 1000. |

## 官方文档

WC specifies the weight factor for each step in Broyden mixing scheme ([IMIX](https://vasp.at/wiki/IMIX)=4).

---

- WC>0

Set all weights identical to WC (resulting in Pulay's mixing method), up to now Pulay's scheme was always superior to Broyden's 2nd method.


Switch to Broyden's 2nd method, i.e., set the weight for the last step equal to 1000 and all other weights equal to 0.

- WC<0 (implemented for test purposes: **not** recommended)

Try some automatic setting of the weights according to:

${ W_{\rm iter}=0.01 |{\rm WC}|/||\rho_{\rm out}-\rho_{\rm in}||_{\rm precond.}\, }$

in order to set small weights for the first steps and increase weights for the last steps.

### Related tags and sections

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22WC%22_incategory:%22Examples%22)

---

分类：Density mixing、INCAR tag
