"""从图里提取配色方案。用法: python palette.py <图目录> <输出json> [编号 …]
做法: 缩小后去掉近白像素，把像素分成彩色（最大最小通道差 ≥ 40）和中性色两堆；
     彩色堆按色相分组（每个色相一个代表色，取饱和度较高像素的中位色，避开抗锯齿和误差带的浅色），
     占彩色像素 2% 以下的丢掉；中性色堆单独取最多 2 个。
结果是"建议配色"，供提示词引用，不代表原作者声明的色值。
"""
import json, os, sys
import numpy as np
from PIL import Image

def kmeans(x, k, it=20, seed=0):
    rng = np.random.default_rng(seed)
    c = x[rng.integers(len(x))][None]
    for _ in range(1, k):                                   # k-means++ 初始化
        d = ((x[:, None] - c[None]) ** 2).sum(2).min(1)
        c = np.vstack([c, x[rng.choice(len(x), p=d / d.sum())]])
    for _ in range(it):
        lab = ((x[:, None] - c[None]) ** 2).sum(2).argmin(1)
        c = np.array([x[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(k)])
    return lab

def reps(x, k, floor):
    if len(x) < 30:
        return []
    k = min(k, len(x) // 10)
    lab = kmeans(x.astype(float), k)
    out = []
    for j in range(k):
        m = x[lab == j]
        if not len(m):
            continue
        ch = m.max(1).astype(int) - m.min(1)
        top = m[ch >= np.median(ch)]
        out.append([tuple(int(v) for v in np.median(top, 0)), len(m)])
    out.sort(key=lambda e: -e[1])
    merged = []
    for c, n in out:
        for e in merged:
            if sum((a - b) ** 2 for a, b in zip(c, e[0])) < 40 ** 2:
                e[1] += n; break
        else:
            merged.append([c, n])
    tot = len(x)
    return [(c, n / tot) for c, n in merged if n / tot >= floor]

def hue_groups(x, floor):
    """按色相分 36 格，连续的有值格合成一组；每组取饱和度较高一半像素的中位色。"""
    import colorsys
    f = x / 255.0
    mx, mn = f.max(1), f.min(1)
    hue = np.array([colorsys.rgb_to_hsv(*p)[0] for p in f])
    bins = (hue * 36).astype(int) % 36
    cnt = np.bincount(bins, minlength=36) / len(x)
    on = cnt >= 0.004
    groups, seen = [], set()
    for b0 in np.argsort(-cnt):                             # 从峰值格向两侧扩展到谷底
        if not on[b0] or b0 in seen:
            continue
        g = {b0}
        for step in (1, -1):
            b, prev = b0, cnt[b0]
            while True:
                nb = (b + step) % 36
                if nb in seen or nb in g or not on[nb] or cnt[nb] > prev * 1.2:
                    break
                g.add(nb); prev = cnt[nb]; b = nb
        seen |= g
        m = x[np.isin(bins, list(g))]
        if len(m) / len(x) < floor:
            continue
        ch = m.max(1).astype(int) - m.min(1)
        top = m[ch >= np.percentile(ch, 60)]
        groups.append((tuple(int(v) for v in np.median(top, 0)), len(m) / len(x)))
    return sorted(groups, key=lambda e: -e[1])

def palette(path):
    im = Image.open(path).convert("RGB")
    im.thumbnail((400, 400))
    a = np.asarray(im).reshape(-1, 3)
    a = a[a.min(1) < 236]
    if len(a) > 40000:
        a = a[np.random.default_rng(1).choice(len(a), 40000, replace=False)]
    ch = a.max(1).astype(int) - a.min(1)
    col, neu = a[ch >= 40], a[ch < 40]
    share_col = len(col) / max(len(a), 1)
    res = []
    for c, s in hue_groups(col, 0.02)[:6]:
        res.append({"hex": "#%02X%02X%02X" % c, "类": "彩色", "占比": round(s * share_col, 3)})
    for c, s in reps(neu, 3, 0.15)[:2]:
        res.append({"hex": "#%02X%02X%02X" % c, "类": "中性色", "占比": round(s * (1 - share_col), 3)})
    return res

if __name__ == "__main__":
    src, dst, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
    ids = ids or sorted(f[:-4] for f in os.listdir(src) if f.endswith(".png"))
    res = {k: palette(os.path.join(src, k + ".png")) for k in ids}
    json.dump(res, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(res), "张")
