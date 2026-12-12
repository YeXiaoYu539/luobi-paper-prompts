"""合并工科库原有样本、独立全文标注和 OpenAlex 快照。仅依赖仓库中的公开数据。"""
from collections import Counter
from pathlib import Path
from statistics import median
import json

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
DATA = ROOT / "data" / "energy"
FIELDS = CONTENT / "fields"
CHAPTERS = {"intro": "引言", "abstract": "摘要", "related": "相关工作",
            "method": "方法", "experiments": "实验", "conclusion": "结论"}
# 首批论文保留原有全部标注。下列条目在后续纳入的每篇论文中也有检查。
CHECKED = set("""abstract.cmp abstract.number abstract.gap intro.contrib intro.gap intro.closest
related.fair related.group related.closest method.fig method.titles method.assume
experiments.failure experiments.ablation experiments.variance
conclusion.impact conclusion.number conclusion.limits""".split())
DIRECTIONS = {"MS01": "计算材料", "MS02": "计算材料", "MS03": "结构材料",
              "EN01": "电催化制氢", "EN02": "钠离子电池", "EN03": "能源系统",
              "EC07": "能源系统", "EC08": "能源系统"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def annotated_paper(row):
    key = row["id"]
    assert set(row["learn"]) == set(CHAPTERS.values()) and row["examples"], key
    assert set(row["examples"]) <= CHAPTERS.keys() and set(row["yes"]) <= CHECKED, key
    paper = {k: row[k] for k in ("id", "doi", "pmcid", "title", "year", "author", "name",
                                  "venue", "dir", "desc", "examples")}
    learn = [[ch, row["learn"][ch]] for ch in CHAPTERS.values()]
    # 精选栏优先展示可跳转的范例，其余章节在详情里查阅。
    featured = [CHAPTERS[ch] for ch in row["examples"]]
    good = sorted(learn, key=lambda pair: pair[0] not in featured)[:2]
    return dict(paper, short=key, vshort=row["venue"], vtype="综合类期刊",
                learn=learn, good=good, arxiv="", review=None, review_items=0)


def main():
    eng = read(FIELDS / "eng" / "papers.json")
    original = [p for p in eng["papers"] if p["id"] in DIRECTIONS]
    old = {p["id"] for p in original}
    assert len(old) == 6
    extra = [item for group in ("materials", "storage", "conversion") for item in read(DATA / (group + ".json"))]
    citations = read(DATA / "citations.json")
    papers = original + [annotated_paper(row) for row in extra]
    assert len(papers) >= 30 and len({p["doi"].lower() for p in papers}) == len(papers)
    assert not {p["doi"].lower() for p in eng["papers"]} & {p["doi"].lower() for p in extra}
    assert len(papers) == len({p["id"] for p in papers}) == len(citations["items"])
    images = read(CONTENT / "figures" / "energy.json")
    counts = Counter(f["id"].split("_")[0] for f in images)
    assert set(counts) <= {p["id"] for p in papers}
    for p in papers:
        key = p["id"]
        p["dir"] = DIRECTIONS.get(key, p["dir"])
        record = citations["items"][key]
        assert record["doi"].lower() == p["doi"].lower()
        p.update(cites=record["cites"], figs=counts[key])
    # 工科库首批六篇的六章均有内容，且引言均记录了缺口段。
    rules = {}
    for key, rule in eng["rules"].items():
        yes = [pid for pid in rule["yes"] if pid in old]
        if key in CHECKED:
            yes.extend(p["id"] for p in extra if key in p["yes"])
        rules[key] = {"yes": yes, "n": len(papers) if key in CHECKED else len(original)}
    assert CHECKED <= rules.keys()
    cites = [p["cites"] for p in papers]
    by_dir = Counter(p["dir"] for p in papers)
    summary = {
        "field": "energy", "field_name": "材料与能源", "dirs": list(by_dir),
        "n": len(papers), "cites_sum": sum(cites), "cites_median": median(cites),
        "cites_date": citations["date"], "cites_source": citations["source"],
        "reviews_files": sum(bool(p["review"]) for p in papers),
        "reviews_with_items": sum(bool(p["review_items"]) for p in papers),
        "review_items": sum(p["review_items"] for p in papers),
        "vtype": Counter(p["vtype"] for p in papers), "dir": by_dir,
    }
    result = {"summary": summary, "papers": papers, "rules": rules}
    target = FIELDS / "energy" / "papers.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
