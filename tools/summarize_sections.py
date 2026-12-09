"""汇总章节标注（摘要、相关工作、方法、实验、结论），生成 data/sections_stats.md 和 data/sections_table.csv。
用法: python summarize_sections.py <项目目录>
"""
import csv, glob, json, os, statistics, sys
from collections import Counter

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
meta = {r["编号"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "samples.csv"), encoding="utf-8-sig"))}
A = {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "annotations_sections", "*.json"))):
    a = json.load(open(p, encoding="utf-8")); A[a["编号"]] = a


def venue(cid):
    v = meta[cid]["发表处"]
    if any(k in v for k in ("Nature", "Science")): return "综合类期刊"
    if any(k in v for k in ("Conference", "Robotics: Science and Systems", "International Conference")): return "会议"
    return "领域期刊"


L = []
def out(s=""): L.append(s)
def have(sec):
    return {k: a[sec] for k, a in A.items() if not a[sec].get("不存在") and not (sec == "相关工作" and a[sec].get("位置") == "无")}
def frac(d, key, val=True):
    n = sum(1 for o in d.values() if o.get(key) == val); return n, len(d)
def line(label, n, N): out("| %s | %d / %d | %.0f%% |" % (label, n, N, 100 * n / N if N else 0))
def med(xs): xs = [x for x in xs if isinstance(x, (int, float))]; return statistics.median(xs) if xs else None
def by_venue(d, f):
    g = {}
    for k, o in d.items(): g.setdefault(venue(k), []).append(f(o))
    return "；".join("%s %s（%d 篇）" % (v, med(xs), len(xs)) for v, xs in sorted(g.items()))
def dist(d, key):
    c = Counter(o.get(key) for o in d.values()); return "，".join("%s %d" % kv for kv in c.most_common())

out("# 章节标注统计（摘要、相关工作、方法、实验、结论）"); out()
out("样本 %d 篇。发表处分组：%s。" % (len(A), "，".join("%s %d" % kv for kv in Counter(venue(k) for k in A).most_common()))); out()

d = have("摘要")
out("## 摘要（%d 篇）" % len(d)); out()
out("- 词数中位数 %s；按发表处：%s" % (med([o["词数"] for o in d.values()]), by_venue(d, lambda o: o["词数"])))
out("- 句数中位数 %s" % med([o["句数"] for o in d.values()]))
out("- 第一句切入：" + dist(d, "第一句切入"))
out("- 本文首次出现在第几句：中位数 %s；按发表处：%s" % (med([o["本文首次出现句"] for o in d.values()]), by_venue(d, lambda o: o["本文首次出现句"])))
out("- 结尾句：" + dist(d, "结尾句"))
seq = Counter()
for o in d.values():
    s = []
    for x in o["句子功能"]:
        if not s or s[-1] != x: s.append(x)
    seq[" → ".join(s)] += 1
out("- 最常见的句子功能序列（相邻重复合并）：" + "；".join("%s（%d）" % kv for kv in seq.most_common(5)))
adj = Counter(w.lower() for o in d.values() for w in o["空泛形容词"])
out("- 无支撑的空泛形容词：%d 篇出现过；常见：%s" % (sum(1 for o in d.values() if o["空泛形容词"]), "，".join("%s %d" % kv for kv in adj.most_common(8))))
out(); out("| 做法 | 篇数 | 占比 |"); out("|---|---|---|")
for k in ("含缺口", "含量化结果", "结果有比较对象或条件", "提到开源"): line(k, *frac(d, k))
line("含方法句", sum(1 for o in d.values() if "方法" in o["句子功能"]), len(d))
line("含意义句", sum(1 for o in d.values() if "意义" in o["句子功能"]), len(d))
line("量化数字 ≥ 2 个", sum(1 for o in d.values() if o["量化数字个数"] >= 2), len(d))
out()

d = have("相关工作")
allrw = {k: a["相关工作"] for k, a in A.items()}
out("## 相关工作（有相关工作内容的 %d 篇）" % len(d)); out()
out("- 位置（全部 %d 篇）：%s" % (len(allrw), dist(allrw, "位置")))
out("- 组织方式：" + dist(d, "组织方式"))
out("- 类别数中位数 %s；词数中位数 %s；引用条数中位数 %s" % (med([o["类别数"] for o in d.values()]), med([o["词数"] for o in d.values()]), med([o["引用条数"] for o in d.values()])))
out("- 每类末尾说明与本文的关系：" + dist(d, "每类末尾说明与本文的关系"))
out("- 先肯定再指出不足：" + dist(d, "先肯定再指出不足"))
out(); out("| 做法 | 篇数 | 占比 |"); out("|---|---|---|")
line("按方法类别或问题组织（不逐篇罗列）", sum(1 for o in d.values() if o["组织方式"] in ("按方法类别", "按问题或任务")), len(d))
line("每类末尾说明与本文的关系（是或部分）", sum(1 for o in d.values() if o["每类末尾说明与本文的关系"] in ("是", "部分")), len(d))
line("点名最接近的工作并说明差别", *frac(d, "点名最接近的工作并说明差别"))
line("有小标题", *frac(d, "有小标题"))
out()

d = have("方法")
out("## 方法（%d 篇）" % len(d)); out()
out("- 词数中位数 %s；小节数中位数 %s" % (med([o["词数"] for o in d.values()]), med([o["小节数"] for o in d.values()])))
for k in ("小节标题", "关键设计给出理由", "公式数量", "实现细节位置", "超参数给出"): out("- %s：%s" % (k, dist(d, k)))
out(); out("| 做法 | 篇数 | 占比 |"); out("|---|---|---|")
for k in ("开头先给全貌", "有总览图", "总览图在方法开头附近", "先定义问题和符号", "明说假设或适用条件", "有算法框或伪代码"): line(k, *frac(d, k))
line("关键设计给出理由（多数）", *frac(d, "关键设计给出理由", "多数"))
line("小节标题描述性", *frac(d, "小节标题", "描述性"))
out(); out("理由的写法（逐篇）："); out()
for k, o in d.items(): out("- %s：%s" % (k, o["理由的写法"]))
out()

d = have("实验")
out("## 实验（%d 篇）" % len(d)); out()
out("- 词数中位数 %s；对比基线数中位数 %s；表格数中位数 %s；图数中位数 %s" % tuple(med([o[k] for o in d.values()]) for k in ("词数", "对比基线数量", "表格数", "图数")))
for k in ("报告方差或重复次数", "结果段先给结论再给数字", "结果有解释原因", "每个实验对应一个主张或贡献"): out("- %s：%s" % (k, dist(d, k)))
out(); out("| 做法 | 篇数 | 占比 |"); out("|---|---|---|")
line("开头列出要回答的问题或实验目标", *frac(d, "开头列出要回答的问题或实验目标"))
line("实验设置四项齐全", sum(1 for o in d.values() if all(o["实验设置"].values())), len(d))
for k in ("数据集或场景", "对比基线", "评价指标", "实现或硬件细节"): line("设置含" + k, sum(1 for o in d.values() if o["实验设置"].get(k)), len(d))
for k in ("基线选择有理由", "有消融实验", "有真实世界或实物实验", "报告运行时间或计算量", "展示失败案例或局限"): line(k, *frac(d, k))
line("报告方差或重复次数（是或部分）", sum(1 for o in d.values() if o["报告方差或重复次数"] in ("是", "部分")), len(d))
line("结果段先给结论再给数字（多数）", *frac(d, "结果段先给结论再给数字", "多数"))
line("结果有解释原因（多数）", *frac(d, "结果有解释原因", "多数"))
line("每个实验对应一个主张（是）", *frac(d, "每个实验对应一个主张或贡献", "是"))
out()

d = have("结论")
out("## 结论（有结论或讨论节的 %d 篇）" % len(d)); out()
out("- 词数中位数 %s；按发表处：%s" % (med([o["词数"] for o in d.values()]), by_venue(d, lambda o: o["词数"])))
out("- 段数中位数 %s" % med([o["段数"] for o in d.values()]))
out("- 局限：%s；局限所在：%s" % (dist(d, "局限"), dist(d, "局限所在")))
out("- 标题：" + dist(d, "标题"))
out(); out("| 做法 | 篇数 | 占比 |"); out("|---|---|---|")
for k in ("复述做了什么", "关键结果数字", "意义或影响", "局限", "未来工作"): line("内容含" + k, sum(1 for o in d.values() if k in o["内容"]), len(d))
line("局限具体", *frac(d, "局限", "具体"))
line("引入了正文没有的新结果", *frac(d, "引入了正文没有的新结果"))
line("与摘要大段重复", *frac(d, "与摘要大段重复"))
out()

out("## 定性：新手易错而高引论文做对的地方"); out()
for k, a in A.items():
    for x in a["新手易错而本文做对的地方"]: out("- %s：%s" % (k, x))
out(); out("## 值得借鉴（逐篇）"); out()
for sec in ("摘要", "相关工作", "方法", "实验", "结论"):
    out("### " + sec); out()
    for k, a in A.items():
        v = a[sec].get("值得借鉴")
        if v: out("- %s：%s" % (k, v))
    out()
open(os.path.join(ROOT, "data", "sections_stats.md"), "w", encoding="utf-8").write("\n".join(L))

rows = []
for k, a in A.items():
    r = {"编号": k, "发表处分组": venue(k)}
    for sec in ("摘要", "相关工作", "方法", "实验", "结论"):
        for kk, v in a[sec].items():
            if kk in ("值得借鉴", "备注", "理由的写法", "句子功能"): continue
            r["%s.%s" % (sec, kk)] = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
    rows.append(r)
keys = []
for r in rows:
    for k in r:
        if k not in keys: keys.append(k)
w = csv.DictWriter(open(os.path.join(ROOT, "data", "sections_table.csv"), "w", encoding="utf-8-sig", newline=""), fieldnames=keys)
w.writeheader(); w.writerows(rows)
print(len(A), "篇 → data/sections_stats.md, data/sections_table.csv")
