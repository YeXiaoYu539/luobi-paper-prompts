"""从 PMC JATS 正文提取可复查的结构标记。离线建站使用已提交的索引即可。
复算示例 python tools/index_library.py <含 PMC编号.xml 的目录>
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "data" / "library"
FIELDS = ("ai", "ece", "mech", "climate", "bme")
# 仅统计能由 XML 直接观察的特征。名称、适用范围和边界同时展示在页面上。
LABELS = {
    "abstract": [
        ("figures", "摘要中出现阿拉伯数字"),
        ("percent", "摘要使用百分数"),
        ("we", "摘要中出现英文 we"),
    ],
    "intro": [
        ("paragraphs", "开篇至少分成三段"),
        ("cite", "开篇首段标有参考文献"),
        ("here", "开篇使用 Here 或 In this study 引入工作"),
    ],
    "related": [
        ("many", "开篇引用至少十条不同的文献记录"),
        ("cluster", "开篇有一段至少标出三条不同的文献记录"),
        ("contrast", "开篇出现 however、yet 或 nevertheless"),
    ],
    "method": [
        ("named", "正文设有英文方法或实验设计标题"),
        ("sub", "方法部分用二级小标题分节"),
        ("data", "设有数据或代码可用性标题"),
    ],
    "experiments": [
        ("charts", "正文包含至少四幅编号图"),
        ("multi", "正文至少一幅图的图注明示分图 a 与 b"),
        ("table", "正文设有表格"),
    ],
    "conclusion": [
        ("discuss", "正文设有 Discussion 标题或合并讨论节"),
        ("named", "正文单列 Conclusion 或 Conclusions 标题"),
        ("future", "正文末段出现 future 或 further"),
    ],
}
NOTES = {
    "abstract": "数字可能指样本规模、年份或结果。单看有无数字无法判断证据强弱。",
    "intro": "开篇取 Introduction 或 Main 的直接段落。无对应标题时取正文首组段落，Main 也可能包含部分结果。",
    "related": "统计开篇段落内明确标出的文献编号，连续引文范围仅计 XML 中逐条链接的编号。转折词也可能用于讨论其他问题。",
    "method": "按正文的 Methods、Materials and methods、Experimental 等标题识别。具体步骤也可能放在补充材料里。",
    "experiments": "按正文编号图和表格记录计数，补充文件不计。部分期刊把扩展图编入正文。分图字母按图注中的独立标记识别。",
    "conclusion": "统计正文标题和最后一段的英文词形，未单列结论的论文也可能在讨论中总结发现。关键词只供定位。",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inner(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def author_name(root):
    names = root.findall("./front/article-meta/contrib-group/contrib[@contrib-type='author']")
    first = names[0].find("name")
    if first is None:
        # 团体署名下还可能嵌套成员列表、机构、通信信息。
        group = names[0].find("collab")
        return (group.text or "").strip() if group is not None else ""
    full = " ".join(filter(None, (first.findtext("given-names"), first.findtext("surname"))))
    return full + (" 等" if len(names) > 1 else "")


def annotate(root):
    meta = root.find("./front/article-meta")
    body = root.find("./body")
    abstract = inner(meta.find("abstract"))
    sections = body.findall("sec")
    heads = [inner(s.find("title")).lower().strip().rstrip(".") for s in sections]
    opening = next((s for s, title in zip(sections, heads)
                    if title in ("introduction", "main")), None)
    first = opening.findall("p") if opening is not None else body.findall("p")
    if not first and sections:
        first = sections[0].findall("p")
    intro = " ".join(map(inner, first))
    refs = [{ref for a in p.findall('.//xref[@ref-type="bibr"]')
             for ref in a.get("rid", "").split()} for p in first]
    methods = [s for s, t in zip(sections, heads)
               if re.search(r"\bmethods?\b|^experimental|^study design", t)]
    headings = [inner(t).lower() for t in root.findall(".//sec/title")]
    figures = [fig for fig in body.findall(".//fig") if re.search(r"\d", inner(fig.find("label")))]
    captions = [inner(fig.find("caption")).lower() for fig in figures]
    paragraphs = body.findall("p") + [p for sec, h in zip(sections, heads)
                  if sec not in methods and not re.search(r"availab|supplement|online content|extended data|acknowledg", h)
                  for p in sec.findall("p") + sec.findall("sec/p")]
    ending = inner(paragraphs[-1]) if paragraphs else ""
    flags = {
        "abstract": [re.search(r"[0-9]", abstract), "%" in abstract, re.search(r"\bwe\b", abstract, re.I)],
        "intro": [len(first) >= 3, refs and refs[0], re.search(r"\b(here|in this study)\b", intro, re.I)],
        "related": [len(set().union(*refs)) >= 10, any(len(x) >= 3 for x in refs),
                    re.search(r"\b(however|yet|nevertheless)\b", intro, re.I)],
        "method": [methods, any(s.findall("sec/title") for s in methods),
                   any(re.search(r"(data|code).*availab|availab.*(data|code)", h) for h in headings)],
        "experiments": [len(figures) >= 4,
                        any(re.search(r"\ba\b", t) and re.search(r"\bb\b", t) for t in captions),
                        body.findall(".//table-wrap")],
        "conclusion": [any("discussion" in h for h in heads),
                       any(re.fullmatch(r"conclusions?", h) for h in heads),
                       re.search(r"\b(future|further)\b", ending, re.I)],
    }
    available = dict(abstract=bool(abstract), intro=bool(intro), related=bool(intro),
                     method=True, experiments=True, conclusion=bool(ending))
    return {chapter + "." + name: bool(value) if available[chapter] else None
            for chapter, labels in LABELS.items()
            for (name, _), value in zip(labels, flags[chapter])}


def inspect(folder, meta):
    root = ET.parse(folder / (meta["pmcid"] + ".xml")).getroot()
    assert root.findtext('.//article-id[@pub-id-type="doi"]').lower() == meta["doi"].lower()
    assert root.get("article-type") in ("research-article", "article", "brief-report", "report")
    return dict(meta, author=author_name(root), yes=annotate(root))


def main():
    folder = Path(sys.argv[1])
    snapshot = read(LIB / "index.json")
    for key, item in snapshot["items"].items():
        snapshot["items"][key] = inspect(folder, item)
    (LIB / "index.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
