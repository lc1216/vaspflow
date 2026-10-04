# IRC DIRECTION

> 来源：[VASP Wiki · IRC DIRECTION](https://vasp.at/wiki/IRC_DIRECTION)

**说明**：Defines the direction of the initial displacement of the initial transition-state structure in IRC calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `IRC DIRECTION` |
| 类型 | -1 1 |
| 默认值 | 1 |

## 官方文档

Defines the direction of the initial displacement of the initial transition-state structure in [IRC calculations](https://vasp.at/wiki/IRC_calculations).

---

Defines the direction of the initial displacement of the initial transition-state structure along the unstable direction (corresponding to Hesse matrix eigenmode with negative force constant) used in [IRC calculations](https://vasp.at/wiki/IRC_calculations). Only the values 1 and -1 are allowed, corresponding to the parallel and the antiparallel directions, respectively.

### Related tags and articles

[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[IRC_STOP](https://vasp.at/wiki/IRC_STOP),
[IRC_DELTA0](https://vasp.at/wiki/IRC_DELTA0),
[IRC_MINSTEP](https://vasp.at/wiki/IRC_MINSTEP),
[IRC_MAXSTEP](https://vasp.at/wiki/IRC_MAXSTEP),
[IRC_VNORM0](https://vasp.at/wiki/IRC_VNORM0)

---

分类：INCAR tag、Transition states
