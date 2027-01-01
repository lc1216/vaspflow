#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""vaspflow-ui 部署自检（在服务器上跑）

用法：
    python3 conf/verify_deploy.py                      # 用默认配置搜索路径
    python3 conf/verify_deploy.py --config ~/.config/vaspflow/vaspflow.conf.json
    python3 conf/verify_deploy.py --repo ~/vasp/vaspflow

检查三件事：
  1. 代码版本是否够新（有 patch_job_script / env_block / vasp_bin_dir 等关键能力）
  2. 机器配置是否被正确加载（打印实际用的哪份文件）
  3. 用该配置生成的 GPU 作业脚本是否含关键行（NVHPC 路径、qd 库、绑卡、MCA 开关）
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--config", default=None)
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    sys.path.insert(0, str(repo))

    ok, fail, warn = 0, 0, 0

    def chk(cond, name, extra=""):
        nonlocal ok, fail
        if cond:
            ok += 1
            print(f"  [OK]   {name}" + (f"   {extra}" if extra else ""))
        else:
            fail += 1
            print(f"  [FAIL] {name}" + (f"   {extra}" if extra else ""))

    def note(msg):
        nonlocal warn
        warn += 1
        print(f"  [WARN] {msg}")

    print(f"=== 1. 代码位置与版本检查 ({repo}) ===")
    chk((repo / "vaspflow.py").is_file(), "vaspflow.py 存在")
    chk((repo / "slurm_gen.py").is_file(), "slurm_gen.py 存在")

    try:
        import slurm_gen
        import ui
    except Exception as e:                                   # noqa: BLE001
        print(f"  [FAIL] 无法 import: {e!r}")
        return 1

    chk(hasattr(slurm_gen, "patch_job_script"), "slurm_gen.patch_job_script（继承脚本自动修正）")
    chk(hasattr(slurm_gen, "_apply_machine_profile"), "slurm_gen._apply_machine_profile（机器配置覆盖层）")
    chk(hasattr(ui, "set_script_postprocessor"), "ui.set_script_postprocessor（提交前钩子）")

    cfg_keys = {"vasp_exe", "vasp_bin_dir", "launcher", "account", "account_from_node",
                "pin_node", "walltime", "prelude", "env_block"}
    missing = sorted(cfg_keys - set(slurm_gen.DEFAULT_CONFIG))
    chk(not missing, "DEFAULT_CONFIG 字段齐全", f"缺失={missing}" if missing else "")

    print("\n=== 2. Python 依赖 ===")
    for mod in ("numpy", "ase", "spglib", "scipy"):
        try:
            m = __import__(mod)
            ver = getattr(m, "__version__", "?")
            chk(True, f"{mod} 可导入", ver)
        except Exception as e:                               # noqa: BLE001
            hard = mod == "numpy"
            (chk if hard else note)(False if hard else f"{mod} 不可用（{type(e).__name__}）：相关功能会降级")

    print("\n=== 3. 机器配置 ===")
    if args.config:
        p = Path(args.config).expanduser()
        if not p.is_file():
            chk(False, f"--config 指定的文件不存在: {p}")
        else:
            # 让 slurm_gen 通过 VASPFLOW_CONFIG 读取指定文件
            import os
            os.environ["VASPFLOW_CONFIG"] = str(p)
    found = None
    for cand in ([Path(__import__("os").environ["VASPFLOW_CONFIG"])]
                 if __import__("os").environ.get("VASPFLOW_CONFIG") else []) + [
                 Path("vaspflow.conf.json"),
                 Path.home() / ".config" / "vaspflow" / "vaspflow.conf.json"]:
        if cand.is_file():
            found = cand
            break
    if found:
        print(f"  [INFO] 生效的配置文件: {found.resolve()}")
    else:
        note("没有找到 vaspflow.conf.json —— 将使用内置默认（旧集群路径）")

    cfg = slurm_gen._load_config(verbose=False)
    exe_gpu = (cfg.get("vasp_exe") or {}).get("gpu")
    chk(exe_gpu is not None, "vasp_exe.gpu 已设置", str(exe_gpu))

    # 生成一份 GPU 脚本并检查关键行
    try:
        raw = slurm_gen._render_gpu_template(
            partition="debug", account="slurm1", node_name="localhost",
            gpus=8, cpus_per_gpu=8, mem="300G", walltime="72:00:00", job_name="verify")
        out = slurm_gen._apply_machine_profile(raw, "gpu")
    except Exception as e:                                   # noqa: BLE001
        chk(False, "GPU 模板渲染", repr(e))
        out = ""

    print("\n=== 4. 生成的 GPU 作业脚本关键行 ===")
    eb = (cfg.get("env_block") or {})
    eb = eb.get("gpu") if isinstance(eb, dict) else eb
    if eb:
        for key in ("NVHPC", "extras/qd/lib",
                    "coll_ucc_enable=0", "coll_hcoll_enable=0", "OMPI_MCA_pml=ob1"):
            chk(key in out, f"环境块含 {key}")
    else:
        note("配置里没有 gpu 的 env_block —— 会用模板内置的旧 NVHPC 路径")

    # 必须【没有】生效的 CUDA_VISIBLE_DEVICES：VASP 自己按 rank 分配 GPU，
    # 手工按 rank 掩码会让它误判多 rank 共享 GPU 并关闭 NCCL。
    active_cvd = [ln for ln in out.splitlines()
                  if ln.strip().startswith("export CUDA_VISIBLE_DEVICES")]
    chk(not active_cvd, "没有生效的 CUDA_VISIBLE_DEVICES",
        f"（发现 {len(active_cvd)} 行）" if active_cvd else "")
    chk(exe_gpu and exe_gpu in out, "VASP_EXE 指向配置里的 GPU 二进制")
    chk("mpirun -np $SLURM_NTASKS" in out, "用 mpirun 启动")
    chk("OPAL_PREFIX" not in out, "没有残留 OPAL_PREFIX")
    chk("--gres=gpu:8" in out, "保留 --gres=gpu:8")

    print("\n" + "=" * 60)
    print(f"结果: {ok} 项通过, {fail} 项失败, {warn} 项提示")
    print("=" * 60)
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
