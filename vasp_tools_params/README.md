# VASP 生态工具参数集（Wannier90 / VTST / VASPsol / LOBSTER）

把四套常用 VASP 工具（及插件）的**官方参数文档**整理成离线数据集，按各自官方文档的层级结构分目录存放；并额外提供**按官方示例使用频率排序的常用键清单**。

| 工具 | 参数数 | 层级组数 | 数据 | 常用键清单 |
| --- | --- | --- | --- | --- |
| [Wannier90](wannier90/WANNIER90.md) | 248 | 13 | [wannier90/wannier90_params.json](wannier90/wannier90_params.json) | [wannier90/COMMON_KEYS.md](wannier90/COMMON_KEYS.md) |
| [VTST](vtst/VTST.md) | 42 | 5 | [vtst/vtst_params.json](vtst/vtst_params.json) | [vtst/COMMON_KEYS.md](vtst/COMMON_KEYS.md) |
| [VASPsol](vaspsol/VASPSOL.md) | 26 | 5 | [vaspsol/vaspsol_params.json](vaspsol/vaspsol_params.json) | [vaspsol/COMMON_KEYS.md](vaspsol/COMMON_KEYS.md) |
| [LOBSTER](lobster/LOBSTER.md) | 61 | 2 | [lobster/lobster_params.json](lobster/lobster_params.json) | [lobster/COMMON_KEYS.md](lobster/COMMON_KEYS.md) |

LOBSTER 的资料来自官方 PDF（用户手册 / FAQ / CHANGELOG / 论文），由 `fetch_lobster.py` 生成，见 [`lobster/README.md`](lobster/README.md)。

## 先用哪个文件

| 你想做什么 | 打开 |
| --- | --- |
| 先搞清“我到底要写哪几个键” | [`COMMON_KEYS.md`](COMMON_KEYS.md)（总览）或各工具的 `COMMON_KEYS.md` |
| 查某个键的默认值/类型/官方说明 | 各工具的 `*_params.json` 或对应层级目录下的 `<键名>.md` |
| 看完整参数表（按官方层级分组） | [`ALL_TOOLS.md`](ALL_TOOLS.md) |
| 查 LOBSTER 的 `lobsterin` 关键词 | [`lobster/lobsterin/`](lobster/lobsterin/) |

## 目录结构

每个工具一个子目录，内部按官方文档的层级再分一级目录，每个参数一份 Markdown：

```text
vasp_tools_params/
├── wannier90/                # wannier90.x 的 seedname.win + postw90.x
│   ├── WANNIER90.md          # 参数总表（按官方 Keyword List 分组）
│   ├── wannier90_params.json # 全量数据（含正文）
│   ├── seedname_win/…        # System / Job Control / Disentanglement …
│   └── postw90/
├── vtst/                     # 过渡态工具
│   ├── VTST.md
│   ├── neb/…  dimer/…  lanczos/…  optimizers/…  dymmat/…
└── vaspsol/                  # 隐式溶剂化 / 电解质
    ├── VASPSOL.md
    ├── general/…  cavity/…  solvent/…  electrolyte/…  constant_potential/…
```

每个层级目录里的 `_INDEX.md` 列出该层所有参数（含默认值/类型/一句话说明）。

## 背景：为什么是这些层级

- **Wannier90** 的 `seedname.win` 参数在官方文档里分成两类：`wannier90.x` 按 Keyword List 划分为 System / Projection / Job Control / Disentanglement / Wannierise / Post-Processing，`postw90.x` 按功能模块划分为 Global variables / DOS / kpath / kslice / berry / Gyrotropic / BoltzWann / Generic Band Interpolation，目录即照此划分（因此是「程序 → 小节」两级）。
- **VTST** 的 INCAR 参数按“方法族”组织：NEB、Dimer、Lanczos、Optimizers、Dynamical Matrix；`ICHAIN` 等参数被多个方法共用，会在每个用到它的方法目录里各出现一次，条目里标了 `归属`（VTST 参数 / VASP 标准标签）。
- **VASPsol** 的 INCAR 参数按官方 README 的五个小节组织：General、Cavity definition、Solvent specification、Electrolyte specification、Constant potential calculations；部分参数只在 `ISOL=1`（线性局部模型）或 `ISOL=2`（非线性非局部模型）下有效，已记录在各自的“适用条件”里。
- **LOBSTER**（另一个后处理程序，资料来自官方 PDF）按用户手册的层级：`lobsterin` 关键词分 Standard commands / For experts only，另有输出文件、FAQ、CHANGELOG 与论文；见 [`lobster/README.md`](lobster/README.md)。

## 常用键清单是怎么来的

不是按“文档里被提到几次”，而是统计**官方示例文件里是否真的写了它**：

- Wannier90：官方仓库里全部 `.win` 文件（examples + test-suite，共 170 个）
- VTST：官网挂出的示例 INCAR（NEB / Dimer / Lanczos）
- VASPsol：README 推荐的 INCAR 片段

次数 = 该键出现在多少份示例文件里。这样得到的清单直接回答“想跑一次典型计算，最少要写哪几个键”。

## 与 vasp_incar_params 的关系

- [`../vasp_incar_params/`](../vasp_incar_params/) 是 **VASP 本体**的 INCAR 标签全集（613 个），例如接口开关 `LWANNIER90`、`LWANNIER90_RUN`、`KPAR`、`SPRING` 都在那里。
- 本目录是**外挂工具自己的**参数：`LCLIMB`、`LSOL`、`EB_K`、`ICHAIN` 这类在 VASP Wiki 分类里查不到（已用 API 逐条核对过），只有工具官网/README 才有。
- 两者配合使用：VASP 侧用 `LWANNIER90`/`LWANNIER90_RUN` 触发接口，工具侧用 `seedname.win` 里的 `num_wann`/`dis_win_min` 等控制行为；VTST 的 NEB 也是 VASP 侧 `IMAGES`/`IBRION` 配合 VTST 的 `LCLIMB`/`IOPT`。仓库现有代码里出现的标签都能在本目录或 `vasp_incar_params/` 里查到。

## 更新

```pwsh
python fetch_tool_params.py              # 增量更新（含官方示例使用频率统计）
python fetch_tool_params.py --refresh    # 全部重抓
python fetch_tool_params.py --offline    # 不联网，用 .cache/ 重建
python fetch_tool_params.py --tool vtst  # 只更新某一个工具

python fetch_lobster.py                  # LOBSTER：读官方 PDF → 生成 lobster/
python fetch_lobster.py --offline        # 用已缓存的 PDF 文本重建
python fetch_lobster.py --pdf-dir DIR    # 指定 PDF 目录
```

`fetch_tool_params.py` 会下载 wannier90 官方源码包（约 220 MB）统计示例使用频率，缓存为 `.cache/wannier90_examples.tar.gz`，之后 `--offline` 可复用。
`fetch_lobster.py` 依赖同目录的 `pdf_text.py`（纯标准库 PDF 文本提取）。

## 注意

- 内容版权归各项目所有：Wannier90（GPL）、VTST（见官网）、VASPsol（Apache-2.0）。本目录是本地检索副本，请以官方页面为准并引用原文。
- 参数值是抓取时点的快照；工具版本升级后请用 `--refresh` 更新。
- Wannier90 正文里的公式保留为 `$...$` / `$$...$$`（原始 LaTeX）。
- **字段缺失说明**：VTST 与 VASPsol 的官方文档没有给出参数“类型”，因此这两套的 `类型` 字段大多为空（VTST 的 NEB 表有类型，已填上）；Wannier90 官方文档对“无默认值”的参数写作 `No default`，也照原样保留。空值不代表抓取失败。
