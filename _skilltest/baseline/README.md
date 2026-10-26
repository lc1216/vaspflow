# CP2KFLOW

CP2K 计算流水线 CLI，架构与同工作区的 `vaspflow-ui` 同构（四层：基础设施 → 调度 → 入口 → 领域）。

```
python cp2kflow.py help
python cp2kflow.py geo    [目录名] [KEY=VALUE ...] [--no-submit]
python cp2kflow.py md     work/md_330k "&MOTION/&MD/TEMPERATURE=330"
python cp2kflow.py energy --no-submit
python cp2kflow.py cont
python cp2kflow.py ssmp|psmp|gpu
```

## 分层

| 层 | 文件 | 职责 | 硬约束 |
| --- | --- | --- | --- |
| L0 基础设施 | `core.py` | 结构解析（xyz/cell）、CP2K 输入改写、`cp2k.out` 反演 | **全仓唯一**允许改写输入文件的地方 |
| L1 调度 | `ui.py` | `TaskSubmitter`（提交/级联/批量/守护）+ `job_is_running` | **全仓唯一**允许碰 `sbatch` 的地方；不含 CP2K 输入/物理知识 |
| L1 脚本 | `slurm_gen.py` | 探测集群 + 渲染 `ssmp/psmp/gpu` 模板 | **全仓唯一**写作业脚本的地方；二进制路径集中在 `CONFIG` |
| L2 入口 | `cp2kflow.py` | 扁平 if/elif 路由 + 全局 `--no-submit` | 子模块入口统一 `run_<name>_workflow(args)` |
| L2 帮助 | `help.py` + `docs/help.md` | Markdown 渲染成终端彩色帮助 | 命令清单只在 Markdown 里 |
| L3 领域 | `cp2k/` | `common.py` 装配内核 + `geo_opt/md/energy/cont` 四个任务 | 包内不互相 import 兄弟包 |

母版目录约定：执行目录需含 `cp2k.inp`（或 `cp2k.in`）+ `cp2k.xyz`（或 `coord.xyz` / `*.cell`）；
`BASIS_MOLOPT` / `GTH_POTENTIALS` / `cp2k.slurm` 若存在会被继承。

## 离线回归（不需要 Slurm 集群）

```bash
python samples/make_samples.py     # 生成最小样例母版 + 合成 cp2k.out
python samples/run_samples.py      # 35 项断言：编排、幂等、路径寻址、剥离、脚本渲染
```

`--no-submit` 下 `submit_job` 与 `daemonize` 双双短路，因此整条命令链能在无集群机器上跑完，
只产出目录/输入/脚本，零 `sbatch`、零幽灵守护进程。收敛判定 `core.cp2k_job_finished(out)`
只吃一个输出文件，可脱离守护循环单独测试。

## 换机器

只改 `slurm_gen.CONFIG` 一处，或用环境变量覆盖：
`CP2KFLOW_EXE` / `CP2KFLOW_MPI_EXE` / `CP2KFLOW_ENV_SETUP` / `CP2KFLOW_PARTITION` /
`CP2KFLOW_ACCOUNT` / `CP2KFLOW_NTASKS` / `CP2KFLOW_MEM` / `CP2KFLOW_WALLTIME`。
