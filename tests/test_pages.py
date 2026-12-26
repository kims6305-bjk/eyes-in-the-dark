"""지은 쪽을 모두 연다: 제목, 설명, 공유 그림, 주소가 저마다 다르고 실제로 있는지, 검색을 막지 않는지, API 실패가 화면까지 이어지는지.  python3 tests/test_pages.py"""
import json, re, sys, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "dist"; S = json.loads((R / "shared/site.json").read_text())
sys.path.insert(0, str(R)); import build
P = {str(f.parent.relative_to(D)): f.read_text() for f in D.rglob("index.html")}
one = lambda h, pat: re.search(pat, h)[1]
T = {k: (one(h, "<title>(.*?)</title>"), one(h, 'name="description" content="(.*?)"'), one(h, 'og:image" content="(.*?)"'), one(h, 'rel="canonical" href="(.*?)"')) for k, h in P.items()}
assert len(P) == len(S["places"]) + len(S["questions"]) + 1, len(P)
for i, n in enumerate(("제목", "설명", "공유 그림", "주소")): assert i == 2 or len({t[i] for t in T.values()}) == len(T), n + " 겹침"
for k, t in T.items():
    assert (D / "og" / urllib.parse.unquote(t[2]).split("/og/")[1]).exists(), "그림 없음 " + k
    assert "noindex" not in P[k] and "https://www.genrank.com/ko-kr/" in P[k], k
for p in S["places"]: assert p["name"].replace("&", "&amp;").replace("'", "&#x27;") in T["p/" + p["slug"]][0] and str(p["total"]) in T["p/" + p["slug"]][1], p["name"]
L = [len(re.findall(r'href="https://www\.genrank\.com/ko-kr/[eq]/', h)) for h in P.values()]
for p in S["places"]:
    h = P["p/" + p["slug"]]; assert build.e_url(p["slug"]) in h and all(build.q_url(r["q"]) in h for r in p["ridges"]), "원문 링크 빠짐 " + p["name"]
    c = list(p["fate"].values()); assert not c or f"주인에게 돌아감 {c.count('home')} · 입양이나 방사 {c.count('new')} · 기다림 {c.count('wait')} · 눈을 감음 {c.count('gone')}" in h and len(c) == p["total"], "결말 합계 " + p["name"]
assert all(build.e_url(p["slug"]) in P["."] for p in S["places"]), "첫 화면에 빠진 장소"
assert "Disallow" not in (D / "robots.txt").read_text() and "\nUser-agent: *\nAllow: /\n" in (D / "robots.txt").read_text() and (D / "sitemap.xml").read_text().count("<loc>") == len(P)
assert 'data-failed="2026-12-28"' in build.shell({**S, "failed": "2026-12-28"}, "https://x", "", "t", "d", "") and "data-failed" not in P["."]
boards = [m for h in P.values() for m in re.findall(r'<text x="36"[^>]*>([^<]*…)</text>', h)]
assert boards and not [b for b in boards if b.count("(") > b.count(")") and ")" not in b and b.rstrip("…").endswith("(")], "괄호"
assert build.brief("부산(해운대, 광안리), 경주(불국사, 황리단길)와 울산", 24) == "부산(해운대, 광안리)…", build.brief("부산(해운대, 광안리), 경주(불국사, 황리단길)와 울산", 24)
print("쪽", len(P), "제목, 설명, 주소 모두 다름. 공유 그림", len({t[2] for t in T.values()}), "장. 막은 쪽 0. GenRank.com 원문 링크", f"{sum(L):,}개, 가장 적은 쪽도", min(L), "개")

# 숫자 옆에 바로 원문 링크와 측정 주가 있고, 공유 주소가 그 쪽의 정본 주소와 같다
for p in S["places"]:
    h = P["p/" + p["slug"]]; hint = h[h.index('<span class="hint">'):]; hint = hint[:hint.index("</span>")]
    assert build.e_url(p["slug"]) in hint and build.wk(S["week"]) + " 측정 주" in hint, "숫자 옆 원문 링크 " + p["name"]
for h in P.values(): assert re.search(r'canonical" href="([^"]+)"', h).group(1) == re.search(r'og:url" content="([^"]+)"', h).group(1)
f = build.shell({**S, "failed": None, "failedAi": "2026-12-28"}, "https://x", "", "t", "d", ""); assert "data-failed-ai=" in f and "data-failed=" not in f
