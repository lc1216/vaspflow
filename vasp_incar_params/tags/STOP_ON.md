# STOP ON

> 来源：[VASP Wiki · STOP ON](https://vasp.at/wiki/STOP_ON)

**说明**：defines if the code should stop on errors only or also on alerts.

| 字段 | 值 |
| --- | --- |
| 标签 | `STOP ON` |
| 类型 | ErrorAlert |
| 默认值 | Error |

## 官方文档

STOP_ON defines if the code should stop on errors only or also on alerts.

---

There are two instances, why one might want a more conservative choice when running calculations.

First, VASP will overwrite user provided input, if the input does not make sense. You may want to

Secondly, VASP will continue if it encounters issues during the calculation if there is a chance
that these disappear during the self consistency. However, if you are at a stage where you still
explore what parameters to use, being more conservative makes the calculation fail faster so
that you can try different parameters.

---

分类：INCAR tag、Performance
