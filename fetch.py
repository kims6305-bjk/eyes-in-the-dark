"""구조 공고 90일은 부를 때마다, GenRank 답은 새 측정 주가 나왔을 때만 받는다. 실패하면 지난 자료를 그대로 둔다.
GENRANK_API_KEY=... DATA_GO_KR_API_KEY=... python3 fetch.py"""
import datetime, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
RAW = Path(__file__).resolve().parent / "raw"
today = lambda: datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()  # GitHub 서버는 세계 표준시라 한국 새벽에는 어제다
def get(url, head={}):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60))
        except OSError:
            if i == 4: raise
            time.sleep(10 * (i + 1))
def animals():
    end = today(); q = dict(serviceKey=urllib.parse.unquote(os.environ["DATA_GO_KR_API_KEY"]), bgnde=f"{end - datetime.timedelta(90):%Y%m%d}", endde=f"{end:%Y%m%d}", numOfRows=1000, _type="json")
    for _ in range(3):   # 받는 사이에 공고가 늘면 쪽이 밀려 몇 건이 빠진다. 다 받을 때까지 세 번
        I, n, p = {}, 1, 1
        while (p - 1) * 1000 < n:
            b = get("https://apis.data.go.kr/1543061/abandonmentPublicService_v2/abandonmentPublic_v2?" + urllib.parse.urlencode({**q, "pageNo": p}))["response"]["body"]; n = b["totalCount"]; p += 1
            for x in (b["items"] or {}).get("item", []): I[x["desertionNo"]] = x
        if len(I) >= n: break
    if len(I) < max(1000, n * .995): raise ValueError(f"구조 공고를 덜 받음 {len(I)}/{n}")
    (RAW / "animals.json").write_text(json.dumps(list(I.values()), ensure_ascii=False)); print("구조 공고", len(I))
def answers():
    G = RAW / "genrank"; have = sorted({f.name[:10] for f in G.glob("*.json")}); slugs = sorted({f.stem[12:] for f in G.glob("*.json")}); new = {}
    def wait(why):   # 새 주가 덜 찼으면 지난 답을 그대로 두고 내일 다시 본다. 열흘이 넘도록 그러면 실패로 알린다
        if (today() - datetime.date.fromisoformat(have[-1])).days > 10: raise ValueError(why)
        print(why, "지난 답을 그대로 씁니다")
    for s in slugs:
        time.sleep(7); d = get(f"https://www.genrank.com/api/v2/questions/{s}/results?language=ko", {"Authorization": "Bearer " + os.environ["GENRANK_API_KEY"]})  # 분당 10건 한도
        if d["week_start"] <= have[-1]: return wait("새 측정 주 없음" if not new else "새 측정 주가 질문마다 다름")
        if sum(bool((a.get("response_text") or "").strip()) for a in d["responses"]) < 4: return wait(f"새 측정 주의 답이 덜 참 {s}")   # 질문마다 AI 여섯 곳
        new[s] = d
    week = {d["week_start"] for d in new.values()}
    if len(week) != 1: raise ValueError(f"측정 주가 섞임 {week}")
    for s, d in new.items(): (G / f"{d['week_start']}__{s}.json").write_text(re.sub(r"[?&]art=[\w.\-]+", "", json.dumps(d, ensure_ascii=False)))
    for f in G.glob(have[0] + "__*"):
        if len(have) >= 4: f.unlink()
    print("새 측정 주", week)
def done():
    """새벽에 다 끝냈나. 낮에는 못 끝낸 날만 다시 받는다."""
    until = json.loads((RAW.parent / "shared/site.json").read_text())["until"]
    return not (RAW.parent / "shared/failed.json").exists() and until >= f"{today() - datetime.timedelta(1):%Y%m%d}"

if __name__ == "__main__":
    if sys.argv[1:] == ["done"]: sys.exit(not done())
    bad = []
    what = []
    for f in (animals, answers):
        try: f()
        except Exception as e: what.append(f.__name__); bad.append(f"{f.__name__}: {type(e).__name__}")  # 주소에 키가 들어 있어 오류 글은 적지 않는다
    note = RAW.parent / "shared/failed.json"  # 있으면 prepare.py가 화면에 알림을 넣는다. 다음에 성공하면 지운다
    if bad: note.write_text(json.dumps({"on": f"{today()}", "what": what})); print("받지 못함, 지난 자료를 씁니다.", ", ".join(bad))
    else: note.unlink(missing_ok=True)
