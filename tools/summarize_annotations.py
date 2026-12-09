"""汇总引言标注：算出每篇的词数、段落数、各要素出现的位置，再按小方向和发表类型统计分布。

用法:  python summarize_annotations.py <项目目录>
依赖:  仅标准库
读入:  data/annotations/<编号>.json、data/samples.csv、corpus/intro 或 corpus/text 下的文字
产出:  data/annotations_table.csv   每篇一行的汇总表
       data/intro_stats.md          统计结果（可公开：只含统计数字，不含原文）
"""
import csv, glob, json, os, statistics as st, sys
from collections import Counter, defaultdict

SUBS = {"A": "定位与状态估计", "B": "运动控制与操作学习", "C": "计算机视觉"}


def family(venue):
    v = venue.lower()
    if v.startswith("nature") or v.startswith("science"):
        return "综合类期刊"
    if "conference" in v or "science and systems" in v:
        return "会议"
    return "领域期刊"


def words_of(lines, ranges):
    return sum(len(" ".join(lines[a - 1:b]).split()) for a, b in ranges)


def load(root):
    samples = {r["编号"]: r for r in csv.DictReader(open(os.path.join(root, "data", "samples.csv"), encoding="utf-8-sig"))}
    rows = []
    for p in sorted(glob.glob(os.path.join(root, "data", "annotations", "*.json"))):
        a = json.load(open(p, encoding="utf-8"))
        cid = a["编号"]
        lines = open(os.path.join(root, "corpus", a["行号来源"], cid + ".txt"), encoding="utf-8").read().split("\n")
        pw = [words_of(lines, x["行"]) for x in a["段落"]]
        total = sum(pw) or 1

        def before(n):      # 第 n 段开始之前的文字占引言的百分比
            return None if n is None else round(100 * sum(pw[:n - 1]) / total)

        s = samples[cid]
        rows.append({
            "编号": cid, "简称": s["简称"], "小方向": s.get("小方向") or SUBS.get(cid[0], ""), "发表处": s["发表处"], "发表类型": family(s["发表处"]),
            "年份": s["年份"], "论文类型": a["论文类型"], "引言词数": total, "段落数": len(pw),
            "段均词数": round(total / len(pw)),
            "功能序列": " → ".join(x["主"] for x in a["段落"]),
            "第一句切入": a["第一句切入"], "缺口表述方式": a["缺口表述方式"], "缺口具体程度": a["缺口具体程度"],
            "缺口段": a["缺口段"], "缺口起始位置%": before(a["缺口段"]),
            "本文首次出现段": a["本文首次出现段"], "本文起始位置%": before(a["本文首次出现段"]),
            "贡献呈现形式": a["贡献呈现形式"], "贡献条数": a["贡献条数"], "贡献类型": "、".join(a["贡献类型"]),
            "贡献与缺口对应": a["贡献与缺口对应"], "与最接近工作的明确区分": a["与最接近工作的明确区分"],
            "量化结果类型": a.get("量化结果类型"), "提到开源": a["提到开源"],
            "首图类型": a["首图类型"], "首图在前两页": a["首图在前两页"], "引言引用条数": a["引言引用条数"],
            "文章结构段": a["文章结构段"], "独立相关工作章节": a["独立相关工作章节"], "相关工作位置": a["相关工作位置"],
            "引言内小节": "；".join(a["引言内小节"]),
            "值得借鉴的结构": a["值得借鉴的结构"], "新手易错而本文做对的地方": a["新手易错而本文做对的地方"] or "",
            "_labels": [(x["主"], x.get("次")) for x in a["段落"]], "_pw": pw,
        })
    return rows


def med(xs):
    xs = [x for x in xs if x is not None]
    return "—" if not xs else "%g" % st.median(xs)


def rng(xs):
    xs = [x for x in xs if x is not None]
    return "—" if not xs else "%g–%g" % (min(xs), max(xs))


def share(rows, key, val=True):
    n = sum(1 for r in rows if r[key] == val)
    return "%d/%d" % (n, len(rows))


def dist(rows, key):
    c = Counter(r[key] for r in rows)
    return "；".join("%s %d" % (k, v) for k, v in c.most_common())


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    return "\n".join(out)


def main(root):
    rows = load(root)
    pub = [k for k in rows[0] if not k.startswith("_")]
    with open(os.path.join(root, "data", "annotations_table.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=pub, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

    groups = [("全部", rows)]
    for key in ("小方向", "发表类型"):
        d = defaultdict(list)
        for r in rows:
            d[r[key]].append(r)
        groups += sorted(d.items())

    md = ["# 引言标注统计", "",
          "样本：%d 篇（%s）。数字由 `tools/summarize_annotations.py` 从 `data/annotations/` 生成。" % (
              len(rows), "；".join("%s %d" % (k, v) for k, v in Counter(r["小方向"] for r in rows).items())),
          "词数按标注给出的段落行号从提取文字中计数，不含摘要、图注和脚注；位置百分比指该段开始之前的文字占引言的比例。", ""]

    md += ["## 一、篇幅", "", table(
        ["分组", "篇数", "引言词数中位数", "词数范围", "段落数中位数", "段落数范围", "引用条数中位数"],
        [[g, len(rs), med([r["引言词数"] for r in rs]), rng([r["引言词数"] for r in rs]),
          med([r["段落数"] for r in rs]), rng([r["段落数"] for r in rs]), med([r["引言引用条数"] for r in rs])]
         for g, rs in groups]), ""]

    md += ["## 二、缺口与本文工作出现的位置", "", table(
        ["分组", "缺口段中位数", "缺口起始位置%中位数", "本文首次出现段中位数", "本文起始位置%中位数", "本文起始位置%范围", "缺口表述具体"],
        [[g, med([r["缺口段"] for r in rs]), med([r["缺口起始位置%"] for r in rs]),
          med([r["本文首次出现段"] for r in rs]), med([r["本文起始位置%"] for r in rs]),
          rng([r["本文起始位置%"] for r in rs]), share(rs, "缺口具体程度", "具体")] for g, rs in groups]), ""]

    md += ["## 三、贡献的呈现", "", table(
        ["分组", "列表", "段内叙述", "无显式表述", "贡献条数中位数", "贡献与缺口对应（是）", "点名区分最接近工作", "给出性能数字", "只给规模或设定数字", "引言正文提到开源"],
        [[g, share(rs, "贡献呈现形式", "列表"), share(rs, "贡献呈现形式", "段内叙述"), share(rs, "贡献呈现形式", "无显式表述"),
          med([r["贡献条数"] for r in rs]), share(rs, "贡献与缺口对应", "是"), share(rs, "与最接近工作的明确区分"),
          share(rs, "量化结果类型", "性能数字"), share(rs, "量化结果类型", "仅规模或设定数字"), share(rs, "提到开源")] for g, rs in groups]), ""]

    md += ["## 四、其他结构特征", "", table(
        ["分组", "有文章结构段", "有独立相关工作章节", "首图在前两页", "首图类型分布"],
        [[g, share(rs, "文章结构段"), share(rs, "独立相关工作章节"), share(rs, "首图在前两页"), dist(rs, "首图类型")]
         for g, rs in groups]), ""]

    md += ["## 五、分布", ""]
    for key in ("第一句切入", "缺口表述方式", "相关工作位置", "论文类型"):
        md += ["**%s**" % key, "", table(["分组", "分布"], [[g, dist(rs, key)] for g, rs in groups]), ""]

    # 各功能标签：出现在多少篇里、占多少篇幅
    md += ["## 六、各类段落的出现率与篇幅占比", "",
           "出现率 = 有至少一段以它为主功能或次功能的论文数；篇幅占比 = 以它为主功能的段落词数占全部引言词数的比例。", ""]
    labels = ["背景", "问题", "现状", "缺口", "思路", "方法要点", "结果预告", "贡献", "结构", "其他"]
    body = []
    sel = groups[:1] + [x for x in groups if x[0] in ("领域期刊", "会议", "综合类期刊")]
    for lab in labels:
        line = [lab]
        for g, rs in sel:
            has = sum(1 for r in rs if any(lab in pair for pair in r["_labels"]))
            w = sum(x for r in rs for x, (m, _) in zip(r["_pw"], r["_labels"]) if m == lab)
            tot = sum(sum(r["_pw"]) for r in rs)
            line.append("%d/%d，%d%%" % (has, len(rs), round(100 * w / tot)))
        body.append(line)
    md += [table(["标签"] + [g for g, _ in sel], body), ""]

    md += ["## 七、开头与结尾", ""]
    first = Counter(r["_labels"][0][0] for r in rows)
    last = Counter(r["_labels"][-1][0] for r in rows)
    md += ["- 第一段的主功能：" + "；".join("%s %d" % kv for kv in first.most_common()),
           "- 最后一段的主功能：" + "；".join("%s %d" % kv for kv in last.most_common()), ""]

    md += ["## 八、逐篇功能序列", "", table(
        ["编号", "简称", "发表类型", "词数", "段数", "功能序列"],
        [[r["编号"], r["简称"], r["发表类型"], r["引言词数"], r["段落数"], r["功能序列"]] for r in rows]), ""]

    with open(os.path.join(root, "data", "intro_stats.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("已汇总 %d 篇 → data/annotations_table.csv, data/intro_stats.md" % len(rows))


if __name__ == "__main__":
    main(sys.argv[1])
