"""样本核实与下载脚本（试点：机器人与智能系统 / 三个小方向）。

用法:  python build_corpus.py <输出目录>
产出:  <输出目录>/data/samples.csv      样本表（可公开：只有元数据和链接）
       <输出目录>/data/samples.json
       <输出目录>/corpus/papers/*.pdf   论文原文（仅本地使用，不公开分发）
       <输出目录>/corpus/reviews/*.pdf  公开的同行评议文件（仅本地使用）

数据来源: OpenAlex（元数据与引用量）、arXiv（预印本与协议）、期刊官网（开放获取正式版与评审文件）。
只用标准库，可在任何 Python 3.8+ 上运行。
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request, http.cookiejar
import xml.etree.ElementTree as ET

UA = "research-corpus-builder/0.1"
TODAY = time.strftime("%Y-%m-%d")

SUBS = {"A": "定位与状态估计", "B": "机器人运动控制与操作学习", "C": "计算机视觉"}

# (编号, OpenAlex 编号, arXiv 编号或 None, 简称)
CANDIDATES = [
    ("A01", "W4210423514", "2107.06829", "FAST-LIO2"),
    ("A02", "W4315778466", "2209.15397", "KISS-ICP"),
    ("A03", "W3138764046", "2103.07899", "GVINS"),
    ("A04", "W4226481925", "2106.14386", "Kimera-Multi"),
    ("A05", "W4389819300", "2308.00688", "AnyLoc"),
    ("A06", "W4404520519", "2408.14035", "FAST-LIVO2"),
    ("A07", "W4362698359", None, "Point-LIO"),
    ("A08", "W4205544116", "2201.04114", "DM-VIO"),
    ("A09", "W4312878643", None, "NICE-SLAM"),
    ("A10", "W4402727865", None, "Gaussian-Splatting-SLAM"),
    ("A11", "W4294993033", None, "Robust-Positioning-NMI"),
    ("A12", "W4390636204", None, "Moving-Event-Detection-NC"),
    ("B01", "W4205430897", "2201.08117", "Perceptive-Locomotion-Wild"),
    ("B02", "W4386285856", None, "Drone-Racing-Nature"),
    ("B03", "W4409147637", "2301.04104", "DreamerV3-Nature"),
    ("B04", "W4382366145", "2212.08333", "AnyGrasp"),
    ("B05", "W4394872716", "2303.03381", "Humanoid-Locomotion-RL"),
    ("B06", "W4378696928", "2208.08373", "Perceptive-Locomotion-NMPC"),
    ("B07", "W4386718967", "2310.10943", "Racing-OC-vs-RL"),
    ("B08", "W4385403811", "2303.04137", "Diffusion-Policy"),
    ("B09", "W4385430674", "2304.13705", "ALOHA-Bimanual"),
    ("B10", "W4401487947", None, "Tactile-Vision-Housekeeping-NC"),
    ("B11", "W4382344551", None, "M4-Morphobot-NC"),
    ("B12", "W4394603121", "2306.07419", "Gait-Transitions-NC"),
    ("B13", "W4416793355", "2403.09110", "SINDy-RL-NC"),
    ("C01", "W4390874575", "2304.02643", "Segment-Anything"),
    ("C02", "W4226002507", None, "Masked-Autoencoders"),
    ("C03", "W4385318467", "2308.04079", "3D-Gaussian-Splatting"),
    ("C04", "W4366208220", "2304.07193", "DINOv2"),
    ("C05", "W3155072588", "2104.07636", "SR3-Super-Resolution"),
    ("C06", "W3175515048", "2106.13797", "PVT-v2"),
    ("C07", "W4229042118", "2205.01917", "CoCa"),
    ("C08", "W4319866011", "2202.13514", "StrongSORT"),
    ("C09", "W4390872507", "2306.13643", "LightGlue"),
    ("C10", "W4402727359", None, "Depth-Anything"),
    ("C11", "W4391109864", "2304.12306", "MedSAM-NC"),
    ("C12", "W4281643269", "2110.14378", "Multimodal-Foundation-NC"),
    ("C13", "W4411892026", None, "MiniCPM-V-NC"),
]

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def fetch(url, tries=3, timeout=90):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with opener.open(req, timeout=timeout) as r:
                return r.read(), r.geturl(), r.headers.get("Content-Type", "")
        except Exception as e:  # noqa
            err = e
            time.sleep(3 + 3 * i)
    raise err


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def openalex(wid):
    raw, _, _ = fetch("https://api.openalex.org/works/" + wid)
    return json.loads(raw)


def arxiv_find(title):
    q = urllib.parse.urlencode({"search_query": 'ti:"%s"' % title.replace('"', ""), "max_results": 5})
    raw, _, _ = fetch("https://export.arxiv.org/api/query?" + q)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for e in ET.fromstring(raw).findall("a:entry", ns):
        t = " ".join(e.find("a:title", ns).text.split())
        if norm(t) == norm(title):
            return re.sub(r"v\d+$", "", e.find("a:id", ns).text.rsplit("/abs/", 1)[-1])
    return None


def arxiv_meta(aid):
    """返回 (协议网址, 版本数)。"""
    raw, _, _ = fetch("https://oaipmh.arxiv.org/oai?verb=GetRecord&identifier=oai:arXiv.org:%s&metadataPrefix=arXivRaw" % aid)
    txt = raw.decode("utf-8", "replace")
    lic = re.search(r"<license>([^<]+)</license>", txt)
    return (lic.group(1) if lic else ""), len(re.findall(r"<version version=", txt))


def lic_short(url):
    if not url:
        return ""
    if "nonexclusive-distrib" in url:
        return "arXiv 非独占许可（可阅读分析，不可再分发）"
    m = re.search(r"creativecommons.org/(licenses|publicdomain)/([a-z-]+)/([0-9.]+)", url)
    if m:
        return ("CC " + m.group(2).upper() + " " + m.group(3)).replace("CC ZERO", "CC0")
    return url


def save_pdf(url, path):
    data, final, ctype = fetch(url)
    if not data.startswith(b"%PDF"):
        raise RuntimeError("不是 PDF（%s, %d 字节, 最终地址 %s）" % (ctype, len(data), final))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main(out):
    for d in ("data", "corpus/papers", "corpus/reviews"):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    rows = []
    for cid, wid, aid, short in CANDIDATES:
        row = {"编号": cid, "小方向": SUBS[cid[0]], "简称": short}
        try:
            w = openalex(wid)
        except Exception as e:
            print(cid, "OpenAlex 失败:", e); continue
        src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        src = src.split("/Proceedings")[0].strip()
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        authors = [a["author"]["display_name"] for a in w.get("authorships", [])]
        row.update({
            "标题": w["title"], "第一作者": (authors[0] + (" 等" if len(authors) > 1 else "")) if authors else "",
            "发表处": src, "年份": w["publication_year"], "引用量": w["cited_by_count"],
            "引用量来源": "OpenAlex " + TODAY, "DOI": doi, "OpenAlex": wid,
            "开放状态": (w.get("open_access") or {}).get("oa_status") or "",
        })
        pub_lic = ((w.get("best_oa_location") or {}).get("license") or "")
        is_nature = doi.startswith("10.1038/")
        # --- arXiv 信息
        if not aid and not is_nature:
            try:
                aid = arxiv_find(w["title"]); time.sleep(3)
            except Exception as e:
                print(cid, "arXiv 检索失败:", e)
        a_lic, a_ver = "", 0
        if aid:
            try:
                a_lic, a_ver = arxiv_meta(aid); time.sleep(3)
            except Exception as e:
                print(cid, "arXiv 协议查询失败:", e)
        row["arXiv"] = aid or ""
        row["arXiv版本数"] = a_ver or ""
        # --- 下载原文
        pdf_path = os.path.join(out, "corpus", "papers", "%s_%s.pdf" % (cid, short))
        review_note, got = "", ""
        attempts = []
        if is_nature:
            attempts.append(("期刊正式版", "https://www.nature.com/articles/%s.pdf" % doi.split("/", 1)[1], "CC " + pub_lic.replace("cc-", "").upper() if pub_lic else ""))
        if aid:
            attempts.append(("arXiv 预印本", "https://arxiv.org/pdf/" + aid, lic_short(a_lic)))
        oa_pdf = (w.get("best_oa_location") or {}).get("pdf_url")
        if oa_pdf and not is_nature and "arxiv.org" not in oa_pdf:
            attempts.append(("期刊正式版", oa_pdf, "CC " + pub_lic.replace("cc-", "").upper() if pub_lic else ""))
        for kind, url, lic in attempts:
            try:
                n = save_pdf(url, pdf_path)
                got = kind; row["下载版本"] = kind; row["下载地址"] = url; row["所下载版本的协议"] = lic
                row["文件"] = "corpus/papers/" + os.path.basename(pdf_path); row["文件大小KB"] = n // 1024
                break
            except Exception as e:
                print(cid, "下载失败", kind, url, "->", e)
            finally:
                time.sleep(3)
        if not got:
            row.update({"下载版本": "未下载", "下载地址": "", "所下载版本的协议": "", "文件": "", "文件大小KB": ""})
        # --- 同行评议文件（Nature 系期刊在文章页面公开）
        row["评审文件"] = ""; row["评审文件地址"] = ""
        if is_nature:
            try:
                html, _, _ = fetch("https://www.nature.com/articles/" + doi.split("/", 1)[1])
                html = html.decode("utf-8", "replace")
                m = re.search(r'href="([^"]+)"[^>]*>\s*(?:Transparent\s+)?Peer Review [Ff]ile', html)
                cc = re.search(r"creativecommons.org/licenses/([a-z-]+)/([0-9.]+)", html)
                if cc and got == "期刊正式版":
                    row["所下载版本的协议"] = "CC %s %s" % (cc.group(1).upper(), cc.group(2))
                if m:
                    rp = os.path.join(out, "corpus", "reviews", "%s_%s_peer_review.pdf" % (cid, short))
                    time.sleep(2)
                    save_pdf(m.group(1).replace("&amp;", "&"), rp)
                    row["评审文件"] = "corpus/reviews/" + os.path.basename(rp); row["评审文件地址"] = m.group(1).replace("&amp;", "&")
                else:
                    review_note = "文章页面未提供评审文件"
            except Exception as e:
                review_note = "评审文件获取失败: %s" % e
            time.sleep(3)
        row["备注"] = review_note
        rows.append(row)
        print(cid, row["年份"], row["引用量"], "|", row["发表处"][:40], "|", row["下载版本"], row.get("文件大小KB"), "KB |", row["所下载版本的协议"], "| 评审:", "有" if row["评审文件"] else "无", review_note)
        sys.stdout.flush()
    cols = ["编号", "小方向", "简称", "标题", "第一作者", "发表处", "年份", "引用量", "引用量来源", "DOI", "arXiv", "arXiv版本数",
            "开放状态", "下载版本", "所下载版本的协议", "下载地址", "文件", "文件大小KB", "评审文件", "评审文件地址", "OpenAlex", "备注"]
    with open(os.path.join(out, "data", "samples.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=cols); wr.writeheader(); wr.writerows(rows)
    with open(os.path.join(out, "data", "samples.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("完成: %d 篇, 已下载 %d 篇, 含评审 %d 篇" % (len(rows), sum(1 for r in rows if r["文件"]), sum(1 for r in rows if r["评审文件"])))


if __name__ == "__main__":
    main(sys.argv[1])
