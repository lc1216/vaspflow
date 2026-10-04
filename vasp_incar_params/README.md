# VASP INCAR 参数数据集（vasp_incar_params）

从 [VASP Wiki](https://vasp.at/wiki/Category:INCAR_tag) 的 `Category:INCAR_tag` 抓取并整理的
**全部 INCAR 标签（INCAR tag / 参数）** 离线数据集，供本仓库（vaspflow-ui）在生成、校验、
补全 `INCAR` 文件时查询使用。

- 抓取时间：见 `incar_params.json` 里的 `source.fetched_utc`
- 参数数量：**613**（该分类只有主命名空间页面；分类里另有 1 个受保护的
  `Construction:NMAXFOCKAE and LMAXFOCKAE` 无法读取，已跳过）
- 每个参数的字段：`name`（标签名）、`type`（类型）、`default`（默认值）、
  `description`（一句话说明）、`available`（可用性/版本）、`incar_examples`（用法示例）、
  `body_markdown`（整理后的完整官方文档）、`wikitext`（原始 wikitext，保真备份）

## 目录内容

| 文件 | 说明 |
| --- | --- |
| <code>COMMON_TAGS.md</code> | **常用清单**（核心 72 个 + 扩展 303 个），按官方教程引用次数排序，日常写 INCAR 先看这个 |
| <code>common_tags.json</code> | 常用清单的机器可读版（core / extended 列表 + 每个标签的引用次数） |
| <code>incar_params.json</code> | 全量数据（含每个参数的完整 Markdown 正文与原始 wikitext），程序读取用 |
| <code>incar_params.csv</code> | 扁平索引（name / type / default / description / usage_refs / categories / url） |
| <code>INCAR_TAGS.md</code> | 全部 613 个标签的速查总表（Markdown 表格） |
| <code>tags/&lt;TAG&gt;.md</code> | 每个标签一份独立文档，含元数据表、INCAR 用法示例、官方说明 |
| <code>fetch_incar_params.py</code> | 生成脚本，可重复运行以更新数据集 |
| <code>.gitignore</code> | 忽略 `.cache/` 与 `__pycache__/` |
| <code>.cache/</code> | 原始 wikitext / 渲染 HTML / 教程页缓存（删除后可全量重抓） |

> **613 与 72 的关系**：`Category:INCAR_tag` 是"所有能写进 INCAR 的键"的全集（含
> `ML_*`、`ELPH_*`、`SELFEN_*` 这类专用模块的细节开关），共 613 个；而官方教程/操作类页面
> 里真正反复出现的只有 70 个左右。`COMMON_TAGS.md` 就是按这个口径筛出来的常用清单，
> 全量表则作为"遇到陌生键时查默认值和含义"的字典。

## 用法

### 1. 代码里查参数（推荐）

```python
import json
from pathlib import Path

data = json.loads(Path("vasp_incar_params/incar_params.json").read_text(encoding="utf-8"))
params = {p["name"]: p for p in data["params"]}

print(params["ENCUT"]["type"])        # [real]
print(params["ENCUT"]["default"])     # largest ENMAX in the POTCAR file
print(params["ISMEAR"]["default"])    # 1
print(params["ALGO"]["description"])  # Selects the electronic-minimization algorithm ...
```

只想拿轻量索引时读 `incar_params.csv`（注意是 `utf-8-sig`，Excel 可直接打开）：

```python
import csv
with open("vasp_incar_params/incar_params.csv", encoding="utf-8-sig") as fh:
    rows = {r["name"]: r for r in csv.DictReader(fh)}
```

### 2. 人看文档

- 想挑参数（推荐先看这个）：打开 [`COMMON_TAGS.md`](COMMON_TAGS.md)，核心 72 个标签按引用频次排好；
- 想查全部参数：打开 [`INCAR_TAGS.md`](INCAR_TAGS.md)，613 个标签按名称排序；
- 想看某个参数的全部说明和示例：打开 `tags/<TAG>.md`，例如
  [`tags/ENCUT.md`](tags/ENCUT.md)、[`tags/ISMEAR.md`](tags/ISMEAR.md)。

### 3. 只取常用标签

```python
import json
from pathlib import Path

common = json.loads(Path("vasp_incar_params/common_tags.json").read_text(encoding="utf-8"))
print(len(common["core"]), "个核心标签")        # 72
print(common["core"][:10])                      # ['ENCUT', 'IBRION', 'ALGO', ...]
print(common["usage_counts"]["ENCUT"])          # 23（教程引用次数）
```

### 4. 更新数据集

```pwsh
python fetch_incar_params.py              # 增量：只抓没缓存的页面，然后重建全部产物
python fetch_incar_params.py --refresh    # 全量重抓（wiki 更新后用）
python fetch_incar_params.py --offline    # 不联网，只用 .cache/ 重建文档、索引与常用清单
python fetch_incar_params.py --no-render  # 不调用 parse 接口，仅由 wikitext 转换
python fetch_incar_params.py --core-min 8 # 收紧“核心标签”阈值（默认 4）
python fetch_incar_params.py --no-usage   # 跳过教程统计，不生成常用清单
```

脚本只依赖 Python 标准库（`urllib` / `json` / `re` / `html` / `csv`），无需安装第三方包。

## 数据是怎么来的

1. `action=query&list=categorymembers&cmtitle=Category:INCAR_tag&cmnamespace=0` 枚举全部标签；
2. 批量取每页原始 wikitext（`prop=revisions&rvprop=content`）并写入 `.cache/wikitext/`；
3. 取 MediaWiki 渲染结果（`action=parse&prop=text`）并写入 `.cache/html/`，用来还原模板展开后的
   真实默认值、`{{NB}}` 提示框和表格；
4. 从 wikitext 的 `{{TAGDEF|NAME|TYPE|DEFAULT}}` / `{{DEF|...}}` 模板与渲染抬头中交叉提取
   `type` / `default`，再抽取 `Description:` 作为 `description`；
5. 把正文（渲染 HTML 优先，缺失时回退 wikitext）转成 Markdown，写出 `tags/*.md`、CSV、JSON 与总表；
6. 统计 `Category:Tutorials` + `Category:Howto` + `Category:Calculation setup` 共 114 个官方页面里
   每个标签被 `{{TAG|...}}` 引用的次数（缓存在 `.cache/usage/`），据此生成 `COMMON_TAGS.md`
   与 `common_tags.json`。

## 注意事项

- 内容版权归 **VASP Wiki** 所有，采用
  [GNU Free Documentation License 1.2](http://www.gnu.org/licenses/old-licenses/fdl-1.2.txt)。
  本数据集为本地检索副本，请在正式文档中引用原页面 URL（每个参数都带 `url` 字段）。
- 数据是抓取时点的快照；VASP 版本升级后建议用 `--refresh` 更新。
- `type` / `default` 是从官方页面模板与抬头推导的，个别标签的说明方式比较特殊，如与页面原文
  不一致，**以 `body_markdown` / `wikitext` 里的原文为准**。
- 常用清单的"引用次数"只反映官方文档里被提到的频繁程度，**不代表某个标签对具体计算的必要性**；
  阈值可用 `--core-min` 调整。分类个位数标签（如 `NICS`、`POMASS`）出现在核心表里属于正常现象。
- 标签名与文件名：文件名把空格和斜杠替换为下划线（如 `KERNEL_TRUNCATION/FACTOR` →
  `tags/KERNEL_TRUNCATION_FACTOR.md`），`incar_params.json` 中的 `name` 始终是真实标签名。
