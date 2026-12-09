"""汇总评审文件笔记：审稿人对写作与呈现的批评，按类别、针对部分、作者回应统计。

用法:  python summarize_reviews.py <项目目录>
依赖:  仅标准库
读入:  data/review_notes/<编号>.json
产出:  data/review_stats.md      统计与逐条清单（概括均为自写，不含评审原文）
       data/review_items.csv     逐条批评
"""
import csv, glob, json, os, sys
from collections import Counter

PARTS = ["标题", "摘要", "引言", "相关工作", "方法", "实验", "讨论与结论", "图表", "补充材料", "全文"]


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(out + ["| " + " | ".join(str(x) for x in r) + " |" for r in body])


def main(root):
    notes = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(root, "data", "review_notes", "*.json")))]
    items = [dict(x, 编号=n["编号"]) for n in notes for x in n["批评"]]
    with open(os.path.join(root, "data", "review_items.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["编号", "审稿人", "轮次", "类别", "针对部分", "概括", "作者回应", "如何修改"])
        for x in items:
            w.writerow([x["编号"], x["审稿人"], x["轮次"], x["类别"], "、".join(x["针对部分"]), x["概括"], x["作者回应"], x.get("如何修改") or ""])

    md = ["# 评审意见统计", "",
          "来源：%d 份公开的同行评议文件，共 %d 条写作与呈现类批评。由 `tools/summarize_reviews.py` 生成。" % (len(notes), len(items)),
          "只统计不补实验、改稿即可回应的意见；补实验类意见只计数。概括为自写，不含评审原文。", ""]

    md += ["## 一、各文件概况", "", table(
        ["编号", "审稿人数", "轮次", "写作类批评", "技术性意见", "技术性意见类型"],
        [[n["编号"], n["审稿人数"], n["轮次数"], len(n["批评"]), sum(n["技术性意见"].values()),
          "；".join("%s %d" % kv for kv in n["技术性意见"].items())] for n in notes]), ""]

    cat = Counter(x["类别"] for x in items)
    papers = {c: len({x["编号"] for x in items if x["类别"] == c}) for c in cat}
    md += ["## 二、批评类别", "", table(
        ["类别", "条数", "占比", "出现在几份文件"],
        [[c, v, "%d%%" % round(100 * v / len(items)), "%d/%d" % (papers[c], len(notes))] for c, v in cat.most_common()]), ""]

    part = Counter(p for x in items for p in x["针对部分"])
    md += ["## 三、针对的部分", "", "一条批评可针对多个部分。", "",
           table(["部分", "条数"], [[p, part[p]] for p in PARTS if part[p]] + [[p, v] for p, v in part.items() if p not in PARTS]), ""]

    md += ["## 四、类别与部分的交叉", "", table(
        ["类别"] + PARTS,
        [[c] + [sum(1 for x in items if x["类别"] == c and p in x["针对部分"]) or "" for p in PARTS] for c, _ in cat.most_common()]), ""]

    resp = Counter(x["作者回应"] for x in items)
    md += ["## 五、作者回应", "", table(["回应", "条数"], resp.most_common()), ""]

    for p in ("引言", "摘要", "标题"):
        sub = [x for x in items if p in x["针对部分"]]
        md += ["## 针对%s的批评（%d 条）" % (p, len(sub)), "", table(
            ["编号", "类别", "审稿人指出了什么", "作者回应", "如何修改"],
            [[x["编号"], x["类别"], x["概括"], x["作者回应"], x.get("如何修改") or "—"] for x in sub]), ""]

    md += ["## 审稿人明确肯定的写作优点", ""]
    md += ["- %s：%s" % (n["编号"], s) for n in notes for s in n["审稿人肯定的写作优点"]] + [""]
    md += ["## 各文件提炼的经验", ""]
    md += ["- %s：%s" % (n["编号"], s) for n in notes for s in n["对新手最有启发的三条"]] + [""]

    with open(os.path.join(root, "data", "review_stats.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print("已汇总 %d 份，%d 条 → data/review_stats.md, data/review_items.csv" % (len(notes), len(items)))


if __name__ == "__main__":
    main(sys.argv[1])
