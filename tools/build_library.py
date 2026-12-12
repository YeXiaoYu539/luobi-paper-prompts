"""从公开的导读、结构标记与图样记录构建领域论文库及六章内容。无需联网。"""
from collections import Counter
import json
from statistics import median

from index_library import FIELDS, LABELS, LIB, NOTES, ROOT, read
from showcase import INTRO_STYLES

CONTENT = ROOT / "content"
AREAS = CONTENT / "fields"
CHAPTERS = dict(abstract="摘要", intro="引言", related="相关工作", method="方法",
                experiments="实验", conclusion="结论")
PNAS = "Proceedings of the National Academy of Sciences"


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def summarize(summary, papers):
    cites = [p["cites"] for p in papers]
    dirs = Counter(p["dir"] for p in papers)
    summary.update(n=len(papers), dirs=list(dirs), dir=dirs, cites_sum=sum(cites),
                   cites_median=median(cites), vtype=Counter(p["vtype"] for p in papers),
                   reviews_files=sum(bool(p["review"]) for p in papers),
                   reviews_with_items=sum(bool(p["review_items"]) for p in papers),
                   review_items=sum(p["review_items"] for p in papers))


def update_original_fields(lookup):
    # 沿用两篇工科库期刊文章，加入两篇新研究。早期的写法统计保留原始分母。
    snapshot = read(LIB / "original-citations.json")
    eng_path = AREAS / "eng" / "papers.json"
    robot_path = AREAS / "rcv" / "papers.json"
    eng, robot = read(eng_path), read(robot_path)
    additions = read(LIB / "rcv.json")
    new = {row["id"] for row in additions}
    extra = {"AE03", "BM03"}
    rows = [p for p in robot["papers"] if p["id"] not in extra | new]
    rows += [dict(p, dir="运动控制与操作") for p in eng["papers"] if p["id"] in extra]
    rows.extend(make_paper(row, lookup[row["id"]], 0) for row in additions)
    robot["papers"] = rows
    for data, target in ((eng, eng_path), (robot, robot_path)):
        for paper in data["papers"]:
            if paper["id"] not in new:
                ref = snapshot["items"][paper["id"]]
                assert ref["doi"].lower() == paper["doi"].lower()
                paper["cites"] = ref["cites"]
        data["summary"].update(cites_date=snapshot["date"], cites_source=snapshot["source"])
        summarize(data["summary"], data["papers"])
        target.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return new


def make_paper(row, meta, nfig):
    pid = row["id"]
    examples = row.get("examples", {})
    notes = row["learn"]
    assert len(notes) >= 2 and set(notes) <= set(CHAPTERS.values()), pid
    assert all(CHAPTERS[ch] in notes for ch in examples), pid
    # 两条编辑导读直接呈现，详情包含所有已经核对的章节。
    learn = [[ch, notes[ch]] for ch in CHAPTERS.values() if ch in notes]
    title = meta["venue"]
    article = {key: meta[key] for key in ("doi", "pmcid", "title", "author", "venue", "year", "cites")}
    vtype = "综合类期刊" if title in {"Nature", "Science", "Science Advances", PNAS, "Nature Communications"} else "领域期刊"
    return dict(article, id=pid, name=row["name"], short=pid, dir=row["dir"], desc=row["desc"],
                vshort="PNAS" if title == PNAS else title, vtype=vtype, learn=learn,
                good=learn[:2], examples=examples, figs=nfig, review=None, review_items=0, arxiv="")


def make_figure(row, paper):
    pid, number = row["id"].split("_F")
    assert pid == paper["id"] and paper["pmcid"] in row["sourceUrl"]
    assert len(row["配色"]) >= 3 and len(row["风格要点"]) >= 2
    source = {"标题": paper["title"], "第一作者": paper["author"], "年份": str(paper["year"]),
              "发表处": paper["vshort"], "DOI": paper["doi"], "协议": "CC BY 4.0"}
    return dict(row, direction=paper["dir"], 出处=source, credit=f"原文图 {number}，PMC 原图，未裁切")


def make_chapter(guide, cid, revision, rules, size):
    chapter = CHAPTERS[cid]
    advice, check = guide["advice"][cid]
    name = guide["name"]
    before, after, reason = revision
    rows = []
    for code, label in LABELS[cid]:
        key = cid + "." + code
        r = rules[key]
        if r["n"] and r["yes"]:
            rows.append(f"{label}|{len(r['yes'])}|{r['n']}|{key}")
    assert rows, (name, cid)
    return f"""# {chapter}

~~~page
desc: {name}论文的{chapter}写法、来源与中文范例。{advice}
ref: 粘贴你想借鉴的论文{chapter}片段
ev_intro: 下列项目按论文 XML 的正文结构和词形自动统计，供查找范例。
ev_em: {name} · {size} 篇期刊论文
~~~

~~~prompt-short id={cid}
请根据我的材料撰写或润色{chapter}。{advice}沿用已有事实和术语，关键信息不足时先问我。
~~~

~~~prompt id={cid}
请帮我起草或修改一篇{name}论文的{chapter}，沿用原稿语言。

我的材料
【粘贴草稿、研究笔记或上传相关文件】

投稿去向：【期刊名称】
参考论文：【粘贴想借鉴的{chapter}片段】

第一步：核对可用材料
按本章需要查看{guide["inputs"]}。如果缺少会改变论断的关键信息，先向我确认。

第二步：组织本章
{advice}按研究内容决定详略。保留原文中的定义和引用，核对{guide["units"]}。{guide["boundary"]}。

第三步：给出改稿
给出完整的{chapter}，标明需要补证的地方。数据和文献只使用我提供的材料。
~~~

## 它会做什么
1. **查材料**：核对{guide["inputs"]}。
2. **理思路**：{advice}
3. **查依据**：{guide["boundary"]}。

## 用完后自己核对
1. {check}
2. {guide["units"]}是否与原始记录一致？
3. 关键判断能否在原稿、文献或数据中找到依据？

## 写法依据
~~~meters
{chr(10).join(rows)}
~~~
~~~caveat
{NOTES[cid]} 统计只描述这组论文。无法定位相应段落的记录不计入该项分母。
~~~

## 前后对比
本例为虚构课题“{guide["topic"]}”，设定与数值仅用于展示写法。

**修改前**

> ~~{before}~~①

**修改后**

> =={after}==①

~~~notes
1 | =改写要点 | {reason}
~~~
""".replace("~~~", "`" * 3)


def main():
    index = read(LIB / "index.json")
    lookup = index["items"]
    guides = read(LIB / "guides.json")
    revisions = read(LIB / "revisions.json")
    site = read(CONTENT / "site.json")
    areas = {f["id"]: f for f in site["fields"]}
    site["soon"] = [name for name in site["soon"] if name != "电子信息"]
    comparison_file = CONTENT / "writing" / "comparisons.json"
    comparisons = read(comparison_file)
    gallery = []
    selected = update_original_fields(lookup)
    for field in FIELDS:
        guide = guides[field]
        records = read(LIB / (field + ".json"))
        image_data = read(LIB / (field + "-figures.json"))
        counts = Counter(row["id"].split("_")[0] for row in image_data)
        papers = {}
        for row in records:
            pid = row["id"]
            assert pid not in selected, pid
            selected.add(pid)
            papers[pid] = make_paper(row, lookup[pid], counts[pid])
        assert len(papers) >= 30 and len({p["doi"].lower() for p in papers.values()}) == len(papers)
        assert all(sum(ch in p["examples"] for p in papers.values()) >= 3 for ch in CHAPTERS)
        summary = dict(field=field, field_name=guide["name"], cites_date=index["date"],
                       cites_source=index["source"], automatic=True)
        summarize(summary, papers.values())
        rules = {}
        for chapter, labels in LABELS.items():
            for suffix, _ in labels:
                key = chapter + "." + suffix
                checked = {pid: lookup[pid]["yes"][key] for pid in papers}
                rules[key] = {"yes": [k for k, value in checked.items() if value],
                              "n": sum(value is not None for value in checked.values())}
        folder = AREAS / field
        (folder / "paper").mkdir(parents=True, exist_ok=True)
        dump(folder / "papers.json", dict(summary=summary, papers=list(papers.values()), rules=rules))
        for chapter in CHAPTERS:
            md = make_chapter(guide, chapter, revisions[field][chapter], rules, len(papers))
            (folder / "paper" / (chapter + ".md")).write_text(md, encoding="utf-8")
        styles = {p["examples"]["intro"]["style"]: k for k, p in papers.items() if "intro" in p["examples"]}
        assert len(styles) >= 3 and set(styles) <= INTRO_STYLES.keys(), styles
        comparisons[field] = dict(topic=guide["topic"], versions={
            pid: guide["openings"][style] for style, pid in list(styles.items())[:3]})
        order = [image["id"] for image in image_data]
        assert len(set(order)) == len(order) >= 30, field
        areas[field]["gallery"] = order
        gallery.extend(make_figure(row, papers[row["id"].split("_")[0]]) for row in image_data)
        print(guide["name"], len(papers), "篇期刊论文，", len(order), "张原图")
    assert selected == lookup.keys()
    # 跨领域论文可同时出现在两个论文库，图数按全站实际收录量统计。
    originals = []
    for filename in ("figures.json", "engineering.json", "robot.json", "energy.json"):
        originals.extend(read(CONTENT / "figures" / filename))
    by_doi = Counter(f["出处"]["DOI"].lower() for f in originals + gallery)
    for field in ("eng", "rcv", "energy"):
        target = AREAS / field / "papers.json"
        source = read(target)
        for paper in source["papers"]:
            paper["figs"] = by_doi[paper["doi"].lower()]
        target.write_text(json.dumps(source, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    dump(CONTENT / "site.json", site)
    dump(comparison_file, comparisons)
    dump(CONTENT / "figures" / "library.json", gallery)


if __name__ == "__main__":
    main()
