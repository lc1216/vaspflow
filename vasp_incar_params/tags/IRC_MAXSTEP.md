# IRC MAXSTEP

> 来源：[VASP Wiki · IRC MAXSTEP](https://vasp.at/wiki/IRC_MAXSTEP)

**说明**：Upper limit for the step size (in fs).

| 字段 | 值 |
| --- | --- |
| 标签 | `IRC MAXSTEP` |
| 类型 | real |
| 默认值 | 3.000 |

## 官方文档

Upper limit for the step size (in fs).

---

The damped-velocity-Verlet algorithm for the [IRC calculations](https://vasp.at/wiki/IRC_calculations) uses an adaptively varying size of the time step. It depends on the estimated accuracy of the previous step. IRC_MAXSTEP defines the upper limit for the step size in fs.

### Related tags and articles

[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[IRC_DIRECTION](https://vasp.at/wiki/IRC_DIRECTION),
[IRC_STOP](https://vasp.at/wiki/IRC_STOP),
[IRC_DELTA0](https://vasp.at/wiki/IRC_DELTA0),
[IRC_MINSTEP](https://vasp.at/wiki/IRC_MINSTEP),
[IRC_VNORM0](https://vasp.at/wiki/IRC_VNORM0)

---

分类：INCAR tag、Transition states
