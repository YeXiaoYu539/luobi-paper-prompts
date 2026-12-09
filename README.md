<h1 align="center">落笔 · 论文提示词手册</h1>

<p align="center"><b>照着顶刊，写论文、画图。</b></p>

<p align="center">
  <a href="https://yexiaoyu539.github.io/luobi-paper-prompts/"><b>打开网站 →</b></a>
  &nbsp;·&nbsp; 测试版 &nbsp;·&nbsp; 内容 CC BY 4.0 &nbsp;·&nbsp; 代码 MIT
</p>

<p align="center">
  <a href="https://yexiaoyu539.github.io/luobi-paper-prompts/"><img src="docs/images/home.jpg" width="900" alt="落笔首页：左边是标语和入口，右边是顶刊原图墙"></a>
</p>

<table align="center">
  <tr>
    <td align="center"><b>44</b> 篇<br><sub>高引论文</sub></td>
    <td align="center"><b>14</b> 个<br><sub>工科方向</sub></td>
    <td align="center"><b>9.8</b> 万<br><sub>合计被引</sub></td>
    <td align="center"><b>324</b> 条<br><sub>公开评审意见</sub></td>
    <td align="center"><b>16</b> 张<br><sub>顶刊原图</sub></td>
  </tr>
</table>

摘要、引言、相关工作、方法、实验、结论，每章一个复制即用的提示词。提示词里的每条规则，都来自对 Nature、Science、IEEE 等期刊和顶会高引论文的逐篇统计，以及公开评审里审稿人最常提的意见。把提示词连同你的材料交给 ChatGPT、Claude、DeepSeek 等智能体，它先读材料，缺什么再问你，然后帮你改好或写好这一章。

## 一个提示词，改好一章

选好投稿去向（会议、领域期刊、综合类期刊），点“复制提示词”，把红色虚线处换成你自己的内容即可。

<p align="center"><img src="docs/images/prompt.jpg" width="820" alt="引言页：提示词卡片，可切换完整版和一句话版，选择投稿去向"></p>

## 落笔前后

每章都有一段中文改写示例：左边是常见写法，右边是按提示词改过的，逐处标出改了什么、为什么改。

<p align="center"><img src="docs/images/before-after.jpg" width="820" alt="落笔前后对比：空泛的开头换成具体场景，模糊的缺口写成具体条件"></p>

## 每条规则都有出处

“44 篇里 41 篇明确写出贡献”这样的比例条，点开就能看到是哪些论文做到的；每章还挑了几篇不同方向的高引论文，讲它们这一章是怎么写的。

<p align="center"><img src="docs/images/evidence.jpg" width="820" alt="高引论文这样写（Active RIS、DeepSeek-R1、Segment Anything）和写法依据比例条"></p>

## 照着顶刊画图

图表页收了 16 张顶刊原图，分示意图、数据图、组合图。点开任意一张，可以把**原图、提示词和配色**一起复制给能生成图片的智能体，用你自己的数据画出同样风格的图。

<p align="center"><img src="docs/images/figures.jpg" width="820" alt="图表页：16 张顶刊原图的图片墙，每张附配色"></p>

## 论文库

规则从哪些论文里来，一篇篇列出：出处、被引、一句话介绍、各章可学之处，附出版方页面和公开评审文件的链接。可以按方向、发表类型、是否有公开评审筛选。

<p align="center"><img src="docs/images/papers.jpg" width="820" alt="论文库：44 篇论文的统计、期刊分布、筛选和论文卡片"></p>

## 两个领域，手机也好用

**工科通用**（默认，44 篇，覆盖机械、电气、电子、通信、人工智能、计算机视觉、控制与机器人、土木与交通、航空航天、生物医学工程、能源、材料、化工、环境 14 个方向）和**机器人与计算机视觉**（37 篇），页眉一键切换，停在同一章。医学、数学等领域筹备中。手机上照样能看、能复制；支持深色模式。

<p align="center"><img src="docs/images/mobile.jpg" width="820" alt="手机版：首页、引言页和图表页"></p>

<p align="center"><img src="docs/images/dark.jpg" width="820" alt="深色模式下的方法页"></p>

## 怎么用

1. 打开[网站](https://yexiaoyu539.github.io/luobi-paper-prompts/)，在页眉选领域，进入要写的那一章。
2. 选投稿去向，点“复制提示词”。
3. 连同你的草稿、笔记、数据一起发给你常用的智能体，按它的追问补充信息。
4. 用页面上的“用完后自己核对”清单检查一遍。

> 截图里的论文原图来自 CC BY 4.0 许可的论文，版权归原作者，出处见网站图表页。

---

# 开发者说明

目标：做一个按论文章节组织的"提示词手册"网站，帮助科研新手用自己的智能体把论文写好、把图画好。
当前阶段：已从 37 篇高引论文和 9 份公开评审中提炼出摘要、引言、相关工作、方法、实验、结论六个部分的写作规律，每部分起草了一个提示词，并做了图表页（第一批 16 张图样）和论文库。网站有两个领域：**工科通用**（默认，44 篇高引论文，覆盖 14 个工科方向，11 份公开评审）和**机器人与计算机视觉**（37 篇，9 份公开评审）。每个领域有首页、六个写作章节页和论文库，图表页两个领域共用；页眉的领域菜单可以切换，切换时停在同一章。下一步是用真实稿件测试。

### 网站

网站发布在 GitHub Pages：推送到 `main` 分支后，`.github/workflows/pages.yml` 会把 `prototype/` 里的页面、样式、图片和字体发布出去（不含 `prototype/src/` 和截图）。本地预览直接双击 `prototype/index.html`。

目前是测试版：提示词还没有用真实稿件测试；论文库里的一句话介绍和可学之处由智能体整理，还没有逐条人工核对。发现问题欢迎提 issue。

工科通用的论文原文没有放进 `corpus/`（共约 190 MB），需要时用 `tools/eng/build_corpus_general.py` 重新下载；其中 4 篇 Elsevier 论文出版方拒绝自动下载，已换成同领域的其他论文，部分论文只拿到预印本或作者稿，`data/eng/samples.csv` 里写明了版本。

### 许可

代码以 MIT 发布（`LICENSE`），其余内容以 CC BY 4.0 发布；图表页原图按原论文的 CC BY 4.0 许可使用，版权归原作者；字体按 SIL OFL 1.1。详见 `LICENSE-CONTENT.md`。

### 目录

| 路径 | 内容 | 能否公开 |
|---|---|---|
| `content/fields/<领域>/paper/<章节>.md` | 六个章节页的内容：`abstract` 摘要、`intro` 引言、`related` 相关工作、`method` 方法、`experiments` 实验、`conclusion` 结论。每页一个"修改与重写"提示词、它会做什么、核对清单、写法依据、前后对比（中文示例；旧的英文示例在 `content/fields/rcv/paper/_archive/英文示例版/`）。领域 `eng` 是工科通用，`rcv` 是机器人与计算机视觉；页面用的数据写在 ```page、```meters、```notes 等代码块里，```meters 每行第 4 列是规则键 | 可以 |
| `content/fields/<领域>/papers.json`、`meta.json` | 论文库数据：每篇论文的出处、被引、一句话介绍、可学之处，以及每条写法规则由哪些论文做到（由 `tools/build_papers.py` 从标注和 `meta.json` 生成）；`meta.json` 是本站自写的方向、显示名和一句话介绍 | 可以 |
| `content/site.json` | 领域列表、筹备中的领域、作者和社交账号、浏览量统计 | 可以 |
| `data/eng/` | 工科通用新增的 37 篇：样本表、引言和章节标注、评审批评整理，以及合并复用的 7 篇后算出的统计（`*_stats.md`、`review_items.csv`） | 可以 |
| `tools/eng/` | 工科通用的选样（`oa_fields.py`、`selection.json`）、下载（`build_corpus_general.py`、`retry.py`）和合并语料（`merge.py`）脚本 | 可以 |
| `content/_archive/` | 被替换掉的旧版本（八个分步提示词） | 可以 |
| `findings/intro_findings.md` | 从语料里总结出的引言写作规律和开关设计 | 可以 |
| `findings/smoke_test_intro.md`、`findings/smoke_test_sections.md` | 引言和其余五个部分提示词的试跑记录 | 可以 |
| `data/samples.csv` | 样本表：论文元数据、引用量、协议、下载地址 | 可以 |
| `data/annotation_scheme_intro.md` | 引言标注方案，可整份交给智能体执行 | 可以 |
| `data/annotation_scheme_reviews.md` | 评审文件分析方案 | 可以 |
| `data/annotation_scheme_sections.md` | 摘要、相关工作、方法、实验、结论的标注方案，可整份交给智能体执行 | 可以 |
| `data/annotations_sections/` | 37 篇论文这五个部分的结构标注（只记结构，不含原句） | 可以 |
| `data/sections_table.csv`、`data/sections_stats.md` | 五个部分的标注汇总表和统计 | 可以 |
| `data/annotations/` | 37 篇引言的结构标注（只记结构，不含原句） | 可以 |
| `data/annotations_table.csv`、`data/intro_stats.md` | 标注汇总表和统计 | 可以 |
| `data/review_notes/` | 9 份评审文件的批评整理（自写概括，不含原文） | 可以 |
| `data/review_items.csv`、`data/review_stats.md` | 评审批评逐条清单和统计 | 可以 |
| `data/extract_report.csv` | 文字提取报告 | 可以 |
| `prototype/index.html`、`prototype/rcv/` | 网站样张：根目录是工科通用，`rcv/` 是机器人与计算机视觉。首页 `index.html`。双击即可在浏览器打开，从这里进入其余各页 | 可以 |
| `prototype/abstract.html` 等六页 | 写作章节页：摘要、引言、相关工作、方法、实验、结论。写法依据的每一条都能点开看是哪些论文做到 | 可以 |
| `prototype/papers.html` | 论文库：37 篇论文的出处、被引、可学之处，可按方向、发表类型和写法规则筛选 | 可以 |
| `prototype/figures.html` | 网站样张：图表页。图片墙 + 详情，可复制图片、提示词、配色；图片已内嵌，双击即可打开 | 可以 |
| `content/figures/` | 图表页内容：第一批 16 张图的风格要点、配色、提示词（`figures_spec.py` → `build_prompts.py` → `figures.json`、`图样提示词.md`）和图片 `img/` | 可以（图片仅限 CC BY 论文，需署名） |
| `figures/初筛候选/` | 从 17 篇 CC 许可论文抽出的 58 张候选图的筛选页 | 仅本地 |
| `prototype/screenshots/` | 样张的电脑版和手机版截图（旧版截图在 `_archive/`） | 可以 |
| `docs/images/` | 本说明里的网站截图（截图中的论文原图按原论文的 CC BY 4.0 许可使用） | 可以 |
| `prototype/assets/`、`prototype/img/`、`prototype/fonts/` | 样式和脚本、图片、裁剪后的标题字体，由生成脚本输出 | 可以 |
| `prototype/src/`、`tools/build_site.py` | 样张的源文件（`shell.html` 页眉页脚、`section.html` 章节页、`figures.html` 图表页、`site.css` 和各页脚本）和生成脚本（生成九页、裁剪标题字体）。旧模板在 `prototype/src/_archive/`，旧生成脚本在 `tools/_archive/` | 可以 |
| `tools/extract_figures.py`、`tools/palette.py`、`tools/contact.py` | 从论文 PDF 裁出图片、提取配色、拼缩略总览 | 可以 |
| `tests/intro_smoke/`、`tests/sections_smoke/` | 试跑用的自写样稿、提示词和模型输出 | 可以 |
| `tools/` | 选样下载、文字提取、标注校验（`check_annotations.py`、`check_sections.py`）、汇总统计（`summarize_*.py`）脚本 | 可以 |
| `corpus/papers/` | 论文原文 PDF | **不可以，仅本地分析** |
| `corpus/reviews/`、`corpus/reviews_text/` | 公开的同行评议文件及其文字 | **不可以，仅本地分析** |
| `corpus/text/`、`corpus/intro/` | 提取出的全文和"摘要+引言"文字 | **不可以，仅本地分析** |

`corpus/` 已写入 `.gitignore`。对外发布的是统计规律、自己写的例子，以及 CC BY 许可论文里的原图（注明作者、出处和许可，标明"从原文裁切"）。不发布原文、非 CC BY 论文的图和评审文件。

### 重新生成

```
python tools/build_corpus.py .      # 核实元数据并下载，只用标准库
pip install pymupdf
python tools/extract_text.py .      # 提取文字
python tools/check_annotations.py .        # 校验标注文件
python tools/summarize_annotations.py .    # 生成标注汇总表和统计
python tools/summarize_reviews.py .        # 生成评审批评清单和统计
python tools/check_sections.py .           # 校验五个部分的标注
python tools/summarize_sections.py .       # 生成五个部分的汇总表和统计
```

标注和评审整理由智能体按 `data/annotation_scheme_*.md` 完成，需要人工抽查。五个部分的标注由六个智能体分批完成，"与摘要大段重复""方法小节数"等字段各批判断尺度不一，页面上没有使用。

引用量取自 OpenAlex，数值随时间变化，且通常与谷歌学术不一致，只用于相对比较。

论文库里的一句话介绍是自写的；可学之处来自智能体的标注，没有逐条人工核对，页面上已注明。生成章节页时会核对每条比例条的篇数与 `papers.json` 一致，不一致就报错。

样张的标题字体是思源宋体的裁剪版。重新生成需要 `pip install fonttools brotli`，并自行下载思源宋体 CN 的 SemiBold 和 Heavy 两个字重：

```
python tools/build_papers.py . content/fields/rcv/meta.json content/fields/rcv/papers.json content/figures/figures.json
python tools/eng/merge.py .                                         # 工科通用：先组装合并语料（需要本地 corpus/eng）
python tools/build_papers.py corpus/eng_merged content/fields/eng/meta.json content/fields/eng/papers.json content/figures/figures.json
python tools/build_site.py . prototype/src <思源宋体所在目录>      # 生成两个领域的全部页面，另需 pip install pillow
```
