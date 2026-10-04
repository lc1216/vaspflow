# IRC STOP

> 来源：[VASP Wiki · IRC STOP](https://vasp.at/wiki/IRC_STOP)

**说明**：Sets the number of steps in which the energy must monotonously increase before an IRC calculation terminates.

| 字段 | 值 |
| --- | --- |
| 标签 | `IRC STOP` |
| 类型 | integer |
| 默认值 | 20 |

## 官方文档

Sets the number of steps in which the energy must monotonously increase before an [IRC calculation](https://vasp.at/wiki/IRC_calculations) terminates.

---

Along the IRC pathway, from a higher energy state, i.e., the transition state or the excited state, towards a lower energy state, i.e., reactants or products, the energy generally decreases. In some cases, the IRC pathway may encounter regions with relatively constant energy (plateaus) or fluctuations due to numerical noise or complex interactions, particularly in the vicinity of transition states.

IRC_STOP sets the number of time steps with increasing energy, after which the damped-velocity-Verlet algorithm in an [IRC calculation](https://vasp.at/wiki/IRC_calculations) terminates. In order to avoid a premature termination, especially close to transition states, IRC_STOP should always be greater than 1.

### Related tags and articles

[IRC calculations](https://vasp.at/wiki/IRC_calculations),
[IRC_DIRECTION](https://vasp.at/wiki/IRC_DIRECTION),
[IRC_DELTA0](https://vasp.at/wiki/IRC_DELTA0),
[IRC_MINSTEP](https://vasp.at/wiki/IRC_MINSTEP),
[IRC_MAXSTEP](https://vasp.at/wiki/IRC_MAXSTEP),
[IRC_VNORM0](https://vasp.at/wiki/IRC_VNORM0)

---

分类：INCAR tag、Transition states
