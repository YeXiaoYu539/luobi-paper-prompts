"""按 OpenAlex 子领域拉取 2022-2025 年高被引开放获取研究论文候选（排除综述），写 candidates.json。"""
import json, time, urllib.parse, urllib.request
UA = {"User-Agent": "research-corpus-builder/0.2"}
FIELDS = {  # 名称: OpenAlex 过滤（subfield 或 field）
    "机械工程": "primary_topic.subfield.id:2210",
    "电气工程": "primary_topic.subfield.id:2208",
    "通信与网络": "primary_topic.subfield.id:1705",
    "信号处理与电子": "primary_topic.subfield.id:1711",
    "人工智能": "primary_topic.subfield.id:1702",
    "控制与自动化": "primary_topic.subfield.id:2207",
    "土木与结构": "primary_topic.subfield.id:2205",
    "交通运输": "primary_topic.subfield.id:3313",
    "航空航天": "primary_topic.subfield.id:2202",
    "生物医学工程": "primary_topic.subfield.id:2204",
    "能源": "primary_topic.field.id:21",
    "材料": "primary_topic.field.id:25",
    "化学工程": "primary_topic.field.id:15",
    "环境工程": "primary_topic.subfield.id:2305",
    "电子器件与半导体": "primary_topic.subfield.id:2504",
}
BAD = ("review", "survey", "perspective", "overview", "tutorial", "roadmap", "progress", "advances in", "challenges", "opportunities", "state of the art", "state-of-the-art review", "guideline", "consensus")
out = {}
for name, f in FIELDS.items():
    flt = ",".join([f, "publication_year:2022-2025", "type:article", "is_oa:true", "has_doi:true"])
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": flt, "sort": "cited_by_count:desc", "per-page": 60,
        "select": "id,doi,display_name,publication_year,cited_by_count,primary_location,best_oa_location,open_access,primary_topic,ids,authorships"})
    for t in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)); break
        except Exception as e:
            time.sleep(3)
    rows = []
    for w in d.get("results", []):
        title = w["display_name"] or ""
        if any(b in title.lower() for b in BAD): continue
        src = ((w.get("primary_location") or {}).get("source") or {})
        oa = w.get("best_oa_location") or {}
        rows.append({"id": w["id"].split("/")[-1], "title": title, "year": w["publication_year"], "cites": w["cited_by_count"],
                     "venue": src.get("display_name"), "vtype": src.get("type"), "doi": w.get("doi"), "license": oa.get("license"),
                     "pdf": oa.get("pdf_url"), "oa_status": (w.get("open_access") or {}).get("oa_status"),
                     "arxiv": (w.get("ids") or {}).get("arxiv") if False else None, "topic": (w.get("primary_topic") or {}).get("display_name"),
                     "first_author": (w["authorships"][0]["author"]["display_name"] if w.get("authorships") else "")})
    out[name] = rows
    print(name, len(rows))
    time.sleep(1)
json.dump(out, open("candidates.json", "w"), ensure_ascii=False, indent=1)
