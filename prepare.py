# -*- coding: utf-8 -*-
"""받아 둔 GenRank 답(4주)과 구조 공고(90일)를 화면용 shared/site.json으로 줄인다. 사람 이름(보호센터 대표)은 넣지 않는다."""
import datetime, json, re
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent; RAW = ROOT / "raw"
AI = [("anthropic", "Claude"), ("google/", "Gemini"), ("openai", "ChatGPT"), ("google-ai", "구글 AI 개요"), ("naver-ai-mode", "네이버 AI탭"), ("naver-ai", "네이버 AI 브리핑")]
who = lambda m: next((n for k, n in AI if k in m), None)

def told(m):
    """점 하나나 "특징 없음"처럼 알려 주는 것이 없는 특징은 비운다."""
    m = re.sub(r"\s+-\s+", ", ", m)
    return "" if re.fullmatch(r"\W*|(특이?\s*(징|사항|점)?\s*)?(없[음슴]|미상|무)\W*", m) else m

def clean(t):
    t = re.sub(r"\(\[[^\]]*\]\([^)]*\)\)|!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\(출처:[^)]*(\)|$)", "", t)
    t = re.sub(r"https?://\S+|\[\d[\d, ]*\]|[*_`#>]+|[\U0001F000-\U0001FAFF\u2600-\u27bf\ufe0f]", "", t)
    t = re.sub(r"\\([^\w\s])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip(" -|:·,")

SPOT = [("아파트와 빌라", "아파트|빌라|주공|자이|푸르지오|맨션|단지|빌딩"), ("가게와 편의점 앞", "편의점|CU|GS|세븐일레븐|마트|식당|카페|상가|슈퍼|펜션|호텔|리조트|민박"), ("학교와 관공서", "학교|초교|유치원|면사무소|읍사무소|주민센터|경찰|파출소|지구대|119|소방|회관|병원|의료원"), ("주차장", "주차장"), ("공원과 물가", "공원|산책로|하천|천변|해수욕장|해변|항|포구|저수지|둘레길|등산로"), ("창고와 농장, 공사장", "창고|농장|공장|공사|축사|과수원|목장|밭|비닐하우스"), ("큰길과 교차로", "도로|교차로|사거리|삼거리|대로변|터널|다리|육교")]
FATE = {"종료(반환)": "home", "종료(입양)": "new", "종료(기증)": "new", "종료(방사)": "new", "보호중": "wait", "종료(안락사)": "gone", "종료(자연사)": "gone"}
TAG, NOTAG = re.compile("목줄|목걸이|하네스|인식표"), re.compile("(목줄|목걸이|하네스|인식표)[^.,칩]{0,6}(없|미착용|x|X|안 ?함)")   # "목줄착용 칩없음"의 없음은 칩의 말이다
LOST = re.compile("(?<!수)유실|실종|잃어버|목줄|리드줄|인식표|보호소|동물보호센터|동물등록")  # 개를 놓쳤을 때를 말한 답을 고르는 말
SAME = {"동구", "서구", "남구", "북구", "중구", "강서구", "고성군"}  # 여러 시도에 있는 이름. 주소표에 시도(sido)가 있어야 한다
def spot(at): return next((n for n, pat in SPOT if re.search(pat, at)), None)

# 여러 곳이 함께 쓰는 끝말. 이것만으로 찾으면 북촌 한옥마을에 전주 한옥마을의 말이 붙는다
COMMON = set("한옥마을 카페거리 커피거리 거리 문화의 골목 도로 해안도로 한강공원 동물원 케이블카 레일바이크 마켓 크리스마스 축제 호텔 그랜드 서울 부산 인천 제주 평창".split())
def core(name):
    n = re.sub(r"\(.*?\)", "", name).strip(); w = n.split()
    while len(w) > 1 and w[-1] in COMMON: w.pop()
    n = " ".join(w)
    return re.sub(r"(해수욕장|해변|국립공원)$", "", n.split()[-1]) or n

def quote(text, name):
    """그 장소를 말한 줄에서 가장 읽을 만한 한 토막. 표의 칸은 쉼표로 잇는다."""
    c, best, top, head = core(name), "", -1, ""
    if name.split()[-1] in COMMON | {"숲길"}:  # 끝말이 흔한 곳은 온 이름이 있으면 그 줄에서만
        full = re.search(r"\s*".join(map(re.escape, re.sub(r"\(.*?\)|\s", "", name))), text); c = full[0] if full else c
    for i, l in enumerate(L := text.split("\n")):
        if c not in l or "[[" in l or "대백과" in l: continue   # 참고문헌 줄은 말이 아니다
        s = clean(re.sub(r"\s*\|\s*", ", ", l.strip().strip("|")))
        s = re.sub(r"^[’”][^.]*\.\s*", "", s)   # 링크를 지우고 남은 앞 문장의 꼬리
        bare = len(re.sub(r"[\W_\d]", "", s.replace(name, "").replace(c, ""))) < 4; nxt = clean(L[i + 1]) if i + 1 < len(L) else ""   # 이름만 적힌 줄
        if bare and not re.search(r"[가-힣](다|요|음|함|곳|됨)\.?$|[.]\s", nxt): continue   # 다음 줄이 설명이 아니라 다른 장소의 이름이면 말이 아니다
        if len(s) < 34 and nxt and "|" not in L[i + 1]: s = (s + ". " + nxt).strip(". ")
        s = re.sub(r"^(\d+[.)]|[-•])\s*", "", s)
        h = re.match(r"[^:.]{2,24}(?=: )", s); h = h[0] if h and c not in h[0] else ""  # "낙산공원: …대학로와" 처럼 다른 곳을 말하는 줄
        rank = 0 if re.match(r"\W*\[\d", l) else 1 if h else 2
        if (rank, len(s)) > (top, len(best)): best, top, head = s, rank, h
    if len(best) > 96:
        k = max(0, best.find(c) - 10); k = best.rfind(" ", 0, k) + 1 if k else 0
        k = 0 if k <= len(head) + 2 and head else k   # 머리 안에서 자르면 처음부터
        best = ((head + ": " if head else "") + "… " if k else "") + best[k:k + 96].rsplit(" ", 1)[0].rstrip(",.") + "…"
    return best

def main():
    D = {}
    for f in sorted((RAW / "genrank").glob("*.json"), reverse=True):
        w, s = f.stem.split("__"); D[(w, s)] = json.loads(f.read_text())
    weeks = sorted({w for w, _ in D}, reverse=True)
    M = [dict(n=n, **v) for n, v in json.loads((ROOT / "shared/addr.json").read_text()).items()]  # 새로 나온 이름은 주소를 확인해 이 표에 더한 뒤에 화면에 나온다
    I = [i for i in json.loads((RAW / "animals.json").read_text()) if i["upKindNm"] in ("개", "고양이")]  # 거북이나 토끼는 싣지 않는다
    Q = {s: d["question"].get("text") or d["question"].get("question") or d["question"].get("title") for (w, s), d in D.items()}
    last = datetime.datetime.strptime(max(i["happenDt"] for i in I), "%Y%m%d"); cut = f"{last - datetime.timedelta(6):%Y%m%d}"  # 최근 이레
    P, used, skipped = [], {}, 0
    same = lambda r: (r.get("sido", ""), r["sgg"], *sorted(r["dong"])); pats = defaultdict(list)   # 같은 읍면동의 곳은 같은 공고를 센다. 한 곳의 이름으로 찾은 공고도 함께 쓴다
    for r in M: pats[same(r)].append(r["pat"])
    for r in M:
        ridges, qs, slug, n, ais, lost, named = {}, Counter(), None, 0, set(), 0, None
        for (w, s), d in D.items():
            for a in d["responses"]:
                hit = [e for e in a["entities"] if e["name"] == r["n"] and e.get("role") == "answer"]
                if not hit: continue
                n += 1; lost += bool(LOST.search(a["response_text"] or "")); slug = slug or hit[0]["slug"]
                if who(a["model_id"]): ais.add(who(a["model_id"]))
                qs[s] += 1   # 질문마다 이곳을 부른 답의 수
                q = quote(a["response_text"] or "", r["n"])
                if who(a["model_id"]) and not named and re.search("(?m)^\\W*" + re.escape(r["n"]) + "\\W*$", a["response_text"] or ""): named = dict(ai=who(a["model_id"]), week=w, q=s, text=r["n"], bare=True)
                if who(a["model_id"]) and len(q) >= 14 and who(a["model_id"]) not in ridges: ridges[who(a["model_id"])] = dict(ai=who(a["model_id"]), week=w, q=s, text=q)
        if not ridges and named: ridges[named["ai"]] = named   # 답마다 이름만 올린 곳은 이름 그대로 싣는다
        if not ridges: skipped += 1; continue
        s, dongs = r["sgg"], r["dong"]
        assert s not in SAME or r.get("sido"), ("주소표에 시도가 없음", r["n"])
        inside = [i for i in I if r.get("sido", "") in i["orgNm"] + i["happenPlace"] and (s in i["orgNm"] or s in i["happenPlace"] or (s in ("제주시", "서귀포시") and "제주" in i["orgNm"] and s in i["happenPlace"]))]
        pat = re.compile("|".join(dict.fromkeys(pats[same(r)])))
        at = lambda i: re.sub(f"{s}(?=[가-힣])", s + " ", i["happenPlace"])   # "원주시지정면"처럼 붙여 적은 주소
        other = lambda t: not any(d in t for d in dongs) and re.search(r"(?<![가-힣])[가-힣]{2,4}(동|읍|면)(?![가-힣])", t)
        near = [i for i in inside if pat.search(at(i)) and not other(at(i))]
        mine = lambda L: [i for i in L if s in i["orgNm"].split() or len(i["orgNm"].split()) == 1]
        c = Counter((i["careNm"], i["careTel"], i["careAddr"].strip()) for i in (mine(near) or mine(inside))).most_common(1)
        for i in near: used[i["desertionNo"]] = i
        eyes = [dict(id=i["desertionNo"], day=i["happenDt"], at=i["happenPlace"].strip(), kind=i["upKindNm"], breed=i["kindNm"], color=i["colorCd"], sex={"M": "수컷", "F": "암컷"}.get(i["sexCd"], ""), tag=bool(TAG.search(i["specialMark"] or "") and not NOTAG.search(i["specialMark"] or "")), mark=told(re.sub(r"\s+", " ", i["specialMark"] or "").strip()[:90]), care=i["careNm"], tel=i["careTel"])
                for i in sorted(near, key=lambda i: i["happenDt"], reverse=True) if i["processState"] == "보호중"]
        kind = "바다" if re.search("해수욕장|해변|비치|바다|섬|도$|포$|항$|곶|등대|해안", r["n"]) else "산" if re.search("산$|산 |국립공원|봉$|숲|계곡|수목원|고원|리조트|목장", r["n"]) else "마을"
        P.append(dict(slug=slug, name=r["n"], stay=r["kind"] == "숙소", land=kind, sgg=s, dong=dongs, answers=n, lost=lost, ais=len(ais), qs=qs, ridges=list(ridges.values())[:6], total=len(near), week=[sum(i["happenDt"] >= cut for i in near), sum(i["processState"] == "종료(반환)" and i["updTm"][:10].replace("-", "") >= cut for i in near), sum(FATE.get(i["processState"]) == "gone" and i["updTm"][:10].replace("-", "") >= cut for i in near)], fate={i["desertionNo"]: FATE.get(i["processState"], "wait") for i in near}, looks={i["desertionNo"]: [i["upKindNm"], i["colorCd"]] for i in near}, spots=Counter(x for i in near if (x := spot(i["happenPlace"]))).most_common(3),
                      end=dict(Counter(i["processState"] for i in near if i["processState"] != "보호중")), eyes=eyes, center=dict(zip(("name", "tel", "addr"), c[0][0])) if c else None))
    assert len({p["slug"] for p in P}) == len(P), "주소가 겹침"
    A = [(s, a["response_text"] or "") for (w, s), d in D.items() for a in d["responses"] if (a["response_text"] or "").strip()]
    dogs = [i for i in used.values() if i["upKindNm"] == "개"]
    alldog = [i for i in I if i["upKindNm"] == "개"]; tagged = [bool(TAG.search(i["specialMark"] or "") and not NOTAG.search(i["specialMark"] or "")) for i in alldog]
    split = {k: Counter(FATE.get(i["processState"], "wait") for i, g in zip(alldog, tagged) if g == v) for k, v in (("tag", True), ("bare", False))}
    facts = dict(split={k: dict(v) for k, v in split.items()}, spots=Counter(x for i in dogs if (x := spot(i["happenPlace"]))).most_common(5), answers=len(A), lost=sum(bool(LOST.search(t)) for _, t in A), stay=sum(s.startswith("accommodations") for s, _ in A), stay_lost=sum(bool(LOST.search(t)) for s, t in A if s.startswith("accommodations")),
                 places=len(P), some=sum(p["total"] > 0 for p in P), now=sum(bool(p["eyes"]) for p in P), dogs=len(dogs), home=sum(i["processState"] == "종료(반환)" for i in dogs), dead=sum(i["processState"] == "종료(안락사)" for i in dogs))
    assert facts["answers"] > 100 and len(P) > 100 and facts["some"] > 50
    P.sort(key=lambda p: -p["answers"])
    natl = [sum(i["happenDt"] >= cut for i in I), sum(i["processState"] == "종료(반환)" and i["updTm"][:10].replace("-", "") >= cut for i in I)]
    failed = ROOT / "shared/failed.json"; bad = json.loads(failed.read_text()) if failed.exists() else {}; animals = "animals" in bad.get("what", ["animals"])
    site = dict(failed=bad.get("on") if animals else None, failedAi=None if animals else bad.get("on"), natl=natl, cut=cut, week=weeks[0], weeks=weeks, since=min(i["happenDt"] for i in I), until=max(i["happenDt"] for i in I), questions={s: Q[s] for s in Q}, facts=facts, places=P)
    old = ROOT / "shared/site.json"; assert not old.exists() or json.loads(old.read_text())["until"] <= site["until"], "받아 둔 구조 기록이 지금 화면보다 옛것이다. fetch.py를 먼저 돌린다"
    t = json.dumps(site, ensure_ascii=False); assert "careOwnerNm" not in t
    (ROOT / "shared/site.json").write_text(t)
    print(facts, "뺀 장소", skipped, "크기", len(t) // 1024, "KB")

if __name__ == "__main__": main()
