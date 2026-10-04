# LVHAR

> 来源：[VASP Wiki · LVHAR](https://vasp.at/wiki/LVHAR)

**说明**：Determines whether the local potential $V_{\text{ionic}}(\mathbf{r}) +V_{\text{hartree}}(\mathbf{r})$ (in eV) is written to the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `LVHAR` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Determines whether the local potential ${ V_{\text{ionic}}(\mathbf{r}) +V_{\text{hartree}}(\mathbf{r})  }$ (in eV) is written to the [LOCPOT](https://vasp.at/wiki/LOCPOT) file.

---

${
V_{\text{ionic}}(\mathbf{r})+V_{\text{hartree}}(\mathbf{r}) =
V_{\text{ionic}}(\mathbf{r}) +
\int \frac{n(\mathbf{r'})}{|\mathbf{r}-\mathbf{r'}|}d\mathbf{r'}
 }$

where ${ V_{\text{ionic}}(\mathbf{r}) }$ is the ionic potential as mimicked by the pseudopotentials and ${ V_{\text{hartree}}(\mathbf{r}) }$ is the Hartree potential.

The local potential is written to the [LOCPOT](https://vasp.at/wiki/LOCPOT) file and hence to the same file as the local potential for [LVTOT](https://vasp.at/wiki/LVTOT)=T. Carefully check that the [LOCPOT](https://vasp.at/wiki/LOCPOT) file contains the potential you expect.
[WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL) also gives access to the ionic and Hartree potentials and offers more options.


See [LOCPOT](https://vasp.at/wiki/LOCPOT) to find out how to write ${ V_{\text{ionic}}(\mathbf{r}) +V_{\text{hartree}}(\mathbf{r})  }$ in VASP < 5.2.12.

### Related tags and articles

[Computing the work function](https://vasp.at/wiki/Computing_the_work_function), [LVTOT](https://vasp.at/wiki/LVTOT), [LOCPOT](https://vasp.at/wiki/LOCPOT), [WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL), [LVACPOTAV](https://vasp.at/wiki/LVACPOTAV)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LVHAR%22_incategory:%22Examples%22)

---

分类：Electrostatics、INCAR tag、Potential
