"""从论文 PDF 里按图注定位并裁出每一张图。

用法:  python extract_figures.py <PDF目录> <输出目录> [编号前缀 …]
依赖:  pymupdf, numpy
产出:  <输出目录>/<编号>_F<图号>.png  和  <输出目录>/figures.json
做法:  1. 把页面低分辨率渲染，抹掉文字，对剩下的非白像素膨胀后求连通块，每块是一组挨在一起的图形；
       2. 找到以 "Fig. N" / "Figure N" 开头的图注，取紧挨在它上方的连通块，再把上方紧邻的块逐个并入；
       3. 把贴边的短文字（坐标轴标签、子图标号）并进来，按 170 dpi 渲染。
       页眉区域的横条和短字不算图形。
"""
import json, os, re, sys
from collections import deque
import numpy as np
import pymupdf

CAP = re.compile(r"^\s*(Extended Data\s+)?(Fig\.|Figure|Fig|FIG\.|FIGURE)\s*(S?\d+)\s*[\.\|:：]?\s*", re.S)
NOTCAP = re.compile(r"^\s*(Fig\.|Figure|Fig)\s*S?\d+[a-z]?\s*(shows|and|\)|,|illustrates|presents|depicts|demonstrates|compares|is |we |for |in )", re.I)
TAB = re.compile(r"^\s*(Table|TABLE|Extended Data Table)\s*[IVX\d]+")
THIRD = re.compile(r"(reproduced|reprinted|adapted|taken) (from|with)|with permission|©|copyright|courtesy of|image credit", re.I)
DPI, CELL, DIL = 170, 2.0, 4


def text_blocks(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        txt = " ".join("".join(s["text"] for s in l["spans"]) for l in b["lines"]).strip()
        if txt:
            out.append((pymupdf.Rect(b["bbox"]), txt))
    return out


def components(page):
    """把页面按 36 dpi 渲染，抹掉文字后求非白像素的连通块。用渲染结果而不是路径外框，被裁剪掉的部分就不会算进来。"""
    pr = page.rect
    pix = page.get_pixmap(matrix=pymupdf.Matrix(1 / CELL, 1 / CELL), alpha=False)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    ink = (img.min(axis=2) < 243)
    H, W = ink.shape
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            x0, y0, x1, y1 = l["bbox"]
            ink[max(0, int(y0 / CELL)):int(y1 / CELL) + 1, max(0, int(x0 / CELL) - 1):int(x1 / CELL) + 2] = False
    ink[int(0.955 * H):, :] = False                         # 页脚
    # 版面装饰线：贯穿半页以上、两侧留白的细线（如 Nature 版式左侧的竖线和页眉横线）
    for arr, n, m in ((ink, H, W), (ink.T, W, H)):          # 先查竖线，再转置查横线
        for x in range(m):
            col = arr[:, x]
            if col.sum() < 0.45 * n:
                continue
            ys = np.nonzero(col)[0]
            side = np.zeros(n, bool)
            for dx in (-2, 2):
                if 0 <= x + dx < m:
                    side |= arr[:, x + dx]
            if side[ys].mean() < 0.1:
                for dx in (-1, 0, 1):
                    if 0 <= x + dx < m:
                        arr[ys, x + dx] = False
    occ = ink.copy()
    for dy in range(-DIL, DIL + 1):
        for dx in range(-DIL, DIL + 1):
            if dy or dx:
                src = ink[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
                occ[max(0, dy):H - max(0, -dy), max(0, dx):W - max(0, -dx)] |= src
    lab = np.zeros((H, W), np.int32)
    boxes = []
    for sy, sx in zip(*np.nonzero(occ)):
        if lab[sy, sx]:
            continue
        n = len(boxes) + 1
        lab[sy, sx] = n
        q = deque([(sy, sx)])
        x0 = x1 = sx; y0 = y1 = sy
        while q:
            y, x = q.popleft()
            if ink[y, x]:
                x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and occ[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n
                    q.append((yy, xx))
        boxes.append(pymupdf.Rect(x0 * CELL, y0 * CELL, (x1 + 1) * CELL, (y1 + 1) * CELL))
    head = 0.085 * pr.height
    out = []
    for b in boxes:
        if b.width < 14 or b.height < 14:
            continue                                        # 分隔线、表格线、零星符号
        if b.y1 < head + 6 and b.height < 40:
            continue                                        # 页眉横条
        out.append(b + (pr.x0, pr.y0, pr.x0, pr.y0))
    return out, ink


def hov(a, b):          # 水平方向重叠占较窄者的比例
    w = min(a.x1, b.x1) - max(a.x0, b.x0)
    return w / max(1.0, min(a.width, b.width))


def extract(pdf, cid, outdir, recs):
    doc = pymupdf.open(pdf)
    seen = set()
    for pno, page in enumerate(doc):
        pr = page.rect
        head = pr.y0 + 0.085 * pr.height
        bl = text_blocks(page)
        caps = [(r, t, CAP.match(t)) for r, t in bl if CAP.match(t) and len(t) > 12 and not NOTCAP.match(t)]
        if not caps:
            continue
        comps, ink = components(page)
        full = None
        body = [r for r, t in bl if len(t) > 220 and not CAP.match(t)]      # 正文段落
        stops = [r for r, t, m in caps] + [r for r, t in bl if TAB.match(t)]
        for r, t, m in sorted(caps, key=lambda c: c[0].y0):
            num = ("ED" if m.group(1) else "") + m.group(3)
            if (cid, num) in seen:
                continue
            above = [c for c in comps if c.y1 <= r.y0 + 6 and hov(c, r) > 0.3]
            # 图注与图之间不能隔着别的图注、表注或正文
            def blocked(c, low):
                for s in stops + body:
                    if s == r:
                        continue
                    if s.y0 >= c.y1 - 2 and s.y1 <= low + 2 and hov(s, c) > 0.5 and s.height > 6:
                        return True
                return False
            above = [c for c in above if r.y0 - c.y1 < 70 and not blocked(c, r.y0)]
            side = False
            if not above:                                   # 图注在图的侧面
                above = [c for c in comps if c.y0 < r.y1 and c.y1 > r.y0 and c.width > 80 and c.height > 80 and hov(c, r) < 0.2]
                side = True
            if not above:
                continue
            box = max(above, key=lambda c: c.width * c.height)
            box = pymupdf.Rect(box)
            for c in above:
                if c.y1 > box.y0 - 30:
                    box |= c
            if not side:
                grew = True
                while grew:                                 # 向上并入紧邻的块
                    grew = False
                    for c in comps:
                        if c.y1 <= box.y0 + 2 and box.y0 - c.y1 < 30 and hov(c, box) > 0.3 and not box.contains(c) and not blocked(c, box.y0):
                            box |= c
                            grew = True
                grew = True
                while grew:                                 # 并入左右紧邻、纵向落在框内的块
                    grew = False
                    for c in comps:
                        if c.y0 >= box.y0 - 4 and c.y1 <= box.y1 + 4 and (0 <= c.x0 - box.x1 < 30 or 0 <= box.x0 - c.x1 < 30) and not (c.x0 >= box.x0 and c.x1 <= box.x1):
                            box |= c
                            grew = True
            if box.width < 70 or box.height < 45:
                continue
            for _ in range(2):                              # 并入贴边的短文字
                grown = box + (-12, -12, 12, 8)
                for br, bt in bl:
                    if br == r or len(bt) > 120 or CAP.match(bt) or TAB.match(bt) or br.y1 < head:
                        continue
                    if br.intersects(grown) and (side or br.y1 <= r.y0 + 1) and br.y0 > box.y0 - 26 and br.x0 > box.x0 - 40 and br.x1 < box.x1 + 40:
                        box |= br
            # —— 用含文字的 1 pt 渲染修整上边界 ——
            if full is None:
                px = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
                full = np.frombuffer(px.samples, np.uint8).reshape(px.height, px.width, px.n)[:, :, :3].min(axis=2) < 235
            c0, c1 = max(0, int(box.x0)), min(full.shape[1], int(box.x1) + 1)
            cov = full[:, c0:c1].mean(axis=1)
            floor = pr.y0 + 12                              # 上边界最高能到哪
            # 1) 页眉：页眉区里一条不超过 24 pt 高、几乎通栏、下方有留白的带子（横线或色条），从它下面开始
            y, lim = int(pr.y0) + 8, int(head) + 8
            while y < lim:
                if cov[y] > 0:
                    e = y
                    while e + 1 < len(cov) and cov[e + 1] > 0:
                        e += 1
                    if e < lim and e - y < 24 and cov[y:e + 1].max() > 0.9 and not cov[e + 1:e + 4].any():
                        floor = max(floor, e + 3)
                    y = e + 1
                else:
                    y += 1
            # 2) 正文：紧挨在图上方的正文段落，不能并进来
            for s in body:
                if hov(s, box) > 0.5 and s.y1 < box.y0 + 16 and s.y1 > floor:
                    floor = s.y1 + 3
            if bl and floor <= pr.y0 + 12:                  # 页眉文字（没有页眉线的版式）：页眉区里全页最靠上的那一行
                first = min(br.y0 for br, bt in bl)
                for br, bt in bl:
                    if br.y1 < head and br.y0 <= first + 3 and br.y1 + 3 > floor and br.y1 < box.y0 + 30:
                        floor = br.y1 + 3
            box.y0 = max(box.y0, floor)
            # 3) 上边界若切在一行字或一条线中间，向上推到留白处（间隙不足 4 pt 的相邻行一并纳入）
            y = int(box.y0)
            gap = 0
            top = y
            while y - 1 >= floor and top - y < 60:
                y -= 1
                if cov[y] > 0:
                    top, gap = y, 0
                else:
                    gap += 1
                    if gap >= 4:
                        break
            box.y0 = min(box.y0, top - 1)
            pad_top = min(5, box.y0 - floor + 2)
            box = (box + (-5, -max(0, pad_top), 5, 5)) & pr
            box.y0 = max(box.y0, floor)
            if not side:
                box.y1 = min(box.y1, r.y0 - 1)
            seen.add((cid, num))
            name = "%s_F%s.png" % (cid, num)
            pix = page.get_pixmap(clip=box, dpi=DPI, alpha=False)
            pix.save(os.path.join(outdir, name))
            recs.append({"id": "%s_F%s" % (cid, num), "论文": cid, "图号": num, "页": pno + 1, "文件": name,
                         "宽": pix.width, "高": pix.height, "框": [round(v, 1) for v in box],
                         "图注": re.sub(r"\s+", " ", t)[:600], "疑含第三方素材": bool(THIRD.search(t)),
                         "扩展数据": bool(m.group(1)) or num.startswith("S")})


def main(src, out, only):
    os.makedirs(out, exist_ok=True)
    recs = []
    for f in sorted(os.listdir(src)):
        if not f.endswith(".pdf") or (only and not any(f.startswith(o) for o in only)):
            continue
        cid = f.split("_")[0]
        n0 = len(recs)
        extract(os.path.join(src, f), cid, out, recs)
        print(cid, len(recs) - n0, "张:", " ".join(r["图号"] for r in recs[n0:]))
    json.dump(recs, open(os.path.join(out, "figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("共", len(recs), "张")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
