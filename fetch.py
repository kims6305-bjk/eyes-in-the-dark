"""구조 공고 90일은 부를 때마다, GenRank 답은 새 측정 주가 나왔을 때만 받는다. 실패하면 지난 자료를 그대로 둔다.
GENRANK_API_KEY=... DATA_GO_KR_API_KEY=... python3 fetch.py"""
import datetime, json, os, re, time, urllib.parse, urllib.request
from pathlib import Path
RAW = Path(__file__).resolve().parent / "raw"
def get(url, head={}):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60))
        except OSError:
            if i == 4: raise
            time.sleep(10 * (i + 1))
def animals():
    end = datetime.date.today(); q = dict(serviceKey=urllib.parse.unquote(os.environ["DATA_GO_KR_API_KEY"]), bgnde=f"{end - datetime.timedelta(90):%Y%m%d}", endde=f"{end:%Y%m%d}", numOfRows=1000, _type="json"); I, n, p = {}, 1, 1
    while (p - 1) * 1000 < n:
        b = get("https://apis.data.go.kr/1543061/abandonmentPublicService_v2/abandonmentPublic_v2?" + urllib.parse.urlencode({**q, "pageNo": p}))["response"]["body"]; n = b["totalCount"]; p += 1
        for x in (b["items"] or {}).get("item", []): I[x["desertionNo"]] = x
    if len(I) < max(1000, n * .98): raise ValueError(f"구조 공고를 덜 받음 {len(I)}/{n}")
    (RAW / "animals.json").write_text(json.dumps(list(I.values()), ensure_ascii=False)); print("구조 공고", len(I))
def answers():
    G = RAW / "genrank"; have = sorted({f.name[:10] for f in G.glob("*.json")}); slugs = sorted({f.stem[12:] for f in G.glob("*.json")}); new = {}
    for s in slugs:
        time.sleep(7); d = get(f"https://www.genrank.com/api/v2/questions/{s}/results?language=ko", {"Authorization": "Bearer " + os.environ["GENRANK_API_KEY"]})  # 분당 10건 한도
        if d["week_start"] <= have[-1]: print("새 측정 주 없음", d["week_start"]); return
        new[s] = d
    week = {d["week_start"] for d in new.values()}
    if len(week) != 1: raise ValueError(f"측정 주가 섞임 {week}")
    for s, d in new.items(): (G / f"{d['week_start']}__{s}.json").write_text(re.sub(r"[?&]art=[\w.\-]+", "", json.dumps(d, ensure_ascii=False)))
    for f in G.glob(have[0] + "__*"):
        if len(have) >= 4: f.unlink()
    print("새 측정 주", week)
if __name__ == "__main__":
    bad = []
    what = []
    for f in (animals, answers):
        try: f()
        except Exception as e: what.append(f.__name__); bad.append(f"{f.__name__}: {type(e).__name__}")  # 주소에 키가 들어 있어 오류 글은 적지 않는다
    note = RAW.parent / "shared/failed.json"  # 있으면 prepare.py가 화면에 알림을 넣는다. 다음에 성공하면 지운다
    if bad: note.write_text(json.dumps({"on": f"{datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))):%Y-%m-%d}", "what": what})); print("받지 못함, 지난 자료를 씁니다.", ", ".join(bad))
    else: note.unlink(missing_ok=True)
