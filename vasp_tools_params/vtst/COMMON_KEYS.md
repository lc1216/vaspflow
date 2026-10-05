# VTST 常用键清单

排序依据：**官方示例里的实际使用次数**（VTST 官网提供的示例 INCAR（NEB / Dimer / Lanczos））。

- 在官方示例里出现过的键：**13** 个（本目录共收录 42 个）
- 其余 29 个没在官方示例里出现，多为专用/后处理键。

| 排名 | 键 | 使用次数 | 默认值 | 所属层级 | 说明 |
| --- | --- | --- | --- | --- | --- |
| 1 | [`EDIFF`](lanczos/EDIFF.md) | 3 | 1E-8 | Lanczos/Dynamical Matrix | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Strict force criteria to accur… |
| 2 | [`EDIFFG`](optimizers/EDIFFG.md) | 3 | -0.01 | Optimizers/Dynamical Matrix | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Must be negative (see VASP doc… |
| 3 | [`IBRION`](dimer/IBRION.md) | 3 | 3 | Dimer/Lanczos/Optimizers/Dynamical Matrix | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a… |
| 4 | [`ICHAIN`](neb/ICHAIN.md) | 3 | 0 | NEB/Dimer/Lanczos/Dynamical Matrix | Indicates which method to run. NEB (ICHAIN=0) is the default |
| 5 | [`NSW`](optimizers/NSW.md) | 3 | 100 | Optimizers/Dynamical Matrix | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of ionic relaxation ste… |
| 6 | [`POTIM`](dimer/POTIM.md) | 3 | 0 | Dimer/Lanczos/Optimizers/Dynamical Matrix | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP do… |
| 7 | [`IOPT`](optimizers/IOPT.md) | 2 | 3 | Optimizers | Quick-Min is the most beginner-friendly (default is IOPT=0) |
| 8 | [`IMAGES`](neb/IMAGES.md) | 1 | none | NEB | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of NEB images between t… |
| 9 | [`LCLIMB`](neb/LCLIMB.md) | 1 | .TRUE. | NEB | Flag to turn on the climbing image algorithm |
| 10 | [`SdR`](lanczos/SdR.md) | 1 | 0.001 | Lanczos | Specify that VASP do MD with a zero time step |
| 11 | [`SLTOL`](lanczos/SLTOL.md) | 1 | 0.01 | Lanczos | Use the Lanczos method |
| 12 | [`SNL`](lanczos/SNL.md) | 1 | 20 | Lanczos | Zero time step so that VASP does not move the ions |
| 13 | [`SPRING`](neb/SPRING.md) | 1 | -5.0 | NEB | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） The spring constant, in eV/Ang… |

## NEB（有使用的 4 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`ICHAIN`](neb/ICHAIN.md) | 3 | 0 |
| [`IMAGES`](neb/IMAGES.md) | 1 | none |
| [`SPRING`](neb/SPRING.md) | 1 | -5.0 |
| [`LCLIMB`](neb/LCLIMB.md) | 1 | .TRUE. |

## Dimer（有使用的 3 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`ICHAIN`](dimer/ICHAIN.md) | 3 | 2 |
| [`IBRION`](dimer/IBRION.md) | 3 | 3 |
| [`POTIM`](dimer/POTIM.md) | 3 | 0 |

## Lanczos（有使用的 7 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`ICHAIN`](lanczos/ICHAIN.md) | 3 | 3 |
| [`IBRION`](lanczos/IBRION.md) | 3 | 3 |
| [`POTIM`](lanczos/POTIM.md) | 3 | 0 |
| [`EDIFF`](lanczos/EDIFF.md) | 3 | 1E-8 |
| [`SLTOL`](lanczos/SLTOL.md) | 1 | 0.01 |
| [`SdR`](lanczos/SdR.md) | 1 | 0.001 |
| [`SNL`](lanczos/SNL.md) | 1 | 20 |

## Optimizers（有使用的 5 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`IBRION`](optimizers/IBRION.md) | 3 | 3 |
| [`POTIM`](optimizers/POTIM.md) | 3 | 0 |
| [`NSW`](optimizers/NSW.md) | 3 | 100 |
| [`EDIFFG`](optimizers/EDIFFG.md) | 3 | -0.01 |
| [`IOPT`](optimizers/IOPT.md) | 2 | 3 |

## Dynamical Matrix（有使用的 6 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`ICHAIN`](dymmat/ICHAIN.md) | 3 | 1 |
| [`IBRION`](dymmat/IBRION.md) | 3 | 3 |
| [`POTIM`](dymmat/POTIM.md) | 3 | 0 |
| [`EDIFF`](dymmat/EDIFF.md) | 3 | 1E-8 |
| [`EDIFFG`](dymmat/EDIFFG.md) | 3 | -1E-8 |
| [`NSW`](dymmat/NSW.md) | 3 | DOF+1 |

---

由 `fetch_tool_params.py` 自动生成。
