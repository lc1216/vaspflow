# IRC VNORM0

> 来源：[VASP Wiki · IRC VNORM0](https://vasp.at/wiki/IRC_VNORM0)

**说明**：The constant velocity vector (in Å/fs) in an IRC calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `IRC VNORM0` |
| 类型 | real |
| 默认值 | 0.002 |

## 官方文档

The constant velocity vector (in Å/fs) in an [IRC calculation](https://vasp.at/wiki/IRC_calculations).

---

In the damped-velocity-Verlet algorithm for [IRC calculations](https://vasp.at/wiki/IRC_calculations), the damping is realized via rescaling the velocity vector to a constant value (in Å/fs) defined via the parameter IRC_VNORM0.

### Related tags and articles

[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[IRC_DIRECTION](https://vasp.at/wiki/IRC_DIRECTION),
[IRC_STOP](https://vasp.at/wiki/IRC_STOP),
[IRC_DELTA0](https://vasp.at/wiki/IRC_DELTA0),
[IRC_MINSTEP](https://vasp.at/wiki/IRC_MINSTEP),
[IRC_MAXSTEP](https://vasp.at/wiki/IRC_MAXSTEP)

---

分类：INCAR tag、Transition states
