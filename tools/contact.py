"""把抽出的图拼成缩略图总览。用法: python contact.py <图目录> <输出目录> [列数 行数]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
cols, rows = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (4, 3)
recs = json.load(open(os.path.join(src, "figures.json"), encoding="utf-8"))
os.makedirs(out, exist_ok=True)
CW, CH, LB = 480, 380, 26
font = ImageFont.load_default(18)
per = cols * rows
for s in range(0, len(recs), per):
    sheet = Image.new("RGB", (cols * CW, rows * (CH + LB)), "#888")
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(recs[s:s + per]):
        im = Image.open(os.path.join(src, r["文件"])).convert("RGB")
        im.thumbnail((CW - 8, CH - 8))
        x, y = (i % cols) * CW, (i // cols) * (CH + LB)
        d.rectangle([x + 2, y + 2, x + CW - 3, y + CH + LB - 3], fill="white")
        sheet.paste(im, (x + (CW - im.width) // 2, y + LB + (CH - im.height) // 2))
        d.text((x + 8, y + 4), "%s  p%d  %dx%d%s" % (r["id"], r["页"], r["宽"], r["高"], "  [3rd?]" if r["疑含第三方素材"] else ""), fill="#c00", font=font)
    sheet.save(os.path.join(out, "sheet_%02d.jpg" % (s // per + 1)), quality=82)
print((len(recs) + per - 1) // per, "sheets")
