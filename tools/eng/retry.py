"""对首轮没下载到的论文，改从 OpenAlex 列出的其他开放获取位置下载（预印本、机构知识库、出版方开放链接）。
出版方拒绝访问（403）的不重试、不绕过。"""
import csv, re, time, urllib.request, urllib.parse
UA = "research-corpus-builder/0.2"
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "*/*"}), timeout=90)
    return r.read(), r.geturl(), r.headers.get("Content-Type", "")
TRY = {
 "ME02": [("预印本（Research Square 投稿版）", "https://www.researchsquare.com/article/rs-1425552/latest.pdf", "CC BY 4.0")],
 "ME03": [("作者接受稿（格拉斯哥大学知识库）", "https://eprints.gla.ac.uk/267634/1/267634.pdf", "")],
 "ED03": [("预印本（Research Square 投稿版）", "https://www.researchsquare.com/article/rs-90701/v1.pdf?c=1603129420000", "CC BY 4.0")],
 "CE02": [("投稿版（Griffith 知识库）", "page:https://hdl.handle.net/10072/435812", "")],
 "CE04": [("投稿版（米兰理工知识库）", "https://re.public.polimi.it/bitstream/11311/1300136/1/20240205_Abbiasov-etal_15-minuteCity_NatureHB.pdf", "")],
 "AE01": [("预印本（Research Square 投稿版）", "https://www.researchsquare.com/article/rs-1871023/latest.pdf", "CC BY 4.0")],
 "AE03": [("投稿版（塞维利亚大学知识库）", "page:https://idus.us.es/handle/11441/136434", "")],
 "EN03": [("期刊正式版", "https://pubs.rsc.org/en/content/articlepdf/2022/ee/d2ee01023b", "CC BY 3.0"), ("期刊正式版（PSI 知识库）", "https://www.dora.lib4ri.ch/psi/dload/psi:45102/PDF/view", "CC BY 3.0")],
 "CH03": [("投稿版（伯明翰大学知识库）", "page:https://research.birmingham.ac.uk/en/publications/53bb7fcb-45ce-4b93-b7b2-4ad9b261710f", "")],
 "EV02": [("期刊正式版", "https://hess.copernicus.org/articles/26/3377/2022/hess-26-3377-2022.pdf", "CC BY 4.0")],
 "EV03": [("期刊正式版（Europe PMC）", "https://europepmc.org/articles/PMC9301922?pdf=render", "CC BY 4.0"), ("投稿版（瓦赫宁根知识库）", "https://edepot.wur.nl/575243", "")],
}
rows = list(csv.DictReader(open("out/data/samples.csv", encoding="utf-8-sig"))); R = {r["编号"]: r for r in rows}
for c, opts in TRY.items():
    for kind, u, lic in opts:
        try:
            if u.startswith("page:"):
                html, final, _ = get(u[5:]); html = html.decode("utf-8", "replace")
                links = [urllib.parse.urljoin(final, x) for x in re.findall(r'href="([^"]+\.pdf[^"]*)"', html)]
                if not links: raise RuntimeError("页面里没找到 PDF 链接")
                u = links[0]
            data, final, ct = get(u)
            if not data.startswith(b"%PDF"): raise RuntimeError("不是 PDF %s %d" % (ct, len(data)))
            p = "corpus/papers/%s_%s.pdf" % (c, R[c]["简称"]); open("out/" + p, "wb").write(data)
            R[c].update({"下载版本": kind, "下载地址": u, "所下载版本的协议": lic, "文件": p, "文件大小KB": len(data) // 1024})
            print(c, "OK", kind, len(data) // 1024, "KB"); break
        except Exception as e:
            print(c, "失败", kind, str(e)[:100])
        time.sleep(2)
w = csv.DictWriter(open("out/data/samples.csv", "w", newline="", encoding="utf-8-sig"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("已下载", sum(1 for r in rows if r["文件"]), "/", len(rows))
