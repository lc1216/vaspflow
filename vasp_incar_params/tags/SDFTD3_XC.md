# SDFTD3 XC

> 来源：[VASP Wiki · SDFTD3 XC](https://vasp.at/wiki/SDFTD3_XC)

**说明**：sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D3 method implemented in the simple-DFT-D3 package.

| 字段 | 值 |
| --- | --- |
| 标签 | `SDFTD3 XC` |
| 类型 | [string] |
| 默认值 | The functional set by the GGA , METAGGA or XC tag. |

## 官方文档

SDFTD3_XC sets the exchange-correlation functional which determines the van der Waals parameters used in the DFT-D3 method implemented in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) package.

---

SDFTD3_XC allows to choose the exchange-correlation functional that determines which set of van der Waals parameters is used in the DFT-D3 method implemented in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) package ([IVDW](https://vasp.at/wiki/IVDW)=15).


> **Mind**: • The SDFTD3_XC tag is available from VASP.6.6.0 onwards. • The SDFTD3_XC tag can be used only for the simple DFT-D3 package (IVDW=15).

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING),
[GGA](https://vasp.at/wiki/GGA),
[METAGGA](https://vasp.at/wiki/METAGGA),
[XC](https://vasp.at/wiki/XC),
[DFTD4_XC](https://vasp.at/wiki/DFTD4_XC),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SDFTD3_XC%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
