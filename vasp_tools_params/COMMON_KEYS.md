# 常用键清单（按官方示例使用频率）

四套工具的完整清单在各自目录里；这里是总览与结论。

| 工具 | 收录键数 | 官方示例里用过的 | 清单 |
| --- | --- | --- | --- |
| Wannier90 | 248 | 168 | [`wannier90/COMMON_KEYS.md`](wannier90/COMMON_KEYS.md) · [`wannier90/common_keys.json`](wannier90/common_keys.json) |
| VTST | 42 | 13 | [`vtst/COMMON_KEYS.md`](vtst/COMMON_KEYS.md) · [`vtst/common_keys.json`](vtst/common_keys.json) |
| VASPsol | 26 | 5 | [`vaspsol/COMMON_KEYS.md`](vaspsol/COMMON_KEYS.md) · [`vaspsol/common_keys.json`](vaspsol/common_keys.json) |
| LOBSTER | 61 | 8 | [`lobster/COMMON_KEYS.md`](lobster/COMMON_KEYS.md) · [`lobster/common_keys.json`](lobster/common_keys.json) |

## 最常用的几个

- **Wannier90**：`mp_grid`(167)、`num_wann`(162)、`num_iter`(137)、`num_bands`(131)、`dis_win_max`(108)、`dis_froz_max`(102)、`dis_num_iter`(100)、`use_ws_distance`(79)、`search_shells`(72)、`dis_mix_ratio`(64)
- **VTST**：`EDIFF`(3)、`EDIFFG`(3)、`IBRION`(3)、`ICHAIN`(3)、`NSW`(3)、`POTIM`(3)、`IOPT`(2)、`IMAGES`(1)、`LCLIMB`(1)、`SdR`(1)
- **VASPsol**：`C_MOLAR`(1)、`EFERMI_ref`(1)、`ISOL`(1)、`LSOL`(1)、`R_ION`(1)
- **LOBSTER**：`cohpBetween`(2)、`cohpGenerator`(2)、`molecule`(1)、`basisFunctions`(1)、`cell`(1)、`COHPStartEnergy`(1)、`COHPEndEnergy`(1)、`includeOrbitals`(1)

## 统计口径

- **Wannier90**：wannier90 官方仓库里全部 .win 文件（examples + test-suite）
- **VTST**：VTST 官网提供的示例 INCAR（NEB / Dimer / Lanczos）
- **VASPsol**：VASPsol++ README 推荐的 INCAR 片段
- **LOBSTER**：用户手册 §2.2 示例 lobsterin + FAQ 里的输入片段；另统计手册正文/FAQ 的提及次数

次数 = 该键在多少份官方示例文件里被真正写过（Wannier90/VTST/VASPsol 为一次性统计；LOBSTER 另列“正文提及”作参考）；只反映官方文档的使用习惯，不代表对某个具体计算的必要性。

由 `fetch_tool_params.py` 与 `fetch_lobster.py` 共同维护（本文件由后者汇总重写）。
