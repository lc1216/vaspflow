# VASPFLOW CLI 指令速查 (v.2026.10)
> 本页只写**在哪执行、需要哪些文件、产出到哪**；每条指令的作用、交互与产出细节见 `docs/commands.md`

统一主入口：`python ~/vasp/vaspflow/vaspflow.py <指令> [参数] [--no-submit]`
---
## 💡 全局开关与通用写法
* `--no-submit`         : 追加在任意指令之后；只生成文件与目录，不提交作业、不启守护
* `help` / `-h` / `--help` : `python vaspflow.py help`，或直接不带参数执行
* `<指令> [目录名]`     : 目录名省略时用各模块的默认目录（见下方括注）
---
## 🧩 MODEL 模块
* `model <分子.mol2> <结构文件>` : 任意目录执行；两个文件写相对或绝对路径即可；产出**当前目录** `POSCAR`
* `model surf`          : 当前目录执行（读 `CONTCAR`，需体相结构）。分步交互：切面 (hkl) → 看一个堆垛周期内各层成分 → 厚度（周期数，可 1.5）→ 面内扩胞 → 暴露层 → **真空层厚度**（总厚度 c 最后汇总表里给出）→ 沿 z 平移；**任何一步输入 `q` 回到上一步**，汇总表里按 `q` 也能回去改。产物写进 `<切面>_<层数>L[_<na>x<nb>]` 子目录（如 `110_4L_2x2`），当前目录不动；`--out=` 可自定义（别名 `model surface` / `model slab`）
* `model [根目录]`       : 根目录下需有 `<体系>/<子目录>/CONTCAR`（子目录名不限，001/001_v2 都行）；产出 `<体系>/<子目录>/<分子名>/POSCAR`（别名 `mk`）
---
## 🖥️ SCRIPT 模块
* `cpu` / `sol` / `vtst` / `w90` : 母版目录（有 `INCAR` + `POSCAR`）原地执行；产出 `vasp_slurm.sh`
* `gpu`                 : 同上，交互配置 GPU 卡数、每卡 OpenMP 线程与 `--mem`（按探测到的节点内存给默认值）
* `script <类型>`       : `python vaspflow.py script cpu|sol|gpu|vtst|w90`
---
## ⚙️ OPT 模块
* `check [目录...]`     : 提交前自检 —— POTCAR/POSCAR 元素顺序、名称/计数个数、MAGMOM 个数、f 元素 LDAUL/LMAXMIX、重复标签（别名 `chk`）
* `static`              : 当前目录执行（需 `POSCAR`，只有 `CONTCAR` 会自动复制）；生成**只做单点能**的 INCAR（`NSW=0`、`IBRION=-1`、`LCHARG/LWAVE=.TRUE.`，注释 `ISIF/EDIFFG/POTIM`）；交互问自旋/色散/ALGO/NELM/EDIFF；`--no-submit` 只生成不提交（别名 `sp` / `single` / `ene`）
* `cell [目录名]`       : 母版目录执行（需 `POSCAR`）；交互选自旋、**色散校正（13 种：关闭/D3-BJ/D3-zero/D2/TS/TS-HI/dDsC/ulg/MBD×2/D4/libMBD/simple-D3）**与收敛参数；`--vdw[=12|d3bj]` / `--novdw` 可跳过；给目录名则隔离到该目录（别名 `i`）
* `geo [目录名]`        : 母版目录执行；给目录名则隔离到该目录
* `surf [目录名]`       : 母版目录执行；**不带目录名就地重写当前目录**，给目录名则隔离输出（别名 `surf_opt`）
* `adsorb [输出目录]`    : 含吸附分子的目录执行（需 `POSCAR`，优先 `CONTCAR`）；自动识别基底/分子，识别错时可输入元素（`O H`）或精确标签（`O17 H1 H2`）手工指定；产出 `<输出目录>/d<距离>/`（别名 `ads`）
* `cont [目录名]`       : 已算完的计算目录执行（需 `WAVECAR`/`CHGCAR`）（别名 `restart`）
* `defect [目录名]`     : 母版目录执行（需 `POSCAR`）；产出 `defect/`（可用目录名改写）
* `sym [目录名]`        : 母版目录执行（需 `POSCAR`）；产出 `./sym/`（可用目录名改写）
---
## 🔥 MD 模块
* `aimd [目录名]`       : 母版目录执行，交互确认系综/时间步长，以及 **ALGO、EDIFF、NELM/NELMIN、ISMEAR/SIGMA、PREC、ADDGRID**（可回车沿用母版）
* `aimd gradient [目录]` : 母版目录执行（别名 `aimd grad`）
* `aimd dp [目录名]`    : 母版目录执行（别名 `aimd nn` / `aimd dp_gen`）
* `arrhenius [目录名]`  : 母版目录执行（别名 `arr`）
* `anneal [目录名]`     : 母版目录执行；给目录名则隔离到该目录
---
## 🔋 VOLT 模块
* `volt [目录名]`       : 母版目录执行；默认分析 `defect/`（别名 `voltage` / `voltage_calc`）
---
## 🧭 NEB 模块
* `neb`                 : 母版目录执行（需初末态结构）
* `neb multi`           : 母版目录执行（别名 `neb chain`）
* `neb1`                : 母版目录执行
* `neb2 [目录名]`       : 母版目录执行
* `neb3`                : `neb2` 生成的目录内原地执行
---
## 📊 CONV 模块
* `status [目录]`        : 容器目录执行；扫描其下**一层**子目录（`-r` 递归）（别名 `conv_status` / `done` / `check`）
* `neb_energy [n]`      : NEB 根目录执行（含 `00`/`01`… 子目录）；`n` 默认 15（别名 `energy`）
* `neb_force [f_tol]`   : NEB 根目录执行（别名 `force`）
* `neb_traj`            : NEB 根目录执行（别名 `traj`）
* `sym_energy [目录名]` : `sym/` 这类母容器执行；产出 `CONTCARs_results.tar.gz`（别名 `symen` / `defect_energy`）
---
## 🧰 TOOL 模块（辅助工具）

通用的小工具，和具体计算类型无关 —— 层级扫描、文件提取打包、报表合并。

* `pack [根目录]`       : 扫出所有"按层级有文件"的目录，两种模式：
    * 模式 1（默认）：**选一层**，再挑这一层里的几个文件打包
    * 模式 2：**选几层**（如 1 和 3），把每层里指定文件名的文件都打进去（包内保留相对路径，不重名）
    参数：`--mode=multi --levels=1,3 --name=CHGCAR,POSCAR --out=名字.tar.gz --list`

## 🔬 ESC 模块

### 电荷密度（chg / cdd）
* `chg [目录]`（执行时选 a/b/c 轴，`--axis=` 可跳过）          : 目录内有 `CHGCAR` + `POSCAR` 就画单份；否则扫描其下子目录，先选层级、再选文件夹类型（`d*/wf` vs `d*/cdd` 等）（`--depth=N` / `--name=wf` / `--list`）（别名 `chgprof` / `chg_plot`）
* `cdd [容器]`         : 与 `cdd batch` 相同（先选任务类型；单个目录也支持，就在该目录执行）；`cdd total` 才是旧的「只建静态计算环境」行为
* `cdd batch [容器]`    : 容器下需有 `<...>/d**/CONTCAR`，自动取最浅层；**先选任务类型**（1=表面模型 / 2=掺杂模型）。表面模型：CONTCAR1=上层干净基底，CONTCAR2=吸附分子（元素计数差）；掺杂模型：从 CONTCAR 选一个元素，CONTCAR2=该元素本身，CONTCAR1=其余原子（`--task=doped --dopant=V`）；在每个 `d**` 内建 `cdd/CONTCAR1`、`cdd/CONTCAR2`（别名 `cdd3` / `cdd_delta` / `cdd_sub`）

### bader（电荷 / 磁性）
* `bader [目录名]`      : 含 `CHGCAR` 的算完目录执行；产出 `bader/`
* `bader batch [文件夹名]` : 容器目录执行（缺省 `defect/`）；扫描其下一层子目录
* `bader_vtst [目录名]` : 含 `CHGCAR` 的算完目录执行；产出 `bader_vtst/`
* `bader_vtst batch`    : 同 `bader batch`
* `chgspin`             : 含 `CHGCAR` 的目录执行；纯本地
* `chgspin batch`       : 同 `bader batch`
* `mag [目录名]`        : 计算目录执行

### dos（态密度）
* `dos [目录名]`        : 计算目录执行；或在母容器目录执行以批量处理其下一层
* `dos batch [目录名]`  : 母容器执行（缺省 `defect/`）；扫描其下一层已收敛子目录
* `dos_90 [目录名]`     : 计算目录执行（别名 `dos90` / `wannier_dos`）

### elf（电子局域函数）
* `elf [目录名]`        : 算完目录执行；产出 `elf/`
* `elf batch`           : 同 `bader batch`

### cohp（投影晶体轨道哈密顿布居）
* `cohp [目录名]`       : 计算目录执行；产出 `cohp/`
* `rsh`                 : 含 LOBSTER 输出的目录执行（别名 `hamiltonian` / `hopping`）

### 能带 / 电荷分析
* `parchg`              : 含 `EIGENVAL` 的目录执行
* `parchg batch`        : 容器为**当前目录**，扫描其下一层
* `f-band [文件夹名]`   : 容器目录执行（别名 `fband` / `forbidden_band`）
* `cfs`                 : 计算目录执行（别名 `10dq`）
* `pbc`                 : 含 `POSCAR`+`DOSCAR` 的目录执行（别名 `pband` / `p_band`）
* `dbc`                 : 含 `POSCAR`+`DOSCAR` 的目录执行（别名 `dband` / `d_band`）
* `bca`                 : 含 `POSCAR`+`DOSCAR` 的目录执行（别名 `band_coupling` / `coupling`）

### 功函数（wf）
* `wf [目录名]`         : 计算目录执行（需 `CONTCAR`/`POSCAR`）；交互选泛函与色散方法（`--gga=PE|PS`、`--vdw[=12|d3bj]`、`--novdw` 可跳过）；产出 `wf/` + `_sol`(PBEsol) + 色散后缀（`_d3bj` / `_novdw` …）（别名 `workfunction`）
* `wf batch [容器]`     : 容器下需有 `<...>/CONTCAR`；交互选泛函与色散方法（整批统一，`--gga=PE|PS`、`--vdw[=…]`、`--novdw` 可跳过）；产出 `<子目录>/wf[_sol][_d3bj|_novdw…]/`
* `wf report [容器]`    : 容器下需有 `<子目录>/wf*`（自动列出 `wf` / `wf_sol` / `wf_novdw` …，`--dir=` 可指定）；产出 `wf_report.csv` / `wf_report.md`；真空有多个平台时交互选 near/far
* `wf plot [目录]`      : 有 `LOCPOT` 就单目录画；否则扫描其下 `*/wf` 与 `*/wf_*`，出现多种目录时交互选一类（`--dir=wf_sol` / `--all` 可跳过），逐个画并打包
---
## 🎵 FREQ 模块
* `freq [目录名]`       : 计算目录执行；交互选固定/放开模式（别名 `frequency`）
---
## ❓ 帮助系统
* `help` / `-h` / `--help` : `python vaspflow.py help`，或直接不带参数执行
