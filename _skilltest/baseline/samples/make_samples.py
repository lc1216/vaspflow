# -*- coding: utf-8 -*-
"""生成 CP2KFLOW 离线回归用的最小样例母版与合成输出。

跑法: python samples/make_samples.py
产物: samples/master/  (一个可被 cp2kflow 直接消费的母版目录)
      samples/cases/   (伪造的 cp2k.out，用于离线判定"算完了没")
"""

import sys
from pathlib import Path

SAMPLES = Path(__file__).resolve().parent
MASTER = SAMPLES / "master"
CASES = SAMPLES / "cases"

CP2K_INP = """&GLOBAL
  PROJECT cp2kflow_sample
  RUN_TYPE ENERGY                     # 样例母版：默认单点
  PRINT_LEVEL LOW
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
  &DFT
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    CHARGE 0
    &MGRID
      CUTOFF 400
      NGRIDS 5
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-12
    &END QS
    &SCF
      SCF_GUESS ATOMIC
      EPS_SCF 1.0E-06
      MAX_SCF 100
      &OT
        MINIMIZER DIIS
        PRECONDITIONER FULL_SINGLE_INVERSE
      &END OT
      &OUTER_SCF
        EPS_SCF 1.0E-06
        MAX_SCF 20
      &END OUTER_SCF
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
    &END XC
  &END DFT
  &SUBSYS
    &CELL
      ABC 12.0 12.0 12.0
      PERIODIC XYZ
    &END CELL
    &TOPOLOGY
      COORD_FILE_NAME coord.xyz
      COORD_FILE_FORMAT XYZ
    &END TOPOLOGY
    &KIND H
      BASIS_SET DZVP-MOLOPT-GTH
      POTENTIAL GTH-PBE-q1
    &END KIND
    &KIND O
      BASIS_SET DZVP-MOLOPT-GTH
      POTENTIAL GTH-PBE-q6
    &END KIND
  &END SUBSYS
&END FORCE_EVAL

&MOTION
  &GEO_OPT
    OPTIMIZER BFGS
    MAX_ITER 50
    MAX_FORCE 4.5E-04
  &END GEO_OPT
  &MD
    ENSEMBLE NVT
    STEPS 100
    TIMESTEP 0.5
    TEMPERATURE 300.0
  &END MD
&END MOTION
"""

COORD_XYZ = """3
i xyz
O        0.000000    0.000000    0.000000
H        0.757000    0.586000    0.000000
H       -0.757000    0.586000    0.000000
"""

# 多帧轨迹：末帧刻意与首帧不同，供"切末帧"断言
TRAJ_XYZ = """3
i =      0, time = 0.000, E = -17.100
O        0.000000    0.000000    0.000000
H        0.757000    0.586000    0.000000
H       -0.757000    0.586000    0.000000
3
i =      1, time = 0.500, E = -17.200
O        0.010000    0.020000    0.000000
H        0.760000    0.580000    0.010000
H       -0.750000    0.590000    0.000000
3
i =      2, time = 1.000, E = -17.305
O        0.020000    0.030000    0.000000
H        0.770000    0.570000    0.020000
H       -0.740000    0.600000    0.000000
"""

BASIS_STUB = """# 样例基组文件（占位；真实计算请换成完整 BASIS_MOLOPT）
H  DZVP-MOLOPT-GTH  DZVP-MOLOPT-GTH
 2
 0 0 0 2 1 1
      6.50000000   0.15432897  -0.04700000   0.00000000
      1.20000000   0.53532814   0.16200000   0.00000000
O  DZVP-MOLOPT-GTH  DZVP-MOLOPT-GTH
 2
 0 0 0 2 1 1
      9.40000000   0.15432897  -0.09900000   0.00000000
      2.10000000   0.53532814   0.24500000   0.00000000
"""

POT_STUB = """# 样例赝势文件（占位；真实计算请换成完整 GTH_POTENTIALS）
H GTH-PBE-q1 GTH-PBE
 1
 0.20000000    2    -4.17890044     0.72446331
O GTH-PBE-q6 GTH-PBE
 2
 0.24455430    2   -16.66721480     2.48731132
"""

# 最小波函数块存根：只用来验证 cont 工作流会注入 WFN_RESTART_FILE_NAME，
# 真实计算的 wfn 是二进制大文件，绝不能进样例。
WFN_STUB = "CP2K-WFN-STUB sample binary wavefunction placeholder\n"

GOOD_OUT = """ DBCSR| CPU Multiplication driver ............................................. XSMM
 GLOBAL| Run type ............................................................. ENERGY
 SCF WAVEFUNCTION OPTIMIZATION
  *** SCF run converged in    14 steps ***
 ENERGY| Total FORCE_EVAL ( QS ) energy [a.u.]:              -17.30512345678901
 PROGRAM ENDED AT 2026-01-01 00:00:00
"""

ABORTED_OUT = """ GLOBAL| Run type ............................................................. MD
  SCF run NOT converged
 ABORT
 PROGRAM ENDED AT 2026-01-01 00:00:00
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def main():
    for name, text in [
        ("cp2k.inp", CP2K_INP),
        ("coord.xyz", COORD_XYZ),
        ("BASIS_MOLOPT", BASIS_STUB),
        ("GTH_POTENTIALS", POT_STUB),
        ("geo_opt-pos-1.xyz", TRAJ_XYZ),
        ("cp2k-RESTART.wfn", WFN_STUB),
    ]:
        print(f"  [+] 母版样例: {write(MASTER / name, text).relative_to(SAMPLES)}")
    print(f"  [+] 合成输出 (正常结束): {write(CASES / 'finished.out', GOOD_OUT).relative_to(SAMPLES)}")
    print(f"  [+] 合成输出 (中途失败): {write(CASES / 'aborted.out', ABORTED_OUT).relative_to(SAMPLES)}")
    print("\n[√] 样例母版与合成输出已就绪，可运行: python samples/run_samples.py")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
