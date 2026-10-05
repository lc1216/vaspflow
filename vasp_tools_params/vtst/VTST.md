# VTST 参数总表

共 **42** 个参数（60 条参数条目，按官方层级分组；其中 9 个参数被多个层级共用，会在各自层级下各出现一次。）

详细说明见各子目录。

## neb

### NEB（8 个参数）

Nudged Elastic Band / CI-NEB：最小能量路径与鞍点搜索

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](neb/ICHAIN.md) | 0 | int | 3 | Indicates which method to run. NEB (ICHAIN=0) is the default |
| [`IMAGES`](neb/IMAGES.md) ⚠️VASP | none | int | 1 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of NEB images between the fixed endpoints |
| [`SPRING`](neb/SPRING.md) ⚠️VASP | -5.0 | float | 1 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） The spring constant, in eV/Ang^2 between the images; negative value turns on nudging |
| [`LCLIMB`](neb/LCLIMB.md) | .TRUE. | boolean | 1 | Flag to turn on the climbing image algorithm |
| [`LTANGENTOLD`](neb/LTANGENTOLD.md) | .FALSE. | boolean | — | Flag to turn on the old central difference tangent |
| [`LDNEB`](neb/LDNEB.md) | .FALSE. | boolean | — | Flag to turn on modified double nudging |
| [`LNEBCELL`](neb/LNEBCELL.md) | .FALSE. | boolean | — | Flag to turn on SS-NEB. Used with ISIF=3 and IOPT=3. |
| [`JACOBIAN`](neb/JACOBIAN.md) | (Ω/N)^{1/3}N^{1/2} | real | — | Controls weight of lattice to atomic motion. Ω is volume and N is the number of atoms. |

## dimer

### Dimer（3 个参数）

Dimer 方法：只已知一个初态时寻找鞍点

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](dimer/ICHAIN.md) | 2 | — | 3 | Use the dimer method (required for the latest code) |
| [`IBRION`](dimer/IBRION.md) ⚠️VASP | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](dimer/POTIM.md) ⚠️VASP | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |

## lanczos

### Lanczos（7 个参数）

Lanczos 方法：求最低曲率模式并沿其寻找鞍点

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](lanczos/ICHAIN.md) | 3 | — | 3 | Use the Lanczos method |
| [`IBRION`](lanczos/IBRION.md) ⚠️VASP | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](lanczos/POTIM.md) ⚠️VASP | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`EDIFF`](lanczos/EDIFF.md) ⚠️VASP | 1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Strict force criteria to accurately find force differences (curvature) |
| [`SLTOL`](lanczos/SLTOL.md) | 0.01 | — | 1 | Use the Lanczos method |
| [`SdR`](lanczos/SdR.md) | 0.001 | — | 1 | Specify that VASP do MD with a zero time step |
| [`SNL`](lanczos/SNL.md) | 20 | — | 1 | Zero time step so that VASP does not move the ions |

## optimizers

### Optimizers（36 个参数）

VTST 提供的离子/结构优化器（IOPT 系列）

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`IBRION`](optimizers/IBRION.md) ⚠️VASP | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do molecular dynamics (with zero time step) |
| [`POTIM`](optimizers/POTIM.md) ⚠️VASP | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`IOPT`](optimizers/IOPT.md) | 3 | — | 2 | Quick-Min is the most beginner-friendly (default is IOPT=0) |
| [`NSW`](optimizers/NSW.md) ⚠️VASP | 100 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of ionic relaxation steps (see VASP doc on NSW) |
| [`EDIFFG`](optimizers/EDIFFG.md) ⚠️VASP | -0.01 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Must be negative (see VASP doc on EDIFFG |
| [`MAXMOVE`](optimizers/MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`ILBFGSMEM`](optimizers/ILBFGSMEM.md) | 20 | — | — | Number of steps saved when building the inverse Hessian matrix |
| [`LGLOBAL`](optimizers/LGLOBAL.md) | .TRUE. | — | — | Optimize the NEB globally instead of image-by-image |
| [`LAUTOSCALE`](optimizers/LAUTOSCALE.md) | .TRUE. | — | — | Automatically determines INVCURV |
| [`INVCURV`](optimizers/INVCURV.md) | 0.01 | — | — | Initial inverse curvature, used to construct the inverse Hessian matrix |
| [`LLINEOPT`](optimizers/LLINEOPT.md) | .FALSE. | — | — | Use a force based line minimizer for translation |
| [`FDSTEP`](optimizers/FDSTEP.md) | 5E-3 | — | — | Finite difference step size for line optimizer |
| [`MAXMOVE`](optimizers/MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`FDSTEP`](optimizers/FDSTEP.md) | 5E-3 | — | — | Finite difference step size to calculate curvature |
| [`MAXMOVE`](optimizers/MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`TIMESTEP`](optimizers/TIMESTEP.md) | 0.1 | — | — | Dynamical time step |
| [`MAXMOVE`](optimizers/MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`SDALPHA`](optimizers/SDALPHA.md) | 0.01 | — | — | Ratio between force and step size |
| [`MAXMOVE`](optimizers/MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`TIMESTEP`](optimizers/TIMESTEP.md) | 0.1 | — | — | Dynamical time step |
| [`FTIMEMAX`](optimizers/FTIMEMAX.md) | 1.0 | — | — | Maximum dynamical time step allowed |
| [`FTIMEDEC`](optimizers/FTIMEDEC.md) | 0.5 | — | — | Factor to decrease dt |
| [`FTIMEINC`](optimizers/FTIMEINC.md) | 1.1 | — | — | Factor to increase dt |
| [`FALPHA`](optimizers/FALPHA.md) | 0.1 | — | — | Parameter that controls velocity damping |
| [`FNMIN`](optimizers/FNMIN.md) | 5 | — | — | Minimum number of iterations before adjusting alpha and dt |
| [`PYAMFF_MODEL`](optimizers/PYAMFF_MODEL.md) | mlff.pyamff | — | — | Input file name for neural network parameters |
| [`PYAMFF_CONV`](optimizers/PYAMFF_CONV.md) | GRADNORM | — | — | Convergence criteria of neural network training (GRADNORM, RMSE) |
| [`PYAMFF_ETOL`](optimizers/PYAMFF_ETOL.md) | 0.001 | — | — | Energy RMSE tolerance of neural network training |
| [`PYAMFF_FTOL`](optimizers/PYAMFF_FTOL.md) | 0.01 | — | — | Force RMSE tolerance of neural network training |
| [`PYAMFF_TOL`](optimizers/PYAMFF_TOL.md) | 0.001 | — | — | Grandnorm tolerance of neural network training |
| [`PYAMFF_FCOEFF`](optimizers/PYAMFF_FCOEFF.md) | 1.0 | — | — | Parameter that controls contribution of force loss to the training |
| [`PYAMFF_MAXEPOCH`](optimizers/PYAMFF_MAXEPOCH.md) | 2000 | — | — | Maximum number of epochs of neural network training |
| [`PYAMFF_OPT`](optimizers/PYAMFF_OPT.md) | RPROP | — | — | Type of optimizer for neural network training (RPROP, ADAM, LBFGS) |
| [`PYAMFF_SWFTOL`](optimizers/PYAMFF_SWFTOL.md) | 0.05 | — | — | Criteria of switching optimizer type from ML-optimizer to LBFGS |
| [`PYAMFF_MAXMOVE`](optimizers/PYAMFF_MAXMOVE.md) | 0.5 | — | — | Maximum allowed step size in total for translation by ML-optimizer |
| [`PYAMFF_MAXITER`](optimizers/PYAMFF_MAXITER.md) | 30 | — | — | Maximum number of relaxation steps on ML potential energy surface |

## dymmat

### Dynamical Matrix（6 个参数）

有限差分动力学矩阵：振动模式与反应前置因子

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`ICHAIN`](dymmat/ICHAIN.md) | 1 | — | 3 | Use the Dynamical Matrix method |
| [`IBRION`](dymmat/IBRION.md) ⚠️VASP | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do MD with a zero time step |
| [`POTIM`](dymmat/POTIM.md) ⚠️VASP | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`EDIFF`](dymmat/EDIFF.md) ⚠️VASP | 1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Strict force criteria to accurately find force differences (curvature) |
| [`EDIFFG`](dymmat/EDIFFG.md) ⚠️VASP | -1E-8 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Make sure that vasp does not quit if the forces are low |
| [`NSW`](dymmat/NSW.md) ⚠️VASP | DOF+1 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Do a force call at equilibrium and along each degree of freedom |

## 数据来源


---

由 `fetch_tool_params.py` 自动生成。
