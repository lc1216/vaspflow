# VASPFLOW CLI 指令速查 (v.2026.10)
> 本页只写怎么调：在哪执行、要哪些文件、产出什么。作用与交互细节见 `docs/commands.md`

统一入口：`python vaspflow.py <cmd> [args] [--no-submit]`
---
## 💡 全局开关
* `--no-submit`         : 任意指令后可加；只生成文件，不提交作业、不启需等待作业的守护（纯本地批处理同步执行）
* `help` / `-h`         : 显示本页
* `<cmd> [dir]`     : 文件夹参数按命令解释（工作流输出子目录 / batch 批量容器 / 分析扫描根）；省略时用该模块默认位置
---
## ⚙️ SETUP（外部程序配置，代码在 tools/setup.py）
* `setup`               : 交互式登记外部程序（LOBSTER / bader / chgsum），自动在给定目录里找可执行文件；写入 `~/.vaspflow.json`（别名 `config`）
* `setup --list`        : 看已登记的工具与当前生效路径
* `setup --tool=lobster --path=<dir>` : 非交互，单条设置
* `setup --reset`       : 清空配置
---
## ✅ CHECK 模块（自检 / 资源 / 任务）
* `check [dir...]`     : 输入自检 `POTCAR`/`POSCAR`/`INCAR`（别名 `chk` / `checkinp`）
* `check gpu`          : GPU 使用情况（总数/占用/进程；`--json` 机器可读）
* `check cpu`          : CPU 使用情况（物理核心/逻辑线程/占用；`--json`）
* `check slurm`        : 当前 Slurm 任务与各自执行目录（`--all` 看全部用户；`--json`）
---
---
## 🧩 MODEL 模块
* `model <mol.mol2> <structure>` : 任意目录；产出当前目录 `POSCAR`
* `model surf`          : 当前目录（需体相 `CONTCAR`）；产出 `<hkl>_<layers>L[_<na>x<nb>]/`；`--out=` 自定义（别名 `model surface` / `model slab`）
* `model [root]`       : 需 `<system>/<subdir>/CONTCAR`；产出 `<system>/<subdir>/<molecule>/POSCAR`（别名 `mk`）
---
## 🖥️ SCRIPT 模块
* `cpu` / `sol` / `vtst` / `w90` : 母版目录（`INCAR`+`POSCAR`）；产出 `vasp_slurm.sh`
* `gpu`                 : 同上（交互问卡数、线程、`--mem`）
* `script <type>`       : 等价写法 `script cpu|sol|gpu|vtst|w90`
---
## ⚙️ OPT 模块
* `cell [dir]`       : 母版目录（需 `POSCAR`）；`ISIF=3` 变胞弛豫；给目录名则输出到该目录（别名 `i`）
* `geo [dir]`        : 母版目录；给目录名则输出到该目录
* `surf [dir]`       : 母版目录；不给目录名就就地覆写（别名 `surf_opt`）
* `adsorb [outdir]`    : 含吸附分子的目录（优先 `CONTCAR`）；产出 `<outdir>/d<dist>/`（别名 `ads`）
* `cont [dir]`       : 已算完的目录（需 `WAVECAR`/`CHGCAR`）（别名 `restart`）
* `defect [dir]`     : 母版目录；产出 `defect/`（别名改目录名）
* `sym [dir]`        : 母版目录；产出 `<dir>/`（含 `SYM_REPORT.txt`；已有目录先检查计算与报告）
---
## 🔥 MD 模块
* `aimd [dir]`       : 母版目录；产出 `aimd/`（含 `TEMPERATURE`、轨迹）
* `aimd gradient [dir]` : 母版目录（别名 `aimd grad`）
* `aimd dp [dir]`    : 母版目录（别名 `aimd nn` / `aimd dp_gen`）
* `arrhenius [dir]`  : 母版目录（别名 `arr`）
* `anneal [dir]`     : 母版目录；给目录名则隔离输出
---
## 🔋 VOLT 模块
* `volt [dir]`       : 母版目录；默认分析 `defect/`（别名 `voltage` / `voltage_calc`）
---
## 🧭 NEB 模块
* `neb`                 : 母版目录（需初末态）
* `neb multi`           : 母版目录（别名 `neb chain`）；`--images=N` 指定中间像数（默认 5，可从已有 path/INCAR 读取）
* `neb1`                : 母版目录
* `neb2 [dir]`       : 母版目录
* `neb3`                : `neb2` 生成的目录内
---
## 📊 CONV 模块
* `status [dir]`        : 容器目录；扫其下一层（`-r` 递归）（别名 `conv_status` / `done`）
* `neb_energy [n]`      : NEB 根目录（别名 `energy`）
* `neb_force [f_tol]`   : NEB 根目录（别名 `force`）
* `neb_traj`            : NEB 根目录（别名 `traj`）
* `sym_energy [dir]` : `sym/` 母容器；产出 `CONTCARs_results.tar.gz`（别名 `symen` / `defect_energy`）
---
## 🧰 TOOL 模块（辅助工具）
* `pack [dir...]`       : 层级扫描与打包；`--mode=single|multi`、`--depth=`、`--levels=`、`--name=`、`--out=`、`--no-compress`、`--list`
---
## 🔬 ESC 模块
> 电荷密度（chg / cdd）
* `chg [dir]`          : 含 `CHGCAR`+`POSCAR`；产出 `chg_profile.csv`/`.png`（`--axis=a|b|c`、`--depth=`、`--name=`、`--list`）（别名 `chgprof` / `chg_plot`）
* `cdd [dir]`          : 同 `cdd batch`；单目录也可直接在该目录执行
* `cdd batch [dir]`    : 需 `<...>/d*/CONTCAR`；产出 `cdd/CONTCAR1`、`cdd/CONTCAR2`（`--task=`、`--dopant=`、`--diff`）（别名 `cdd3` / `cdd_delta` / `cdd_sub`）
> bader / 磁性
* `bader [dir]`      : 含 `CHGCAR`；产出 `bader/`
* `bader batch [dir]` : 容器目录；扫其下一层
* `bader_vtst [dir]` : 含 `CHGCAR`；产出 `bader_vtst/`
* `bader_vtst batch`    : 同 `bader batch`
* `chgspin`             : 含 `CHGCAR`；纯本地
* `chgspin batch`       : 同 `bader batch`
* `mag [dir]`        : 计算目录
> dos / elf
* `dos [dir]`        : 计算目录，或母容器批量
* `dos batch [dir]`  : 母容器（缺省 `defect/`）
* `dos_90 [dir]`     : 计算目录（别名 `dos90` / `wannier_dos`）
* `elf [dir]`        : 算完目录；产出 `elf/`
* `elf batch`           : 同 `bader batch`
> COHP（LOBSTER，代码在 esc/cohp/）
* `cohp [dir]`        : 计算目录；产出 `cohp/`（lobsterin + VASP/LOBSTER 级联提交）
* `cohp report [dir]`   : LOBSTER 跑完的目录；产出 `cohp_*.csv`/`.png` 与 `*_report.md`（选项见 docs/commands.md）
* `cohp compare [A] [B]` : 对比两个 cohp 目录（别名 `cohp cmp` / `cohp diff`）；产出 `cohp_compare.csv`/`.png`/`.md`
* `rsh`                 : 含 LOBSTER 输出（别名 `hamiltonian` / `hopping`）
> 能带 / 电荷分析
* `parchg`              : 含 `EIGENVAL`
* `parchg batch`        : 当前目录为容器，扫其下一层
* `f-band [dir]`   : 容器目录（别名 `fband` / `forbidden_band`）
* `cfs`                 : 计算目录（别名 `10dq`）
* `pbc`                 : 含 `POSCAR`+`DOSCAR`（别名 `pband` / `p_band`）
* `dbc`                 : 含 `POSCAR`+`DOSCAR`（别名 `dband` / `d_band`）
* `bca`                 : 含 `POSCAR`+`DOSCAR`（别名 `band_coupling`）
> 功函数（wf）
* `wf [dir]`         : 需 `CONTCAR`/`POSCAR`；产出 `wf[_sol][_disp]/`（`--gga=PE|PS`、`--vdw=`、`--novdw`）（别名 `workfunction`）
* `wf batch [dir]`     : 需 `<...>/CONTCAR`；产出 `<subdir>/wf*/`
* `wf report [dir]`    : 需 `<subdir>/wf*`；产出 `wf_report.csv` / `.md`（`--dir=`）
* `wf plot [dir]`      : 有 `LOCPOT` 单目录画，否则扫其下 `*/wf*`；产出 `wf_potential.png`/`.csv`（`--dir=` / `--all`）
---
## 🎵 FREQ 模块
* `freq [dir]`       : 计算目录（别名 `frequency`）
---
## ❓ 帮助
* `version` / `--version` : 打印版本号；细节见 `docs/commands.md`
