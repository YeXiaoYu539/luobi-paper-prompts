"""构建可按论文章节浏览的写作范例和图样。"""
import json
from html import escape
from pathlib import Path


INTRO_STYLES = {
    "scene": "现实场景", "gap": "方法瓶颈", "question": "科学问题",
    "contrast": "质疑假设", "opportunity": "技术机会",
}

FIGURE_BRIEFS = {
    "示意图": "请参考附图的构图和视觉风格，用我的内容画一张论文示意图。按实际关系组织信息，布局由你安排，尽量交付可编辑的 PPT。\n我的内容：【粘贴说明或附上草图】",
    "数据图": "请借鉴附图的视觉风格，用我提供的真实数据绘制论文图。根据数据和表达目的选择合适的图形，保留单位与不确定性。\n数据和想说明的问题：【粘贴或上传】",
    "组合图": "请参考附图的信息层次和排版，把我提供的素材与真实数据组织成一张论文组合图。根据内容安排子图，尽量交付可编辑的 PPT。\n我的材料和表达重点：【粘贴或上传】",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def writing_library(root, field):
    content = Path(root) / "content"
    legacy = content / "writing" / (field["id"] + ".json")
    examples = read(legacy) if legacy.exists() else {}
    papers = {paper["id"]: paper for paper in field["D"]["papers"]}
    # 共有语料只存一份，用本领域论文库确定名称、方向、出处和排序。
    intro = {}
    preferred = []
    for path in sorted((content / "intro").glob("*.json")):
        for item in read(path):
            if item["id"] in intro:
                raise ValueError("引言范例重复：" + item["id"])
            item["style"] = INTRO_STYLES[item["style"]]
            intro[item["id"]] = item
            if path.stem == field["id"]:
                preferred.append(item["id"])
    examples["intro"] = [intro[key] for key in dict.fromkeys(preferred + list(intro)) if key in papers]
    # 新论文的范例与标注保存在同一记录中，每章首屏优先覆盖不同方向。
    fresh = {}
    for paper in papers.values():
        for chapter, entry in paper.get("examples", {}).items():
            item = dict(entry, id=paper["id"])
            if chapter == "intro":
                item["style"] = INTRO_STYLES[item["style"]]
            fresh.setdefault(chapter, []).append(item)
    for chapter, entries in fresh.items():
        seen = set()
        first, rest = [], []
        for item in entries:
            group = item["id"][:2] if field["id"] == "energy" else papers[item["id"]]["dir"]
            (rest if group in seen else first).append(item)
            seen.add(group)
        examples[chapter] = first + examples.get(chapter, []) + rest
    if set(examples) != {"abstract", "intro", "related", "method", "experiments", "conclusion"}:
        raise ValueError(f"{field['id']} 缺少写作章节")
    for chapter, items in examples.items():
        keys = [item["id"] for item in items]
        if not keys or len(keys) != len(set(keys)) or not set(keys) <= papers.keys():
            raise ValueError(f"{field['id']}/{chapter} 缺少范例、论文不存在或编号重复")
    return examples


def comparison_html(comparison, items):
    labels = {item["id"]: item["style"] for item in items}
    versions = "".join(
        f'<article><h3>{escape(labels[key])}</h3><p>{escape(passage)}</p>'
        f'<button class="adopt" data-example="{key}">借鉴这种写法</button></article>'
        for key, passage in comparison["versions"].items()
    )
    return f"""<button class="compare-open" aria-haspopup="dialog">同一课题，三种开头 ↗</button>
    <dialog id="compare" aria-labelledby="compare-title">
      <button class="dismiss" aria-label="关闭对照">×</button>
      <h2 class="s6" id="compare-title">{escape(comparison["topic"])}</h2>
      <p>以下是同一假设课题的三段开头，均由落笔编写。</p>
      <div class="compare-grid">{versions}</div>
    </dialog>"""


def options(values, default):
    return "<option value=\"\">" + default + "</option>" + "".join(
        f"<option>{escape(value)}</option>" for value in dict.fromkeys(values)
    )


def examples_html(items, chapter, papers):
    cards = []
    styles = []
    sources = [papers[item["id"]] for item in items]
    for item, paper in zip(items, sources):
        key = paper["id"]
        style = item["style"]
        styles.append(style)
        analysis = item.get("analysis") or dict(paper["learn"])[chapter]
        title = escape(item["title"])
        label = escape(paper["name"] or paper["short"])
        venue = escape(paper["vshort"])
        url = "https://doi.org/" + escape(paper["doi"]) if paper["doi"] else "https://arxiv.org/abs/" + escape(paper["arxiv"])
        cards.append(f"""<article class="sample" id="sample-{key}" data-key="{key}" data-style="{escape(style)}" data-dir="{escape(paper['dir'])}" data-kind="{escape(paper['vtype'])}" data-hint="{escape(item['hint'])}">
  <div class="sample-tag"><b>{escape(style)}</b><span>{escape(paper['dir'])}</span></div>
  <h3 class="s6">{title}</h3>
  <p class="sample-text">{escape(item['example'])}</p>
  <a class="sample-source" href="papers.html#{key}" title="{escape(paper['title'])}"><b>{label}</b> <span>{venue} · {paper['year']}</span></a>
  <div class="sample-actions">
    <button class="analyze" aria-haspopup="dialog" aria-label="查看{label}的写法分析">看拆解</button>
    <button class="adopt" aria-pressed="false">借鉴这种写法</button>
  </div>
  <template>
    <h2 class="s6" id="analysis-title">{title}</h2>
    <h3>落笔示例</h3><p class="passage">{escape(item['example'])}</p>
    <h3>原论文怎么写</h3><p>{escape(analysis)}</p>
    <h3>用到自己的论文里</h3><p>{escape(item['hint'])}</p>
    <div class="original"><a href="{url}" target="_blank" rel="noopener">{escape(paper['title'])} ↗</a>
    <span>{escape(paper['author'])} · {venue} · {paper['year']}</span><a href="papers.html#{key}">论文库 · 写法导读 →</a></div>
  </template>
</article>""")
    return {
        "SAMPLES": "\n".join(cards),
        "DIRECTIONS": options([p["dir"] for p in sources], "全部方向"),
        "KINDS": options([p["vtype"] for p in sources], "全部发表类型"),
        "STYLES": "".join(f'<button data-style="{escape(s)}" aria-pressed="false">{escape(s)}</button>'
                          for s in dict.fromkeys(styles)),
    }


def load_figures(root):
    folder = Path(root) / "content" / "figures"
    tags = read(folder / "tags.json")
    figures = read(folder / "figures.json") + read(folder / "energy.json")
    for collection in ("engineering.json", "robot.json", "library.json"):
        figures.extend(read(folder / collection))
    if len(set(f["id"] for f in figures)) != len(figures):
        raise ValueError("图样编号重复")
    for figure in figures:
        if figure["id"] in tags:
            figure.update(tags[figure["id"]])
            figure["credit"] = "从原文裁切"
        figure["brief"] = FIGURE_BRIEFS[figure["大类"]]
        figure["image"] = figure["id"] + (".jpg" if figure.get("sourceUrl") else ".webp")
        figure.pop("提示词", None)
    return figures


def field_figures(figures, field):
    picks = field["gallery"]
    index = {fig["id"]: fig for fig in figures}
    featured = set(picks)
    remaining = [key for key in index if key not in featured]
    return [dict(index[key], featured=key in featured) for key in picks + remaining]
