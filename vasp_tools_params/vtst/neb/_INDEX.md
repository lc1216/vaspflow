# NEB

Nudged Elastic Band / CI-NEB：最小能量路径与鞍点搜索

来源：https://henkelmangroup.github.io/vtsttools/neb.html

共 8 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](ICHAIN.md) | 0 | int | 3 | Indicates which method to run. NEB (ICHAIN=0) is the default |
| [`IMAGES`](IMAGES.md) | none | int | 1 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of NEB images between the fixed endpoints |
| [`SPRING`](SPRING.md) | -5.0 | float | 1 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） The spring constant, in eV/Ang^2 between the images; negative value turns on nudging |
| [`LCLIMB`](LCLIMB.md) | .TRUE. | boolean | 1 | Flag to turn on the climbing image algorithm |
| [`LTANGENTOLD`](LTANGENTOLD.md) | .FALSE. | boolean | — | Flag to turn on the old central difference tangent |
| [`LDNEB`](LDNEB.md) | .FALSE. | boolean | — | Flag to turn on modified double nudging |
| [`LNEBCELL`](LNEBCELL.md) | .FALSE. | boolean | — | Flag to turn on SS-NEB. Used with ISIF=3 and IOPT=3. |
| [`JACOBIAN`](JACOBIAN.md) | (Ω/N)^{1/3}N^{1/2} | real | — | Controls weight of lattice to atomic motion. Ω is volume and N is the number of atoms. |

---

由 `fetch_tool_params.py` 自动生成；上游：[vtst](https://henkelmangroup.github.io/vtsttools/neb.html)。
