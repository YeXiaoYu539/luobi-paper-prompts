"""生成论文库数据 content/papers/papers.json：论文元数据、可学之处、各条写法规则由哪些论文做到。
用法: python build_papers.py <项目目录>
读取 data/samples.csv、data/annotations/*.json（引言）、data/annotations_sections/*.json（其余章节）、
data/review_items.csv、content/figures/figures.json。不读取、不输出任何原文文字。
"""
import csv, glob, json, os, sys
from collections import Counter

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(ROOT, "tools"))

# 一句话介绍（本站自写，按论文标题和公开摘要概括）
DESC = {
    "A01": "激光雷达-惯性里程计：直接配准原始点，用增量 k-d 树维护地图",
    "A02": "只用点到点 ICP 的激光里程计，参数少、开箱即用",
    "A03": "把卫星定位、相机和惯导紧耦合融合的状态估计",
    "A04": "多机器人分布式、带语义的稠密 SLAM 系统",
    "A05": "用通用视觉基础模型特征做跨场景视觉地点识别",
    "A06": "激光雷达、惯导、相机三者直接法融合的里程计",
    "A08": "用延迟边缘化改进视觉-惯性里程计的初始化与精度",
    "A09": "用分层神经隐式表示做可扩展的稠密 SLAM",
    "A10": "以 3D 高斯溅射为唯一地图表示的单目 SLAM",
    "A11": "用深度学习融合雷达等传感器，实现全天候自动驾驶定位",
    "A12": "从激光雷达点流中实时检测运动物体",
    "B01": "四足机器人在野外靠感知与本体感觉融合稳健行走",
    "B02": "强化学习训练的无人机在竞速中战胜人类世界冠军",
    "B03": "DreamerV3：一套超参数掌握上百种控制任务的世界模型方法",
    "B04": "在空间和时间上都稳健的通用抓取感知",
    "B05": "用强化学习让人形机器人在真实世界行走",
    "B06": "用非线性模型预测控制实现带地形感知的足式运动",
    "B07": "在无人机竞速上对比最优控制与强化学习",
    "B08": "把扩散模型用作机器人视觉运动策略",
    "B09": "用低成本双臂硬件和动作分块学习精细操作",
    "B10": "触觉与视觉融合，让机器人完成灵巧的家务操作",
    "B11": "能把肢体改作不同用途的多模态移动机器人 M4",
    "B12": "四足在复杂地形上学习时自发出现步态切换",
    "B13": "用稀疏字典学习做可解释、省样本的基于模型强化学习",
    "C01": "Segment Anything：可提示的通用图像分割模型与十亿级掩码数据集",
    "C02": "掩码自编码器 MAE：遮住大部分图像块再重建的视觉自监督预训练",
    "C03": "3D 高斯溅射：实时渲染的辐射场表示",
    "C04": "DINOv2：无监督学到的通用视觉特征",
    "C05": "用迭代去噪（扩散）做图像超分辨率",
    "C06": "金字塔视觉 Transformer 的改进版 PVT v2",
    "C07": "对比与生成联合训练的图文基础模型 CoCa",
    "C08": "多目标跟踪 StrongSORT：把 DeepSORT 各环节逐一加强",
    "C09": "LightGlue：又快又准的局部特征匹配",
    "C10": "Depth Anything：靠大规模无标注数据训练的单目深度估计",
    "C11": "MedSAM：把 Segment Anything 推广到医学图像分割",
    "C12": "面向通用人工智能的多模态基础模型",
    "C13": "能在端侧设备上部署、达到 GPT-4V 水平的多模态大模型",
}
DIR = {"A": "定位与状态估计", "B": "运动控制与操作", "C": "计算机视觉"}


def vtype(v):
    if any(k in v for k in ("Nature", "Science")): return "综合类期刊"
    if any(k in v for k in ("Conference", "Robotics: Science and Systems")): return "会议"
    return "领域期刊"


def vshort(v):
    m = {"IEEE Transactions on Robotics": "IEEE TRO", "IEEE Robotics and Automation Letters": "IEEE RA-L",
         "IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)": "CVPR",
         "IEEE/CVF International Conference on Computer Vision (ICCV)": "ICCV", "Robotics: Science and Systems": "RSS",
         "Transactions on Machine Learning Research (TMLR)": "TMLR", "ACM Transactions on Graphics": "ACM TOG",
         "IEEE Transactions on Pattern Analysis and Machine Intelligence": "IEEE TPAMI",
         "IEEE Transactions on Multimedia": "IEEE TMM", "Computational Visual Media": "CVM"}
    return m.get(v, v)


S = {r["编号"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "samples.csv"), encoding="utf-8-sig"))}
A = {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "annotations_sections", "*.json"))):
    a = json.load(open(p, encoding="utf-8")); A[a["编号"]] = a
I = {}
for p in sorted(glob.glob(os.path.join(ROOT, "data", "annotations", "*.json"))):
    a = json.load(open(p, encoding="utf-8")); I[a["编号"]] = a
from summarize_annotations import load as load_intro          # 计算“本文起始位置%”
POS = {r["编号"]: r["本文起始位置%"] for r in load_intro(ROOT)}
REV = Counter(r["编号"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "review_items.csv"), encoding="utf-8-sig")))
FIGS = Counter(f["id"].split("_")[0] for f in json.load(open(os.path.join(ROOT, "content", "figures", "figures.json"), encoding="utf-8")))
IDS = sorted(A)


def has(sec, k):
    o = A[k][sec]
    return not o.get("不存在") and not (sec == "相关工作" and o.get("位置") == "无")


# 规则：键 → (分母筛选, 做到的判断)。和 content/paper/*.md 里 ```meters 的第 4 列对应。
RULES = {
    "abstract.cmp": ("摘要", lambda o: o["结果有比较对象或条件"]),
    "abstract.method": ("摘要", lambda o: "方法" in o["句子功能"]),
    "abstract.early": ("摘要", lambda o: (o["本文首次出现句"] or 99) <= 3),
    "abstract.gap": ("摘要", lambda o: o["含缺口"]),
    "abstract.impact": ("摘要", lambda o: o["结尾句"] == "意义或影响"),
    "abstract.number": ("摘要", lambda o: o["含量化结果"]),
    "abstract.code": ("摘要", lambda o: o["提到开源"]),
    "related.diff": ("相关工作", lambda o: o["每类末尾说明与本文的关系"] in ("是", "部分")),
    "related.group": ("相关工作", lambda o: o["组织方式"] in ("按方法类别", "按问题或任务")),
    "related.fair": ("相关工作", lambda o: o["先肯定再指出不足"] in ("是", "部分")),
    "related.closest": ("相关工作", lambda o: o["点名最接近的工作并说明差别"]),
    "related.heads": ("相关工作", lambda o: o["有小标题"]),
    "method.titles": ("方法", lambda o: o["小节标题"] == "描述性"),
    "method.why": ("方法", lambda o: o["关键设计给出理由"] == "多数"),
    "method.fig": ("方法", lambda o: o["有总览图"]),
    "method.overview": ("方法", lambda o: o["开头先给全貌"]),
    "method.assume": ("方法", lambda o: o["明说假设或适用条件"]),
    "method.notation": ("方法", lambda o: o["先定义问题和符号"]),
    "method.hparams": ("方法", lambda o: o["超参数给出"] == "完整"),
    "experiments.claims": ("实验", lambda o: o["每个实验对应一个主张或贡献"] == "是"),
    "experiments.ablation": ("实验", lambda o: o["有消融实验"]),
    "experiments.setup": ("实验", lambda o: all(o["实验设置"].values())),
    "experiments.runtime": ("实验", lambda o: o["报告运行时间或计算量"]),
    "experiments.failure": ("实验", lambda o: o["展示失败案例或局限"]),
    "experiments.baseline": ("实验", lambda o: o["基线选择有理由"]),
    "experiments.why": ("实验", lambda o: o["结果有解释原因"] == "多数"),
    "experiments.variance": ("实验", lambda o: o["报告方差或重复次数"] in ("是", "部分")),
    "experiments.questions": ("实验", lambda o: o["开头列出要回答的问题或实验目标"]),
    "experiments.first": ("实验", lambda o: o["结果段先给结论再给数字"] == "多数"),
    "conclusion.recap": ("结论", lambda o: "复述做了什么" in o["内容"]),
    "conclusion.impact": ("结论", lambda o: "意义或影响" in o["内容"]),
    "conclusion.limits": ("结论", lambda o: o["局限"] == "具体"),
    "conclusion.future": ("结论", lambda o: "未来工作" in o["内容"]),
    "conclusion.number": ("结论", lambda o: "关键结果数字" in o["内容"]),
}
INTRO = {
    "intro.gap": (lambda a: True, lambda a: a["缺口具体程度"] == "具体"),
    "intro.order": (lambda a: a["缺口段"] is not None, lambda a: a["缺口段"] <= (a["本文首次出现段"] or 99)),
    "intro.contrib": (lambda a: True, lambda a: a["贡献呈现形式"] != "无显式表述"),
    "intro.match": (lambda a: True, lambda a: a["贡献与缺口对应"] == "是"),
    "intro.closest": (lambda a: True, lambda a: a["与最接近工作的明确区分"]),
    "intro.early": (lambda a: True, lambda a: POS[a["编号"]] is not None and POS[a["编号"]] < 50),
    "intro.roadmap": (lambda a: True, lambda a: a["文章结构段"]),
}

rules = {}
for key, (sec, ok) in RULES.items():
    pool = [k for k in IDS if has(sec, k)]
    rules[key] = {"yes": [k for k in pool if ok(A[k][sec])], "n": len(pool)}
for key, (inpool, ok) in INTRO.items():
    pool = [k for k in IDS if k in I and inpool(I[k])]
    rules[key] = {"yes": [k for k in pool if ok(I[k])], "n": len(pool)}

SEC_ORDER = [("引言", None), ("摘要", "摘要"), ("相关工作", "相关工作"), ("方法", "方法"), ("实验", "实验"), ("结论", "结论")]
papers = []
for k in IDS:
    s = S[k]
    learn = []                                          # 按章节的“值得借鉴”
    if k in I and I[k].get("值得借鉴的结构"): learn.append(["引言", I[k]["值得借鉴的结构"]])
    for name, sec in SEC_ORDER[1:]:
        v = A[k][sec].get("值得借鉴")
        if v and has(sec, k): learn.append([name, v])
    good = []                                           # 新手易错而本文做对的地方
    if k in I and I[k].get("新手易错而本文做对的地方"): good.append(["引言", I[k]["新手易错而本文做对的地方"]])
    for x in A[k]["新手易错而本文做对的地方"]:
        sec, _, txt = x.partition("：")
        good.append([sec, txt] if txt else ["", x])
    papers.append({
        "id": k, "short": s["简称"], "title": s["标题"], "author": s["第一作者"], "venue": s["发表处"], "vshort": vshort(s["发表处"]),
        "vtype": vtype(s["发表处"]), "year": int(s["年份"]), "cites": int(s["引用量"]), "dir": DIR[k[0]], "desc": DESC[k],
        "doi": s["DOI"], "arxiv": s["arXiv"], "review": s["评审文件地址"] or None, "review_items": REV.get(k, 0),
        "figs": FIGS.get(k, 0), "learn": learn, "good": good,
    })
c = sorted(p["cites"] for p in papers)
summary = {"n": len(papers), "cites_sum": sum(c), "cites_median": c[len(c) // 2], "cites_date": "2026-12-08", "cites_source": "OpenAlex",
           "reviews_files": sum(1 for p in papers if p["review"]), "reviews_with_items": sum(1 for p in papers if p["review_items"]),
           "review_items": sum(REV.values()), "vtype": Counter(p["vtype"] for p in papers), "dir": Counter(p["dir"] for p in papers)}
dst = os.path.join(ROOT, "content", "papers")
os.makedirs(dst, exist_ok=True)
json.dump({"summary": summary, "papers": papers, "rules": rules}, open(os.path.join(dst, "papers.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for key, r in rules.items(): print("%-22s %2d/%d" % (key, len(r["yes"]), r["n"]))
print(summary)
