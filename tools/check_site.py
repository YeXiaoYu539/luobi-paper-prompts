"""在项目根目录运行 python tools/check_site.py，离线检查各领域生成的网页。"""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.nav = None
        self.nav_links = {}
        self.current = {}
        self.examples = []
        self.comparison = []
        self.data = {}
        self.script = None
        html = path.read_text(encoding="utf-8")
        assert "{{" not in html, path
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "nav":
            self.nav = a.get("aria-label")
        if tag == "a" and self.nav:
            self.nav_links.setdefault(self.nav, []).append(a["href"])
            if a.get("aria-current") == "page":
                self.current.setdefault(self.nav, []).append(a["href"])
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "script":
            self.script = a.get("id")
        if "data-key" in a:
            self.examples.append(a["data-key"])
        if "data-example" in a:
            self.comparison.append(a["data-example"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])

    def handle_endtag(self, tag):
        if tag == "nav":
            self.nav = None
        if tag == "script":
            self.script = None

    def handle_data(self, data):
        if self.script in {"rules", "data"}:
            self.data[self.script] = json.loads(data)


def check_field(directory, field):
    names = ("abstract", "intro", "related", "method", "experiments", "conclusion")
    pages = {name: Page(directory / f"{name}.html") for name in (*names, "index", "papers", "figures")}
    papers = pages["papers"]
    source = Path(__file__).resolve().parents[1] / "content" / "fields" / field["id"] / "papers.json"
    library = json.loads(source.read_text(encoding="utf-8"))
    records = library["papers"]
    identities = {p["id"] for p in records}
    journals = {p["doi"].strip().lower() for p in records if p["vtype"] != "会议"}
    assert len(records) == len(identities) == library["summary"]["n"], source
    assert len({p["doi"].lower() for p in records}) == len(records), source
    assert "" not in journals and len(journals) >= 30, (source, len(journals))
    cited = {p["doi"].strip().lower() for p in records if p["vtype"] != "会议" and p["cites"] >= 100}
    assert len(cited) >= 30, (source, len(cited))
    assert identities <= papers.ids, source
    assert all(p["cites"] >= 0 and p["venue"] and p["learn"] for p in records), source
    assert all(p["author"] and "@" not in p["author"] for p in records), source
    papers.ids.update("rule=" + key for key in papers.data["rules"])
    for key, rule in papers.data["rules"].items():
        assert set(rule["yes"]) <= identities, (source, key)
        assert len(set(rule["yes"])) == len(rule["yes"]) <= rule["n"] <= len(identities), (source, key)
    gallery = pages["figures"]
    figures = gallery.data["data"]
    keys = [fig["id"] for fig in figures]
    assert len(keys) == len(set(keys)), gallery.path
    assert [f["id"] for f in figures if f["featured"]] == field["gallery"], gallery.path
    assert len(set(field["gallery"])) >= 30, gallery.path
    assert all(f["出处"]["DOI"].lower() in {p["doi"].lower() for p in records}
               for f in figures if f["featured"]), gallery.path
    gallery.ids.update(keys + ["all"])
    for fig in figures:
        gallery.ids.add("cat=" + fig["大类"])
        gallery.links.append(fig["src"])
        assert fig["出处"]["DOI"] and fig["配色"] and fig["brief"] and fig["风格要点"], fig["id"]
        assert fig["出处"]["协议"] and fig["credit"] and fig["出处"]["第一作者"], fig["id"]
        if fig.get("sourceUrl"):
            assert fig["sourceUrl"].startswith("https://pmc-oa-opendata.s3.amazonaws.com/"), fig["id"]
    for chapter in names:
        page = pages[chapter]
        assert len(page.examples) >= 3 and set(page.examples) <= identities, page.path
        assert len(set(page.examples)) == len(page.examples), page.path
        assert {"p-full", "p-short", "copy", "prompt", "reading", "draft", "dock"} <= page.ids, page.path
        if chapter == "intro":
            assert len(set(page.comparison)) == 3 and set(page.comparison) <= set(page.examples), page.path
    print(field["name"], len(journals), "篇期刊论文，", sum(len(p.examples) for p in pages.values()), "个范例，", len(field["gallery"]), "张推荐图")
    return {page.path: page for page in pages.values()}


def main():
    root = Path(__file__).resolve().parents[1]
    fields = json.loads((root / "content/site.json").read_text(encoding="utf-8"))["fields"]
    pages = {}
    for field in fields:
        pages.update(check_field(root / "prototype" / field["dir"], field))
    gallery = pages[root / "prototype" / "figures.html"].data["data"]
    assert {f["id"] for f in gallery} == {key for field in fields for key in field["gallery"]}
    fingerprints = set()
    for figure in gallery:
        photo = root / "prototype" / figure["src"]
        assert photo.read_bytes() == (root / "content" / "figures" / figure["src"]).read_bytes(), photo
        digest = hashlib.sha256(photo.read_bytes()).hexdigest()
        assert digest not in fingerprints, photo
        fingerprints.add(digest)
    print(len(fingerprints), "张不重复原图，均与源文件一致。")
    count = 0
    for path, page in pages.items():
        assert {"top", "theme", "gh-link", "traffic"} <= page.ids, path
        expected = {root / "prototype" / field["dir"] / path.name for field in fields}
        for nav in (["切换研究领域", "浏览研究领域"] if path.name == "index.html" else ["切换研究领域"]):
            assert {(path.parent / href).resolve() for href in page.nav_links[nav]} == expected, path
            assert [(path.parent / href).resolve() for href in page.current[nav]] == [path], path
        assert len(page.nav_links["写作章节直达"]) == 6, path
        assert page.current["主导航"] == [path.name if path.name in ("index.html", "figures.html", "papers.html") else "intro.html"], path
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            assert target.is_file(), (path, link)
            if url.fragment:
                assert target in pages and unquote(url.fragment) in pages[target].ids, (path, link)
            if url.query.startswith("v="):
                digest = hashlib.sha256(target.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                assert digest.startswith(url.query[2:]), (path, link)
            count += 1
    print(f"{len(pages)} 页，{count} 个站内链接与资源引用通过检查。")


if __name__ == "__main__":
    main()
