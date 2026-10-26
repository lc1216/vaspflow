# cp2kflow —— CP2K 分层工作流 CLI

> 用法：`python cp2kflow.py <命令> [参数...]`
> 全局开关 `--no-submit`（可出现在任意位置、大小写不敏感）：只组装目录/输入/作业脚本，
> **不执行 sbatch、不注入守护进程**——无集群环境下的完整离线演练。

## 命令一览

* `geo` / `relax` —— 几何优化（`RUN_TYPE GEO_OPT`）：锁定母版结构 → 建 `geo_opt/` →
  路径寻址改输入（剥离 `&MD` 段）→ 继承/生成 `cp2k.slurm` → 提交 → 守护 → 归集报告
* `cell` / `i` —— 变胞优化（`RUN_TYPE CELL_OPT`）：同上，改写在 `&MOTION &CELL_OPT`
* `md` —— 分子动力学（`RUN_TYPE MD`）：写 `&MOTION &MD`（`ENSEMBLE/TEMPERATURE/STEPS/TIMESTEP`），
  剥离 `&GEO_OPT`/`&CELL_OPT`
* `scf` / `energy` / `sp` —— 单点能（`RUN_TYPE ENERGY`），支持双模式：
  * `scf` —— 当前目录已算完则**归集报告**；当前目录是母容器则扫子目录批量起算
  * `scf batch [容器]` —— 显式批量：已算完的子目录归集；未算完的子目录建 `<name>_scf/` 并批量提交
* `script` / `slurm` —— 探测集群（`scontrol`/`sinfo`/`lscpu`/`nvidia-smi`）并生成 `cp2k.slurm`；
  非交互环境自动取配置默认值
* `help` / `-h` / `--help` —— 显示本帮助

## 常用参数

* `--no-submit` 演练：全流程照跑，零 sbatch、零守护进程
* `--collect` 只做后处理归集（阶段 10–11），不提交、不守护
* `--profile cpu|mpi|gpu` 选资源档案（定义在 `cp2kflow.conf.json`）
* `--type ssmp|psmp|popt|gpu` 指定 CP2K 可执行变体
* `--cpus N`、`--mem 64G`、`--time 24:00:00`、`--node <name>` 覆盖资源
* `--yes` 跳过交互提问

## 配置（唯一来源）

集群相关的**二进制路径 / module load / 分区名**只定义在 `cp2kflow.conf.json` 一处：

* `cluster.root` + `cluster.executables` 决定生成的脚本里的 `CP2K_EXE`
* `cluster.modules` 决定 `module load` 行
* `cluster.profiles` 决定分区 / 核数 / 内存 / 时长
* 换机器：改这一个 JSON，或把 `FLOW_CONFIG` 指向另一份
* 调度器命令本身也可换：`FLOW_SBATCH_CMD` / `FLOW_SQUEUE_CMD` / `FLOW_QUERY_INTERVAL`

## 离线回归

```bash
python samples/make_samples.py     # 造最小样例（含伪 cp2k.out）
python samples/run_samples.py      # 断言解析、改写、编排、归集、护栏
```

## 目录约定

* 作业目录：`<母版目录>/<任务名>/`（`geo_opt` / `cell_opt` / `md` / `<name>_scf`）
* 归集目录：`<容器>/<tag>_collected/`，打包成 `<tag>_collected.tar.gz` 后删除——
  **归集目录名与作业目录名刻意不同**，避免清理时把刚算完的原始输出一起删掉
* 提交流水：每次成功提交追加一行到当前工作目录的 `SUBMISSION_LOG.txt`
