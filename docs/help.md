# VASPFLOW CLI 指令速查 (v.2026.10)
> 本页只写"怎么执行"；每条指令的作用、交互与产出，详见 docs/commands.md

统一主入口：`python ~/vasp/vaspflow/vaspflow.py <指令> [参数] [--no-submit]`
---
## 💡 全局开关与通用写法
* `--no-submit`         : 追加在任意指令之后；只生成文件与目录，不提交作业、不启守护
* `help` / `-h` / `--help` : `python vaspflow.py help`，或直接不带参数执行
* `<指令> [目录名]`     : 目录名省略时使用各模块的默认目录（见下方括注）
---
## 🧩 MODEL 模块
* `model <分子.mol2> <结构文件>` : 单个构建——在当前目录生成 `POSCAR`（已存在则备份为 `POSCAR.before_model`）
* `model [根目录]`       : 批量构建表面吸附模型。扫描 `<体系>/001/CONTCAR`（已优化的干净基底），把指定 `.mol2` 分子摆到基底中心原子正上方；`--mol=` 指定分子、`--ref=` 指定贴面原子、`--dist=` 指定距离、`--no-write` 只预览。**只产出 POSCAR**（+MODEL_INFO.txt），不生成 INCAR/KPOINTS/POTCAR/脚本（别名 `mk`）
## 🖥️ SCRIPT 模块
* `cpu`                 : 母版目录原地执行，无参数
* `sol`                 : 母版目录原地执行，无参数
* `gpu`                 : 母版目录原地执行，交互配置 GPU 卡数与 OpenMP
* `vtst`                : 母版目录原地执行，无参数
* `w90`                 : 母版目录原地执行，无参数
* `script <类型>`       : `python vaspflow.py script cpu|sol|gpu|vtst|w90`
---
## ⚙️ OPT 模块
* `cell [目录名]`       : 母版目录执行；给目录名则隔离到该目录（别名 `i`）
* `geo [目录名]`        : 母版目录执行；给目录名则隔离到该目录
* `surf [目录名]`       : 母版目录执行；**不带目录名则原位生成**，给目录名则隔离输出（别名 `surf_opt`）
* `adsorb [输出目录]`    : 在含吸附分子的目录执行；固定基底+可选固定分子/指定原子，按距离序列生成 `d<x>/` 并批量提交（别名 `ads`）
* `cont [目录名]`       : 在已算完的计算目录内执行（别名 `restart`）
* `defect [目录名]`     : 母版目录执行，交互选元素与扣除数；默认收纳 `defect/`
* `sym [目录名]`        : 母版目录执行；默认收纳 `./sym/`，给目录名则改写；造样可选「单点位」或「共掺杂枚举」（可按原子编号自选团、可要求位点由 O 桥接、可批量提交）
---
## 🔥 MD 模块
* `aimd [目录名]`       : 母版目录执行，交互确认系综与时间步长
* `aimd gradient [目录]` : `python vaspflow.py aimd gradient [目录名]`，交互给元素/步长/种子（别名 `aimd grad`）
* `aimd dp [目录名]`    : `python vaspflow.py aimd dp [目录名]`（别名 `aimd nn` / `aimd dp_gen`）
* `arrhenius [目录名]`  : 母版目录执行，交互给温区与步长（别名 `arr`）
* `anneal [目录名]`     : 母版目录执行；给目录名则隔离到该目录
---
## 🔋 VOLT 模块
* `volt [目录名]`       : 母版目录执行；默认分析 `defect/`（别名 `voltage` / `voltage_calc`）
---
## 🧭 NEB 模块
* `neb`                 : 母版目录执行，交互自选 Linear / IDPP 插值
* `neb multi`           : `python vaspflow.py neb multi`，交互指定位点顺序（别名 `neb chain`）
* `neb1`                : 母版目录执行，交互指定迁移原子与空位
* `neb2 [目录名]`       : 母版目录执行，可给目录名
* `neb3`                : 母版目录原地执行
---
## 📊 CONV 模块
* `status [目录]`        : 容器目录执行；检查一系列文件夹是否算完（`reached required accuracy` 为标志），给出五档状态/能量/离子步与完成率（别名 `conv_status` / `done` / `check`；支持 `-r` / `--pending` / `--csv` / `--stale=N`）
* `neb_energy [n]`      : 在 NEB 根目录执行；`n` 为滑动采样步长，默认 15（别名 `energy`）
* `neb_force [f_tol]`   : 在 NEB 根目录执行；可选给出力收敛阈值（别名 `force`）
* `neb_traj`            : 在 NEB 根目录执行，无参数（别名 `traj`）
* `sym_energy [目录名]` : 在 `sym/` 这类母容器执行，汇总各掺杂/缺陷子目录自由能、指出能量最低构型；CONTCAR 与报告一起打包成 `CONTCARs_results.tar.gz`（别名 `symen` / `defect_energy`）
---
## 🧪 CHARGE 模块（电荷密度）
* `chg [目录]`          : 从 CHGCAR 提取沿真空轴的平面平均电荷密度曲线；有 CHGCAR 就单份，含一系列子目录则先选层级再逐个画 + 叠加数据 + 打包（别名 `chgprof` / `chg_plot`）
* `cdd [目录名]`        : 单目录装配差分电荷密度计算环境（静态单点，输出 CHGCAR）
* `cdd batch [容器]`    : 三分量差分（整体 − 基底 − 分子），自动选层批量建目录/提交/自动差分（别名 `cdd3` / `cdd_delta` / `cdd_sub`）

## 🔬 ESC 模块
* `bader [目录名]`      : 在带 `CHGCAR` 的算完目录执行；默认子目录 `bader/`
* `bader batch`         : 在 `defect/` 内、其同级（自动进入 `defect/`）、或 `bader batch <文件夹名> [--label=列名] [--force]`；已算完的子目录自动跳过、不重算
* `bader_vtst [目录名]` : 在带 `CHGCAR` 的算完目录执行；默认子目录 `bader_vtst/`
* `bader_vtst batch`    : 同 `bader batch`（已算完的不再提交作业）
* `elf [目录名]`        : 在算完目录执行；默认子目录 `elf/`
* `elf batch`           : 同 `bader batch`（已算完的不再提交作业）
* `dos [目录名]`        : 单目录执行；或在母容器目录执行以批量处理其下各子目录
* `dos batch [目录名]`  : 批量分析容器（目录名缺省 defect）下各已收敛子目录；已算完且有 PDOS 的自动跳过（`--force` 重算）
* `dos_90 [目录名]`     : 计算目录执行，交互配置能窗与轨道（别名 `dos90` / `wannier_dos`）
* `cohp [目录名]`       : 计算目录执行；默认子目录 `cohp/`
* `wf [目录名]`         : 计算目录执行；默认输出 `wf/`（别名 `workfunction`）
* `wf batch [容器]`     : 容器目录执行；为每个子目录装配 `wf/`（CONTCAR→POSCAR + 继承 INCAR/KPOINTS/POTCAR/脚本 + LVHAR/LVTOT/NSW=0/IBRION=-1 + 偶极修正）并批量提交（`--no-submit` / `--force`）
* `wf pack [根目录]`    : 在体系根目录（如 `CIF`）逐层扫描，先列出所有"可打包的层级"（depth 1..5，如 分子层 / d*层 / wf层），选一层后列出该层所有目录都有的文件，选一个/多个打包到根目录；`--depth=N` 直接指定层级、`--name=X` 直接指定文件、`--list` 只列出全部层级与共同文件；打包 csv 报表时可选择合并出 `wf_E_fermi.csv` / `wf_E_vac.csv` / `wf_work_function.csv` 三张总表（同时打进压缩包根目录）
* `wf plot [目录]`      : **有 LOCPOT 就单目录画**；在含一系列 `*/wf` 的目录执行则**逐个 wf 画**，并额外生成**叠加数据** `wf_potential_merged_raw.csv`（未扣费米能级）与 `wf_potential_merged_shifted.csv`（已扣）+ 叠加图 `wf_potential_merged.png`，再把所有结果打包成 `wf_potential_all.tar.gz` 放在执行目录（各 wf 内结果保留、重复执行覆盖）。输出 `wf_potential.csv` / `.png`（`--both` 同时画绝对势与减 E_F 后的势；`--shift=none` 只画绝对势；`--out=` `--dpi=`）
* `wf report [容器]`    : 汇总各子目录 `wf/` 的功函数（`LOCPOT` 平面平均真空能级 − `OUTCAR` 的 E-fermi），在容器目录生成 `wf_report.csv` / `wf_report.md`
* `cdd batch [容器]`         : 三分量电荷密度差分。按层级选 `d**`，在每个里建 `cdd/CONTCAR1`（干净基底，取自上层母版 CONTCAR）与 `cdd/CONTCAR2`（只含分子，同晶胞），各写 POSCAR/INCAR/KPOINTS/POTCAR/脚本并**批量提交单点**（层级自动取最浅层）；提交后可选择**启动后台监视**，每份的两张 CHGCAR 一算完就自动做差分；也可手动 `--diff --wait` 轮询。做 `整体 − 基底 − 分子` 得到 `cdd/CHGCAR`。`--depth=N`、`--list`、`--no-submit`（别名 `cdd_delta` / `cdd_sub`）
* `chg [目录]`          : 从 CHGCAR 提取沿真空轴的**平面平均电荷密度**曲线（横轴密度 e/Å³、纵轴 z）；有 CHGCAR 就画单份；含一系列子目录时**先列出可选的层级**（depth 1/2/…，如 `d*/` 与 `d*/wf/`），选一层后逐个画 + 生成叠加数据 `chg_profile_merged.csv` + 打包 `chg_profile_all.tar.gz`；`--depth=N` 跳过选择、`--list` 只看层级、`--integrate` 换成每层积分电荷（e/Å）（别名 `chgprof` / `chg_plot`）
* `chgspin`             : 在带 `CHGCAR` 的目录执行，无参数、纯本地
* `chgspin batch`       : 同 `bader batch`（已算完的不再重算）
* `mag [目录名]`        : 计算目录执行
* `parchg`              : 在含 `EIGENVAL` 的目录执行，交互选通道与 vbm/cbm
* `parchg batch`        : `python vaspflow.py parchg batch`，容器为当前目录
* `f-band [文件夹名]`   : `python vaspflow.py f-band [文件夹名]`（别名 `fband` / `forbidden_band`）
* `cdd [文件夹名]`      : `python vaspflow.py cdd [文件夹名]`
* `cfs`                 : 计算目录执行，交互接受或指定 `n_d,HS/LS`（别名 `10dq`）
* `pbc`                 : 在带 `POSCAR`+`DOSCAR` 的目录执行，交互选目标（别名 `pband` / `p_band`）
* `dbc`                 : 在带 `POSCAR`+`DOSCAR` 的目录执行，交互输入过渡金属（别名 `dband` / `d_band`）
* `rsh`                 : 在带 LOBSTER 输出的目录执行，交互给配对与 `R_cut`（别名 `hamiltonian` / `hopping`）
* `bca`                 : 在带 `POSCAR`+`DOSCAR` 的目录执行，交互输入 TM 与配体（别名 `band_coupling` / `coupling`）
---
## 🎵 FREQ 模块
* `freq [目录名]`       : 计算目录执行，交互选择固定/放开模式（别名 `frequency`）
---
## ❓ 帮助系统
* `help` / `-h` / `--help` : `python vaspflow.py help`，或直接不带参数执行
