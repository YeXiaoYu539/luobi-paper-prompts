"""组装工科通用的合并语料（仅本地分析用，放在 corpus/eng_merged/，不公开）：
data/eng/ 里新标注的 37 篇 + data/ 里机器人与视觉语料复用的 7 篇。之后对 corpus/eng_merged 运行
summarize_*.py 和 build_papers.py。用法: python tools/eng/merge.py <项目目录>"""
import csv, glob, os, shutil, sys
R = sys.argv[1] if len(sys.argv) > 1 else "."
NEW_D, NEW_C = os.path.join(R, "data", "eng"), os.path.join(R, "corpus", "eng")
OLD_D, OLD_C = os.path.join(R, "data"), os.path.join(R, "corpus")
M = os.path.join(R, "corpus", "eng_merged")
REUSE = {"A01": "控制与机器人", "B01": "控制与机器人", "B02": "控制与机器人", "B08": "控制与机器人", "C01": "计算机视觉", "C03": "计算机视觉", "C10": "计算机视觉"}
shutil.rmtree(M, ignore_errors=True)
for d in ("data/annotations", "data/annotations_sections", "data/review_notes", "corpus/intro", "corpus/text"): os.makedirs(os.path.join(M, d))
rows = list(csv.DictReader(open(os.path.join(NEW_D, "samples.csv"), encoding="utf-8-sig")))
for r in csv.DictReader(open(os.path.join(OLD_D, "samples.csv"), encoding="utf-8-sig")):
    if r["编号"] in REUSE: r["小方向"] = REUSE[r["编号"]]; rows.append(r)
w = csv.DictWriter(open(os.path.join(M, "data/samples.csv"), "w", newline="", encoding="utf-8-sig"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
ids = {r["编号"] for r in rows}
for d, c in ((NEW_D, NEW_C), (OLD_D, OLD_C)):
    for sub, base in (("data/annotations", d), ("data/annotations_sections", d), ("data/review_notes", d), ("corpus/intro", c), ("corpus/text", c)):
        for f in glob.glob(os.path.join(base, sub.split("/", 1)[1], "*")):
            if os.path.isfile(f) and os.path.basename(f).split(".")[0].split("_")[0] in ids: shutil.copy(f, os.path.join(M, sub))
print(len(rows), "篇 →", M)
