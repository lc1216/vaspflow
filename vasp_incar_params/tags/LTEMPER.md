# LTEMPER

> 来源：[VASP Wiki · LTEMPER](https://vasp.at/wiki/LTEMPER)

**说明**：specified whether parallel tempering is used. The flag must be used in combination with.

| 字段 | 值 |
| --- | --- |
| 标签 | `LTEMPER` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LTEMPER specified whether parallel tempering is used. The flag must be used in combination with  [IMAGES](https://vasp.at/wiki/IMAGES).

---

VASP supports various modes where simultaneous calculations for different INCAR, KPOINTS, POTCAR, or POSCAR files are performed.
The parallel tempering mode is explained in this section, however, please read the section [IMAGES](https://vasp.at/wiki/IMAGES) first. Parallel tempering is also known as replica-exchange molecular dynamics.[[1]](https://vasp.at/wiki/#cite_note-sugi99-1)


In the course of the simulations, VASP will attempt to swap the temperatures between the images. Swapping attempts are made every
[NTEMPER](https://vasp.at/wiki/NTEMPER) MD steps and accepted with a likelyhood of

${  p = \min \left( 1, \frac{ \exp \left( -\frac{E_j}{kT_i} - \frac{E_i}{kT_j} \right) }{ \exp \left( -\frac{E_i}{kT_i} - \frac{E_j}{kT_j} \right) } \right) = \min \left( 1, e^{(E_i - E_j) \left( \frac{1}{kT_i} - \frac{1}{kT_j} \right)} \right) , }$

where ${  E_i, E_j }$ and ${  T_i, T_j  }$ are the energies and temperatures of the considered two replicas. Note that VASP swaps the temperatures and not the positions between images. This means that the temperatures in each subdirectory change as the MD progresses. Information on the current temperatures for each image can be found in the [OUTCAR](https://vasp.at/wiki/OUTCAR) files around the lines (all OUTCAR files will show the same information):

```
parallel tempering new
```

The average acceptance ratios are also written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. For efficient parallel tempering the acceptance ratio should not fall much below 0.2-0.3. If the acceptance ratio is too small, one usually needs to increase the number of images. However, too many images can also decrease the probability that all images visit all allowed temperatures.

### Related tags and articles

[IMAGES](https://vasp.at/wiki/IMAGES),
[NTEMPER](https://vasp.at/wiki/NTEMPER)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IMAGES%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-sugi99_1-0) [Y. Sugita and Y. Okamoto, Chemical Physics Letters. 314, 141 (1999).](http://dx.doi.org/10.1016/S0009-2614(99)01123-9)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
