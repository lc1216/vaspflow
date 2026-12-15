# VASPFLOW CLI 指令速查 (v.2026.10)
> 本页只写怎么调：在哪执行、要哪些文件、产出什么。作用与交互细节见 `docs/commands.md`

统一入口：`python ~/vasp/vaspflow/vaspflow.py <指令> [参数] [--no-submit]`
---
## 💡 全局开关
* `--no-submit`         : 任意指令后可加；只生成文件，不提交作业、不启守护
* `help` / `-h`         : 显示本页
* `<指令> [目录名]`     : 目录名省略时用该模块默认位置
---
## ⚙️ SETUP（外部程序配置，代码在 tools/setup.py）
* `setup`               : 交互式登记外部程序（LOBSTER / bader / chgsum），自动在给定目录里找可执行文件；写入 `~/.vaspflow.json`（别名 `config`）
* `setup --list`        : 看已登记的工具与当前生效路径
* `setup --tool=lobster --path=~/vasp/lobster-6.0.0` : 非交互，单条设置
* `setup --reset`       : 清空配置
---
## ✅ CHECK 模块（自检 / 资源 / 任务）
* `check [目录...]`     : 输入自检 `POTCAR`/`POSCAR`/`INCAR`（别名 `chk` / `checkinp`）
* `check gpu`          : GPU 使用情况（总数/占用/进程；`--json` 机器可读）
* `check cpu`          : CPU 使用情况（物理核心/逻辑线程/占用；`--json`）
* `check slurm`        : 当前 Slurm 任务与各自执行目录（`--all` 看全部用户；`--json`）
---
---
## 🧩 MODEL 模块
* `model <分子.mol2> <结构文件>` : 任意目录；产出当前目录 `POSCAR`
* `model surf`          : 当前目录（需体相 `CONTCAR`）；产出 `<hkl>_<层数>L[_<na>x<nb>]/`；`--out=` 自定义（别名 `model surface` / `model slab`）
* `model [根目录]`       : 需 `<体系>/<子目录>/CONTCAR`；产出 `<体系>/<子目录>/<分子名>/POSCAR`（别名 `mk`）
---
## 🖥️ SCRIPT 模块
* `cpu` / `sol` / `vtst` / `w90` : 母版目录（`INCAR`+`POSCAR`）；产出 `vasp_slurm.sh`
* `gpu`                 : 同上（交互问卡数、线程、`--mem`）
* `script <类型>`       : 等价写法 `script cpu|sol|gpu|vtst|w90`
---
## ⚙️ OPT 模块
* `cell [目录名]`       : 母版目录（需 `POSCAR`）；`ISIF=3` 变胞弛豫；给目录名则输出到该目录（别名 `i`）
* `geo [目录名]`        : 母版目录；给目录名则输出到该目录
* `surf [目录名]`       : 母版目录；不给目录名就就地覆写（别名 `surf_opt`）
* `adsorb [输出目录]`    : 含吸附分子的目录（优先 `CONTCAR`）；产出 `<输出目录>/d<距离>/`（别名 `ads`）
* `cont [目录名]`       : 已算完的目录（需 `WAVECAR`/`CHGCAR`）（别名 `restart`）
* `defect [目录名]`     : 母版目录；产出 `defect/`（别名改目录名）
* `sym [目录名]`        : 母版目录；产出 `sym/`
---
## 🔥 MD 模块
* `aimd [目录名]`       : 母版目录；产出 `aimd/`（含 `TEMPERATURE`、轨迹）
* `aimd gradient [目录]` : 母版目录（别名 `aimd grad`）
* `aimd dp [目录名]`    : 母版目录（别名 `aimd nn` / `aimd dp_gen`）
* `arrhenius [目录名]`  : 母版目录（别名 `arr`）
* `anneal [目录名]`     : 母版目录；给目录名则隔离输出
---
## 🔋 VOLT 模块
* `volt [目录名]`       : 母版目录；默认分析 `defect/`（别名 `voltage` / `voltage_calc`）
---
## 🧭 NEB 模块
* `neb`                 : 母版目录（需初末态）
* `neb multi`           : 母版目录（别名 `neb chain`）；`--images=N` 指定中间像数（默认 5，可从已有 path/INCAR 读取）
* `neb1`                : 母版目录
* `neb2 [目录名]`       : 母版目录
* `neb3`                : `neb2` 生成的目录内
---
## 📊 CONV 模块
* `status [目录]`        : 容器目录；扫其下一层（`-r` 递归）（别名 `conv_status` / `done`）
* `neb_energy [n]`      : NEB 根目录（别名 `energy`）
* `neb_force [f_tol]`   : NEB 根目录（别名 `force`）
* `neb_traj`            : NEB 根目录（别名 `traj`）
* `sym_energy [目录名]` : `sym/` 母容器；产出 `CONTCARs_results.tar.gz`（别名 `symen` / `defect_energy`）
---
## 🧰 TOOL 模块（辅助工具）
* `pack [文件夹...]`       : 层级扫描与打包；`--mode=single|multi`、`--depth=`、`--levels=`、`--name=`、`--out=`、`--no-compress`、`--list`
---
## 🔬 ESC 模块
> 电荷密度（chg / cdd）
* `chg [目录]`          : 含 `CHGCAR`+`POSCAR`；产出 `chg_profile.csv`/`.png`（`--axis=a|b|c`、`--depth=`、`--name=`、`--list`）（别名 `chgprof` / `chg_plot`）
* `cdd [容器]`          : 同 `cdd batch`；单目录也可直接在该目录执行
* `cdd batch [容器]`    : 需 `<...>/d*/CONTCAR`；产出 `cdd/CONTCAR1`、`cdd/CONTCAR2`（`--task=`、`--dopant=`、`--diff`）（别名 `cdd3` / `cdd_delta` / `cdd_sub`）
> bader / 磁性
* `bader [目录名]`      : 含 `CHGCAR`；产出 `bader/`
* `bader batch [文件夹名]` : 容器目录；扫其下一层
* `bader_vtst [目录名]` : 含 `CHGCAR`；产出 `bader_vtst/`
* `bader_vtst batch`    : 同 `bader batch`
* `chgspin`             : 含 `CHGCAR`；纯本地
* `chgspin batch`       : 同 `bader batch`
* `mag [目录名]`        : 计算目录
> dos / elf
* `dos [目录名]`        : 计算目录，或母容器批量
* `dos batch [目录名]`  : 母容器（缺省 `defect/`）
* `dos_90 [目录名]`     : 计算目录（别名 `dos90` / `wannier_dos`）
* `elf [目录名]`        : 算完目录；产出 `elf/`
* `elf batch`           : 同 `bader batch`
> COHP（LOBSTER，代码在 esc/cohp/）
* `cohp [目录名]`       : 计算目录；产出 `cohp/`（lobsterin + VASP/LOBSTER 级联提交）
* `cohp report [目录]` : LOBSTER 跑完的目录执行；产出 `cohp_curves.csv` / `coop_curves.csv` / `cobi_curves.csv` / `cohp_pairs.csv` / `cohp_report.md`，以及 `cohp_curves.png` / `coop_curves.png` / `cobi_curves.png` / `cohp_panels.png`（pCOHP 分面图）/ `cohp_integrals.png` / `coop_integrals.png` / `cobi_integrals.png`（三种积分的点线图）；`--panels=N`／`--top=N`／`--sort=value`／`--plot-only`／`--replot`／`--no-plot`
* `cohp compare [A] [B]` : 两个 cohp 目录对比：读各自 CONTCAR 做原子一一对应（掺杂元素跳过），在**当前目录**产出 `cohp_compare.csv`（对应键相邻列 + Δ）/ `cohp_compare.png`（两条点线图叠加）/ `cohp_compare.md`，有 COOP/COBI 数据时同样产出（别名 `cohp cmp` / `cohp diff`）
* `rsh`                 : 含 LOBSTER 输出（别名 `hamiltonian` / `hopping`）
> 能带 / 电荷分析
* `parchg`              : 含 `EIGENVAL`
* `parchg batch`        : 当前目录为容器，扫其下一层
* `f-band [文件夹名]`   : 容器目录（别名 `fband` / `forbidden_band`）
* `cfs`                 : 计算目录（别名 `10dq`）
* `pbc`                 : 含 `POSCAR`+`DOSCAR`（别名 `pband` / `p_band`）
* `dbc`                 : 含 `POSCAR`+`DOSCAR`（别名 `dband` / `d_band`）
* `bca`                 : 含 `POSCAR`+`DOSCAR`（别名 `band_coupling`）
> 功函数（wf）
* `wf [目录名]`         : 需 `CONTCAR`/`POSCAR`；产出 `wf[_sol][_色散后缀]/`（`--gga=PE|PS`、`--vdw=`、`--novdw`）（别名 `workfunction`）
* `wf batch [容器]`     : 需 `<...>/CONTCAR`；产出 `<子目录>/wf*/`
* `wf report [容器]`    : 需 `<子目录>/wf*`；产出 `wf_report.csv` / `.md`（`--dir=`）
* `wf plot [目录]`      : 有 `LOCPOT` 单目录画，否则扫其下 `*/wf*`；产出 `wf_potential.png`/`.csv`（`--dir=` / `--all`）
---
## 🎵 FREQ 模块
* `freq [目录名]`       : 计算目录（别名 `frequency`）
---
## ❓ 帮助
* `version` / `--version` : 打印版本号；细节见 `docs/commands.md`
