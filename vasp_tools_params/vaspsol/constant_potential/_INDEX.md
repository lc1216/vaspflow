# Constant potential calculations

恒电位（grand canonical）计算

共 3 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`EFERMI_ref`](EFERMI_ref.md) | 0 | — | 1 | Electron chemical potential with respect to vacuum. Runs a constant potential calculation when EFERMI_ref < 0 |
| [`EFERMI_tol`](EFERMI_tol.md) | 0 | — | — | Convergence criteria for the Fermi level. If EFERMI_tol ≤ 0, it is set to 10×EDIFF |
| [`capacitance_init`](capacitance_init.md) | 1.0 | — | — | Initial guess for the capacitance of the unit cell (e/V), used for updating the number of electrons |

---

由 `fetch_tool_params.py` 自动生成；上游：[vaspsol]()。
