"""生成网站样张：六个写作章节页 + 图表页，并按各页实际用到的字裁剪标题字体。
用法: python build_site.py <项目目录> <模板目录> <字体源目录>
  模板目录里需要 section.template.html 和 figures.template.html。
  章节页：读 content/paper/<id>.md 里的提示词和页面块（```page、```notes、```meters、```quote、```caveat）。
  图表页：读 content/figures/figures.json 和 content/figures/img/*.webp，图片以 data URI 内嵌。
依赖: pip install fonttools brotli pillow
"""
import base64, html, json, os, re, sys
from html.parser import HTMLParser
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

# 目录：编号、章节 id、名称、英文名、中文序号
CHAPTERS = [("01", "abstract", "摘要", "ABSTRACT", "一"), ("02", "intro", "引言", "INTRODUCTION", "二"),
            ("03", "related", "相关工作", "RELATED WORK", "三"), ("04", "method", "方法", "METHOD", "四"),
            ("05", "experiments", "实验", "EXPERIMENTS", "五"), ("06", "conclusion", "结论", "CONCLUSION", "六"),
            ("07", "figures", "图表", "FIGURES", "七")]
EN_NUM = {2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE"}
CN_NUM = "壹贰叁肆伍陆"
CIRC = "①②③④⑤⑥⑦⑧⑨"


def rail(cur):
    out = ["<ol>"]
    for no, cid, name, _, _ in CHAPTERS:
        on = cid == cur
        out.append('      <li class="s6%s"%s><a href="%s.html"><span>%s</span>%s</a></li>' % (
            " on" if on else "", ' aria-current="page"' if on else "", cid, no, name))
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
    # 标号不单独掉到下一行：把它和前一个词包进不换行的 span
    def nb(m):
        tag, body, word, mk = m.group(1), m.group(2), m.group(3), m.group(4)
        head = "<%s>%s</%s>" % (tag, body, tag) if body.strip() else body
        return '%s<span class="nb"><%s>%s</%s>%s</span>' % (head, tag, word, tag, mk)
    t = re.sub(r'<(del|ins)>([^<]*?)(<span class="slot">[^<]*</span>[^\s<]*|[^\s<]+)</\1>(<span class="mk">\d+</span>)', nb, t)
    t = re.sub(r'(<span class="slot">[^<]*</span>)\s*(<span class="mk">\d+</span>)', r'<span class="nb">\1\2</span>', t)
    return t


def block(md, name):
    m = re.search(r"```%s\n(.*?)```" % re.escape(name), md, re.S)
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


def build_section(md, ch, tpl):
    no, cid, name, en, cn = ch
    P = page_fields(md)
    full = block(md, "prompt id=%s" % cid)
    short = block(md, "prompt-short id=%s" % cid)
    # 章首
    meta = "".join("<span>%s</span>" % html.escape(x.strip()) for x in P["meta"].split("|"))
    hero = ('<section class="hero">\n  <div class="no s9" aria-hidden="true">%s</div>\n  <div class="kicker">第%s章 · %s</div>\n'
            '  <h1 class="s9">%s</h1>\n  <p class="lead">%s</p>\n  <div class="meta">%s</div>\n</section>') % (no, cn, en, name, inline(P["lead"]), meta)
    # 它会做什么
    steps = re.findall(r"^\d+\.\s+\*\*(.+?)\*\*：(.+)$", section(md, "它会做什么"), re.M)
    st = '<ol class="steps">\n' + "".join('    <li><span class="n s9">%s</span><h3 class="s6">%s</h3><p>%s</p></li>\n' % (
        CN_NUM[i], html.escape(h), inline(p)) for i, (h, p) in enumerate(steps)) + "  </ol>"
    # 前后对比
    ba = section(md, "前后对比")
    cap = ba.strip().split("\n")[0].strip()
    def quote(label):
        m = re.search(r"\*\*%s\*\*\s*\n+((?:>.*\n?)+)" % label, ba)
        paras = re.split(r"\n>\s*\n", m.group(1).strip())
        return "".join('<p lang="en">%s</p>' % inline(" ".join(l.lstrip("> ").strip() for l in p.split("\n"))) for p in paras)
    notes = []
    for line in block(md, "notes").split("\n"):
        n, old, new = [x.strip() for x in line.split("|")]
        o = html.escape(old[1:]) if old.startswith("=") else "<s>%s</s>" % html.escape(old) if old else "原稿没有"
        notes.append('    <li><span class="mk">%s</span><span>%s　<b>%s</b></span></li>' % (n, o, html.escape(new)))
    ms = ('\n    <article class="sheet before">\n      <h3>修改前</h3>\n      %s\n    </article>\n'
          '    <article class="sheet after">\n      <h3>修改后</h3>\n      %s\n    </article>\n'
          '    <div class="nw">\n  <ol class="notes">\n%s\n  </ol>\n  <p class="cap">%s</p>\n    </div>\n  ') % (
        quote("修改前"), quote("修改后"), "\n".join(notes), html.escape(cap))
    # 核对
    checks = re.findall(r"^\d+\.\s+(.+)$", section(md, "用完后自己核对"), re.M)
    ck = '<ul class="todo">\n' + "".join('    <li><label><input type="checkbox"><span>%s</span></label></li>\n' % inline(c, False) for c in checks) + "  </ul>"
    # 写法依据
    ms_lines = [l.split("|") for l in block(md, "meters").split("\n")]
    meters = []
    for i, (nm, a, b) in enumerate(ms_lines):
        a, b = int(a), int(b)
        meters.append('    <li%s><span class="nm">%s</span><span class="fig s9" aria-label="%d 篇里 %d 篇">%d<small>/ %d 篇</small></span>'
                      '<span class="bar" aria-hidden="true"><i style="width:%.1f%%"></i></span></li>' % (
                          ' class="x"' if i >= 4 else "", html.escape(nm), b, a, a, b, 100 * a / b))
    more = '  <button class="ev-more" id="ev-more">查看全部 %d 条</button>\n' % len(ms_lines) if len(ms_lines) > 4 else ""
    q = block(md, "quote")
    qh = ""
    if q:
        big, small, txt = q.split("|", 2)
        qh = '  <div class="quote">\n    <div class="big s9">%s<small> / %s</small></div>\n    <p>%s</p>\n  </div>\n' % (big, small, inline(txt).replace("<strong>", "<b>").replace("</strong>", "</b>"))
    ev = ('<section class="sec" id="evidence">\n  <div class="sec-h"><h2 class="s6">写法依据</h2><i>EVIDENCE</i><em>%s</em></div>\n'
          '  <p class="ev-intro">%s</p>\n  <ul class="meters" id="meters">\n%s\n  </ul>\n%s%s  <p class="caveat">%s</p>\n</section>') % (
        html.escape(P.get("ev_em", "37 篇高引论文")), inline(P["ev_intro"]), "\n".join(meters), more, qh, inline(block(md, "caveat")))
    # 上一章 / 下一章
    i = [c[1] for c in CHAPTERS].index(cid)
    def pn(j, label):
        if 0 <= j < len(CHAPTERS):
            return '<a href="%s.html"><small>%s</small><b class="s6">%s</b></a>' % (CHAPTERS[j][1], label, CHAPTERS[j][2])
        return '<a aria-hidden="true"></a>'
    pnh = '<nav class="pn" aria-label="上一章和下一章">\n  %s\n  %s\n</nav>' % (pn(i - 1, "上一章"), pn(i + 1, "下一章"))
    out = tpl
    for k, v in {"TITLE": name, "DESC": html.escape(P["desc"]), "RAIL": rail(cid), "HERO": hero, "STEPS_EN": "%s STEPS" % EN_NUM[len(steps)],
                 "STEPS": st, "MS": ms, "CHECKS": ck, "EVIDENCE": ev, "PN": pnh, "REF_FILL": P["ref"], "N_METERS": str(len(ms_lines)),
                 "PROMPT_FULL": "\n" + full + "\n", "PROMPT_SHORT": "\n" + short + "\n"}.items():
        out = out.replace("{{%s}}" % k, v)
    assert "{{" not in out, re.findall(r"\{\{\w+\}\}", out)
    return out, full


def build_figures(root, tpl):
    figs = json.load(open(os.path.join(root, "content", "figures", "figures.json"), encoding="utf-8"))
    for f in figs:
        p = os.path.join(root, "content", "figures", "img", f["id"] + ".webp")
        f["w"], f["h"] = Image.open(p).size
        f["src"] = "data:image/webp;base64," + base64.b64encode(open(p, "rb").read()).decode()
    data = json.dumps(figs, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    no, cid, name, en, cn = CHAPTERS[-1]
    out = tpl.replace("{{N}}", str(len(figs))).replace("{{DATA}}", data).replace("{{RAIL}}", rail(cid)) \
        .replace("{{NO}}", no).replace("{{KICKER}}", "第%s章 · %s" % (cn, en)) \
        .replace("{{PN}}", '<nav class="pn" aria-label="上一章和下一章">\n  <a href="%s.html"><small>上一章</small><b class="s6">%s</b></a>\n  <a aria-hidden="true"></a>\n</nav>' % (CHAPTERS[-2][1], CHAPTERS[-2][2]))
    assert "{{" not in out.replace("{{DATA}}", "")
    return out, figs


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
    out = os.path.join(root, "prototype")
    os.makedirs(os.path.join(out, "fonts"), exist_ok=True)
    stpl = open(os.path.join(tdir, "section.template.html"), encoding="utf-8").read()
    c = Collect()
    for ch in CHAPTERS[:-1]:
        src = os.path.join(root, "content", "paper", ch[1] + ".md")
        if not os.path.exists(src):
            print("跳过", ch[1], "（没有内容文件）"); continue
        md = open(src, encoding="utf-8").read()
        page, full = build_section(md, ch, stpl)
        open(os.path.join(out, ch[1] + ".html"), "w", encoding="utf-8").write(page)
        c.stack = []; c.feed(page)
        for line in full.split("\n"):                 # 提示词里由脚本渲染成宋体的行
            if re.match(r"^第.步：", line) or line in ("结构", "表达", "底线", "我的材料"):
                c.chars["s6"].update(line)
        print(ch[1] + ".html", len(page), "字符")
    page, figs = build_figures(root, open(os.path.join(tdir, "figures.template.html"), encoding="utf-8").read())
    open(os.path.join(out, "figures.html"), "w", encoding="utf-8").write(page)
    c.stack = []; c.feed(page)
    for f in figs:                                    # 图表页由脚本渲染成宋体的：图名、提示词小标题
        c.chars["s6"].update(f["名称"])
        for line in f["提示词"].split("\n"):
            if re.match(r"^(风格要点|配色方案|要求)", line):
                c.chars["s6"].update(line)
    print("figures.html", len(page) // 1024, "KB")
    c.chars["s9"].update("已复制")
    base = set("0123456789/%.,:;·—-–()（）【】《》“”‘’、，。：；！？+ ")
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
