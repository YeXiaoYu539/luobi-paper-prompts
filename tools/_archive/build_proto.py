"""生成网站样张：引言页和图表页，并按两页实际用到的字裁剪标题字体。
用法: python build_proto.py <项目目录> <模板目录> <字体源目录>
  模板目录里需要 intro.template.html 和 figures.template.html。
  引言页：把 content/paper/intro.md 里的提示词注入模板。
  图表页：读 content/figures/figures.json 和 content/figures/img/*.webp，图片以 data URI 内嵌，
         这样双击打开（file://）时“复制图片”也能用。
依赖: pip install fonttools brotli pillow
"""
import base64, json, os, re, sys
from html.parser import HTMLParser
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

root, tdir, fsrc = sys.argv[1:4]
out = os.path.join(root, "prototype")
os.makedirs(os.path.join(out, "fonts"), exist_ok=True)

# ---- 引言页
md = open(os.path.join(root, "content", "paper", "intro.md"), encoding="utf-8").read()
full = re.search(r"```prompt id=intro\n(.*?)```", md, re.S).group(1).strip()
short = re.search(r"```prompt-short id=intro\n(.*?)```", md, re.S).group(1).strip()
intro = open(os.path.join(tdir, "intro.template.html"), encoding="utf-8").read() \
    .replace("{{PROMPT_FULL}}", "\n" + full + "\n").replace("{{PROMPT_SHORT}}", "\n" + short + "\n")
open(os.path.join(out, "intro.html"), "w", encoding="utf-8").write(intro)

# ---- 图表页
figs = json.load(open(os.path.join(root, "content", "figures", "figures.json"), encoding="utf-8"))
for f in figs:
    p = os.path.join(root, "content", "figures", "img", f["id"] + ".webp")
    f["w"], f["h"] = Image.open(p).size
    f["src"] = "data:image/webp;base64," + base64.b64encode(open(p, "rb").read()).decode()
data = json.dumps(figs, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
figures = open(os.path.join(tdir, "figures.template.html"), encoding="utf-8").read() \
    .replace("{{N}}", str(len(figs))).replace("{{DATA}}", data)
open(os.path.join(out, "figures.html"), "w", encoding="utf-8").write(figures)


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

c = Collect()
c.feed(intro); c.stack = []; c.feed(figures)
for line in full.split("\n"):                       # 引言提示词里由脚本渲染成宋体的行
    if re.match(r"^第.步：", line) or line in ("结构", "表达", "底线", "我的材料"):
        c.chars["s6"].update(line)
for f in figs:                                      # 图表页由脚本渲染成宋体的：图名、序号
    c.chars["s6"].update(f["名称"])
    for line in f["提示词"].split("\n"):             # 提示词里的小标题行
        if re.match(r"^(风格要点|配色方案|要求)", line):
            c.chars["s6"].update(line)
c.chars["s9"].update("已复制")
base = set("0123456789/%.,:;·—-–()（）【】《》“”‘’、，。：；！？+ ")
for key, weight, src in (("s6", 600, "SourceHanSerifCN-SemiBold.otf"), ("s9", 900, "SourceHanSerifCN-Heavy.otf")):
    chars = "".join(sorted((c.chars[key] | base) - {"\n", "\t"}))
    opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["kern", "palt", "liga"]; opts.name_IDs = [1, 2, 4, 6]; opts.notdef_outline = True
    font = TTFont(os.path.join(fsrc, src))
    sub = subset.Subsetter(opts); sub.populate(text=chars); sub.subset(font)
    for rec in font["name"].names:                  # OFL 保留字体名：改动后的字体不得沿用原名
        rec.string = {1: "Luobi Song", 2: "Regular", 4: "Luobi Song %d" % weight, 6: "LuobiSong-%d" % weight}.get(rec.nameID, "Luobi Song")
    dst = os.path.join(out, "fonts", "luobi-song-%d.woff2" % weight)
    font.flavor = "woff2"; font.save(dst)
    print(key, len(chars), "字 →", os.path.getsize(dst) // 1024, "KB")
open(os.path.join(out, "fonts", "OFL.txt"), "w", encoding="utf-8").write(
    "luobi-song-*.woff2 是思源宋体（Source Han Serif）的裁剪版，只保留本站标题用到的字，并按许可要求改名为 Luobi Song。\n原字体许可如下。\n\n" + open(os.path.join(fsrc, "LICENSE.txt"), encoding="utf-8").read())
print("intro.html", len(intro), "字符；figures.html", len(figures) // 1024, "KB")
