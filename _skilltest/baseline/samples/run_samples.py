# -*- coding: utf-8 -*-
"""CP2KFLOW 离线回归：不打 Slurm，断言"编排是否正确"。

跑法:
    python samples/make_samples.py      # 先生成样例母版
    python samples/run_samples.py       # 全部
    python samples/run_samples.py 1 4   # 只跑指定小节

检什么
------
1. 四类工作流在 --no-submit 下能跑完，且沿用旧版单文件脚本的默认目录名
   (geo_opt / md / energy / cont)；
2. 输入改写是**路径寻址**的：&MD/TEMPERATURE 改了，&KIND 等无关行一字不动；
3. 改写**幂等 + 非破坏性**：连跑两次，index 文件逐字节一致，注释与缩进保留；
4. 任务切换时**整段剥离**：切 MD 后 &GEO_OPT 段整体消失（不是只被注释一行）；
5. slurm_gen 是唯一写脚本的地方，且 CP2K 可执行文件只有一处定义；
6. 离线收敛判定：喂一个 cp2k.out 就能回答"算完了没"；
7. 轨迹末帧切分（CP2K 的 CONTCAR 等价物）。
"""

import contextlib
import io
import os
import shutil
import sys
import traceback
from pathlib import Path

SAMPLES = Path(__file__).resolve().parent
ROOT = SAMPLES.parent                 # 仓库根（cp2kflow.py 所在）
MASTER = SAMPLES / "master"
CASES = SAMPLES / "cases"
sys.path.insert(0, str(ROOT))

import core                             # noqa: E402
import slurm_gen                        # noqa: E402
import ui                               # noqa: E402

PASS, FAIL = [], []


def check(cond, msg):
    (PASS if cond else FAIL).append(msg)
    print(f"  [{'OK  ' if cond else 'FAIL'}] {msg}")


def read(path):
    p = Path(path)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def section_block(text, name, indent=None):
    """切出 `&NAME ... &END NAME` 段，返回其正文（空串表示该段不存在）。

    indent 给定时只匹配该缩进层级的同名节，避免把嵌套子节（如 &SCF 里的 &OT）误当顶层。
    """
    out, inside = [], False
    for line in text.splitlines():
        stripped = line.strip().upper()
        lead = len(line) - len(line.lstrip())
        if not inside:
            if stripped.startswith("&" + name.upper()) and (indent is None or lead == indent):
                inside = True
            else:
                continue
        out.append(line)
        if stripped.startswith("&END") and len(out) > 1:
            break
    return "\n".join(out)


def run_cli(argv, case_dir=None):
    """在指定母版目录里跑真实入口，捕获输出。"""
    import cp2kflow
    origin, real_argv = os.getcwd(), sys.argv
    buf = io.StringIO()
    os.chdir(case_dir or MASTER)
    try:
        sys.argv = ["cp2kflow.py"] + list(argv)
        fake_stdin = io.StringIO("n\n")
        real_stdin = sys.stdin
        sys.stdin = fake_stdin
        try:
            with contextlib.redirect_stdout(buf):
                cp2kflow.main()
        finally:
            sys.stdin = real_stdin
        err = None
    except SystemExit as e:
        err = f"SystemExit({e.code})"
    except Exception as e:                                    # noqa: BLE001
        err = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"
    finally:
        sys.argv = real_argv
        os.chdir(origin)
    return err, buf.getvalue()


def fresh_case():
    """把母版复制到工作区内的干净沙箱，避免污染 samples/master。"""
    tmp = SAMPLES / ".case_tmp"
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(MASTER, tmp)
    return tmp


def snapshot(case_dir):
    return {p.name: p.read_bytes() for p in Path(case_dir).iterdir() if p.is_file()}


# ===========================================================================
def section_1_offline_harness():
    print("\n### 1. 离线骨架与样例母版")
    check(core.parse_xyz(MASTER / "coord.xyz") == (["O", "H"], [1, 2]),
          "parse_xyz 正确读出 H2O (O1 H2)")
    info = core.read_cp2k_out(CASES / "finished.out")
    check(info["finished"] and not info["failed"] and info["run_type"] == "ENERGY",
          f"离线判定正常输出为已完成 (energy={info['final_energy']})")
    bad = core.read_cp2k_out(CASES / "aborted.out")
    check(not core.cp2k_job_finished(CASES / "aborted.out") and bad["errors"],
          f"离线判定异常输出为未完成 (errors={bad['errors']})")
    frame = core.last_frame_xyz(MASTER / "geo_opt-pos-1.xyz").splitlines()
    check(frame[0] == "3" and "0.020000" in frame[2],
          "轨迹末帧切分取到最后一帧而非首帧")


def section_2_workflows():
    print("\n### 2. 四类工作流在 --no-submit 下跑通（目录名沿用旧版）")
    case = fresh_case()
    err, out = run_cli(["energy", "--no-submit"], case)
    check(err is None, f"energy --no-submit 无异常 -> {err or 'OK'}")
    check("skip" in out or "跳过作业提交" in out or "DRY-RUN" in out,
          "--no-submit 命中演练模式横幅")
    energy_inp = read(case / "energy" / "cp2k.inp")
    check("RUN_TYPE ENERGY" in energy_inp, "energy/ 内 RUN_TYPE 已写为 ENERGY")
    check(section_block(energy_inp, "MOTION") == "",
          "energy/ 内 &MOTION 已整段剥离（单点不需要动力学段）")
    check(read(case / "energy" / "cp2k.slurm").startswith("#!/bin/bash"),
          "energy/cp2k.slurm 已生成")
    check((case / "energy" / "cp2k.xyz").exists() and (case / "energy" / "BASIS_MOLOPT").exists(),
          "energy/ 继承了坐标与基组资产")

    err, out = run_cli(["geo", "--no-submit"], case)
    check(err is None, f"geo --no-submit 无异常 -> {err or 'OK'}")
    geo_inp = read(case / "geo_opt" / "cp2k.inp")
    check("RUN_TYPE GEO_OPT" in geo_inp and "MAX_ITER 200" in geo_inp,
          "geo_opt/ 内 RUN_TYPE 与 MAX_ITER 均已覆写")
    check(section_block(geo_inp, "MD", indent=2) != "",
          "geo_opt/ 保留了母版的 &MD 段（只改被点名的键）")

    err, out = run_cli(["md", "--no-submit"], case)
    check(err is None, f"md --no-submit 无异常 -> {err or 'OK'}")
    md_inp = read(case / "md" / "cp2k.inp")
    check("RUN_TYPE MD" in md_inp and "TEMPERATURE 330" in md_inp and "STEPS 5000" in md_inp,
          "md/ 内 RUN_TYPE/TEMPERATURE/STEPS 均已覆写")
    check(section_block(md_inp, "GEO_OPT", indent=2) == "",
          "md/ 内 &GEO_OPT 已整段剥离（避免 CP2K section not allowed）")

    err, out = run_cli(["cont", "--no-submit"], case)
    check(err is None, f"cont --no-submit 无异常 -> {err or 'OK'}")
    cont_inp = read(case / "cont" / "cp2k.inp")
    check("WFN_RESTART_FILE_NAME cp2k-RESTART.wfn" in cont_inp,
          "cont/ 内已注入波函数复用关键词 (WFN_RESTART_FILE_NAME)")
    check(read(case / "cp2k.xyz").splitlines()[0] == "3"
          and "0.020000" in read(case / "cp2k.xyz").splitlines()[2],
          "cont 已把轨迹末帧落成单帧结构资产")
    shutil.rmtree(case, ignore_errors=True)


def section_3_editor_contract():
    print("\n### 3. 输入改写的三条硬契约（幂等 / 非破坏 / 路径寻址）")
    case = fresh_case()
    run_cli(["geo", "--no-submit"], case)
    first = snapshot(case / "geo_opt")
    run_cli(["geo", "--no-submit"], case)
    second = snapshot(case / "geo_opt")
    check(first == second, "连跑两次 geo：geo_opt/ 内所有文件逐字节一致（幂等）")
    inp = read(case / "geo_opt" / "cp2k.inp")
    master_inp = read(MASTER / "cp2k.inp")
    changed = [i for i, (a, b) in enumerate(zip(master_inp.splitlines(), inp.splitlines())) if a != b]
    check(len(changed) <= 3, f"diff 只落在被点名的行上（{len(changed)} 行）")
    check("# 样例母版：默认单点" in inp and "CUTOFF 400" in inp,
          "原有行尾注释与无关键 (CUTOFF) 原样保留")
    editor = core.Cp2kInput(case / "geo_opt" / "cp2k.inp")
    check(editor.get("&FORCE_EVAL/&DFT/&MGRID/CUTOFF") == "400"
          and editor.get("&MOTION/&GEO_OPT/MAX_ITER") == "200",
          "改 MAX_ITER 未波及其它节（路径寻址，不是全局键名替换）")
    check(section_block(inp, "GEO_OPT", indent=2) != ""
          and section_block(inp, "MD", indent=2) != "",
          "改 MAX_ITER 未误删 &MD，也未误伤 &GEO_OPT 段本身")
    shutil.rmtree(case, ignore_errors=True)


def section_4_slurm_layer():
    print("\n### 4. 脚本层：渲染纯函数 + 配置集中")
    script = slurm_gen.render_slurm_script("ssmp", cpus=16, jobname="probe", required_files=("cp2k.inp",))
    check(script.startswith("#!/bin/bash") and "#SBATCH --cpus-per-task=16" in script,
          "ssmp 模板渲染出 SBATCH 头与 OpenMP 核数")
    check("-i cp2k.inp -o cp2k.out" in script and "OMP_NUM_THREADS" in script,
          "ssmp 模板用 -i/-o 指定 CP2K 输入输出并导出 OMP_NUM_THREADS")
    check('if [ ! -f "cp2k.inp" ]' in script, "模板内含输入资产存在性检查")
    psmp = slurm_gen.render_slurm_script("psmp", cpus=32, jobname="probe")
    check("srun --mpi=pmi2" in psmp and "整除" in psmp,
          "psmp 模板走 MPI 并带并行拓扑自检")
    gpu = slurm_gen.render_slurm_script("gpu", cpus=2, jobname="probe")
    check("#SBATCH --gres=gpu:2" in gpu, "gpu 模板正确申请 GRES 显卡")
    check(slurm_gen.get_cp2k_exe() == slurm_gen.CONFIG["cp2k_exe"]
          and "CONFIG" in read(ROOT / "slurm_gen.py"),
          "CP2K 可执行文件只有一个出口 (slurm_gen.CONFIG)")
    hits = [p.name for p in ROOT.glob("cp2k/*.py") if "/soft/cp2k" in read(p)]
    check(not hits, f"领域层没有任何硬编码二进制路径 (命中文件: {hits or '无'})")
    check("sbatch" not in read(ROOT / "core.py"), "core.py 中不出现 sbatch（层次不越界）")
    ui_src = read(ROOT / "ui.py")
    # ui.py 允许知道"默认脚本名/日志名"这类路径约定，但不允许夹带 CP2K 输入格式与物理知识
    forbidden = [t for t in ("&DFT", "&MOTION", "&FORCE_EVAL", "RUN_TYPE", "BASIS_MOLOPT",
                             "MAX_ITER", "TEMPERATURE", "smart_modify") if t in ui_src]
    check(not forbidden, f"ui.py 不夹带 CP2K 输入/物理知识 (命中: {forbidden or '无'})")


def section_5_ui_layer():
    print("\n### 5. 调度层：--no-submit 拦截与返回值")
    ui.TaskSubmitter.set_submit_enabled(False)
    case = fresh_case()
    run_cli(["geo", "--no-submit"], case)
    jid = ui.TaskSubmitter.submit_job(case / "geo_opt", "cp2k.slurm", desc="probe")
    check(jid is None, "演练模式下 submit_job 返回 None（调用方必须处理）")
    check(not (MASTER / "SUBMISSION_LOG.txt").exists(), "演练模式不产生提交审计日志")
    ui.TaskSubmitter.set_submit_enabled(True)
    shutil.rmtree(case, ignore_errors=True)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not MASTER.exists():
        print("[-] 未找到 samples/master，请先运行 python samples/make_samples.py")
        return 1

    suite = {
        "1": section_1_offline_harness,
        "2": section_2_workflows,
        "3": section_3_editor_contract,
        "4": section_4_slurm_layer,
        "5": section_5_ui_layer,
    }
    wanted = [a for a in sys.argv[1:] if a in suite] or list(suite)
    for key in wanted:
        suite[key]()

    print("\n" + "=" * 78)
    print(f" 通过 {len(PASS)} 项 | 失败 {len(FAIL)} 项")
    for msg in FAIL:
        print(f"   [-] FAIL: {msg}")
    print("=" * 78)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
