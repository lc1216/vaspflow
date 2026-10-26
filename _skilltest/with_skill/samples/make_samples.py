# -*- coding: utf-8 -*-
"""造最小样例夹具（``samples/cases/``）—— 无集群、无 CP2K 二进制也能回归。

生成的东西：

* ``cases/water/``     母版（嵌套 cp2k.inp，``&GEO_OPT`` 与 ``&CELL_OPT`` 都有 MAX_ITER，
                        用来证明"按路径寻址"而不是全局键名替换）
* ``cases/geo_done/``  一个"已算完的几何优化"目录（合成 cp2k.out）
* ``cases/md_done/``   一个"已算完的 MD"目录（合成 cp2k.out，带 MD| 行）
* ``cases/done/``      母容器：两个已算完子目录 + 一个未算完子目录（双模式/批量用）

⚠️ 所有 ``cp2k.out`` 都是**合成**的（首行有 SYNTHETIC 标注），只用于断言解析与编排，
不代表真实 CP2K 输出。``cases/`` 可随时重建。
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"

MASTER_INP = """&GLOBAL
  PROJECT water
  RUN_TYPE ENERGY
  PRINT_LEVEL LOW
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME POTENTIAL
    &MGRID
      CUTOFF 400
      REL_CUTOFF 60
      NGRIDS 5
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
    &END QS
    &SCF
      SCF_GUESS ATOMIC   ! 保留行尾注释：改写必须整行替换且不吞注释
      EPS_SCF 1.0E-7
      MAX_SCF 50
    &END SCF
  &END DFT
  &SUBSYS
    &CELL
      ABC 12.0 12.0 12.0
    &END CELL
    &COORD
      O 0.000000 0.000000 0.000000
      H 0.757000 0.586000 0.000000
      H -0.757000 0.586000 0.000000
    &END COORD
    &KIND H
      BASIS_SET DZVP-MOLOPT-SR-GTH
      POTENTIAL GTH-PBE-q1
      MAGNETIZATION 0.0
    &END KIND
    &KIND O
      BASIS_SET DZVP-MOLOPT-SR-GTH
      POTENTIAL GTH-PBE-q6
      MAGNETIZATION 0.0
    &END KIND
  &END SUBSYS
&END FORCE_EVAL

&MOTION
  &GEO_OPT
    MAX_ITER 100
    OPTIMIZER BFGS
  &END GEO_OPT
  &CELL_OPT
    MAX_ITER 50
    OPTIMIZER BFGS
  &END CELL_OPT
  &MD
    ENSEMBLE NVE
    STEPS 10
    TIMESTEP 0.5
    TEMPERATURE 300
  &END MD
&END MOTION
"""

XYZ = """3
water
O 0.000000 0.000000 0.000000
H 0.757000 0.586000 0.000000
H -0.757000 0.586000 0.000000
"""

BASIS = """# 合成占位文件（真实体系请换成 CP2K data 目录下的 BASIS_MOLOPT）
H DZVP-MOLOPT-SR-GTH DZVP-MOLOPT-SR-GTH-q1
O DZVP-MOLOPT-SR-GTH DZVP-MOLOPT-SR-GTH-q6
"""

CELL = """# 合成 .cell 夹具（立方 12 Å）
A 12.0 0.0 0.0
B 0.0 12.0 0.0
C 0.0 0.0 12.0
"""

OUT_HEAD = """# SYNTHETIC cp2k.out fixture —— 由 samples/make_samples.py 生成，不是真实 CP2K 运行结果
 DBCSR| Multiplication driver                                               BLAS
 SCF WAVEFUNCTION OPTIMIZATION
"""

OUT_SCF = """ SCF run converged in     9 steps

 ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:            -17.15349240
"""

OUT_TAIL = """ *******************************************************************************
 PROGRAM ENDED AT  2024-01-01 00:00:00
"""

GEO_OUT = (
    OUT_HEAD
    + " GEO_OPT| Step number                                1\n"
    + OUT_SCF
    + " ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:            -17.15500010\n"
    + " GEO_OPT| Step number                                2\n"
    + " ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:            -17.15620130\n"
    + " GEO_OPT| Step number                                3\n"
    + " ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:            -17.15628880\n"
    + " *******************************************************************************\n"
    + " **                        GEOMETRY OPTIMIZATION COMPLETED                    **\n"
    + " *******************************************************************************\n"
    + OUT_TAIL
)

MD_STEPS = 12
MD_OUT = OUT_HEAD + "".join(
    f" MD| Step number                            {i}\n"
    f" MD| Time [fs]                          {i * 0.5:.3f}\n"
    f" MD| Potential energy [a.u.]        {-17.1500000 - i * 0.0004:.7f}\n"
    f" MD| Kinetic energy [a.u.]               {0.010000 + i * 0.0001:.7f}\n"
    f" MD| Temperature [K]                     {325.0 + (i % 5) * 2.5:.1f}\n"
    for i in range(1, MD_STEPS + 1)
) + OUT_TAIL


def _write_dir(path: Path, files: dict):
    path.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (path / name).write_text(text, encoding="utf-8")


def build(cases_dir: Path = CASES):
    if cases_dir.exists():
        shutil.rmtree(cases_dir)
    (cases_dir / "water").mkdir(parents=True)
    _write_dir(cases_dir / "water", {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ, "BASIS_MOLOPT": BASIS})

    _write_dir(cases_dir / "geo_done", {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ, "cp2k.out": GEO_OUT})
    _write_dir(cases_dir / "md_done", {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ, "cp2k.out": MD_OUT})
    _write_dir(cases_dir / "cell_case", {"cp2k.inp": MASTER_INP, "cp2k.cell": CELL, "BASIS_MOLOPT": BASIS})

    done = cases_dir / "done"
    _write_dir(done / "a_finished", {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ, "cp2k.out": OUT_HEAD + OUT_SCF + OUT_TAIL})
    _write_dir(done / "b_finished",
               {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ,
                "cp2k.out": OUT_HEAD + " SCF run converged in    14 steps\n"
                            + " ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:            -17.16001120\n" + OUT_TAIL})
    _write_dir(done / "c_pending", {"cp2k.inp": MASTER_INP, "cp2k.xyz": XYZ})

    print(f"[+] 样例已生成: {cases_dir}")
    for item in sorted(cases_dir.rglob("*")):
        if item.is_file():
            print(f"    {item.relative_to(cases_dir)}  ({item.stat().st_size} B)")
    return cases_dir


if __name__ == "__main__":
    build()
    sys.exit(0)
