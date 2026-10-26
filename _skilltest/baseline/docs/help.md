# CP2KFLOW CLI 指令速查 (v.2026.10)
> 本页只写"怎么执行"；每条指令的作用与产出详见各工作流模块的 docstring

统一主入口：`python cp2kflow.py <指令> [目录名] [KEY=VALUE ...] [--no-submit]`
---
## 💡 全局开关与通用写法
* `--no-submit`         : 追加在任意指令之后；只生成目录、输入与脚本，不提交作业、不启守护
* `help` / `-h` / `--help` : `python cp2kflow.py help`，或直接不带参数执行
* `<指令> [目录名]`     : 目录名省略时使用各模块的默认目录（见下方括注）
* `KEY=VALUE ...`       : 追加任意 CP2K 关键词覆写，路径用 `/` 分段，例如
  `&MOTION/&MD/STEPS=20000`、`GLOBAL/RUN_TYPE=CELL_OPT`、`&FORCE_EVAL/&DFT/&MGRID/CUTOFF=600`
* 母版目录约定：当前执行目录需含 `cp2k.inp`（或 `cp2k.in`）+ `cp2k.xyz`（或 `coord.xyz` / `*.cell`），
  可选的 `BASIS_MOLOPT` / `GTH_POTENTIALS` / `cp2k.slurm` 会被一并继承
---
## 🖥️ SCRIPT 模块
* `ssmp`                 : 母版目录原地生成单节点 OpenMP 作业脚本 (别名 `cpu`)，写 `cp2k.slurm`
* `psmp`                 : 生成 MPI+OpenMP 作业脚本 (别名 `mpi`)
* `gpu`                  : 交互配置 GPU 卡数后生成 GPU 作业脚本
* `script <类型>`        : `python cp2kflow.py script ssmp|psmp|gpu`
---
## ⚙️ OPT / MD 模块
* `geo [目录名]`        : 几何优化，切 `RUN_TYPE=GEO_OPT`；默认输出 `geo_opt/`
* `md [目录名]`         : 分子动力学，切 `RUN_TYPE=MD` 并整段剥离 `&GEO_OPT`；默认输出 `md/`
* `energy [目录名]`     : 单点能，切 `RUN_TYPE=ENERGY` 并整段剥离 `&MOTION`；默认输出 `energy/`
  （别名 `scf` / `sp` / `single_point`）
* `cont [目录名]`       : 在已算完目录内执行；从轨迹末帧切出单帧结构续算；默认输出 `cont/`
  （别名 `restart`）
---
## ❓ 帮助系统
* `help` / `-h` / `--help` : `python cp2kflow.py help`，或直接不带参数执行
