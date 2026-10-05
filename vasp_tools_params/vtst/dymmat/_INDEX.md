# Dynamical Matrix

有限差分动力学矩阵：振动模式与反应前置因子

来源：https://henkelmangroup.github.io/vtsttools/dymmat.html

共 6 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](ICHAIN.md) | 1 | — | 3 | Use the Dynamical Matrix method |
| [`IBRION`](IBRION.md) | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](POTIM.md) | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`EDIFF`](EDIFF.md) | 1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Strict force criteria to accurately find force differences (curvature) |
| [`EDIFFG`](EDIFFG.md) | -1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Make sure that vasp does not quit if the forces are low |
| [`NSW`](NSW.md) | DOF+1 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Do a force call at equilibrium and along each degree of freedom |

---

由 `fetch_tool_params.py` 自动生成；上游：[vtst](https://henkelmangroup.github.io/vtsttools/dymmat.html)。
