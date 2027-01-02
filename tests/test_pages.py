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
assert all(len(re.findall(r'\sid="([^"]+)"', h)) == len(set(re.findall(r'\sid="([^"]+)"', h))) for h in P.values()), "한 쪽에 같은 id가 둘"
import prepare
bad = [(p["name"], r["text"][:40]) for p in S["places"] for r in p["ridges"] if prepare.core(p["name"]) not in r["text"] and re.sub(r"\(.*?\)|\s", "", p["name"]) not in re.sub(r"\s", "", r["text"])]; assert not bad, ("다른 곳의 말이 붙음", len(bad), bad[:3])
cut = [(p["name"], q) for p in S["places"] for q, r in zip(re.findall(r'<q aria-hidden="true">(.*?)</q>', P["p/" + p["slug"]]), p["ridges"]) if prepare.core(p["name"]) in r["text"] and build.e(prepare.core(p["name"])) not in q]; assert not cut, ("짧은 글에 그 장소가 안 보임", len(cut), cut[:4])
SI = {k: v["sido"] for k, v in json.loads((R / "shared/addr.json").read_text()).items() if v.get("sido")}  # 서울의 여러 구는 경기도 양주시의 보호센터가 맡는다
assert all(SI[p["name"]] in p["center"]["addr"] or SI[p["name"]] == "서울" and "양주시" in p["center"]["addr"] for p in S["places"] if p["name"] in SI and p["center"]), "다른 시도의 보호센터"
rd = (R / "README.md").read_text(); on_day = f"{int(S['until'][4:6])}월 {int(S['until'][6:])}일 구조 기록"
for w in ("협재해수욕장", "을왕리해수욕장"):
    p = next(p for p in S["places"] if w in p["slug"]); v = list(p["fate"].values()); assert on_day not in rd or f"| {w} | {p['answers']}편 | {p['total']}마리 | {v.count('wait')}마리 | {p['center']['name']} {p['center']['tel']} |" in rd, ("README의 여행지 표", w)
for p in S["places"]: assert p["name"].replace("&", "&amp;").replace("'", "&#x27;") in T["p/" + p["slug"]][0] and str(p["total"]) in T["p/" + p["slug"]][1], p["name"]
L = [len(re.findall(r'href=["\']https://www\.genrank\.com/ko-kr/[eq]/', h)) for h in P.values()]; links = sum(L)
for p in S["places"]:
    h = P["p/" + p["slug"]]; assert build.e_url(p["slug"]) in h and all(build.q_url(r["q"]) in h for r in p["ridges"]), "원문 링크 빠짐 " + p["name"]
    c = list(p["fate"].values()); assert not c or f"주인에게 돌아감 {c.count('home')} · 입양, 기증, 방사 {c.count('new')} · 기다림 {c.count('wait')} · 눈을 감음 {c.count('gone')}" in h.replace('\u00a0', ' ') and len(c) == p["total"], "결말 합계 " + p["name"]
assert all(build.e_url(p["slug"]) in P["."] for p in S["places"]), "첫 화면에 빠진 장소"
assert "Disallow" not in (D / "robots.txt").read_text() and "\nUser-agent: *\nAllow: /\n" in (D / "robots.txt").read_text() and (D / "sitemap.xml").read_text().count("<loc>") == len(P)
assert 'data-failed="2026-12-28"' in build.shell({**S, "failed": "2026-12-28"}, "https://x", "", "t", "d", "") and "data-failed" not in P["."]
boards = [m for h in P.values() for m in re.findall(r'<q aria-hidden="true">([^<]*…)</q>', h)]
assert boards and not [b for b in boards if b.count("(") > b.count(")") and ")" not in b and b.rstrip("…").endswith("(")], "괄호"
assert build.brief("부산(해운대, 광안리), 경주(불국사, 황리단길)와 울산", 24) == "부산(해운대, 광안리)…", build.brief("부산(해운대, 광안리), 경주(불국사, 황리단길)와 울산", 24)
near = {}; A = json.loads((R / "shared/addr.json").read_text())
for p in S["places"]: a = A[p["name"]]; near.setdefault((a.get("sido"), a["sgg"], *sorted(a["dong"])), set()).add(tuple(sorted(p["fate"])))
assert all(len(v) == 1 for v in near.values()), ("같은 읍면동인데 다른 공고를 셈", [k for k, v in near.items() if len(v) > 1])
assert prepare.NOTAG.search("목줄 없음") and prepare.NOTAG.search("목줄,목걸이 미착용") and not prepare.NOTAG.search("초록목줄착용 칩없음"), "목줄을 찬 개"
assert '<p id="stale"' in build.question({**S, "failed": "2026-12-28"}, "https://x", next(iter(S["questions"]))) and not any('<p id="stale"' in h for h in P.values()), "질문 쪽의 실패 알림"
print("쪽", len(P), "제목, 설명, 주소 모두 다름. 공유 그림", len({t[2] for t in T.values()}), "장. 막은 쪽 0. GenRank.com 원문 링크", f"{sum(L):,}개, 가장 적은 쪽도", min(L), "개")

# 숫자 옆에 바로 원문 링크와 측정 주가 있고, 공유 주소가 그 쪽의 정본 주소와 같다
for p in S["places"]:
    h = P["p/" + p["slug"]]; hint = h[h.index('<p class="ais">'):]; hint = hint[:hint.index("</p>")]
    assert build.e_url(p["slug"]) in hint and build.wk(S["week"]) + " 측정 주" in hint, "숫자 옆 원문 링크 " + p["name"]
for h in P.values(): assert re.search(r'canonical" href="([^"]+)"', h).group(1) == re.search(r'og:url" content="([^"]+)"', h).group(1)
f = build.shell({**S, "failed": None, "failedAi": "2026-12-28"}, "https://x", "", "t", "d", ""); assert "data-failed-ai=" in f and "data-failed=" not in f

# AI의 말마다, 그리고 답 편수 바로 아래에 GenRank.com 원문이 붙어 있다
for p in S["places"]:
    h = P["p/" + p["slug"]]; C = re.findall(r'<p class="cite".*?</p>', h)
    assert len(C) == len(p["ridges"]) and all(f'href="{build.q_url(r["q"])}"' in c and build.wk(r["week"]) in c and build.e(r["text"]) in c for r, c in zip(build.whole(p["ridges"]), C)), "AI의 말 원문 " + p["name"]
    k = h.index('class="silent"'); assert all(build.q_url(q) in h[k:k + 6000] for q in S["questions"]), "288편 원문 " + p["name"]
print("AI의 말 원문", sum(len(p["ridges"]) for p in S["places"]), "개 확인")

# 공모전 규칙: 사람이 보는 화면에 "출처"와 "GenRank.com"이 나란히 있어야 한다. 접힌 칸이 아니라 맨 아래 줄에서 본다
for h in P.values(): assert "출처: GenRank.com" in re.sub(r"<[^>]+>", "", re.search(r"<footer.*?</footer>", h, re.S)[0])

# 어느 쪽도 외딴 쪽이 아니다: 질문 쪽은 장소 쪽마다, 장소 쪽은 첫 화면에서 갈 수 있다
for p in S["places"]: assert all(f'href="../../q/{k}/"' in P["p/" + p["slug"]] for k in S["questions"]), "질문 쪽 링크 " + p["name"]
assert all(f'href="q/{k}/"' in P["."] for k in S["questions"])

# 찾은 사실은 긴 장소 목록보다 앞에 있다. 앞부분만 읽는 검색엔진과 사람도 본다
h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style|svg).*?</\1>", " ", P["."]))); assert 0 < h.index("306곳 가운데" if S["facts"]["places"] == 306 else f"{S['facts']['places']}곳 가운데") < h.index("시군구로 찾기") and h.index("측정 주 4회") < 12000, h.index("측정 주 4회")

# AI 수는 인용문을 얻은 곳이 아니라 그 장소를 추천한 곳을 센다
for p in S["places"]: assert len(p["ridges"]) <= p["ais"] <= 6 and f"<b>AI {p['ais']}곳</b>" in P["p/" + p["slug"]], p["name"]

# 그림의 수가 기록의 수다: 눈은 기다리는 동물만큼(많으면 19), 아무도 없는 곳은 떠난 동물의 발자국만. 바닥은 바다, 산, 마을을 따른다
for p in S["places"]:
    h = P["p/" + p["slug"]]; n = len(p["eyes"]); assert h.count('class="eye"') == min(n, 19) and h.count('class="gone-by"') == (0 if n else min(p["total"], 19)), "눈의 수 " + p["name"]
    assert f'<body class="{dict(바다="sea", 산="hill", 마을="town")[p["land"]]}"' in h, "바닥 " + p["name"]
# 어느 발자국도 다른 동물의 머리 윤곽(귀와 턱까지)에 닿지 않는다. 눈만 보던 검사를 머리 윤곽으로 바꿨다.
# 지은 쪽의 자리(left, top, --s, --a, 걸음 수)를 그대로 읽어 폭 390의 px로 옮기고, 가만히 있을 때와 개들이 다가와 1.12배가 됐을 때를 모두 잰다.
# 같은 자로 머리가 본문 여백선(폭 320에서 20px = 24.4) 안에 있고 바닥 아래로 잘리지 않는지도 본다
import art, math
def flat(d, n=8):
    """절대 좌표 M L C Q T Z만 쓰는 길을 꼭짓점으로 편다."""
    T = re.findall(r"[MLCQSTZ]|-?\d*\.?\d+", d); i, P, cur, ctl, cmd = 0, [], None, None, ""
    def num(k):
        nonlocal i; v = [float(x) for x in T[i:i + k]]; i += k; return v
    while i < len(T):
        if T[i] in "MLCQSTZ": cmd = T[i]; i += 1; continue
        if cmd in "ML": cur = tuple(num(2)); P.append(cur); ctl = None; continue
        if cmd in "CS":
            a = tuple(num(2)) if cmd == "C" else (2 * cur[0] - ctl[0], 2 * cur[1] - ctl[1]) if ctl else cur; b, c = tuple(num(2)), tuple(num(2))
            P += [tuple((1 - t) ** 3 * cur[j] + 3 * (1 - t) ** 2 * t * a[j] + 3 * (1 - t) * t * t * b[j] + t ** 3 * c[j] for j in (0, 1)) for t in (k / n for k in range(1, n + 1))]; cur, ctl = c, b
        else:
            a = tuple(num(2)) if cmd == "Q" else (2 * cur[0] - ctl[0], 2 * cur[1] - ctl[1]); c = tuple(num(2))
            P += [tuple((1 - t) ** 2 * cur[j] + 2 * (1 - t) * t * a[j] + t * t * c[j] for j in (0, 1)) for t in (k / n for k in range(1, n + 1))]; cur, ctl = c, a
    return P
HEADS = {k: [(x * .8 - 8, y * .8 - 13.8) for x, y in flat(d)] for k, d in art.SHAPE.items()}   # 칸 안의 머리 윤곽
PAD_ = flat(re.search(r'<path d="([^"]+)"', art.PAW)[1]); TOES = [(float(m[0] or 0), float(m[1] or 0), float(m[2]), float(m[3]), float(m[4] or 0)) for m in re.findall(r'<ellipse(?: cx="([-\d.]+)")?(?: cy="([-\d.]+)")? rx="([\d.]+)" ry="([\d.]+)"(?: transform="rotate\(([-\d.]+)[^"]*")?', art.PAW)]
assert len(PAD_) > 20 and len(TOES) == 4, "발자국 모양을 읽지 못함"
PRINT = PAD_ + [(cx + rx * math.cos(t) * math.cos(r) - ry * math.sin(t) * math.sin(r), cy + rx * math.cos(t) * math.sin(r) + ry * math.sin(t) * math.cos(r)) for cx, cy, rx, ry, deg in TOES for r in [math.radians(deg)] for t in (k * math.pi / 6 for k in range(12))]
WALKS = {k: [(32 + x - .62 * u, y - .62 * v) for x, y, _ in art.WALK[3 - k:] for u, v in PRINT] for k in (1, 2, 3)}   # 칸 안의 발자국(180도 돌려 .62배)
def near(p, Q):
    """점에서 다각형까지의 거리. 안에 있으면 0."""
    x, y = p; inside = False; best = 1e9
    for (ax, ay), (bx, by) in zip(Q, Q[1:] + Q[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: inside = not inside
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / ((dx * dx + dy * dy) or 1))); best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return 0 if inside else best
def trod(html, grow=1.0):
    """한 쪽의 바닥에서 (가장 가까운 발자국과 남의 머리 사이 px, 머리의 왼쪽 끝, 오른쪽 끝, 바닥 밑으로 나간 px, 견준 쌍의 수)."""
    H = float(re.search(r'id="ground" data-h="(\d+)"', html)[1]); A = []
    for k, x, y, s, a, w in re.findall(r'<button class="eye"[^>]*data-k="(\w+)" style="left:([\d.]+)%;top:([\d.]+)%;--s:([\d.]+);--a:(-?\d+)deg"[^>]*><svg[^>]*><use class="steps" href="#steps(\d?)"', html):
        z = art.UNIT * float(s) * (grow if k == "dog" else 1); c, n = math.cos(math.radians(float(a))), math.sin(math.radians(float(a))); px, py = float(x) * 3.9, float(y) * H / 100 + 9.6
        put = lambda P: [(px + z * ((u - 32) * c - (v - art.PIVOT) * n), py + z * ((u - 32) * n + (v - art.PIVOT) * c)) for u, v in P]
        A.append((put(HEADS[k]), put(WALKS[int(w or 3)])))
    box = lambda P: (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)); gap, pairs = 1e9, 0
    for i, (_, walk) in enumerate(A):
        w = box(walk); assert w[1] >= 0, "발자국이 바닥 위로 나감"
        for j, (head, _) in enumerate(A):
            if i == j: continue
            pairs += 1; h = box(head)
            if w[0] < h[2] + 12 and h[0] < w[2] + 12 and w[1] < h[3] + 12 and h[1] < w[3] + 12: gap = min(gap, min(near(p, head) for p in walk))
    B = [box(h) for h, _ in A]
    return gap, min((b[0] for b in B), default=195), max((b[2] for b in B), default=195), max((b[3] for b in B), default=0) - H, pairs
fake = lambda n, kind: art.ground(dict(slug=f"{kind}{n}", total=n, eyes=[dict(kind=kind if i % 3 else "개", day="20261201", at="") for i in range(n)]))
G = {p["name"]: P["p/" + p["slug"]] for p in S["places"] if p["eyes"]} | {f"{k} {n}마리": fake(n, k) for n in range(1, 20) for k in ("개", "고양이")}
assert sum(h.count('class="eye"') for h in G.values()) == sum(min(len(p["eyes"]), 19) for p in S["places"]) + 2 * sum(range(1, 20)), "자리를 읽지 못한 눈이 있음"
M = {k: (trod(h), trod(h, 1.12)) for k, h in G.items()}; worst = min(M, key=lambda k: min(M[k][0][0], M[k][1][0])); pairs = sum(m[0][4] for m in M.values())
assert pairs > 5000 and all(min(a[0], b[0]) >= 2 for a, b in M.values()), ("발자국이 남의 머리 윤곽에 닿음", worst, M[worst])
assert all(a[1] >= 24.4 and a[2] <= 365.6 and a[3] <= -4 for a, _ in M.values()), ("머리가 여백선을 넘거나 바닥에서 잘림", [k for k, (a, _) in M.items() if a[1] < 24.4 or a[2] > 365.6 or a[3] > -4][:5])
print(f"발자국과 남의 머리 윤곽: 눈이 있는 {sum(bool(p['eyes']) for p in S['places'])}곳과 1~19마리 모두, {pairs:,}쌍. 가장 가까운 사이 {min(a[0] for a, _ in M.values()):.1f}px(가만히), {min(b[0] for _, b in M.values()):.1f}px(다가올 때), {worst}. 머리는 {min(a[1] for a, _ in M.values()):.0f}~{max(a[2] for a, _ in M.values()):.0f}/390 안, 턱 아래 {-max(a[3] for a, _ in M.values()):.0f}px 이상")
look = (R / "static/style.css").read_text() + (R / "static/phone.css").read_text(); assert "gradient" not in look and "box-shadow: 0 4px" not in look and len(set(re.findall(r"font-size: (\d+px)", look))) <= 4, "글자 크기"

# 첫 화면의 큰 수를 받아 둔 GenRank.com 답 전문에서 다시 센다. 화면을 만든 코드를 거치지 않는다
import glob
raw = [a for f in glob.glob(str(R / "raw/genrank/*.json")) for a in json.load(open(f))["responses"]]
for p in S["places"]:
    L = [a["response_text"] or "" for a in raw if any(x["name"] == p["name"] and x.get("role") == "answer" for x in a["entities"])]; m = sum(bool(re.search("(?<!수)유실|실종|잃어버|목줄|리드줄|인식표|보호소|동물보호센터|동물등록", x)) for x in L); h = P["p/" + p["slug"]]
    assert f"이곳을 권한 AI 답 <b>{len(L)}편</b> 중<br>개를 놓쳤을 때를 말한 답 <b>{m}편</b>" in h and f"<strong>{len(L)}편</strong>{build.e(p['name'])}" in h, "답 수 " + p["name"]
print("첫 화면의 답 수를 원문", len(raw), "편에서 다시 셈", len(S["places"]), "곳 일치")
home = max(S["places"], key=lambda p: "class=\"name" in P["."] and f">{build.e(p['name'])}</p>" in P["."]); from prepare import who
print(f"첫 화면 {home['name']}의 {home['answers']}편이 들어 있는 응답 파일")
for f in sorted(glob.glob(str(R / "raw/genrank/*.json")), reverse=True):
    A = [who(a["model_id"]) for a in json.load(open(f))["responses"] if any(x["name"] == home["name"] and x.get("role") == "answer" for x in a["entities"])]
    if A: print(f"  raw/genrank/{Path(f).name}  {len(A)}편: {', '.join(A)}")
print("dist/robots.txt:", " / ".join(l for l in (D / "robots.txt").read_text().splitlines() if l and l[0] != "#"))
# README의 수가 화면과 같은 날의 것인지. 새벽 갱신은 README를 바꾸지 않으므로 README가 적은 날짜와 같을 때만 견준다
doc = (R / "README.md").read_text(); f = S["facts"]
# 읽는 쪽이 앞부분만 볼 수 있으므로 핵심은 모두 앞 5,950자에 둔다. 앞 표의 글은 눌러 본 기록(docs/run.txt) 그대로다
top, ran = doc[:5950], (R / "docs/run.txt").read_text()
W = {}  # README 앞의 응답 원문과 편수를 받아 둔 파일에서 다시 센다
for f_ in sorted((R / "raw/genrank").glob("*.json"), reverse=True):
    for r in json.loads(f_.read_text())["responses"]: W[f_.name[:10]] = W.get(f_.name[:10], 0) + any(x["slug"] == "제주-협재해수욕장" for x in r["entities"])
raw_line = re.search(r'response_text  "(.+)"\n', doc)[1]; assert any(raw_line in r["response_text"].split("\n") for r in json.loads((R / re.search(r"raw/genrank/\S+\.json", doc)[0]).read_text())["responses"]), "README의 응답 원문"
said = re.search(r"다시 셈: (.+) = (\d+)편", doc); now = [(w, c) for w, c in W.items() if f"{int(w[5:7])}월 {int(w[8:])}일 " in said[1]]; assert " + ".join(f"{int(w[5:7])}월 {int(w[8:])}일 {c}편" for w, c in now) == said[1] and sum(c for _, c in now) == int(said[2]), ("README 앞의 편수", said[0], now)
for word in ("## 답에서 찾은 것", "## 실행", "/api/v2/questions/", "genrank.com/ko-kr/q/", "| 누르거나 넣은 것 |", "docs/shots/galaxy.jpg", "@media (max-width: 699px) and (max-height: 659px)", "| 새벽 API 실패 |", "orientation: landscape", "## 다시 열 이유", "## 쪽마다 제 주소", "[받기 실패](docs/shots/state-broken.png) |", "`noindex`는 없습니다."): assert word in top, ("README 앞부분에 없음", word, doc.find(word))
rows = re.findall(r"(?m)^\| .+? \| (.+) \|$", doc[doc.index("| 누르거나 넣은 것 |"):doc.index("화면에 뜬 글을 `tests/demo.mjs`")])[1:]; assert len(rows) == 8 and all(x in ran for r in rows for x in r.split(" / ")), ("앞 표가 눌러 본 기록과 다름", rows)
if f"~{build.day(S['until'])})" in doc: assert f"{f['some']}곳은 같은 읍면동" in doc and f"{f['now']}곳에는 지금도" in doc and f"안락사된 개는 {f['dead']}마리" in doc and f"원문 링크 {links:,}개" in doc, "README와 화면의 수가 다름"
if f"~{build.day(S['until'])})" in doc:   # 기간, 목줄이 적힌 개와 나머지의 수와 비율, 지난 이레의 전국 수
    both = [(sum(c.values()), c["home"]) for c in (f["split"]["tag"], f["split"]["bare"])]; (a, x), (b, y) = both; say = f"({build.day(S['since'])}~{build.day(S['until'])})", f"적힌 개 {a:,}마리는 {100 * x / a:.0f}%가, 나머지 {b:,}마리는 {100 * y / b:.0f}%가"; assert all(w in doc for w in say), ("README의 수가 낡음", say)
    say = f"전국에서 {S['natl'][0]:,}마리가 새로 들어왔고 {S['natl'][1]:,}마리가"; assert say in (R / "docs/detail.md").read_text(), ("detail.md의 수가 낡음", say)
C = f["split"].values(); say = f"돌아간 비율은 {100 * f['home'] / f['dogs']:.1f}%로 전국 {100 * sum(c['home'] for c in C) / sum(sum(c.values()) for c in C):.1f}%의 절반"; assert f"~{build.day(S['until'])})" not in doc or say in top, ("README의 비율이 낡음", say)
assert all("<style>@media (max-width: 699px) {" in h and "@media (max-width: 699px) and (min-height: 660px) {" in h for h in P.values() if 'id="d"' in h), "첫 HTML에 화면 크기 규칙이 없음"
inn = [p for p in S["places"] if p["stay"] and "accommodations-best-pet-friendly" in p["qs"]]; say = f"숙소만 물은 {f['stay']}편도 {f['stay_lost']}편입니다. 그 답이 권한 숙소 {len(inn)}곳 가운데 {sum(p['total'] > 0 for p in inn)}곳은 같은 읍면동에 구조 기록이 있습니다."; assert f"~{build.day(S['until'])})" not in doc or say in top, ("README의 숙소 수가 낡음", say)
code = re.search(r"```python\n(.+?)\n```", top, re.S)[1].split("\n"); assert len(code) == 4 and all("…" in l or l in (R / "pages.py").read_text() for l in code), "README 앞의 pages.py 토막이 코드와 다름"

near = re.findall(r"(\d+)마리 가운데 집에 간 (\d+), 입양·기증·방사 (\d+), 기다리는 (\d+), 감은 눈 (\d+)", P["."]); assert near and all(int(a) == sum(map(int, b)) for a, *b in near), ("다른 여행지 목록의 수가 합과 다름", near[:3])
# 질문 쪽의 순서와 답 수를 받아 둔 답에서 다시 센다. 이름 칸이 없는 곳은 이름을 부르라고 하지 않는다
for q in S["questions"]:
    A = [a for f in glob.glob(str(R / f"raw/genrank/*__{q}.json")) for a in json.load(open(f))["responses"]]; L = re.findall(r'<li><a href="\.\./\.\./p/[^"]+">([^<]+)</a><span>이 질문의 답 (\d+)편', P[f"q/{q}"] if f"q/{q}" in P else P[f"q/{q}/"])
    N = [sum(any(build.e(x["name"]) == n and x.get("role") == "answer" for x in a["entities"]) for a in A) for n, _ in L]; assert [int(c) for _, c in L] == N == sorted(N, reverse=True), ("질문 쪽의 순서", q, L[:4], N[:4])
    assert len(L) == sum(q in p["qs"] for p in S["places"]), ("질문 쪽의 곳 수", q)
bad = [k for k, h in P.items() if "<h1>" in h and "이름을 부르면" in re.search(r"<h1>(.*?)</h1>", h)[1] and 'id="hail"' not in h]; assert not bad, ("이름 칸이 없는데 부르라고 함", len(bad), bad[:3])
assert all(w in P["."] for w in ("AI가 추천한 곳에 없습니다", "새벽 자료를 받지 못했습니다", "파일을 받지 못했습니다", "4초가 넘었습니다")), "안내 글이 첫 HTML에 없음"
# 여백은 이름 붙은 네 값(4, 8, 20, 48px)만 쓴다. 그림을 겹치거나 가운데에 맞추는 값과 고정 단추 자리는 여백이 아니라 따로 적어 둔다
ART = {"-1px", "-24px", "-28px", "-30px", "-6px", "62px", "130px"}; CSS = re.sub(r"/\*.*?\*/", "", "".join((R / "static" / f).read_text() for f in ("style.css", "phone.css")), flags=re.S)
V = [v for x in re.findall(r"(?<![\w-])(?:(?:margin|padding)(?:-\w+)*|gap)\s*:\s*([^;}]+)", CSS) for v in re.findall(r"var\(--gap-\d+-[\w-]+\)|(?<![\w.-])-?\d+px", x)]
bad = [v for v in V if v.endswith("px") and v not in ART]; gaps = [v for v in V if v.startswith("var")]; assert len(gaps) > 50 and not bad, ("규칙 밖 여백", bad)
print("여백", len(gaps), "곳 모두 네 값:", ", ".join(f"{k}px {sum(f'--gap-{k}-' in v for v in gaps)}곳" for k in (4, 8, 20, 48)))
say = f"여백을 정한 {len(gaps)}곳이 모두 이 네 값입니다({', '.join(f'{k}px ' + str(sum(f'--gap-{k}-' in v for v in gaps)) + '곳' for k in (4, 8, 20, 48))})"; assert say in (R / "README.md").read_text(), ("README의 여백 수가 낡음", say)
