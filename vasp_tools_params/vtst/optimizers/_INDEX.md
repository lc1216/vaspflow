# Optimizers

VTST 提供的离子/结构优化器（IOPT 系列）

来源：https://henkelmangroup.github.io/vtsttools/optimizers.html

共 36 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`IBRION`](IBRION.md) | 3 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Specify that VASP do molecular dynamics (with zero time step) |
| [`POTIM`](POTIM.md) | 0 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Zero time step so that VASP does not move the ions |
| [`IOPT`](IOPT.md) | 3 | — | 2 | Quick-Min is the most beginner-friendly (default is IOPT=0) |
| [`NSW`](NSW.md) | 100 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Number of ionic relaxation steps (see VASP doc on NSW) |
| [`EDIFFG`](EDIFFG.md) | -0.01 | — | 3 | （这是 VASP 标准标签，VTST 的方法也会用到它；详细说明见 vasp_incar_params/tags/） Must be negative (see VASP doc on EDIFFG |
| [`MAXMOVE`](MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`ILBFGSMEM`](ILBFGSMEM.md) | 20 | — | — | Number of steps saved when building the inverse Hessian matrix |
| [`LGLOBAL`](LGLOBAL.md) | .TRUE. | — | — | Optimize the NEB globally instead of image-by-image |
| [`LAUTOSCALE`](LAUTOSCALE.md) | .TRUE. | — | — | Automatically determines INVCURV |
| [`INVCURV`](INVCURV.md) | 0.01 | — | — | Initial inverse curvature, used to construct the inverse Hessian matrix |
| [`LLINEOPT`](LLINEOPT.md) | .FALSE. | — | — | Use a force based line minimizer for translation |
| [`FDSTEP`](FDSTEP.md) | 5E-3 | — | — | Finite difference step size for line optimizer |
| [`MAXMOVE`](MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`FDSTEP`](FDSTEP.md) | 5E-3 | — | — | Finite difference step size to calculate curvature |
| [`MAXMOVE`](MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`TIMESTEP`](TIMESTEP.md) | 0.1 | — | — | Dynamical time step |
| [`MAXMOVE`](MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`SDALPHA`](SDALPHA.md) | 0.01 | — | — | Ratio between force and step size |
| [`MAXMOVE`](MAXMOVE.md) | 0.2 | — | — | Maximum allowed step size for translation |
| [`TIMESTEP`](TIMESTEP.md) | 0.1 | — | — | Dynamical time step |
| [`FTIMEMAX`](FTIMEMAX.md) | 1.0 | — | — | Maximum dynamical time step allowed |
| [`FTIMEDEC`](FTIMEDEC.md) | 0.5 | — | — | Factor to decrease dt |
| [`FTIMEINC`](FTIMEINC.md) | 1.1 | — | — | Factor to increase dt |
| [`FALPHA`](FALPHA.md) | 0.1 | — | — | Parameter that controls velocity damping |
| [`FNMIN`](FNMIN.md) | 5 | — | — | Minimum number of iterations before adjusting alpha and dt |
| [`PYAMFF_MODEL`](PYAMFF_MODEL.md) | mlff.pyamff | — | — | Input file name for neural network parameters |
| [`PYAMFF_CONV`](PYAMFF_CONV.md) | GRADNORM | — | — | Convergence criteria of neural network training (GRADNORM, RMSE) |
| [`PYAMFF_ETOL`](PYAMFF_ETOL.md) | 0.001 | — | — | Energy RMSE tolerance of neural network training |
| [`PYAMFF_FTOL`](PYAMFF_FTOL.md) | 0.01 | — | — | Force RMSE tolerance of neural network training |
| [`PYAMFF_TOL`](PYAMFF_TOL.md) | 0.001 | — | — | Grandnorm tolerance of neural network training |
| [`PYAMFF_FCOEFF`](PYAMFF_FCOEFF.md) | 1.0 | — | — | Parameter that controls contribution of force loss to the training |
| [`PYAMFF_MAXEPOCH`](PYAMFF_MAXEPOCH.md) | 2000 | — | — | Maximum number of epochs of neural network training |
| [`PYAMFF_OPT`](PYAMFF_OPT.md) | RPROP | — | — | Type of optimizer for neural network training (RPROP, ADAM, LBFGS) |
| [`PYAMFF_SWFTOL`](PYAMFF_SWFTOL.md) | 0.05 | — | — | Criteria of switching optimizer type from ML-optimizer to LBFGS |
| [`PYAMFF_MAXMOVE`](PYAMFF_MAXMOVE.md) | 0.5 | — | — | Maximum allowed step size in total for translation by ML-optimizer |
| [`PYAMFF_MAXITER`](PYAMFF_MAXITER.md) | 30 | — | — | Maximum number of relaxation steps on ML potential energy surface |

---

由 `fetch_tool_params.py` 自动生成；上游：[vtst](https://henkelmangroup.github.io/vtsttools/optimizers.html)。
