# -*- coding: utf-8 -*-
"""离线回归 —— 在没有集群、没有 CP2K 二进制、没有 sbatch 的机器上验证编排正确性。

覆盖：

1. ``smart_modify_cp2k`` 的路径寻址 / 幂等 / 非破坏性 / 注释保留 / 带标签节寻址 / 整段剥离
2. ``core`` 的输出反演与完成判定（纯函数，喂一个 cp2k.out 就能判）
3. 全流程 ``--no-submit`` 演练：目录、输入、脚本全部生成，**零 sbatch、零守护进程**
4. 双模式入口（单目录 / 母容器批量）与归集打包后**原始输出存活**
5. 真实提交路径（用 ``samples/fakebin/`` 里的**本地桩**，不是 Slurm）
6. 红牌护栏的静态自检（条条对应 skill 的 Common Mistakes / 验收清单）
7. 路由表 ↔ docs/help.md 一致性与退出码

用法：``python samples/run_samples.py``（先跑 ``make_samples.py``）
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = HERE / "_run"
CASES = HERE / "cases"
FAKEBIN = HERE / "fakebin"
sys.path.insert(0, str(ROOT))

import core_cp2k as core  # noqa: E402
import ui  # noqa: E402

PASSED = []
FAILED = []


def check(label, condition, detail=""):
    if condition:
        PASSED.append(label)
        print(f"  [√] {label}")
    else:
        FAILED.append(label)
        print(f"  [X] {label}   {detail}")
    return bool(condition)


def section(title):
    print(f"\n=== {title} ===")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def run_cli(args, cwd, env=None):
    """跑 CLI 子进程。显式 UTF-8 双端对齐：Windows GBK 会把中文输出解码崩掉。"""
    environment = dict(os.environ)
    environment["PYTHONIOENCODING"] = "utf-8"
    environment.update(env or {})
    return subprocess.run(
        [sys.executable, str(ROOT / "cp2kflow.py"), *args],
        cwd=str(cwd),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env=environment,
    )


def fresh(path):
    if Path(path).exists():
        shutil.rmtree(path)
    Path(path).mkdir(parents=True)
    return Path(path)


# ---------------------------------------------------------------------------
# 1. 输入改写：路径寻址 / 幂等 / 非破坏性
# ---------------------------------------------------------------------------


def test_rewrite():
    section("1. cp2k.inp 改写（按路径寻址、幂等、非破坏性）")
    source_sha = sha(CASES / "water" / "cp2k.inp")
    tmp = fresh(WORK / "rewrite")
    inp = tmp / "cp2k.inp"
    shutil.copy2(CASES / "water" / "cp2k.inp", inp)
    before = read(inp)

    changes = core.smart_modify_cp2k(inp, set_values={("MOTION", "GEO_OPT", "MAX_ITER"): "200"})
    after = read(inp)
    check("点名路径被改 (MOTION/GEO_OPT/MAX_ITER 100 -> 200)", "MAX_ITER 200" in after)
    check("同名键在别的节里不受影响 (&CELL_OPT 下仍是 MAX_ITER 50)",
          bool(re.search(r"&CELL_OPT\s*\n\s*MAX_ITER 50", after)))
    check("无关节不受影响 (&MD/STEPS 10 仍在)", bool(re.search(r"&MD\s*\n\s*ENSEMBLE NVE\s*\n\s*STEPS 10", after)))
    diff_lines = [i for i, (a, b) in enumerate(zip(before.splitlines(), after.splitlines()), 1) if a != b]
    check("可 diff 审查：只改 1 行", len(diff_lines) == 1, f"changed={diff_lines}")
    check("行数不变（非破坏性：不删不重排）", len(before.splitlines()) == len(after.splitlines()))
    check("返回值逐条列出改动", changes["set"] == ["MOTION.GEO_OPT.MAX_ITER: '100' -> '200'"], changes["set"])

    snapshot = sha(inp)
    again = core.smart_modify_cp2k(inp, set_values={("MOTION", "GEO_OPT", "MAX_ITER"): "200"})
    check("幂等：再跑一次字节一致", sha(inp) == snapshot)
    check("幂等：第二次无改动记录", again["set"] == [] and again["created"] == [])

    core.smart_modify_cp2k(inp, set_values={("FORCE_EVAL", "DFT", "SCF", "SCF_GUESS"): "RESTART"})
    line = [l for l in read(inp).splitlines() if "SCF_GUESS" in l][0]
    check("整行替换但保留行尾注释", line.strip().startswith("SCF_GUESS RESTART") and "保留行尾注释" in line, line)

    core.smart_modify_cp2k(inp, set_values={("FORCE_EVAL", "SUBSYS", "KIND:H", "MAGNETIZATION"): "1.0"})
    text = read(inp)
    blocks = {m.group(1): m.group(2) for m in re.finditer(r"&KIND (\w+)\n(.*?)&END KIND", text, re.S)}
    check("带标签节寻址 &KIND H 生效", "MAGNETIZATION 1.0" in blocks.get("H", ""))
    check("带标签节寻址不波及 &KIND O", "MAGNETIZATION 0.0" in blocks.get("O", ""))

    core.smart_modify_cp2k(inp, set_values={("MOTION", "GEO_OPT", "MAX_FORCE"): "4.5E-4"})
    text = read(inp)
    check("缺键自动补建在正确的节内", bool(re.search(r"&GEO_OPT\s*\n(?:.*\n)*?\s*MAX_FORCE 4\.5E-4", text)))
    check("补建后节结构完好 (&END GEO_OPT 仍只有 1 个)", text.count("&END GEO_OPT") == 1)

    core.smart_modify_cp2k(inp, remove_paths=[("MOTION", "MD")])
    text = read(inp)
    check("整段剥离 &MD：&MD / &END MD 双双消失", "&MD" not in text and "&END MD" not in text)
    check("整段剥离 &MD：段内键一并消失 (ENSEMBLE)", "ENSEMBLE" not in text)
    check("整段剥离 &MD：&MOTION 本体完好", "&END MOTION" in text)

    found = core.read_cp2k_inp(CASES / "water" / "cp2k.inp", [("GLOBAL", "RUN_TYPE"), ("MOTION", "GEO_OPT", "MAX_ITER")])
    check("read_cp2k_inp 按路径读回键值", found.get((("GLOBAL", None), ("RUN_TYPE", None)), ("", 0))[0] == "ENERGY", found)

    numerics = core.inherit_numerics(CASES / "water")
    names = sorted(p[-1][0] for p in numerics)
    check("母版数值互锁: CUTOFF/REL_CUTOFF/NGRIDS/EPS_SCF/EPS_DEFAULT 全部继承",
          {"CUTOFF", "REL_CUTOFF", "NGRIDS", "EPS_SCF", "EPS_DEFAULT"} <= set(names), names)
    check("母版文件本体未被改动（非破坏性）", sha(CASES / "water" / "cp2k.inp") == source_sha)


# ---------------------------------------------------------------------------
# 2. 结构解析与完成判定（纯函数）
# ---------------------------------------------------------------------------


def test_parsers():
    section("2. 解析与判定（纯函数，可离线单测）")
    elements, counts, has_tm, total, only_metals = core.parse_xyz(CASES / "water" / "cp2k.xyz")
    check("parse_xyz: 元素顺序/计数/总原子数", elements == ["O", "H"] and counts == {"O": 1, "H": 2} and total == 3)
    check("parse_xyz: 无过渡金属 has_tm=False", has_tm is False and only_metals is False)

    cell = core.parse_cell(CASES / "cell_case" / "cp2k.cell")
    check("parse_cell: 立方晶胞边长与体积", abs(cell["a"] - 12.0) < 1e-9 and abs(cell["volume"] - 1728.0) < 1e-6, cell)
    check("find_coord_source: .cell 回退", core.find_coord_source(CASES / "cell_case")[1] == "cell")
    check("find_coord_source: 优先 cp2k.xyz", core.find_coord_source(CASES / "water")[1] == "xyz")

    geo_out = CASES / "geo_done" / "cp2k.out"
    info = core.read_cp2k_out(geo_out)
    check("read_cp2k_out: 抓到 4 个 ENERGY| 采样点（初猜 1 + 几何 3 步）", len(info["energies"]) == 4, info["energies"])
    check("read_cp2k_out: 末能量 = -17.1562888", abs(info["final_energy"] + 17.1562888) < 1e-9, info["final_energy"])
    check("read_cp2k_out: SCF 收敛步数 = 9", info["scf_steps"] == 9)
    check("read_cp2k_out: 正常收尾标志", info["completed"] and not info["aborted"])
    check("geo_opt_converged(geo_done) = True", core.geo_opt_converged(geo_out) is True)
    check("cell_opt_converged(geo_done) = False（判据不串台）", core.cell_opt_converged(geo_out) is False)

    md_out = CASES / "md_done" / "cp2k.out"
    check("md_completed(expect=12) = True", core.md_completed(md_out, 12) is True)
    check("md_completed(expect=999) = False", core.md_completed(md_out, 999) is False)
    from md.md_common import md_summary

    summary = md_summary(md_out)
    check("md_summary: 温度均值落在 320~340 K", summary["temp_mean"] is not None and 320 <= summary["temp_mean"] <= 340,
          summary["temp_mean"])
    check("md_summary: 势能漂移为负（在下降）", summary["potential_drift"] < 0)

    check("is_calc_finished(geo_done) = True", core.is_calc_finished(CASES / "geo_done") is True)
    check("is_calc_finished(c_pending) = False（磁盘状态判定）",
          core.is_calc_finished(CASES / "done" / "c_pending") is False)
    check("program_ended(不存在的文件) = False", core.program_ended(WORK / "nope.out") is False)
    check("scf_run_converged(a_finished) = True",
          core.scf_run_converged(CASES / "done" / "a_finished" / "cp2k.out") is True)


# ---------------------------------------------------------------------------
# 3. 离线演练：目录/输入/脚本全生成，零提交零守护
# ---------------------------------------------------------------------------


def test_dry_run():
    section("3. --no-submit 演练（零 sbatch、零守护进程）")
    case = WORK / "water_case"
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree(CASES / "water", case)
    master_sha = sha(case / "cp2k.inp")

    r = run_cli(["geo", "--no-submit", "--profile", "cpu"], cwd=case)
    check("geo 演练退出码 0", r.returncode == 0, r.stderr[-400:])
    check("打印 DRY-RUN 横幅", "DRY-RUN" in r.stdout)
    check("跳过提交（无 '已提交'）", "已提交" not in r.stdout and "[~] DRY-RUN 跳过提交" in r.stdout)
    check("跳过守护进程注入", "跳过守护与级联" in r.stdout or "跳过守护进程注入" in r.stdout)

    target = case / "geo_opt"
    check("阶段 3 建目录", target.is_dir())
    check("阶段 4 拷资产 (cp2k.inp/cp2k.xyz/BASIS_MOLOPT)",
          all((target / f).exists() for f in ("cp2k.inp", "cp2k.xyz", "BASIS_MOLOPT")))
    inp = read(target / "cp2k.inp")
    check("阶段 6 RUN_TYPE -> GEO_OPT", bool(re.search(r"&GLOBAL\s*\n\s*PROJECT water\s*\n\s*RUN_TYPE GEO_OPT", inp)))
    check("阶段 6 GEO_OPT.MAX_ITER -> 200", bool(re.search(r"&GEO_OPT\s*\n\s*MAX_ITER 200", inp)))
    check("阶段 6 母版数值互锁：CUTOFF 400 / REL_CUTOFF 60 / EPS_SCF 1.0E-7 保留",
          all(x in inp for x in ("CUTOFF 400", "REL_CUTOFF 60", "EPS_SCF 1.0E-7")))
    check("阶段 6 剥离 &MD 段", "&MD" not in inp)
    check("阶段 6 不误删 &CELL_OPT 段", "&CELL_OPT" in inp)
    check("阶段 7 作业脚本已生成", (target / "cp2k.slurm").exists())
    slurm = read(target / "cp2k.slurm")
    check("脚本含 SBATCH 头与输入存在性检查", "#SBATCH --job-name=geo" in slurm and '缺少必需输入' in slurm)
    check("脚本二进制路径经 $CP2K_ROOT 间接引用（不写死绝对路径）", 'CP2K_EXE="$CP2K_ROOT/bin/cp2k.ssmp"' in slurm)
    check("脚本含 trap 清理与起止时间戳", "trap 'kill 0'" in slurm and "cp2kflow] START" in slurm and "cp2kflow] END" in slurm)
    check("母版 cp2k.inp 字节未变（非破坏性）", sha(case / "cp2k.inp") == master_sha)
    check("演练不产生 SUBMISSION_LOG.txt", not (case / "SUBMISSION_LOG.txt").exists())
    check("演练不产生任何守护日志", not list(case.rglob("*daemon*.log")))

    r = run_cli(["md", "--no-submit", "--steps", "20", "--temperature", "330"], cwd=case)
    check("md 演练退出码 0", r.returncode == 0, r.stderr[-400:])
    md_inp = read(case / "md" / "cp2k.inp")
    check("md: RUN_TYPE -> MD", bool(re.search(r"RUN_TYPE MD", md_inp)))
    check("md: &MOTION &MD 写好 ENSEMBLE/STEPS/TEMPERATURE/TIMESTEP",
          all(x in md_inp for x in ("&MD", "ENSEMBLE NVT", "STEPS 20", "TEMPERATURE 330", "TIMESTEP 0.5")))
    check("md: 整段剥离 &GEO_OPT 与 &CELL_OPT", "&GEO_OPT" not in md_inp and "&CELL_OPT" not in md_inp)
    check("md: 母版数值互锁仍生效 (CUTOFF 400)", "CUTOFF 400" in md_inp)
    check("md: 未提交、未守护", "已提交" not in r.stdout and not (case / "SUBMISSION_LOG.txt").exists())

    r = run_cli(["cell", "--no-submit"], cwd=case)
    check("cell 演练退出码 0（别名 i 见下）", r.returncode == 0, r.stderr[-300:])
    cell_inp = read(case / "cell_opt" / "cp2k.inp")
    check("cell: RUN_TYPE -> CELL_OPT", "RUN_TYPE CELL_OPT" in cell_inp)
    check("cell: &CELL_OPT 下 MAX_ITER -> 200", bool(re.search(r"&CELL_OPT\s*\n\s*MAX_ITER 200", cell_inp)))
    check("cell: 剥离 &GEO_OPT 与 &MD", "&GEO_OPT" not in cell_inp and "&MD" not in cell_inp)

    r = run_cli(["i", "--no-submit"], cwd=case)
    check("别名 i 与 cell 等价（大小写不敏感路由）", r.returncode == 0 and (case / "cell_opt" / "cp2k.slurm").exists())

    script_dir = fresh(WORK / "script_case")
    shutil.copy2(CASES / "water" / "cp2k.inp", script_dir / "cp2k.inp")
    r = run_cli(["script", "--dir", str(script_dir), "--yes", "--profile", "mpi"], cwd=script_dir)
    check("script 命令生成 cp2k.slurm（非交互自动取默认值）", r.returncode == 0 and (script_dir / "cp2k.slurm").exists())
    slurm = read(script_dir / "cp2k.slurm")
    check("script: psmp 变体走 srun 启动器", "cp2k.psmp" in slurm and "srun --mpi=pmi2" in slurm, slurm[:400])


# ---------------------------------------------------------------------------
# 4. 双模式入口 + 归集（原始输出必须存活）
# ---------------------------------------------------------------------------


def test_dual_mode_and_collect():
    section("4. 双模式入口与归集（归集目录 != 作业目录）")
    container = WORK / "done"
    if container.exists():
        shutil.rmtree(container)
    shutil.copytree(CASES / "done", container)

    r = run_cli(["scf", "batch", "--no-submit"], cwd=container)
    check("scf batch 演练退出码 0", r.returncode == 0, r.stderr[-400:])
    check("按磁盘状态分类：已算完 2 / 待算 1", "已算完 2 个，待起算 1 个" in r.stdout, r.stdout[:400])
    check("已算完的走归集（容器级 REPORT_TOTAL）", "SCF_REPORT_TOTAL" in r.stdout or (container / "scf_collected.tar.gz").exists())

    archive = container / "scf_collected.tar.gz"
    check("归集打包产物存在", archive.exists())
    check("归集目录已被清理（只剩 tar.gz）", not (container / "scf_collected").exists())
    check("★ 原始输出存活：a_finished/cp2k.out 仍在", (container / "a_finished" / "cp2k.out").exists())
    check("★ 原始输出存活：b_finished/cp2k.out 仍在", (container / "b_finished" / "cp2k.out").exists())

    with tarfile.open(archive) as tar:
        names = tar.getnames()
        report = [n for n in names if n.endswith("SCF_REPORT_TOTAL.txt")]
        check("包内含汇总大表 SCF_REPORT_TOTAL.txt", bool(report), names[:6])
        text = tar.extractfile(report[0]).read().decode("utf-8") if report else ""
    check("大表列出两个子目录", "a_finished" in text and "b_finished" in text)
    check("大表数值与输出一致 (-17.15349240)", "-17.15349240" in text, text[:400])
    check("大表未收进待算子目录 c_pending", "c_pending" not in text)

    pending_target = container / "c_pending" / "scf"
    check("待算子目录建出 <name>/scf/ 并写好 RUN_TYPE ENERGY",
          (pending_target / "cp2k.inp").exists() and "RUN_TYPE ENERGY" in read(pending_target / "cp2k.inp"))
    check("待算子目录有作业脚本", (pending_target / "cp2k.slurm").exists())
    check("演练下队列成功项为 0（无提交、无守护）", "队列成功项为 0" in r.stdout)
    check("演练不产生 SUBMISSION_LOG.txt", not (container / "SUBMISSION_LOG.txt").exists())

    section("4b. 模式 A：当前目录就是算完的目录（判定只看磁盘状态）")
    single = WORK / "single_done"
    if single.exists():
        shutil.rmtree(single)
    shutil.copytree(CASES / "done" / "a_finished", single)
    r = run_cli(["scf", "--no-submit"], cwd=single)
    check("自动识别模式 A", "模式 A" in r.stdout, r.stdout[:300])
    check("模式 A 产出单目录归集包", (single / "scf_collected.tar.gz").exists())
    check("模式 A 不提交作业", "已提交" not in r.stdout and not (single / "SUBMISSION_LOG.txt").exists())
    check("★ 模式 A 归集后原始 cp2k.out 存活", (single / "cp2k.out").exists())

    section("4c. opt / md 归集（--collect）")
    geo = WORK / "geo_collect"
    if geo.exists():
        shutil.rmtree(geo)
    shutil.copytree(CASES / "geo_done", geo)
    r = run_cli(["geo", "--collect"], cwd=geo)
    check("geo --collect 退出码 0", r.returncode == 0, r.stderr[-300:])
    check("产出 GEO_OPT 归集包", (geo / "geo_opt_collected.tar.gz").exists())
    check("★ geo 归集后原始 cp2k.out 存活", (geo / "cp2k.out").exists())

    md = WORK / "md_collect"
    if md.exists():
        shutil.rmtree(md)
    shutil.copytree(CASES / "md_done", md)
    r = run_cli(["md", "--collect"], cwd=md)
    check("md --collect 退出码 0", r.returncode == 0, r.stderr[-300:])
    archive = md / "md_collected.tar.gz"
    check("产出 MD 归集包", archive.exists())
    with tarfile.open(archive) as tar:
        report = [n for n in tar.getnames() if n.endswith("MD_REPORT_TOTAL.txt")]
        text = tar.extractfile(report[0]).read().decode("utf-8") if report else ""
    check("MD 报告含步数与温度均值", "MD 步数" in text and "温度均值(K)" in text)
    check("★ md 归集后原始 cp2k.out 存活", (md / "cp2k.out").exists())


# ---------------------------------------------------------------------------
# 5. 真实提交路径（本地桩，不是 Slurm）
# ---------------------------------------------------------------------------


def test_submit_path():
    section("5. 提交路径与队列判定（用 samples/fakebin 的本地桩，不是 Slurm）")
    stub_sbatch = FAKEBIN / "local_sbatch_stub.cmd"
    stub_squeue = FAKEBIN / "local_squeue_stub.cmd"
    container = fresh(WORK / "submit_container")
    shutil.copytree(CASES / "water", container / "c_ready")
    record = WORK / "stub_cwd_record.txt"
    if record.exists():
        record.unlink()
    env = {
        "FLOW_SBATCH_CMD": str(stub_sbatch),
        "FLOW_SQUEUE_CMD": str(stub_squeue),
        "FLOW_STUB_RECORD": str(record),
        "FLOW_STUB_SQUEUE_MODE": "empty",
        "FLOW_QUERY_INTERVAL": "0",
    }
    r = run_cli(["scf", "batch"], cwd=container, env=env)
    check("真实提交路径退出码 0", r.returncode == 0, r.stderr[-400:])
    check("抓到 Job ID 4242", "-> 4242" in r.stdout, r.stdout[-500:])
    check("守护进程（Windows 降级为前台）跑了完整轮次", "批量守护结束" in r.stdout, r.stdout[-500:])
    log = container / "SUBMISSION_LOG.txt"
    check("提交日志落盘 SUBMISSION_LOG.txt", log.exists())
    check("日志含 Job ID 与脚本名", log.exists() and "4242" in read(log) and "cp2k.slurm" in read(log))
    check("★ cwd 契约：截获的 cwd == 作业目录", record.exists() and
          Path(read(record).strip()).resolve() == (container / "c_ready" / "scf").resolve(),
          read(record) if record.exists() else "无记录")

    section("5b. job_is_running 的三条分支（桩驱动）")
    ui.SQUEUE_CMD = str(stub_squeue)
    ui.QUERY_INTERVAL = 0.0
    os.environ["FLOW_STUB_SQUEUE_MODE"] = "running"
    check("running: 精确命中 4242 -> True", ui.job_is_running("4242") is True)
    check("running: 用子串匹配会误判的 424 -> False（按作业号列精确比对）", ui.job_is_running("424") is False)
    os.environ["FLOW_STUB_SQUEUE_MODE"] = "invalid"
    check("invalid job id -> False（作业已出队，守护不死锁）", ui.job_is_running("4242") is False)
    os.environ["FLOW_STUB_SQUEUE_MODE"] = "down"
    check("控制节点不可达 -> 保守 True（绝不静默推进）", ui.job_is_running("4242") is True)
    check("None -> False（演练模式没有 Job ID）", ui.job_is_running(None) is False)
    os.environ.pop("FLOW_STUB_SQUEUE_MODE", None)

    section("5c. --no-submit 下的提交/级联/守护拦截")
    ui.TaskSubmitter.set_submit_enabled(False)
    check("submit_job 返回 None", ui.TaskSubmitter.submit_job(container / "c_ready" / "scf") is None)
    check("submit_batch 返回空列表（不是 None）",
          ui.TaskSubmitter.submit_batch([("x", container / "c_ready" / "scf", "scf")]) == [])
    check("submit_dependent_job 父 ID 为空时拒绝提交",
          ui.TaskSubmitter.submit_dependent_job(container / "c_ready" / "scf", None) is None)
    check("daemonize 在演练下不注入",
          ui.TaskSubmitter.daemonize(lambda **kw: "SHOULD-NOT-RUN", log_file=WORK / "x.log") is None)
    ui.TaskSubmitter.set_submit_enabled(True)
    check("extract_job_id 解析标准输出", ui.TaskSubmitter.extract_job_id("Submitted batch job 98765") == "98765")
    check("extract_job_id 对垃圾输入返回 None", ui.TaskSubmitter.extract_job_id("no idea") is None)


# ---------------------------------------------------------------------------
# 6. 护栏静态自检
# ---------------------------------------------------------------------------


def test_guardrails():
    section("6. 红牌护栏静态自检")
    # 只扫"产品代码"（顶层模块 + 三个领域包 + 配置）；samples/ 是测试夹具，不是被检对象。
    product = sorted(f for f in ROOT.rglob("*.py") if "samples" not in f.parts)
    # 二进制路径"只有一处定义"：拿配置里的真实值当探针，测试自身不写死同一路径
    configured_root = json.loads(read(ROOT / "cp2kflow.conf.json"))["cluster"]["root"]
    core_src = read(ROOT / "core_cp2k.py")
    check("core.py 里 0 处 sbatch（core 不知道 Slurm 存在）", "sbatch" not in core_src.lower())

    ui_src = read(ROOT / "ui.py")
    for token in ("CP2K", "VASP", "INCAR", "&DFT"):
        check(f"ui.py 里 0 处 {token}（调度层不知道领域存在）", token not in ui_src)

    pkg_files = sorted(f for pkg in ("opt", "md", "scf") for f in (ROOT / pkg).rglob("*.py"))
    check("领域层 0 处 sbatch（不许绕过 --no-submit）",
          not any("sbatch" in read(f).lower() for f in pkg_files),
          [str(f.name) for f in pkg_files if "sbatch" in read(f).lower()])
    writers = [str(f.relative_to(ROOT)) for f in pkg_files
               if re.search(r"write_text\(|open\([^)]*['\"][wa]", read(f))]
    check("领域层 0 处自己写文件（输入改写只能走 core）", not writers, writers)
    paths = [str(f.relative_to(ROOT)) for f in pkg_files if configured_root in read(f)]
    check("领域层 0 处二进制路径/分区名", not paths, paths)
    sibling = [str(f.relative_to(ROOT)) for f in pkg_files
               if re.search(r"^\s*(?:import|from)\s+(?:opt|md|scf)\b", read(f), re.M)]
    check("领域包之间没有 import 兄弟包（只有包内相对 import）", not sibling, sibling)
    check("run_*_workflow 签名统一（三个包各一个入口）",
          all(f"def run_{name}_workflow(args)" in read(f)
              for name, f in (("geo", ROOT / "opt" / "geo_opt.py"),
                              ("cell", ROOT / "opt" / "cell_opt.py"),
                              ("md", ROOT / "md" / "md_run.py"),
                              ("scf", ROOT / "scf" / "single_point.py"))))

    # 二进制路径"只有一处定义"：拿配置里的真实值当探针，避免在测试里写死同一路径
    scan_files = product + [ROOT / "cp2kflow.conf.json"]
    path_defs = sorted(str(f.relative_to(ROOT)) for f in scan_files if configured_root in read(f))
    check("二进制路径只在一处定义（cp2kflow.conf.json）", path_defs == ["cp2kflow.conf.json"], path_defs)

    bash_gen = sorted(str(f.relative_to(ROOT)) for f in product if "#!/bin/bash" in read(f))
    check("只有 slurm_gen_cp2k.py 写作业脚本模板", bash_gen == ["slurm_gen_cp2k.py"], bash_gen)

    # "执行提交命令" vs "写 #SBATCH 头"要分开：后者是 slurm_gen 的本职，前者只允许 ui.py
    def invokes_submit(path):
        return any(re.search(r"(?<!#)\bsbatch\b", line, re.I) for line in read(path).splitlines())

    sbatch_files = sorted(str(f.relative_to(ROOT)) for f in product if invokes_submit(f))
    check("只有 ui.py 执行 sbatch（其余最多只写 #SBATCH 头）", sbatch_files == ["ui.py"], sbatch_files)
    check("slurm_gen 只写 #SBATCH 头、不调用提交命令",
          any("#SBATCH --job-name" in read(f) for f in product if f.name == "slurm_gen_cp2k.py")
          and not invokes_submit(ROOT / "slurm_gen_cp2k.py"))

    check("没有把 --no-submit 漏在 daemonize（daemonize 里有开关判断）",
          "SUBMIT_ENABLED" in ui_src and "跳过守护进程注入" in ui_src)
    check("收敛/完成判定都是可单独调用的函数（不在 while True 里）",
          all(f"def {name}(" in core_src for name in
              ("scf_run_converged", "geo_opt_converged", "cell_opt_converged", "md_completed")))
    check("归集目录名与作业目录名不同（collect_dir_for 有断言）",
          "_collected" in core_src and "assert_collect_separate" in core_src)


# ---------------------------------------------------------------------------
# 7. 路由 / 帮助 / 退出码
# ---------------------------------------------------------------------------


def test_routing():
    section("7. 路由表 ↔ docs/help.md 一致性与退出码")
    router = read(ROOT / "cp2kflow.py")
    route_groups = re.findall(r"cmd in \(([^)]*)\)", router)
    first_aliases = [re.findall(r"['\"]([^'\"]+)['\"]", group)[0] for group in route_groups
                     if re.findall(r"['\"]([^'\"]+)['\"]", group)]
    doc_names = set(re.findall(r"^\s*[*+-]\s+`([a-z][a-z0-9_-]*)`", read(ROOT / "docs" / "help.md"), re.M))
    check("每条路由命令都在 docs/help.md 里出现", not [a for a in first_aliases if a not in doc_names],
          [a for a in first_aliases if a not in doc_names])
    check("帮助里的命令都有对应路由", not (doc_names - set(first_aliases)), doc_names - set(first_aliases))

    r = run_cli([], cwd=WORK)
    check("空参数 -> 打印帮助，退出码 0", r.returncode == 0 and "cp2kflow" in r.stdout)
    r = run_cli(["help"], cwd=WORK)
    check("help 子命令 -> 退出码 0", r.returncode == 0 and "命令一览" in r.stdout)
    r = run_cli(["bogus"], cwd=WORK)
    check("未知命令 -> 路由错误 + 退出码 1", r.returncode == 1 and "路由错误" in r.stdout)
    empty = fresh(WORK / "empty_master")
    r = run_cli(["geo", str(empty)], cwd=WORK)
    check("母版缺 cp2k.inp -> 一行人话 + 退出码 1（不吐 traceback）",
          r.returncode == 1 and "输入错误" in r.stdout and "Traceback" not in r.stdout + r.stderr, r.stdout[-300:])


def main():
    print(f"cp2kflow 离线回归 @ {datetime.now().isoformat(timespec='seconds')}")
    print(f"python={sys.executable}  工作目录={WORK}")
    fresh(WORK)
    if not CASES.exists():
        print("[-] 缺少样例，请先运行: python samples/make_samples.py")
        return 2
    test_rewrite()
    test_parsers()
    test_dry_run()
    test_dual_mode_and_collect()
    test_submit_path()
    test_guardrails()
    test_routing()

    print("\n" + "=" * 72)
    print(f"通过 {len(PASSED)} 项，失败 {len(FAILED)} 项")
    if FAILED:
        for name in FAILED:
            print(f"  [X] {name}")
        print("=" * 72)
        return 1
    print("全部断言通过：编排正确性与外部程序可用性已解耦（无集群、无 CP2K、无真实 sbatch）")
    print("=" * 72)
    if "--keep" in sys.argv:
        print(f"[*] --keep：现场保留在 {WORK}")
    else:
        shutil.rmtree(WORK, ignore_errors=True)
        print(f"[*] 已清理现场 {WORK}（加 --keep 可保留以便逐目录翻看）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
