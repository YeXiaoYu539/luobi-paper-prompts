"""从已下载的论文 PDF 提取文字，并尽力切出"摘要 + 引言"部分。

用法:  python extract_text.py <项目目录>
依赖:  pip install pymupdf
产出:  corpus/text/<编号>.txt    全文文字
       corpus/intro/<编号>.txt   摘要与引言（切分是启发式的，标注前需人工或智能体复核）
       data/extract_report.csv   每篇的页数、字数、引言切分方式
"""
import csv, glob, os, re, sys
import fitz  # PyMuPDF

# 引言标题：  "I. INTRODUCTION" / "1 Introduction" / "1. Introduction" / "Introduction"
INTRO = re.compile(r"^\s*(?:(?:I|1)\s*[.:]?\s+)?introduction\s*$", re.I)
# 引言之后的下一个一级标题
NEXT_NUM = re.compile(r"^\s*(?:II|2)\s*[.:]?\s+[A-Z][A-Za-z ,:&\-]{2,60}$")
NEXT_NAT = re.compile(r"^\s*(results|results and discussion|related work|related works|background|preliminaries|methods?)\s*$", re.I)
ABSTRACT = re.compile(r"^\s*abstract\s*[—:\-.]?", re.I)


def page_text(page):
    blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()]
    return "\n".join(b[4].rstrip() for b in blocks)


def split_intro(lines):
    start = next((i for i, l in enumerate(lines) if INTRO.match(l)), None)
    if start is not None:
        end = next((i for i in range(start + 5, len(lines)) if NEXT_NUM.match(lines[i]) or NEXT_NAT.match(lines[i])), None)
        head = next((i for i, l in enumerate(lines[:start]) if ABSTRACT.match(l)), 0)
        return head, end, "有引言标题"
    # 无引言标题（Nature 系常见）：从开头取到 Results 等标题
    end = next((i for i, l in enumerate(lines) if NEXT_NAT.match(l) and i > 15), None)
    return 0, end, "无引言标题，取正文开头至首个章节标题"


def main(root):
    os.makedirs(os.path.join(root, "corpus", "text"), exist_ok=True)
    os.makedirs(os.path.join(root, "corpus", "intro"), exist_ok=True)
    report = []
    for pdf in sorted(glob.glob(os.path.join(root, "corpus", "papers", "*.pdf"))):
        cid = os.path.basename(pdf).split("_")[0]
        doc = fitz.open(pdf)
        pages = [page_text(p) for p in doc]
        full = "\n\n".join("[第 %d 页]\n%s" % (i + 1, t) for i, t in enumerate(pages))
        with open(os.path.join(root, "corpus", "text", cid + ".txt"), "w", encoding="utf-8") as f:
            f.write(full)
        lines = "\n".join(pages[:6]).split("\n")          # 引言一定在前几页
        s, e, how = split_intro(lines)
        if e is None:
            e = min(len(lines), s + 260); how += "；未找到结束标题，按长度截断"
        intro = "\n".join(lines[s:e]).strip()
        with open(os.path.join(root, "corpus", "intro", cid + ".txt"), "w", encoding="utf-8") as f:
            f.write(intro)
        report.append({"编号": cid, "页数": len(doc), "全文字符数": len(full), "摘要引言字符数": len(intro),
                       "摘要引言单词数": len(intro.split()), "切分方式": how})
        print(cid, len(doc), "页 | 摘要+引言", len(intro.split()), "词 |", how)
    with open(os.path.join(root, "data", "extract_report.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(report[0].keys())); w.writeheader(); w.writerows(report)


if __name__ == "__main__":
    main(sys.argv[1])
