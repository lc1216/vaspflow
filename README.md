# vaspflow

面向 VASP 的**一站式 DFT 工作流命令行工具**：建模、提交、监控、后处理全在一个入口里完成。

`python vaspflow.py <命令>` —— 不需要写 Slurm 脚本、不需要记一堆 VASP 参数，也不用为每个小任务重写 Python 片段。

```bash
python vaspflow.py cpu          # 生成 CPU 版 vasp_slurm.sh
python vaspflow.py opt          # 结构优化（自动 INCAR/MAGMOM/U）
python vaspflow.py esc          # 电子结构：DOS / 能带 / 功函数 / 电荷差分 …
python vaspflow.py neb multi    # 多段连续迁移 NEB
python vaspflow.py cohp compare # 两个结构的 COHP 对比（LOBSTER）
python vaspflow.py check gpu    # 服务器 GPU 占用一览
```

## 特性

| 模块 | 能力 |
|---|---|
| **提交与脚本** | `cpu` / `gpu` / `vtst` / `w90` 四类模板；自动探测节点 CPU/GPU/内存给出推荐配置；`pack` 层级打包 |
| **结构优化** | `opt` / `sym` / `defect_opt`：固定底层、对称性、缺陷/掺杂位点生成 |
| **电子结构 (esc)** | DOS、能带、功函数、电荷密度差分（`cdd`，支持表面/掺杂/**分子识别**）、Bader、COHP（LOBSTER）、禁带、BCA 等 |
| **NEB** | `neb` 单段自动流程（IS/FS 收敛门禁）、`neb multi` 多段连续迁移（逐段门禁 + 断点续算） |
| **AIMD** | 分子动力学提交与轨迹分析 |
| **检查** | `check` 输入自检（POTCAR/POSCAR/INCAR 一致性）、`check gpu` / `check cpu` / `check slurm` 资源与任务视图 |

设计上所有 `sbatch` 都收口到 `ui.TaskSubmitter`，脚本生成收口到 `slurm_gen.py`，因此：

- **提交前自动预检**：POTCAR 与 POSCAR 元素顺序不一致、MAGMOM 个数与 NIONS 不符、f 元素 LDAUL/LMAXMIX 写错等会被拦下（`VASPFLOW_IGNORE_CHECK=1` 可强制提交）
- **NEB 收敛门禁**：未出现 `reached required accuracy` 的端点不会用于构建过渡态
- **资源校验**：`ntasks × cpus-per-task ≤ 节点核数`，`ntasks` 必须是 `IMAGES` 的整数倍，避免作业一直 `PD (PartitionConfig)`

## 安装

```bash
git clone https://github.com/lc1216/vaspflow.git
cd vaspflow
pip install -r requirements.txt

python vaspflow.py help          # 查看全部命令
```

推荐用 conda 环境（见 `conf/environment.example.yml`）：

```bash
conda env create -f conf/environment.example.yml
conda activate vasp
```

> 不要在 vaspflow 的环境里装 conda 版 mpi/openmpi —— VASP 用的是系统 MPI，混用会让作业里的 `mpirun` 变成另一个实现。

## 机器配置

把 `conf/vaspflow.conf.example.json` 复制到 `~/.config/vaspflow/vaspflow.conf.json`（或 `~/.vaspflow.json`）后按本机情况修改：

```json
{
  "vasp_exe": {
    "cpu": "/opt/vasp/6.5.0/bin/vasp_std",
    "gpu": "/opt/vasp/6.5.0-gpu/bin/vasp_std"
  },
  "launcher": "mpirun",
  "account": null,
  "walltime": "72:00:00",
  "prelude": []
}
```

不提供配置文件也能用，此时沿用母版脚本里的路径与设置。

外部工具（LOBSTER / Bader / chgsum）用：

```bash
python vaspflow.py setup
```

## 常用命令

```bash
python vaspflow.py help                  # 一级帮助
python vaspflow.py esc                   # 电子结构子命令
python vaspflow.py neb multi <目录名>     # 多段 NEB，默认输出到 neb_multi/
python vaspflow.py cdd --task=molecule --formula=H2O
python vaspflow.py check slurm --all
python vaspflow.py status <目录>          # 扫目录看是否算完
```

完整命令说明见 [`docs/commands.md`](docs/commands.md)，一级用法见 [`docs/help.md`](docs/help.md)。

## 目录结构

```
vaspflow.py           入口与命令路由
core.py               POSCAR/CONTCAR/INCAR 基础操作
checks/               输入自检（check/checkinp.py）
ui.py                 TaskSubmitter：唯一的 sbatch 入口
slurm_gen.py          唯一的脚本生成器
opt/  esc/  neb/  aimd/  conv/  model/   各计算类型
tools/                pack、setup 等辅助命令
samples/              自检样例（python samples/run_samples.py）
docs/                 help.md、commands.md
```

## 自检

```bash
python -m unittest discover -s tests -v    # 单元测试（25 项）
python samples/make_samples.py             # 生成样例数据
python samples/run_samples.py              # 期望：通过 42 项，失败 0 项
```

CI：`.github/workflows/ci.yml`（推送/PR 时跑编译、单元测试与样例自检）。
版本：`python vaspflow.py version`（当前 0.1.0）。

## 许可

[MIT](LICENSE)
