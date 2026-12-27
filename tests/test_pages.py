"""지은 쪽을 모두 연다: 제목, 설명, 공유 그림, 주소가 저마다 다르고 실제로 있는지, 검색을 막지 않는지, API 실패가 화면까지 이어지는지.  python3 tests/test_pages.py"""
import json, re, sys, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R / "dist"; S = json.loads((R / "shared/site.json").read_text())
sys.path.insert(0, str(R)); import build
P = {str(f.parent.relative_to(D)): f.read_text() for f in D.rglob("index.html")}
one = lambda h, pat: re.search(pat, h)[1]
T = {k: (one(h, "<title>(.*?)</title>"), one(h, 'name="description" content="(.*?)"'), one(h, 'og:image" content="(.*?)"'), one(h, 'rel="canonical" href="(.*?)"')) for k, h in P.items()}
assert len(P) == len(S["places"]) + len(S["questions"]) + 1, len(P)
for i, n in enumerate(("제목", "설명", "공유 그림", "주소")): assert len({t[i] for t in T.values()}) == len(T), n + " 겹침"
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

# 안내판마다, 그리고 답 편수 바로 아래에 GenRank.com 원문이 붙어 있다
for p in S["places"]:
    h = P["p/" + p["slug"]]; C = re.findall(r'<p class="cite".*?</p>', h)
    assert len(C) == len(p["ridges"]) and all(f'href="{build.q_url(r["q"])}"' in c and build.wk(r["week"]) in c and build.e(r["text"]) in c for r, c in zip(p["ridges"], C)), "안내판 원문 " + p["name"]
    k = h.index('class="silent"'); assert all(build.q_url(q) in h[k:k + 6000] for q in S["questions"]), "288편 원문 " + p["name"]
print("안내판 원문", sum(len(p["ridges"]) for p in S["places"]), "개 확인")

# 공모전 규칙: 사람이 보는 화면에 "출처"와 "GenRank.com"이 나란히 있어야 한다. 접힌 칸이 아니라 맨 아래 줄에서 본다
for h in P.values(): assert "출처: GenRank.com" in re.sub(r"<[^>]+>", "", re.search(r"<footer.*?</footer>", h, re.S)[0])

# 어느 쪽도 외딴 쪽이 아니다: 질문 쪽은 장소 쪽마다, 장소 쪽은 첫 화면에서 갈 수 있다
for p in S["places"]: assert all(f'href="../../q/{k}/"' in P["p/" + p["slug"]] for k in S["questions"]), "질문 쪽 링크 " + p["name"]
assert all(f'href="q/{k}/"' in P["."] for k in S["questions"])

# 찾은 사실은 긴 장소 목록보다 앞에 있다. 앞부분만 읽는 검색엔진과 사람도 본다
h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style|svg).*?</\1>", " ", P["."]))); assert 0 < h.index("306곳 가운데" if S["facts"]["places"] == 306 else f"{S['facts']['places']}곳 가운데") < h.index("시군구로 찾기") and h.index("측정 주 4회") < 12000, h.index("측정 주 4회")

# AI 수는 인용문을 얻은 곳이 아니라 그 장소를 추천한 곳을 센다
for p in S["places"]: assert len(p["ridges"]) <= p["ais"] <= 6 and f"<b>AI {p['ais']}곳</b>" in P["p/" + p["slug"]], p["name"]
