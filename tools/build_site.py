"""生成网站样张：首页、六个写作章节页、图表页、论文库，并按实际用到的字裁剪标题字体。
用法: python build_site.py <项目目录> <模板目录> <字体源目录>
  模板目录：shell.html（页眉页脚）、section.html、figures.html、figures.after.html、landscape.svg、site.css、site.js、section.js、figures.js、papers.js。
  内容：content/fields/<领域>、content/intro、content/writing、content/figures 和 content/site.json。
  输出到 prototype/：index.html、<章节>.html、figures.html、papers.html、assets/、img/、fonts/。
依赖: pip install fonttools brotli pillow
"""
import base64, hashlib, html, json, os, re, shutil, sys
from pathlib import Path
from html.parser import HTMLParser
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image
from showcase import writing_library, examples_html, load_figures, field_figures, comparison_html, read

# 写作章节：编号、id、名称、英文名、中文序号
CHAPTERS = [("01", "abstract", "摘要", "ABSTRACT", "一"), ("02", "intro", "引言", "INTRODUCTION", "二"),
            ("03", "related", "相关工作", "RELATED WORK", "三"), ("04", "method", "方法", "METHOD", "四"),
            ("05", "experiments", "实验", "EXPERIMENTS", "五"), ("06", "conclusion", "结论", "CONCLUSION", "六")]
EN_NUM = {2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE"}
CN_NUM = "壹贰叁肆伍陆"
CIRC = "①②③④⑤⑥⑦⑧⑨"
# 写作页的“本章配图”：只放和这一章直接相关的图
QUESTIONS = {
    "abstract": "如何让读者一眼看懂你做了什么、发现了什么？",
    "intro": "从哪里写起，读者才会关心你的研究问题？",
    "related": "怎样串联已有研究，讲清你的工作与它们的关系？",
    "method": "怎样让读者跟上思路，理解每一步的设计？",
    "experiments": "如何让实验数据回答你提出的问题？",
    "conclusion": "哪些发现值得带走，又能用在什么条件下？",
}
FIG_CAPTIONS = {"intro": "交代问题与研究思路", "method": "展示方法与设计", "experiments": "呈现实验结果"}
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


FIELD_PATHS = {
    "eng": "M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5M12 12v10M7.5 4.5l9 5v4",
    "rcv": "M8 3H4v4m12-4h4v4M4 17v4h4m12-4v4h-4M2 12q10-13 20 0-10 13-20 0zm13 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
    "energy": "M8 2h8l4 7-4 7H8L4 9zM4 9h16M8 2l4 7 4-7m-4 7v7m-4 0-3 5m11-5 3 5",
    "ai": "M7 5h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m14 0h3M2 15h3m14 0h3",
    "ece": "M5 4a10 10 0 0 0 0 14M8 7a6 6 0 0 0 0 8M19 4a10 10 0 0 1 0 14M16 7a6 6 0 0 1 0 8M14 11a2 2 0 1 1-4 0 2 2 0 1 1 4 0m-2 2v8M9 21h6",
    "mech": "M10 2h4l.6 2.5 2 .9L19 4l2 3.6-1.9 1.9v2.9l2.3 1.4-1.4 3.7-2.6-.4-2.7 2L14 22h-4l-.7-2.9-2.7-2-2.6.4-1.4-3.7 2.3-1.4V9.5L3 7.6 5 4l2.4 1.4 2-.9zM16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0",
    "climate": "M3 19h18m-18-4L9 6l5 9 3-4 4 4M14 5a3 3 0 1 1 3 3M7 22h10",
    "bme": "M5 3c0 10 14 8 14 18M19 3c0 10-14 8-14 18M6 6h12M9 9h6m-6 6h6m-9 3h12",
}


def field_items(home=False):
    out = []
    for f in FIELDS:
        href = rel(CUR["field"]["dir"], f["dir"]) + CUR["page"]
        on = f["id"] == CUR["field"]["id"]
        path = FIELD_PATHS.get(f["id"], FIELD_PATHS["eng"])
        current = ' aria-current="page"' if on else ""
        out.append(f'<a href="{href}"{current}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>'
                   f'<b>{E(f["name"])}</b><small>{f["n"]} 篇{"论文" if home else ""}</small></a>')
    return "\n".join(out)


DY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 3v11.2a3.3 3.3 0 1 1-3.3-3.3" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M14.5 3c.4 2.6 2.2 4.3 4.8 4.6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'


def socials(cls="soc"):
    out = []
    for l in SITE.get("links", []):
        if not l.get("url"): continue
        out.append('<a class="%s" href="%s" target="_blank" rel="noopener me">%s<span>%s</span></a>' % (cls, E(l["url"]), DY_ICON if l["platform"] == "抖音" else "", E(l.get("cta") or l["platform"])))
    return "".join(out)


def shell(tpl, title, desc, body, nav, after="", scripts=(), attrs=""):
    fname = CUR["field"]["name"]
    chapters = "".join(f'<a href="{cid}.html">{nm}</a>' for _, cid, nm, *_ in CHAPTERS)
    social = "".join(f'<a href="{E(item["url"])}" target="_blank" rel="noopener me">{E(item["platform"])}主页</a>'
                     for item in SITE.get("links", []) if item.get("url"))
    on = lambda k: ' class="on" aria-current="page"' if nav == k else ""
    page_css = {"write": "section", "fig": "figures"}.get(nav)
    style = f'<link rel="stylesheet" href="assets/{page_css}.css">' if page_css else ""
    out = tpl.replace("{{PAGE_CSS}}", style)
    for k, v in {"TITLE": title, "DESC": E(desc), "BODY": body, "AFTER": after, "FIELD_NAME": E(fname), "FIELD_ITEMS": field_items(),
                 "ON_HOME": on("home"), "ON_WRITE": on("write"), "ON_FIG": on("fig"), "ON_PAPERS": on("papers"),
                 "SCRIPTS": "\n".join('<script src="assets/%s"></script>' % s for s in scripts), "BODY_ATTRS": attrs, "FOOT_CHAPTERS": chapters,
                 "SOCIAL": social, "REPO": E(SITE["repository"]), "COUNTER": E(SITE.get("counter", ""))}.items():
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


def publication_mix(summary):
    meetings = summary["vtype"].get("会议", 0)
    return (f'{summary["n"] - meetings} 篇期刊论文 · {meetings} 篇会议论文'
            if meetings else f'{summary["n"]} 篇期刊论文')


def paper_stat(summary):
    if summary["review_items"]:
        return f'<b class="s9">{summary["review_items"]}<small>条</small></b><span>来自 {summary["reviews_with_items"]} 篇论文的公开评审意见</span>'
    return f'<b class="s9">{len(summary["dirs"])}<small>个</small></b><span>细分研究方向 · 可查开放全文</span>'


def proof(P, summ, papers):
    metric = (f'{summ["review_items"]} 条公开评审意见' if summ["review_items"] else "附开放全文")
    return ('<a class="proof" href="papers.html"><span class="pf-n s9">%d</span>'
            '<span class="pf-t">篇高引论文<small>合计被引 %s 万次 · %s</small></span>'
            '<span class="pf-v">%s</span><span class="pf-go">看论文库 →</span></a>') % (
        summ["n"], wan(summ["cites_sum"]), metric, venue_tags(papers, 5))


def build_section(md, ch, tpl, D, figs):
    no, cid, nm, en, cn = ch
    P = page_fields(md)
    papers = {p["id"]: p for p in D["papers"]}
    full = block(md, "prompt id=%s" % cid)
    short = block(md, "prompt-short id=%s" % cid)
    examples = CUR["field"]["examples"][cid]
    samples = examples_html(examples, nm, papers)
    samples["COMPARE"] = comparison_html(CUR["field"]["comparison"], examples) if cid == "intro" else ""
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
    fs = ""
    strips = CUR["field"]["strips"]
    if cid in strips:
        txt, ids = FIG_CAPTIONS[cid], strips[cid]
        F = {f["id"]: f for f in figs}
        tiles = "".join('<a href="figures.html#%s"><span class="plate"><img src="img/%s" alt="%s" loading="lazy"></span><span class="s6">%s<small>%s · %s</small></span></a>' % (
            i, F[i]["image"], E(F[i]["名称"]), E(F[i]["名称"]), E(F[i]["出处"]["发表处"]), F[i]["出处"]["年份"]) for i in ids)
        fs = ('<section class="sec" id="figs">\n  <div class="sec-h"><h2 class="s6">本章配图</h2><i>FIGURES</i><em>%s</em></div>\n'
              '  <div class="fstrip">%s<a class="all" href="figures.html#all"><span><b class="s9">%d</b>张顶刊原图<br>去图表页 →</span></a></div>\n</section>') % (E(txt), tiles, len(figs))
    checks = re.findall(r"^\d+\.\s+(.+)$", section(md, "用完后自己核对"), re.M)
    ck = '<ul class="todo">\n' + "".join('    <li><label><input type="checkbox"><span>%s</span></label></li>\n' % inline(c, False) for c in checks) + "  </ul>"
    # 写法依据：每条都能点开看是哪些论文
    rows = [l.split("|") for l in block(md, "meters").split("\n")]
    meters = []
    visible = int(P.get("visible_meters", 4))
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
                          " x" if i >= visible else "", E(lab), b, a, a, b, 100 * a / b, who))
    reveal = P.get("more_meters", "查看全部 %d 条" % len(rows))
    more = f'  <button class="ev-more" id="ev-more" data-label="{E(reveal)}">{E(reveal)}</button>\n' if len(rows) > visible else ""
    q = block(md, "quote")
    qh = ""
    if q:
        big, small, txt = q.split("|", 2)
        qh = '  <div class="quote">\n    <div class="big s9">%s<small> / %s</small></div>\n    <p>%s</p>\n  </div>\n' % (big, small, inline(txt).replace("<strong>", "<b>").replace("</strong>", "</b>"))
    ev = ('<section class="sec" id="evidence">\n  <div class="sec-h"><h2 class="s6">写法依据</h2><i>EVIDENCE</i><em>%s</em></div>\n'
          '  <p class="ev-intro">%s点任意一条，看是哪些论文做到了。</p>\n  <ul class="meters" id="meters">\n%s\n  </ul>\n%s%s  <p class="caveat">%s</p>\n</section>') % (
        E(P.get("ev_em", "%d 篇高引论文" % len(papers))), inline(P["ev_intro"]), "\n".join(meters), more, qh, inline(block(md, "caveat")))
    i = [c[1] for c in CHAPTERS].index(cid)
    prev = ('<a href="%s.html"><small>上一章</small><b class="s6">%s</b></a>' % (CHAPTERS[i - 1][1], CHAPTERS[i - 1][2]) if i > 0
            else '<a href="index.html"><small>回到</small><b class="s6">首页</b></a>')
    nxt = ('<a class="nx" href="%s.html"><small>下一章</small><b class="s6">%s</b></a>' % (CHAPTERS[i + 1][1], CHAPTERS[i + 1][2]) if i + 1 < len(CHAPTERS)
           else '<a class="nx" href="figures.html"><small>写完了，去画图</small><b class="s6">图表</b></a>')
    pnh = '<nav class="pn" aria-label="上一章和下一章">\n  %s\n  %s\n</nav>' % (prev, nxt)
    body = tpl
    parts = {"NAME": nm, "QUESTION": QUESTIONS[cid], "RAIL": rail(cid, figs), "STEPS": st,
             "PROOF": proof(P, D["summary"], D["papers"]), "MS": ms, "FIGSTRIP": fs,
             "CHECKS": ck, "EVIDENCE": ev, "PN": pnh, **samples}
    for key, value in parts.items():
        body = body.replace("{{%s}}" % key, value)
    body += ('\n<script type="text/plain" id="p-full">\n%s\n</script>\n<script type="text/plain" id="p-short">\n%s\n</script>' % (
        full.replace("</", "<\\/"), short.replace("</", "<\\/")))
    return body, P, full


# ---------- 首页 ----------
def build_home(D, figs, metas):
    S, papers = D["summary"], D["papers"]
    years = [int(p["year"]) for p in papers]
    F = {f["id"]: f for f in figs}
    ids = [f["id"] for f in figs if f["featured"]]
    # 首页只陈列前六张图。让总高度较大的一列居中，避免左右留白过大。
    columns = [ids[i:i + 2] for i in range(0, 6, 2)]
    def column_height(column):
        return sum(min(176, max(94, F[i]["h"] * 166 / F[i]["w"])) for i in column)
    columns.sort(key=column_height)
    columns = [columns[1], columns[2], columns[0]]
    covers = {cat: next(f["id"] for f in figs if f["大类"] == cat) for cat in CAT_DESC}
    wall = "".join('<div class="wc">%s</div>' % "".join(
        '<a href="figures.html#%s" title="%s"><img src="img/%s" alt="%s" width="%d" height="%d"></a>' % (i, E(F[i]["名称"]), F[i]["image"], E(F[i]["名称"]), F[i]["w"], F[i]["h"]) for i in col) for col in columns)
    top = sorted(papers, key=lambda p: -p["cites"])
    famous = top[:6]
    fam = "".join('<a href="papers.html#%s">%s<small>%s</small></a>' % (p["id"], E(name(p)), format(p["cites"], ",")) for p in famous)
    chs = "".join('<a class="ch" href="%s.html"><span class="n s9">%s</span><b class="s6">%s</b><p>%s</p></a>' % (
        cid, no, nm, TAGLINE[cid]) for no, cid, nm, _, _ in CHAPTERS)
    cats = "".join('<a class="cat" href="figures.html#cat=%s"><img src="img/%s" alt="" loading="lazy"><span class="ct"><b class="s6">%s</b><small>%d 张 · %s</small></span></a>' % (
        c, F[covers[c]]["image"], c, sum(1 for f in figs if f["大类"] == c), CAT_DESC[c]) for c in ["示意图", "数据图", "组合图"])
    return '''<main>
<section class="home-hero">
  <div>
    <div class="kicker">%s · %s</div>
    <h1 class="s9"><span>照着顶刊，</span><br><span>写论文、<em>画图</em>。</span></h1>
    <p class="lead">从六章写作范例中挑选写法，或从 %d 张论文原图中选布局和配色。复制简短提示词，和你的智能体一起打磨。</p>
    <div class="cta"><a class="btn pri s6" href="intro.html">挑选写法<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 10h16m-6-6 6 6-6 6"/></svg></a><a class="btn s6" href="figures.html">挑选图样<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 10h16m-6-6 6 6-6 6"/></svg></a></div>
  </div>
  <div>
    <div class="wall">%s</div>
    <a class="wall-cap" href="figures.html">浏览本领域推荐图样 <span aria-hidden="true">↗</span></a>
  </div>
</section>

<nav class="field-strip" aria-label="浏览研究领域">%s</nav>

<section class="band">
  <div class="sec-h"><h2 class="s6">范例来自哪些论文</h2><i>EVIDENCE</i><a href="papers.html">看全部 %d 篇 →</a></div>
  <div class="stats">
    <div><b class="s9">%d<small>篇</small></b><span>高引论文，%d 到 %d 年</span></div>
    <div><b class="s9">%s<small>万</small></b><span>合计被引（%s，%s）</span></div>
    <div><b class="s9">%s</b><span>每篇被引中位数</span></div>
    <div>%s</div>
  </div>
  <div class="vrow">%s</div>
  <div class="famous">其中有 %s</div>
</section>

<section class="band">
  <div class="sec-h"><h2 class="s6">写作</h2><i>SIX CHAPTERS</i><a href="intro.html">挑选写法 →</a></div>
  <div class="chs">%s</div>
</section>

<section class="band">
  <div class="sec-h"><h2 class="s6">图表</h2><i>FIGURES</i><a href="figures.html#all">看全部 %d 张 →</a></div>
  <div class="cats">%s</div>
</section>
''' % (E(S["field_name"]), publication_mix(S), len(figs), wall, field_items(home=True), S["n"], S["n"], min(years), max(years), wan(S["cites_sum"]), S["cites_source"], S["cites_date"], format(S["cites_median"], ","),
              paper_stat(S), venue_tags(papers, 6), fam, chs, len(figs), cats) + "</main>"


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
    years = [int(p["year"]) for p in papers]
    mx = max(p["cites"] for p in papers)
    seg = lambda attr, vals, cnt: "".join('<button data-%s="%s" aria-pressed="%s">%s<sup>%d</sup></button>' % (attr, v, str(v == "全部").lower(), v, cnt(v)) for v in vals)
    included = [v for v in VT if S["vtype"].get(v)]
    if S["reviews_files"]:
        included.append("公开评审")
    lead = "按方向挑选论文，先看研究问题和可借鉴的写法。点击论文下方的链接，可以核对原文或进入相关范例。"
    if S.get("automatic"):
        lead = "按方向筛选可查全文的高被引期刊研究。每篇精选两处写法，并列出便于回查原文的结构标记。"
    if CUR["field"]["id"] == "rcv":
        lead += "各章写法统计沿用首批 37 篇的标注。"
    items = []
    for p in papers:
        tags = ['<span class="vt%s">%s</span>' % (" gold" if p["vtype"] == "综合类期刊" else "", E(p["vshort"])), "<span>%d</span>" % p["year"], "<span>%s</span>" % E(p["dir"])]
        if p["review_items"]: tags.append('<span class="rv">附公开评审 · %d 条意见</span>' % p["review_items"])
        if p["figs"]: tags.append('<span>图表收录 %d 张</span>' % p["figs"])
        good = "".join("<li>%s%s</li>" % ("<em>%s</em>" % E(s) if s else "", E(t)) for s, t in p["good"][:2])
        learn = "".join("<dt>%s</dt><dd>%s</dd>" % (E(s), E(t)) for s, t in p["learn"])
        detail_label = "各章可学之处"
        if S.get("automatic"):
            detail_label = "在原文里找这些写法"
            learn = "".join("<dt>%s</dt><dd>%s</dd>" % (E(rule["page"]), E(rule["label"]))
                            for rule in D["rules"].values() if "label" in rule and p["id"] in rule["yes"])
        more = "".join("<li>%s%s</li>" % ("<em>%s</em>" % E(s) if s else "", E(t)) for s, t in p["good"][2:])
        links = ['<a href="https://doi.org/%s" target="_blank" rel="noopener">出版方页面</a>' % E(p["doi"])]
        if p.get("pmcid"):
            links.append('<a href="https://pmc.ncbi.nlm.nih.gov/articles/%s/" target="_blank" rel="noopener">开放全文</a>' % E(p["pmcid"]))
        for _, chapter, label, *_ in CHAPTERS:
            if chapter in p.get("examples", {}):
                links.append('<a href="%s.html#sample-%s">%s范例</a>' % (chapter, p["id"], label))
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
    <details><summary>%s</summary><dl>%s</dl>%s</details>
    <div class="lk">%s</div>
  </div>
</li>''' % (p["id"], E(p["dir"]), E(p["vtype"]), 1 if p["review"] else 0, p["cites"], p["year"], format(p["cites"], ","), 100 * p["cites"] ** .5 / mx ** .5,
            E(name(p)), "" if p["title"].strip().lower() == name(p).lower() else '<p class="tt" lang="en">%s</p>' % E(p["title"]), "".join(tags), E(p["author"]), E(p["desc"]), good, detail_label, learn,
            '<ul class="good">%s</ul>' % more if more else "", " · ".join(links)))
    return '''<main>
<section class="ph">
  <div class="kicker">论文库 · PAPERS</div>
  <h1 class="s9">本领域的 %d 篇论文</h1>
  <p class="lead">%s　%s。</p>
  <div class="stats">
    <div><b class="s9">%d<small>篇</small></b><span>%d 到 %d 年的高引论文</span></div>
    <div><b class="s9">%s</b><span>合计被引（%s，%s）</span></div>
    <div><b class="s9">%s</b><span>每篇被引中位数</span></div>
    <div>%s</div>
  </div>
  <div class="vrow">%s</div>
  <p class="beta"><b>测试版</b><span>一句话介绍和可学之处由智能体阅读原文后整理，还没有逐条人工核对。如与原文不符，欢迎<a href="{{REPO}}/issues" target="_blank" rel="noopener">在 GitHub 反馈</a>。</span></p>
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
<p class="pnote">被引次数来自 %s（%s），通常低于 Google Scholar。引文数据为收录时的快照，入选还考虑研究方向、可读性及原文可用性。</p>
</main>
<script type="application/json" id="rules">%s</script>''' % (
        S["n"], lead, publication_mix(S), S["n"], min(years), max(years), format(S["cites_sum"], ","), S["cites_source"], S["cites_date"], format(S["cites_median"], ","), paper_stat(S), venue_tags(papers, 8),
        seg("d", ["全部"] + S["dirs"], lambda v: len(papers) if v == "全部" else sum(1 for p in papers if p["dir"] == v)),
        seg("v", ["全部"] + included, lambda v: len(papers) if v == "全部" else sum(1 for p in papers if (p["review"] if v == "公开评审" else p["vtype"] == v))),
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
    revisions = {}
    for asset in ("site.css", "site.js", "landscape.svg", "section.css", "section.js", "figures.css", "figures.js", "papers.js"):
        source = Path(tdir) / asset
        shutil.copy(source, Path(out) / "assets" / asset)
        revisions[asset] = hashlib.sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:10]
    sp = os.path.join(root, "content", "site.json")
    if os.path.exists(sp): SITE.update(json.load(open(sp, encoding="utf-8")))
    # 领域：content/fields/<id>/paper/*.md 和 papers.json；第一个领域放在站点根目录，其余放在 <dir>/ 子目录
    if SITE.get("fields"):
        FIELDS[:] = SITE["fields"]
        for f in FIELDS:
            f["content"] = os.path.join(root, "content", "fields", f["id"])
    else:                                             # 旧结构：只有一个领域
        FIELDS[0]["content"] = os.path.join(root, "content")
    comparisons = read(Path(root) / "content" / "writing" / "comparisons.json")
    for f in FIELDS:
        pj = os.path.join(f["content"], "papers.json") if SITE.get("fields") else os.path.join(root, "content", "papers", "papers.json")
        f["comparison"] = comparisons[f["id"]]
        f["D"] = json.load(open(pj, encoding="utf-8")); f["n"] = f["D"]["summary"]["n"]
        f["examples"] = writing_library(root, f)
    library = load_figures(root)
    index = {f["id"]: f for f in library}
    for field in FIELDS:
        assert len(set(field["gallery"])) == len(field["gallery"]) >= 30, field["name"]
        for key in field["gallery"]:
            index[key].setdefault("fields", []).append(field["name"])
        assert all(set(ids) <= set(field["gallery"]) for ids in field["strips"].values())
    assert all(f.get("fields") for f in library)
    for f in library:
        p = os.path.join(root, "content", "figures", "img", f["image"])
        f["w"], f["h"] = Image.open(p).size
        shutil.copy(p, os.path.join(out, "img", f["image"]))
        FIGIDS.append(f["id"])
    shell_t = T("shell.html")
    c = Collect()
    GLOBAL = re.compile(r'((?:href|src)=")(assets/|img/)|(url\()(img/)')
    def write(fn, page):
        d = CUR["field"]["dir"] if CUR["field"] else ""
        # 新页面需要匹配同一版脚本，避免旧缓存造成控件失效。
        for asset, revision in revisions.items():
            page = page.replace(f'"assets/{asset}"', f'"assets/{asset}?v={revision}"')
        if d:                                         # 子目录里的页面：共用资源改成上一级
            page = GLOBAL.sub(lambda m: (m.group(1) or m.group(3)) + "../" + (m.group(2) or m.group(4)), page)
        os.makedirs(os.path.join(out, d), exist_ok=True)
        open(os.path.join(out, d, fn), "w", encoding="utf-8").write(page)
        c.stack = []; c.feed(page)
        assert "{{" not in page, (fn, re.findall(r"\{\{\w+\}\}", page))
        print(d + fn, len(page) // 1024, "KB")
    for F in FIELDS:
        CUR["field"], D = F, F["D"]
        n = D["summary"]["n"]
        figs = field_figures(library, F)
        metas = {}
        for ch in CHAPTERS:
            mdp = os.path.join(F["content"], "paper", ch[1] + ".md")
            md = open(mdp, encoding="utf-8").read()
            CUR["page"] = ch[1] + ".html"
            body, P, full = build_section(md, ch, T("section.html"), D, figs)
            metas[ch[1]] = {}
            attrs = ' class="wide write-page" data-ref="%s"' % E(P["ref"])
            write(ch[1] + ".html", shell(shell_t, "%s · %s · 落笔 论文提示词手册" % (ch[2], F["name"]), P["desc"], body, "write", scripts=["section.js"], attrs=attrs))
            for line in full.split("\n"):             # 提示词里由脚本渲染成宋体的行
                if re.match(r"^第.步：", line) or line in ("结构", "表达", "底线", "我的材料"):
                    c.chars["s6"].update(line)
        CUR["page"] = "papers.html"
        write("papers.html", shell(shell_t, "论文库 · %s · 落笔 论文提示词手册" % F["name"], "落笔 %s 的写作规则来自这 %d 篇高引论文：出处、被引次数和每篇的可学之处。" % (F["name"], n),
                                   build_papers(D), "papers", scripts=["papers.js"], attrs=' class="wide"'))
        CUR["page"] = "index.html"
        write("index.html", shell(shell_t, "落笔 · 照着顶刊写论文、画图" + ("" if not F["dir"] else " · " + F["name"]), "论文写作提示词和顶刊图表样式，规则来自 %d 篇高引论文的统计。" % n,
                                  build_home(D, figs, metas), "home", attrs=' class="wide"'))
        CUR["page"] = "figures.html"
        # 双击 HTML 也能复制图片，各领域共用同一份按需加载的本地图像数据。
        items = [dict(f, src=rel(F["dir"], "") + "img/" + f["image"]) for f in figs]
        search_example = {"eng": "多图", "rcv": "轨迹对比", "energy": "裂纹"}.get(F["id"], items[0]["tasks"][0])
        body = T("figures.html").replace("{{SEARCH_EXAMPLE}}", search_example).replace("{{N}}", str(len(items))).replace(
            "{{N_SRC}}", str(len({f["出处"]["DOI"] for f in items})))
        data = json.dumps(items, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        after = T("figures.after.html").replace("{{DATA}}", data)
        write("figures.html", shell(shell_t, "科研图表 · %s · 落笔" % F["name"],
              "浏览论文图样，独立选择参考图与配色，生成简短的绘图提示词。", body, "fig",
              after=after, scripts=["figures.js"], attrs=' class="wide"'))
    images = {}
    for f in library:
        with open(os.path.join(out, "img", f["image"]), "rb") as img:
            mime = "image/jpeg" if f["image"].endswith(".jpg") else "image/webp"
            images[f["id"]] = "data:" + mime + ";base64," + base64.b64encode(img.read()).decode()
    offline = Path(out) / "assets" / "offline-images.js"
    bundle = "window.luobiImages=" + json.dumps(images, separators=(",", ":")) + ";\n"
    if not offline.exists() or offline.read_text(encoding="utf-8") != bundle:
        offline.write_text(bundle, encoding="utf-8")
    for f in library:
        c.chars["s6"].update(f["名称"])
    c.chars["s9"].update("已复制")
    base = set("0123456789/%.,:;·—-–()（）【】《》“”‘’、，。：；！？+ →")
    for key, weight, src in (("s6", 600, "SourceHanSerifCN-SemiBold.otf"), ("s9", 900, "SourceHanSerifCN-Heavy.otf")):
        chars = "".join(sorted((c.chars[key] | base) - {"\n", "\t"}))
        opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "palt", "liga"]; opts.name_IDs = [1, 2, 4, 6]; opts.notdef_outline = True
        font = TTFont(os.path.join(fsrc, src), recalcTimestamp=False)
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
