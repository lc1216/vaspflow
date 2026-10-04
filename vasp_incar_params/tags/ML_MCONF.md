# ML MCONF

> 来源：[VASP Wiki · ML MCONF](https://vasp.at/wiki/ML_MCONF)

**说明**：This tag sets the maximum number of structures stored in memory that are used for training in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML MCONF` |
| 类型 | [integer] |
| 默认值 | see below |

## 官方文档

This tag sets the maximum number of structures stored in memory that are used for training in the machine learning force field method.

---

The defaults for ML_MCONF are different for each different [ML_MODE](https://vasp.at/wiki/ML_MODE) setting. Here are the defaults for each mode:

- [ML_MODE](https://vasp.at/wiki/ML_MODE)='TRAIN':

- No [ML_AB](https://vasp.at/wiki/ML_AB) present (learning from scratch): min(1500, max(1,[NSW](https://vasp.at/wiki/NSW)))

- [ML_AB](https://vasp.at/wiki/ML_AB) present (continuation of learning): MCONF_AB + min(1500, max(1,[NSW](https://vasp.at/wiki/NSW)))

- [ML_MODE](https://vasp.at/wiki/ML_MODE)='SELECT': MCONF_AB + 1

- [ML_MODE](https://vasp.at/wiki/ML_MODE)='REFIT': MCONF_AB + 1

- [ML_MODE](https://vasp.at/wiki/ML_MODE)='REFITBAYESIAN': MCONF_AB + 1

- [ML_MODE](https://vasp.at/wiki/ML_MODE)='RUN': 1

using the following definition:

- MCONF_AB = Number of training structures read from the [ML_AB](https://vasp.at/wiki/ML_AB) file.

The default value for [ML_MODE](https://vasp.at/wiki/ML_MODE)=*TRAIN* is usually a safe value for solids and easy-to-learn liquids but should be set to a higher value as soon as it is reached. When this happens the code stops and gives an error instructing to increase ML_MCONF.

This flag sets also the maximum number of rows for the design matrix, which is usually a huge matrix. The design matrix is to be allocated statically at the beginning of the program since several parts of the code use MPI shared memory and dynamic reallocation of these arrays can cause severe problems on some systems. So most of the main arrays are statically allocated in the code.

An estimate of the design matrix and all other large arrays are printed out to the [ML_LOGFILE](https://vasp.at/wiki/ML_LOGFILE) before allocation. The design matrix is fully distributed in a block cyclic fashion for scaLAPACK and should almost perfectly linearly scale with the number of used processors.

### Related tags and articles

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_FF_MCONF%22_incategory:%22Examples%22)

---

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MCONF_NEW](https://vasp.at/wiki/ML_MCONF_NEW), [ML_MB](https://vasp.at/wiki/ML_MB)

---

分类：INCAR tag、Machine-learned force fields、Memory
