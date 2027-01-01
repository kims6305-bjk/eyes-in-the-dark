"""덜 받은 자료가 지난 자료를 밀어내지 않는지, 낮에 다시 받을 날을 맞게 고르는지.  python3 tests/test_fetch.py"""
import datetime, json, os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import fetch as f
T = Path(tempfile.mkdtemp()); G = T / "raw/genrank"; G.mkdir(parents=True); (T / "shared").mkdir(); f.RAW = T / "raw"; f.time.sleep = lambda s: None; os.environ.update(GENRANK_API_KEY="x", DATA_GO_KR_API_KEY="x")
f.today = lambda: datetime.date(2027, 1, 4)
def week(w, n=6): return dict(week_start=w, responses=[dict(response_text="답")] * n)
def reset():
    [x.unlink() for x in G.glob("*")]; [(G / f"{w}__{s}.json").write_text("{}") for w in ("2026-12-06", "2026-12-13", "2026-12-20", "2026-12-27") for s in "ab"]
def run(**A): reset(); f.get = lambda u, head={}: A[u.split("questions/")[1][0]]; f.answers(); return sorted({x.name[:10] for x in G.glob("*")})
old, new = ["2026-12-06", "2026-12-13", "2026-12-20", "2026-12-27"], "2027-01-03"
assert run(a=week(new), b=week(new)) == old[1:] + [new], "새 주가 다 차면 바꾼다"
assert run(a=week(new, 0), b=week(new, 0)) == old, "빈 답으로 지난 주를 지우지 않는다"
assert run(a=week(new), b=week(old[-1])) == old, "질문마다 주가 다르면 기다린다"
f.today = lambda: datetime.date(2027, 1, 9)
try: run(a=week(old[-1]), b=week(old[-1])); raise SystemExit("열흘 넘게 새 주가 없는데 조용함")
except ValueError: pass
f.today = lambda: datetime.date(2027, 1, 4)
def pages(drop):
    def get(u, head={}):
        p = int(u.split("pageNo=")[1]); return dict(response=dict(body=dict(totalCount=3000, items=dict(item=[dict(desertionNo=p * 1000 + i) for i in range(1000 - (drop if p == 2 else 0))]))))
    return get
f.get = pages(0); f.animals(); assert len(json.loads((T / "raw/animals.json").read_text())) == 3000
f.get = pages(250)
try: f.animals(); raise SystemExit("250건이 빠졌는데 받아들임")
except ValueError: pass
site = T / "shared/site.json"; site.write_text('{"until": "20270103"}'); assert f.done(); site.write_text('{"until": "20270102"}'); assert not f.done(), "새벽에 짓다 멈춘 날"
site.write_text('{"until": "20270104"}'); (T / "shared/failed.json").write_text("{}"); assert not f.done(), "받지 못한 날"
print("받기 시험 통과")
