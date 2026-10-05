# Wannierise

Wannierise：展宽最小化的迭代与收敛

共 23 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`num_iter`](num_iter.md) | 100 | integer | 137 |  |
| [`num_cg_steps`](num_cg_steps.md) | 5 | integer | 1 |  |
| [`conv_window`](conv_window.md) | -1 | integer | 45 |  |
| [`conv_tol`](conv_tol.md) | 1 | real(kind=dp) | 42 |  |
| [`precond`](precond.md) | false | logical | 2 |  |
| [`conv_noise_amp`](conv_noise_amp.md) | -1 | real(kind=dp) | — |  |
| [`conv_noise_num`](conv_noise_num.md) | 3 | integer | — |  |
| [`num_dump_cycles`](num_dump_cycles.md) | — | integer | 11 |  |
| [`num_print_cycles`](num_print_cycles.md) | — | integer | 49 |  |
| [`write_r2mn`](write_r2mn.md) | — | logical | — |  |
| [`write_proj`](write_proj.md) | — | logical | 2 |  |
| [`guiding_centres`](guiding_centres.md) | false | logical | 31 |  |
| [`use_ss_functional`](use_ss_functional.md) | false | logical | 4 |  |
| [`num_guide_cycles`](num_guide_cycles.md) | 1 | integer | 1 |  |
| [`num_no_guide_iter`](num_no_guide_iter.md) | 0 | integer | — |  |
| [`trial_step`](trial_step.md) | 2 | real(kind=dp) | — |  |
| [`fixed_step`](fixed_step.md) | No default | real(kind=dp) | — |  |
| [`use_bloch_phases`](use_bloch_phases.md) | false | logical | 5 |  |
| [`site_symmetry`](site_symmetry.md) | false | logical | 10 |  |
| [`symmetrize_eps`](symmetrize_eps.md) | 1 | real(kind=dp) | 10 |  |
| [`slwf_num`](slwf_num.md) | — | integer | 2 |  |
| [`slwf_constrain`](slwf_constrain.md) | — | logical | 1 |  |
| [`slwf_lambda`](slwf_lambda.md) | — | real(kind=dp) | 1 |  |

## 非键值型构造

- **Constraints on centres** → [`Constraints_on_centres.md`](Constraints_on_centres.md)

---

由 `fetch_tool_params.py` 自动生成；上游：[wannier90]()。
