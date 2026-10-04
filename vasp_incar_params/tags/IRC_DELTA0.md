# IRC DELTA0

> 来源：[VASP Wiki · IRC DELTA0](https://vasp.at/wiki/IRC_DELTA0)

**说明**：Defines the tolerance factor $\Delta_0$ in Å used in the.

| 字段 | 值 |
| --- | --- |
| 标签 | `IRC DELTA0` |
| 类型 | real |
| 默认值 | 0.0015 |

## 官方文档

Defines the tolerance factor ${ \Delta_0 }$ in  Å used in the [IRC calculations](https://vasp.at/wiki/IRC_calculations).

---

The smaller the value of IRC_DELTA0, the closer the computed IRC trajectory follows the true IRC pathway. However, a small tolerance factor ${ \Delta_0 }$ necessitates more time steps and, thus, computational effort.

### Related tags and articles

[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[IRC_DIRECTION](https://vasp.at/wiki/IRC_DIRECTION),
[IRC_STOP](https://vasp.at/wiki/IRC_STOP),
[IRC_MINSTEP](https://vasp.at/wiki/IRC_MINSTEP),
[IRC_MAXSTEP](https://vasp.at/wiki/IRC_MAXSTEP),
[IRC_VNORM0](https://vasp.at/wiki/IRC_VNORM0)

---

分类：INCAR tag、Transition states
