# Lanczos

Lanczos 方法：求最低曲率模式并沿其寻找鞍点

来源：https://henkelmangroup.github.io/vtsttools/lanczos.html

共 7 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](ICHAIN.md) | 3 | — | 3 | Use the Lanczos method |
| [`IBRION`](IBRION.md) | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](POTIM.md) | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`EDIFF`](EDIFF.md) | 1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Strict force criteria to accurately find force differences (curvature) |
| [`SLTOL`](SLTOL.md) | 0.01 | — | 1 | Use the Lanczos method |
| [`SdR`](SdR.md) | 0.001 | — | 1 | Specify that VASP do MD with a zero time step |
| [`SNL`](SNL.md) | 20 | — | 1 | Zero time step so that VASP does not move the ions |

---

由 `fetch_tool_params.py` 自动生成；上游：[vtst](https://henkelmangroup.github.io/vtsttools/lanczos.html)。
