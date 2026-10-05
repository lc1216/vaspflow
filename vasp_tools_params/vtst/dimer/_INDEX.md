# Dimer

Dimer 方法：只已知一个初态时寻找鞍点

来源：https://henkelmangroup.github.io/vtsttools/dimer.html

共 3 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](ICHAIN.md) | 2 | — | 3 | Use the dimer method (required for the latest code) |
| [`IBRION`](IBRION.md) | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](POTIM.md) | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |

---

由 `fetch_tool_params.py` 自动生成；上游：[vtst](https://henkelmangroup.github.io/vtsttools/dimer.html)。
