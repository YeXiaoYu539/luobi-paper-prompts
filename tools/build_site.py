"""生成网站样张：首页、六个写作章节页、图表页、论文库，并按实际用到的字裁剪标题字体。
用法: python build_site.py <项目目录> <模板目录> <字体源目录>
  模板目录：shell.html（页眉页脚）、section.html、figures.html、figures.after.html、site.css、site.js、section.js、figures.js、papers.js。
  内容：content/paper/<章节>.md、content/figures/figures.json + img/*.webp、content/papers/papers.json（由 tools/build_papers.py 生成）。
  输出到 prototype/：index.html、<章节>.html、figures.html、papers.html、assets/、img/、fonts/。
依赖: pip install fonttools brotli pillow
"""
import base64, html, json, os, re, shutil, sys
from html.parser import HTMLParser
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

# 写作章节：编号、id、名称、英文名、中文序号
CHAPTERS = [("01", "abstract", "摘要", "ABSTRACT", "一"), ("02", "intro", "引言", "INTRODUCTION", "二"),
            ("03", "related", "相关工作", "RELATED WORK", "三"), ("04", "method", "方法", "METHOD", "四"),
            ("05", "experiments", "实验", "EXPERIMENTS", "五"), ("06", "conclusion", "结论", "CONCLUSION", "六")]
SOON = ["医学", "电子信息", "自动化", "能源", "数学"]           # 领域菜单里“筹备中”的领域
EN_NUM = {2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE"}
CN_NUM = "壹贰叁肆伍陆"
CIRC = "①②③④⑤⑥⑦⑧⑨"
# 写作页的“本章配图”：只放和这一章直接相关的图
FIGSTRIP = {"intro": ("引言常配一张总览图放在首页，让读者先看懂全貌。", ["B02_F2", "A11_F1", "B13_F1"]),
            "method": ("方法部分的示意图：先给全貌，再画清模块和数据流。", ["A11_FED2", "A12_F3", "B03_F1"]),
            "experiments": ("实验部分的数据图：对比、误差和多组结果怎么画。", ["B03_F4", "B03_F5", "B02_F3"])}
HOME_WALL = [["B02_F2", "B03_F5", "A12_F3"], ["B13_F1", "A12_F6", "B12_F2"], ["B12_F3", "B03_F1"]]
CAT_COVER = {"示意图": "A11_F1", "数据图": "B02_FED2", "组合图": "B13_F2"}
CAT_DESC = {"示意图": "方法总览、网络结构、原理", "数据图": "柱状、折线、散点、轨迹", "组合图": "示意与数据排在一张图里"}
TAGLINE = {"abstract": "问题、做法、结果，一段说清", "intro": "缺口写具体，贡献对得上", "related": "分类讲清，差距点明",
           "method": "先给全貌，再讲为什么", "experiments": "一个实验对一条主张", "conclusion": "局限写具体，不抄摘要"}
# 论文显示名（默认用简称）
NAME = {"A10": "Gaussian Splatting SLAM", "A11": "Robust Positioning", "A12": "Moving Event Detection",
        "B01": "Perceptive Locomotion in the Wild", "B02": "Champion-level Drone Racing", "B03": "DreamerV3",
        "B05": "Real-world Humanoid Locomotion", "B06": "Perceptive Locomotion via NMPC", "B07": "Racing: OC vs. RL",
        "B08": "Diffusion Policy", "B09": "ALOHA", "B10": "Tactile–Vision Housekeeping", "B11": "M4 Morphobot",
        "B12": "Gait Transitions", "B13": "SINDy-RL", "C01": "Segment Anything", "C02": "MAE", "C03": "3D Gaussian Splatting",
        "C05": "SR3", "C06": "PVT v2", "C08": "StrongSORT", "C10": "Depth Anything", "C11": "MedSAM",
        "C12": "Multimodal Foundation Model", "C13": "MiniCPM-V"}
DIRS = ["定位与状态估计", "运动控制与操作", "计算机视觉"]
VT = ["综合类期刊", "领域期刊", "会议"]
E = lambda s: html.escape(str(s), quote=True)


def name(p): return p.get("name") or NAME.get(p["id"], p["short"])


def wan(n): return ("%.1f" % (n / 10000)).rstrip("0").rstrip(".")


# ---------- 公共外壳 ----------
SITE = {}                                             # content/site.json：领域列表、作者信息、社交账号
CUR = {"field": None, "page": "index.html", "n": 0}    # 正在生成的领域和页面
FIELDS = [{"id": "rcv", "name": "机器人与计算机视觉", "dir": ""}]


def rel(frm, to):
    """从目录 frm 到目录 to 的相对前缀（目录形如 "" 或 "rcv/"）。"""
    return ("../" * frm.count("/")) + to


def field_items():
    out = []
    for f in FIELDS:
        page = CUR["page"] if CUR["page"] != "figures.html" else "index.html"
        href = rel(CUR["field"]["dir"] if CUR["field"] else "", f["dir"]) + page
        on = CUR["field"] and f["id"] == CUR["field"]["id"]
        out.append('      <a href="%s"%s><b>%s</b><small>%s 篇论文</small></a>' % (href, ' class="on" aria-current="true"' if on else "", E(f["name"]), f.get("n", "")))
    return "\n".join(out)
DY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 3v11.2a3.3 3.3 0 1 1-3.3-3.3" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M14.5 3c.4 2.6 2.2 4.3 4.8 4.6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'


def socials(cls="soc"):
    out = []
    for l in SITE.get("links", []):
        if not l.get("url"): continue
        out.append('<a class="%s" href="%s" target="_blank" rel="noopener me">%s<span>%s</span></a>' % (cls, E(l["url"]), DY_ICON if l["platform"] == "抖音" else "", E(l.get("cta") or l["platform"])))
    return "".join(out)


def social_top():
    """页眉右侧的小图标：只放抖音。"""
    return "".join('  <a class="theme dy" href="%s" target="_blank" rel="noopener me" title="作者的抖音：AI 工具实拍" aria-label="作者的抖音">%s</a>' % (E(l["url"]), DY_ICON)
                   for l in SITE.get("links", []) if l.get("url") and l["platform"] == "抖音")


def footer():
    return """<footer class="foot">
  <div class="f1"><span class="motto s6">帮你把稿子改好，不替你写。</span><span class="socs">%s</span></div>
  <div class="f2"><span>测试版</span><span>内容 CC BY 4.0 · 代码 MIT</span><span>图表原图版权归原作者</span><span class="gh" hidden><a id="gh-link" href="#">GitHub</a></span><span id="busuanzi_container_site_pv" style="display:none" title="由第三方服务“不蒜子”统计，统计方会获得访问者的 IP 地址">访问 <b id="busuanzi_value_site_pv">…</b> 次</span></div>
</footer>""" % socials()


def shell(tpl, title, desc, body, nav, n_papers, after="", scripts=(), attrs=""):
    soon = "\n".join('      <span>%s<small>筹备中</small></span>' % s for s in SITE.get("soon", SOON))
    fname = CUR["field"]["name"] if CUR["field"] else FIELDS[0]["name"]
    fn = CUR["field"].get("n", n_papers) if CUR["field"] else FIELDS[0].get("n", n_papers)
    on = lambda k: ' class="on" aria-current="page"' if nav == k else ""
    out = tpl
    for k, v in {"TITLE": title, "DESC": E(desc), "BODY": body, "AFTER": after, "N_PAPERS": str(fn), "FIELDS_SOON": soon, "FIELD_NAME": E(fname), "FIELD_ITEMS": field_items(),
                 "ON_WRITE": on("write"), "ON_FIG": " on" if nav == "fig" else "", "ON_PAPERS": on("papers"),
                 "SCRIPTS": "\n".join('<script src="assets/%s"></script>' % s for s in scripts), "BODY_ATTRS": attrs, "FOOTER": footer(), "SOCIAL_TOP": social_top()}.items():
        out = out.replace("{{%s}}" % k, v)
    return out


GOLD = ("Nature", "Nature 子刊", "Science", "Science Robotics")


def venue_tags(papers, limit=None):
    """发表处标签：Nature/Science 系列用金色；超过 limit 种时只列前 limit 种，末尾写“等 N 种”。"""
    groups = {}
    for p in papers:
        v = p["venue"]
        k = ("Nature" if v == "Nature" else "Nature 子刊" if v.startswith("Nature ") else "Science Robotics" if v == "Science Robotics"
             else "CVPR / ICCV" if p["vshort"] in ("CVPR", "ICCV") else p["vshort"])
        groups[k] = groups.get(k, 0) + 1
    order = ["Nature", "Nature 子刊", "Science", "Science Robotics", "CVPR / ICCV", "IEEE TRO", "RSS", "IEEE TPAMI", "ACM TOG"]
    keys = sorted(groups, key=lambda k: (order.index(k) if k in order else 99, -groups[k]))
    more = '<span class="vt etc">等 %d 种期刊和会议</span>' % len(keys) if limit and len(keys) > limit else ""
    if limit: keys = keys[:limit]
    return "".join('<span class="vt%s">%s <b>%d</b></span>' % (" gold" if k in GOLD else "", E(k), groups[k]) for k in keys) + more


# ---------- 写作页 ----------
def rail(cur, figs):
    out = ["<ol>"]
    for no, cid, nm, _, _ in CHAPTERS:
        on = cid == cur
        out.append('      <li class="s6%s"%s><a href="%s.html"><span>%s</span>%s</a></li>' % (" on" if on else "", ' aria-current="page"' if on else "", cid, no, nm))
    out.append("    </ol>")
    return "\n".join(out)


def railfig(figs):
    ids = ["B02_F2", "B03_F5", "B13_F1", "A12_F6"]
    return ('<a class="railfig" href="figures.html"><span class="rf-img">%s</span><b class="s6">图表 →</b>'
            '<small>%d 张顶刊原图，连同提示词和配色一起复制</small></a>') % (
        "".join('<i style="background-image:url(img/%s.webp)"></i>' % i for i in ids), len(figs))


def inline(t, slots=True):
    """页面文字里的轻标记：**粗体**、~~删除~~、==插入==、①② 标号、【】占位。"""
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"~~(.+?)~~", r"<del>\1</del>", t)
    t = re.sub(r"==(.+?)==", r"<ins>\1</ins>", t)
    if slots: t = re.sub(r"【(待补|引用)[^】]*】", lambda m: '<span class="slot">%s</span>' % m.group(0), t)
    t = re.sub("[%s]" % CIRC, lambda m: '<span class="mk">%d</span>' % (CIRC.index(m.group(0)) + 1), t)
    # 标号不单独掉到下一行：把它和前面最后一个词（中文取最后两个字）包进不换行的 span
    cjk = "　-〿一-鿿＀-￯"
    word = r'(<span class="slot">[^<]*</span>[^\s<]*|[%s]{1,2}|[^\s<%s]+)' % (cjk, cjk)
    def nb(m):
        tag, body, w, mk = m.group(1), m.group(2), m.group(3), m.group(4)
        head = "<%s>%s</%s>" % (tag, body, tag) if body.strip() else body
        return '%s<span class="nb"><%s>%s</%s>%s</span>' % (head, tag, w, tag, mk)
    t = re.sub(r'<(del|ins)>([^<]*?)%s</\1>(<span class="mk">\d+</span>)' % word, nb, t)
    t = re.sub(r'(<span class="slot">[^<]*</span>)\s*(<span class="mk">\d+</span>)', r'<span class="nb">\1\2</span>', t)
    return t


def block(md, nm):
    m = re.search(r"```%s\n(.*?)```" % re.escape(nm), md, re.S)
    return m.group(1).strip() if m else None


def section(md, title):
    m = re.search(r"^## %s.*?\n(.*?)(?=^## |\Z)" % re.escape(title), md, re.S | re.M)
    return m.group(1) if m else ""


def page_fields(md):
    f = {}
    for line in block(md, "page").split("\n"):
        k, _, v = line.partition(":")
        f[k.strip()] = v.strip()
    return f


def proof(P, summ, papers):
    return ('<a class="proof" href="papers.html"><span class="pf-n s9">%d</span>'
            '<span class="pf-t">篇高引论文<small>合计被引 %s 万次 · %d 条公开评审意见</small></span>'
            '<span class="pf-v">%s</span><span class="pf-go">看论文库 →</span></a>') % (
        summ["n"], wan(summ["cites_sum"]), summ["review_items"], venue_tags(papers, 5))


USED = set()                                          # 各章示例论文不重复，让读者看到更多论文
USED_DIRS = []                                        # 已经出现过的方向，按出现顺序


def build_section(md, ch, tpl, D, figs):
    no, cid, nm, en, cn = ch
    P = page_fields(md)
    papers = {p["id"]: p for p in D["papers"]}
    full = block(md, "prompt id=%s" % cid)
    short = block(md, "prompt-short id=%s" % cid)
    draft = [x.strip() for x in P["meta"].split("|") if x.strip().startswith("草稿")]
    hero = ('<section class="hero">\n  <div class="no s9" aria-hidden="true">%s</div>\n  <div class="kicker">写作 · 第%s章 · %s</div>\n'
            '  <h1 class="s9">%s</h1>\n  <p class="lead">%s</p>\n  %s\n  <div class="meta">%s</div>\n</section>') % (
        no, cn, en, nm, inline(P["lead"]), proof(P, D["summary"], D["papers"]),
        "".join("<span>%s</span>" % E(x) for x in draft + ["未经真实稿件测试"]) + '<span id="busuanzi_container_page_pv" style="display:none">本页浏览 <b id="busuanzi_value_page_pv">…</b> 次</span>')
    steps = re.findall(r"^\d+\.\s+\*\*(.+?)\*\*：(.+)$", section(md, "它会做什么"), re.M)
    st = '<ol class="steps">\n' + "".join('    <li><span class="n s9">%s</span><h3 class="s6">%s</h3><p>%s</p></li>\n' % (
        CN_NUM[i], E(h), inline(p)) for i, (h, p) in enumerate(steps)) + "  </ol>"
    # 前后对比
    ba = section(md, "前后对比")
    cap = ba.strip().split("\n")[0].strip()
    def quote(label):
        m = re.search(r"\*\*%s\*\*\s*\n+((?:>.*\n?)+)" % label, ba)
        paras = re.split(r"\n>\s*\n", m.group(1).strip())
        return "".join('<p>%s</p>' % inline("".join(l.lstrip("> ").strip() for l in p.split("\n"))) for p in paras)
    notes = []
    for line in block(md, "notes").split("\n"):
        n, old, new = [x.strip() for x in line.split("|")]
        o = E(old[1:]) if old.startswith("=") else "<s>%s</s>" % E(old) if old else "原稿没有"
        notes.append('    <li><span class="mk">%s</span><span>%s　<b>%s</b></span></li>' % (n, o, E(new)))
    ms = ('\n    <article class="sheet before">\n      <h3>修改前</h3>\n      %s\n    </article>\n'
          '    <article class="sheet after">\n      <h3>修改后</h3>\n      %s\n    </article>\n'
          '    <div class="nw">\n  <ol class="notes">\n%s\n  </ol>\n  <p class="cap">%s</p>\n    </div>\n  ') % (
        quote("修改前"), quote("修改后"), "\n".join(notes), E(cap))
    # 高引论文这样写：每个方向取被引最高、且这一章有“值得借鉴”的一篇
    ex = []
    # 方向轮换：各章依次取还没出现过的方向，每个方向取被引最高、且这一章有“值得借鉴”的论文
    cand = sorted((p for p in D["papers"] if any(s == nm for s, _ in p["learn"])), key=lambda p: -p["cites"])
    dirs = [d for d in D["summary"]["dirs"] if d not in USED_DIRS] + [d for d in D["summary"]["dirs"] if d in USED_DIRS]
    for d in dirs:
        if len(ex) == 3: break
        pick = next((p for p in cand if p["dir"] == d and p["id"] not in USED), None)
        if pick: ex.append(pick); USED.add(pick["id"]); USED_DIRS.append(d) if d not in USED_DIRS else None
    exh = "".join(('<a class="ex-card" href="papers.html#%s"><span class="ex-h"><b class="s6">%s</b><span class="ex-c">被引 %s</span></span>'
                   '<span class="ex-v">%s · %d · %s</span><p>%s</p><span class="ex-go">看这篇的全部要点 →</span></a>') % (
        p["id"], E(name(p)), format(p["cites"], ","), E(p["vshort"]), p["year"], E(p["dir"]), E(next(t for s, t in p["learn"] if s == nm))) for p in ex)
    exs = ('<section class="sec" id="examples">\n  <div class="sec-h"><h2 class="s6">高引论文这样写</h2><i>EXAMPLES</i><em>每个方向一篇</em></div>\n'
           '  <div class="exm">%s</div>\n</section>') % exh
    # 本章配图
    fs = ""
    if cid in FIGSTRIP:
        txt, ids = FIGSTRIP[cid]
        F = {f["id"]: f for f in figs}
        tiles = "".join('<a href="figures.html#%s"><span class="plate"><img src="img/%s.webp" alt="%s" loading="lazy"></span><span class="s6">%s<small>%s · %s</small></span></a>' % (
            i, i, E(F[i]["名称"]), E(F[i]["名称"]), E(F[i]["出处"]["发表处"]), F[i]["出处"]["年份"]) for i in ids)
        fs = ('<section class="sec" id="figs">\n  <div class="sec-h"><h2 class="s6">本章配图</h2><i>FIGURES</i><em>%s</em></div>\n'
              '  <div class="fstrip">%s<a class="all" href="figures.html"><span><b class="s9">%d</b>张顶刊原图<br>去图表页 →</span></a></div>\n</section>') % (E(txt), tiles, len(figs))
    checks = re.findall(r"^\d+\.\s+(.+)$", section(md, "用完后自己核对"), re.M)
    ck = '<ul class="todo">\n' + "".join('    <li><label><input type="checkbox"><span>%s</span></label></li>\n' % inline(c, False) for c in checks) + "  </ul>"
    # 写法依据：每条都能点开看是哪些论文
    rows = [l.split("|") for l in block(md, "meters").split("\n")]
    meters = []
    for i, (lab, a, b, key) in enumerate(rows):
        a, b = int(a), int(b)
        r = D["rules"][key]
        assert (len(r["yes"]), r["n"]) == (a, b), (cid, lab, len(r["yes"]), r["n"], a, b)
        r["label"], r["page"] = lab, nm
        chips = "".join('<a href="papers.html#%s">%s<small>%s</small></a>' % (k, E(name(papers[k])), E(papers[k]["vshort"]))
                        for k in sorted(r["yes"], key=lambda k: -papers[k]["cites"]))
        who = '<div class="who"><p>做到的 %d 篇，按被引排序。<a href="papers.html#rule=%s">在论文库里看 →</a></p><div class="pc">%s</div></div>' % (a, key, chips)
        meters.append('    <li class="has%s" tabindex="0" aria-expanded="false"><span class="nm">%s<span class="ex">哪些论文</span></span><span class="fig s9" aria-label="%d 篇里 %d 篇">%d<small>/ %d 篇</small></span>'
                      '<span class="bar" aria-hidden="true"><i style="width:%.1f%%"></i></span>%s</li>' % (
                          " x" if i >= 4 else "", E(lab), b, a, a, b, 100 * a / b, who))
    more = '  <button class="ev-more" id="ev-more" data-label="查看全部 %d 条">查看全部 %d 条</button>\n' % (len(rows), len(rows)) if len(rows) > 4 else ""
    q = block(md, "quote")
    qh = ""
    if q:
        big, small, txt = q.split("|", 2)
        qh = '  <div class="quote">\n    <div class="big s9">%s<small> / %s</small></div>\n    <p>%s</p>\n  </div>\n' % (big, small, inline(txt).replace("<strong>", "<b>").replace("</strong>", "</b>"))
    ev = ('<section class="sec" id="evidence">\n  <div class="sec-h"><h2 class="s6">写法依据</h2><i>EVIDENCE</i><em>%s</em></div>\n'
          '  <p class="ev-intro">%s点任意一条，看是哪些论文做到了。</p>\n  <ul class="meters" id="meters">\n%s\n  </ul>\n%s%s  <p class="caveat">%s</p>\n</section>') % (
        E(P.get("ev_em", "37 篇高引论文")), inline(P["ev_intro"]), "\n".join(meters), more, qh, inline(block(md, "caveat")))
    i = [c[1] for c in CHAPTERS].index(cid)
    prev = ('<a href="%s.html"><small>上一章</small><b class="s6">%s</b></a>' % (CHAPTERS[i - 1][1], CHAPTERS[i - 1][2]) if i > 0
            else '<a href="index.html"><small>回到</small><b class="s6">首页</b></a>')
    nxt = ('<a class="nx" href="%s.html"><small>下一章</small><b class="s6">%s</b></a>' % (CHAPTERS[i + 1][1], CHAPTERS[i + 1][2]) if i + 1 < len(CHAPTERS)
           else '<a class="nx" href="figures.html"><small>写完了，去画图</small><b class="s6">图表</b></a>')
    pnh = '<nav class="pn" aria-label="上一章和下一章">\n  %s\n  %s\n</nav>' % (prev, nxt)
    toc = [("prompt", "提示词"), ("steps", "它会做什么"), ("ba", "落笔前后"), ("examples", "高引论文这样写")] + ([("figs", "本章配图")] if fs else []) + [("check", "用完后核对"), ("evidence", "写法依据")]
    toch = '<nav class="toc" aria-label="本页"><h4>本页</h4>%s</nav>' % "".join('<a href="#%s">%s</a>' % (i, t) for i, t in toc)
    body = tpl
    for k, v in {"TOC": toch, "NAME": nm, "RAIL": rail(cid, figs), "RAILFIG": railfig(figs), "HERO": hero, "STEPS_EN": "%s STEPS" % EN_NUM[len(steps)], "STEPS": st,
                 "MS": ms, "EXEMPLARS": exs, "FIGSTRIP": fs, "CHECKS": ck, "EVIDENCE": ev, "PN": pnh}.items():
        body = body.replace("{{%s}}" % k, v)
    body += ('\n<script type="text/plain" id="p-full">\n%s\n</script>\n<script type="text/plain" id="p-short">\n%s\n</script>' % (
        full.replace("</", "<\\/"), short.replace("</", "<\\/")))
    return body, P, full


# ---------- 首页 ----------
def build_home(D, figs, metas):
    S, papers = D["summary"], D["papers"]
    F = {f["id"]: f for f in figs}
    wall = "".join('<div class="wc">%s</div>' % "".join(
        '<a href="figures.html#%s" title="%s"><img src="img/%s.webp" alt="%s" width="%d" height="%d"></a>' % (i, E(F[i]["名称"]), i, E(F[i]["名称"]), F[i]["w"], F[i]["h"]) for i in col) for col in HOME_WALL)
    top = sorted(papers, key=lambda p: -p["cites"])
    famous = top[:6]
    fam = "".join('<a href="papers.html#%s">%s<small>%s</small></a>' % (p["id"], E(name(p)), format(p["cites"], ",")) for p in famous)
    chs = "".join('<a class="ch" href="%s.html"><span class="n s9">%s</span><b class="s6">%s</b><p>%s</p></a>' % (
        cid, no, nm, TAGLINE[cid]) for no, cid, nm, _, _ in CHAPTERS)
    cats = "".join('<a class="cat" href="figures.html#cat=%s"><img src="img/%s.webp" alt="" loading="lazy"><span class="ct"><b class="s6">%s</b><small>%d 张 · %s</small></span></a>' % (
        c, CAT_COVER[c], c, sum(1 for f in figs if f["大类"] == c), CAT_DESC[c]) for c in ["示意图", "数据图", "组合图"])
    return '''<main>
<section class="home-hero">
  <div>
    <div class="kicker">%s · %d 篇高引论文</div>
    <h1 class="s9"><span>照着顶刊，</span><br><span>写论文、<em>画图</em>。</span></h1>
    <p class="verse s6"><span>临顶刊之帖，</span><span><b class="v-seal s9">落笔</b>如有神</span></p>
    <p class="lead">六章写作提示词，每条规则都来自高引论文的统计；%d 张顶刊原图，连同提示词和配色一起复制给你的智能体。</p>
    <div class="cta"><a class="btn pri s6" href="abstract.html">开始写作 →</a><a class="btn s6" href="figures.html">看图表</a></div>
  </div>
  <div>
    <div class="wall">%s</div>
    <p class="wall-cap">图片均出自 CC BY 许可论文，点开可复制图片、提示词和配色</p>
  </div>
</section>

<section class="band">
  <div class="sec-h"><h2 class="s6">规则从哪里来</h2><i>EVIDENCE</i><a href="papers.html">看全部 %d 篇 →</a></div>
  <div class="stats">
    <div><b class="s9">%d<small>篇</small></b><span>高引论文，2022 到 2025 年</span></div>
    <div><b class="s9">%s<small>万</small></b><span>合计被引（%s，%s）</span></div>
    <div><b class="s9">%s</b><span>每篇被引中位数</span></div>
    <div><b class="s9">%d<small>条</small></b><span>公开评审意见，来自 %d 篇 Nature 系列论文</span></div>
  </div>
  <div class="vrow">%s</div>
  <div class="famous">其中有 %s</div>
</section>

<section class="band">
  <div class="sec-h"><h2 class="s6">写作</h2><i>SIX CHAPTERS</i><a href="abstract.html">从摘要开始 →</a></div>
  <div class="chs">%s</div>
</section>

<section class="band">
  <div class="sec-h"><h2 class="s6">图表</h2><i>FIGURES</i><a href="figures.html">看全部 %d 张 →</a></div>
  <div class="cats">%s</div>
</section>
''' % (E(S["field_name"]), S["n"], len(figs), wall, S["n"], S["n"], wan(S["cites_sum"]), S["cites_source"], S["cites_date"], format(S["cites_median"], ","),
              S["review_items"], S["reviews_with_items"], venue_tags(papers, 6), fam, chs, len(figs), cats) + "</main>"


def author_block():
    au = SITE.get("author", {})
    if not au: return "</main>"
    tags = "".join('<span>%s</span>' % E(t) for t in au.get("tags", []))
    cta = socials("btn pri s6")
    return """<section class="band" id="about">
  <div class="sec-h"><h2 class="s6">关于作者</h2><i>ABOUT</i></div>
  <div class="au">
    <div class="au-av" aria-hidden="true">🐯</div>
    <div class="au-tx">
      <b class="s6">%s</b>
      <div class="au-tags">%s</div>
      <p>%s</p>
    </div>
    <div class="au-cta">%s</div>
  </div>
</section>
</main>""" % (E(au.get("name") or au.get("headline", "")), tags, E(au.get("bio", "")), cta)


# ---------- 论文库 ----------
def build_papers(D):
    S, papers = D["summary"], D["papers"]
    mx = max(p["cites"] for p in papers)
    seg = lambda attr, vals, cnt: "".join('<button data-%s="%s" aria-pressed="%s">%s<sup>%d</sup></button>' % (attr, v, str(v == "全部").lower(), v, cnt(v)) for v in vals)
    items = []
    for p in papers:
        tags = ['<span class="vt%s">%s</span>' % (" gold" if p["vtype"] == "综合类期刊" else "", E(p["vshort"])), "<span>%d</span>" % p["year"], "<span>%s</span>" % E(p["dir"])]
        if p["review_items"]: tags.append('<span class="rv">附公开评审 · %d 条意见</span>' % p["review_items"])
        if p["figs"]: tags.append('<span>图表收录 %d 张</span>' % p["figs"])
        good = "".join("<li>%s%s</li>" % ("<em>%s</em>" % E(s) if s else "", E(t)) for s, t in p["good"][:2])
        learn = "".join("<dt>%s</dt><dd>%s</dd>" % (E(s), E(t)) for s, t in p["learn"])
        more = "".join("<li>%s%s</li>" % ("<em>%s</em>" % E(s) if s else "", E(t)) for s, t in p["good"][2:])
        links = ['<a href="https://doi.org/%s" target="_blank" rel="noopener">出版方页面</a>' % E(p["doi"])]
        if p["arxiv"]: links.append('<a href="https://arxiv.org/abs/%s" target="_blank" rel="noopener">arXiv</a>' % E(p["arxiv"]))
        if p["review"]: links.append('<a href="%s" target="_blank" rel="noopener">公开评审文件%s</a>' % (E(p["review"]), "" if p["review_items"] else "（无实质意见）"))
        if p["figs"]: links.append('<a href="figures.html#%s">看收录的图</a>' % next(f for f in FIGIDS if f.startswith(p["id"] + "_")))
        items.append('''<li class="pp" id="%s" data-dir="%s" data-vt="%s" data-rv="%d" data-cites="%d" data-year="%d">
  <div class="cit"><b class="s9">%s</b><small>次被引</small><i style="width:%.0f%%"></i></div>
  <div>
    <h3 class="s6">%s</h3>
    %s
    <div class="mt">%s<span>%s</span></div>
    <p class="ds">%s</p>
    <ul class="good">%s</ul>
    <details><summary>各章可学之处</summary><dl>%s</dl>%s</details>
    <div class="lk">%s</div>
  </div>
</li>''' % (p["id"], E(p["dir"]), E(p["vtype"]), 1 if p["review"] else 0, p["cites"], p["year"], format(p["cites"], ","), 100 * p["cites"] ** .5 / mx ** .5,
            E(name(p)), "" if p["title"].strip().lower() == name(p).lower() else '<p class="tt" lang="en">%s</p>' % E(p["title"]), "".join(tags), E(p["author"]), E(p["desc"]), good, learn,
            '<ul class="good">%s</ul>' % more if more else "", " · ".join(links)))
    return '''<main>
<section class="ph">
  <div class="kicker">论文库 · PAPERS</div>
  <h1 class="s9">规则从这 %d 篇论文里来</h1>
  <p class="lead">我们按章读完了每一篇，记下它们怎么写：缺口怎么讲、实验怎么组织、局限怎么交代。写作页上的每个比例，都能在这里找到对应的论文。原文请到出版方页面阅读。</p>
  <div class="stats">
    <div><b class="s9">%d<small>篇</small></b><span>2022 到 2025 年的高引论文</span></div>
    <div><b class="s9">%s</b><span>合计被引（%s，%s）</span></div>
    <div><b class="s9">%s</b><span>每篇被引中位数</span></div>
    <div><b class="s9">%d<small>条</small></b><span>公开评审意见；%d 篇附评审文件，%d 篇有实质意见</span></div>
  </div>
  <div class="vrow">%s</div>
  <p class="beta"><b>测试版</b><span>一句话介绍和可学之处由智能体阅读原文后整理，还没有逐条人工核对。发现与原文不符的地方，欢迎在 GitHub 提问题反馈。</span></p>
</section>

<div class="pfil">
  <div class="seg" role="group" aria-label="按方向筛选">%s</div>
  <div class="seg" role="group" aria-label="按发表类型筛选">%s</div>
  <div class="sort" role="group" aria-label="排序">排序 <button data-s="cites" aria-pressed="true">被引最多</button><button data-s="year" aria-pressed="false">最新</button></div>
</div>
<div class="rulebar" id="rulebar"><span id="rb-t"></span><button id="rb-x">看全部论文</button></div>
<p class="pnote">当前显示 <b id="pcount">%d</b> 篇。</p>
<ol class="plist" id="plist">
%s
</ol>
<p class="pnote">被引次数来自 %s（%s），通常低于 Google Scholar。一句话介绍和可学之处由本站整理：智能体逐章阅读原文后标注，程序检查格式，未逐条人工核对，以原文为准。“附公开评审”指出版方随文公开的同行评审文件。</p>
</main>
<script type="application/json" id="rules">%s</script>''' % (
        S["n"], S["n"], format(S["cites_sum"], ","), S["cites_source"], S["cites_date"], format(S["cites_median"], ","), S["review_items"],
        S["reviews_files"], S["reviews_with_items"], venue_tags(papers, 8),
        seg("d", ["全部"] + S["dirs"], lambda v: len(papers) if v == "全部" else sum(1 for p in papers if p["dir"] == v)),
        seg("v", ["全部"] + VT + ["公开评审"], lambda v: len(papers) if v == "全部" else sum(1 for p in papers if (p["review"] if v == "公开评审" else p["vtype"] == v))),
        len(papers), "\n".join(items), S["cites_source"], S["cites_date"],
        json.dumps({k: {"yes": r["yes"], "n": r["n"], "label": E(r.get("label", k)), "page": r.get("page", "")} for k, r in D["rules"].items() if "label" in r},
                   ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


FIGIDS = []


class Collect(HTMLParser):
    VOID = {"br", "meta", "link", "input", "img", "hr", "rect", "path"}
    def __init__(self):
        super().__init__(); self.stack = []; self.chars = {"s6": set(), "s9": set()}
    def handle_starttag(self, tag, attrs):
        if tag in self.VOID: return
        cls = (dict(attrs).get("class") or "").split()
        self.stack.append((tag, "s9" if "s9" in cls else "s6" if "s6" in cls else None))
    def handle_endtag(self, tag):
        while self.stack:
            if self.stack.pop()[0] == tag: break
    def handle_data(self, data):
        if any(t in ("script", "style") for t, _ in self.stack): return
        w = next((c for _, c in reversed(self.stack) if c), None)
        if w: self.chars[w].update(data)


def main():
    root, tdir, fsrc = sys.argv[1:4]
    T = lambda n: open(os.path.join(tdir, n), encoding="utf-8").read()
    out = os.path.join(root, "prototype")
    for d in ("fonts", "assets", "img"): os.makedirs(os.path.join(out, d), exist_ok=True)
    for nm_ in ("site.css", "site.js", "section.js", "figures.js", "papers.js"): shutil.copy(os.path.join(tdir, nm_), os.path.join(out, "assets", nm_))
    sp = os.path.join(root, "content", "site.json")
    if os.path.exists(sp): SITE.update(json.load(open(sp, encoding="utf-8")))
    # 领域：content/fields/<id>/paper/*.md 和 papers.json；第一个领域放在站点根目录，其余放在 <dir>/ 子目录
    if SITE.get("fields"):
        FIELDS[:] = SITE["fields"]
        for f in FIELDS:
            f["content"] = os.path.join(root, "content", "fields", f["id"])
    else:                                             # 旧结构：只有一个领域
        FIELDS[0]["content"] = os.path.join(root, "content")
    for f in FIELDS:
        pj = os.path.join(f["content"], "papers.json") if SITE.get("fields") else os.path.join(root, "content", "papers", "papers.json")
        f["D"] = json.load(open(pj, encoding="utf-8")); f["n"] = f["D"]["summary"]["n"]
    figs = json.load(open(os.path.join(root, "content", "figures", "figures.json"), encoding="utf-8"))
    for f in figs:
        p = os.path.join(root, "content", "figures", "img", f["id"] + ".webp")
        f["w"], f["h"] = Image.open(p).size
        shutil.copy(p, os.path.join(out, "img", f["id"] + ".webp"))
        FIGIDS.append(f["id"])
    shell_t = T("shell.html")
    c = Collect()
    GLOBAL = re.compile(r'((?:href|src)=")(assets/|img/|figures\.html)|(url\()(img/)')
    def write(fn, page):
        d = CUR["field"]["dir"] if CUR["field"] else ""
        if d:                                         # 子目录里的页面：共用资源和图表页改成上一级
            page = GLOBAL.sub(lambda m: (m.group(1) or m.group(3)) + "../" + (m.group(2) or m.group(4)), page)
        os.makedirs(os.path.join(out, d), exist_ok=True)
        open(os.path.join(out, d, fn), "w", encoding="utf-8").write(page)
        c.stack = []; c.feed(page)
        assert "{{" not in page, (fn, re.findall(r"\{\{\w+\}\}", page))
        print(d + fn, len(page) // 1024, "KB")
    for F in FIELDS:
        CUR["field"], D = F, F["D"]
        n = D["summary"]["n"]; USED.clear(); USED_DIRS.clear()
        metas = {}
        for ch in CHAPTERS:
            mdp = os.path.join(F["content"], "paper", ch[1] + ".md")
            md = open(mdp, encoding="utf-8").read()
            CUR["page"] = ch[1] + ".html"
            body, P, full = build_section(md, ch, T("section.html"), D, figs)
            metas[ch[1]] = {}
            attrs = ' data-ref="%s"' % E(P["ref"])
            write(ch[1] + ".html", shell(shell_t, "%s · %s · 落笔 论文提示词手册" % (ch[2], F["name"]), P["desc"], body, "write", n, scripts=["section.js"], attrs=attrs))
            for line in full.split("\n"):             # 提示词里由脚本渲染成宋体的行
                if re.match(r"^第.步：", line) or line in ("结构", "表达", "底线", "我的材料"):
                    c.chars["s6"].update(line)
        CUR["page"] = "papers.html"
        write("papers.html", shell(shell_t, "论文库 · %s · 落笔 论文提示词手册" % F["name"], "落笔 %s 的写作规则来自这 %d 篇高引论文：出处、被引次数和每篇的可学之处。" % (F["name"], n),
                                   build_papers(D), "papers", n, scripts=["papers.js"], attrs=' class="wide"'))
        CUR["page"] = "index.html"
        write("index.html", shell(shell_t, "落笔 · 照着顶刊写论文、画图" + ("" if not F["dir"] else " · " + F["name"]), "论文写作提示词和顶刊图表样式，规则来自 %d 篇高引论文的统计。" % n,
                                  build_home(D, figs, metas), "home", n, attrs=' class="wide"'))
    # 图表页：各领域共用，放在根目录；图片以 data URI 内嵌（本地打开时复制图片需要同源）
    CUR["field"], CUR["page"] = None, "figures.html"
    n = FIELDS[0]["n"]
    fd = [dict(f, src="data:image/webp;base64," + base64.b64encode(open(os.path.join(root, "content", "figures", "img", f["id"] + ".webp"), "rb").read()).decode()) for f in figs]
    srcs = sorted({f["出处"]["发表处"] for f in figs})
    body = T("figures.html").replace("{{N}}", str(len(figs))).replace("{{N_CAT}}", str(len({f["大类"] for f in figs}))) \
        .replace("{{N_SRC}}", str(len({f["id"].split("_")[0] for f in figs}))).replace("{{SRC_VENUES}}", "、".join(srcs))
    after = T("figures.after.html").replace("{{DATA}}", json.dumps(fd, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    write("figures.html", shell(shell_t, "图表 · 落笔 论文提示词手册", "挑一张顶刊原图，把图、提示词和配色一起交给你的智能体，用你自己的数据画出同样风格的图。",
                                body, "fig", n, after=after, scripts=["figures.js"], attrs=' class="wide"'))
    for f in figs:
        c.chars["s6"].update(f["名称"])
        for line in f["提示词"].split("\n"):
            if re.match(r"^(风格要点|配色方案|要求)", line): c.chars["s6"].update(line)
    c.chars["s9"].update("已复制")
    base = set("0123456789/%.,:;·—-–()（）【】《》“”‘’、，。：；！？+ →")
    for key, weight, src in (("s6", 600, "SourceHanSerifCN-SemiBold.otf"), ("s9", 900, "SourceHanSerifCN-Heavy.otf")):
        chars = "".join(sorted((c.chars[key] | base) - {"\n", "\t"}))
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "palt", "liga"]; opts.name_IDs = [1, 2, 4, 6]; opts.notdef_outline = True
        font = TTFont(os.path.join(fsrc, src))
        sub = subset.Subsetter(opts); sub.populate(text=chars); sub.subset(font)
        for rec in font["name"].names:                # OFL 保留字体名：改动后的字体不得沿用原名
            rec.string = {1: "Luobi Song", 2: "Regular", 4: "Luobi Song %d" % weight, 6: "LuobiSong-%d" % weight}.get(rec.nameID, "Luobi Song")
        dst = os.path.join(out, "fonts", "luobi-song-%d.woff2" % weight)
        font.flavor = "woff2"; font.save(dst)
        print(key, len(chars), "字 →", os.path.getsize(dst) // 1024, "KB")
    open(os.path.join(out, "fonts", "OFL.txt"), "w", encoding="utf-8").write(
        "luobi-song-*.woff2 是思源宋体（Source Han Serif）的裁剪版，只保留本站标题用到的字，并按许可要求改名为 Luobi Song。\n原字体许可如下。\n\n" + open(os.path.join(fsrc, "LICENSE.txt"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
