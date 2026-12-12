"""从工科通用论文库及章节标注生成材料与能源子集，无需下载原文。"""
import json
from collections import Counter
from pathlib import Path
from statistics import median


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ROOT / "content" / "fields"
DATA = ROOT / "data" / "eng"
DIRECTIONS = ["材料", "能源"]
SECTIONS = {
    "abstract": "摘要",
    "related": "相关工作",
    "method": "方法",
    "experiments": "实验",
    "conclusion": "结论",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def applicable(rule, intro, sections):
    # 与 build_papers.py 的分母口径一致。工科库只保存命中编号，未保存分母编号。
    chapter = rule.split(".")[0]
    if chapter == "intro":
        return rule != "intro.order" or intro["缺口段"] is not None
    section = sections[SECTIONS[chapter]]
    return not section.get("不存在") and not (
        chapter == "related" and section.get("位置") == "无"
    )


def main():
    source = read(FIELDS / "eng" / "papers.json")
    papers = [p for p in source["papers"] if p["dir"] in DIRECTIONS]
    annotations = {}
    for paper in papers:
        pid = paper["id"]
        intro = read(DATA / "annotations" / f"{pid}.json")
        sections = read(DATA / "annotations_sections" / f"{pid}.json")
        if intro["编号"] != pid or sections["编号"] != pid:
            raise ValueError(f"{pid} 的标注编号不匹配")
        annotations[pid] = (intro, sections)

    rules = {}
    for key, rule in source["rules"].items():
        pool = {pid for pid, pair in annotations.items() if applicable(key, *pair)}
        if pool:
            rules[key] = {"yes": [pid for pid in rule["yes"] if pid in pool], "n": len(pool)}

    cites = [p["cites"] for p in papers]
    summary = {
        "field": "energy",
        "field_name": "材料与能源",
        "dirs": DIRECTIONS,
        "n": len(papers),
        "cites_sum": sum(cites),
        "cites_median": median(cites),
        "cites_date": source["summary"]["cites_date"],
        "cites_source": source["summary"]["cites_source"],
        "reviews_files": sum(bool(p["review"]) for p in papers),
        "reviews_with_items": sum(bool(p["review_items"]) for p in papers),
        "review_items": sum(p["review_items"] for p in papers),
        "vtype": Counter(p["vtype"] for p in papers),
        "dir": Counter(p["dir"] for p in papers),
    }
    target = FIELDS / "energy" / "papers.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    result = {"summary": summary, "papers": papers, "rules": rules}
    target.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(papers)} 篇论文，{len(rules)} 项统计，已生成 {target}")


if __name__ == "__main__":
    main()
