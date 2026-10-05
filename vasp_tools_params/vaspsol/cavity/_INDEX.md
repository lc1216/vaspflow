# Cavity definition

空腔定义：vdW 空腔判据与空腔生成自由能

共 4 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`NC_K`](NC_K.md) | 0.0025（默认条件：ISOL=1） | — | — | NC_K = Cut-off charge density (e/Å3) for determining the vdW cavity |
| [`SIGMA`](SIGMA.md) | 0.6 | — | — | Smoothness of the cavity transition. Increasing this value will make the cavity transition smoother, decreasing will make it sharper. |
| [`TAU`](TAU.md) | 5.25e-4（默认条件：ISOL=1） | — | — | TAU = Effective surface tension (eV/Å2) for computing the cavity formation free energy |
| [`R_CAV`](R_CAV.md) | 0. | — | — | Offset (Å) for determining the solute surface area used for calculating the cavity formation free energy |

---

由 `fetch_tool_params.py` 自动生成；上游：[vaspsol]()。
