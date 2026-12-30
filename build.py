# -*- coding: utf-8 -*-
"""shared/site.json으로 정적 사이트 dist/를 만든다.  python3 build.py [--base-url 주소]"""
import argparse, json, random, shutil, urllib.parse, re
from html import escape as e
from pathlib import Path
import art
ROOT = Path(__file__).resolve().parent
NAME = "어둠 속 두 눈"
TITLE = NAME + ": 여행지에서 우리 개 이름을 부르면"
GR = "https://www.genrank.com/ko-kr/"
W = 390
day = lambda s: f"{int(s[4:6])}월 {int(s[6:8])}일"
wk = lambda s: f"{int(s[5:7])}월 {int(s[8:])}일"
q_url = lambda s: GR + "q/" + s
e_url = lambda s: GR + "e/" + urllib.parse.quote(s)
josa = lambda w, a, b: w + (a if "가" <= w[-1] <= "힣" and (ord(w[-1]) - 0xAC00) % 28 else b)

# 화면 파일이 늦거나 끊기면 이 짧은 스크립트가 알린다. 바깥 파일보다 먼저 있어야 해서 HTML 안에 둔다.
GUARD = """function tellTop(s,again){let p=document.getElementById("stale");if(!p){p=document.createElement("p");p.id="stale";p.setAttribute("role","status");document.querySelector("main").prepend(p)}p.textContent=s+" ";if(again){const a=document.createElement("a");a.href="";a.textContent="다시 받기";p.append(a)}}
addEventListener("error",ev=>{if(ev.target&&ev.target!==window&&/SCRIPT|LINK/.test(ev.target.tagName))tellTop("화면을 움직이는 파일을 받지 못했습니다. 전화와 아래 목록은 그대로 쓸 수 있습니다.",true)},true);
setTimeout(()=>{if(!window.READY&&!document.getElementById("stale"))tellTop("4초가 넘었습니다. 연결이 느린 것 같습니다. 전화와 아래 목록은 지금도 쓸 수 있습니다.")},4000)"""

def brief(text, n):
    """능선에는 세 줄까지만 싣는다. 쉼표나 문장 끝에서 끊기면 거기까지, 아니면 낱말에서 끊고 줄임표를 단다. 전문은 아래 목록에 있다."""
    ends = [m.end() for m in re.finditer(r"[.,](?= )", text[:n + 1]) if m.end() > n * .55]
    cut = text[:ends[-1]] if ends else text[:n].rsplit(" ", 1)[0]
    if cut.count("(") > cut.count(")"): cut = cut[:cut.rindex("(")]; cut = cut.rsplit(",", 1)[0] if "," in cut else cut  # 괄호가 열린 채 끝나지 않는다
    return cut if cut.endswith(".") else cut.rstrip(" ,.…") + "…"

def said(s, r, up, short=0, nth=""):
    """AI 한 곳의 말과 바로 옆 GenRank.com 원문. short면 첫 화면에 맞게 줄이고 전문은 화면 낭독기와 검색이 읽는다."""
    text = brief(r["text"], short) if short and len(r["text"]) > short else r["text"]
    full = f'<span class="rest">{e(r["ai"])}: {e(r["text"])}</span>'
    return f'<p class="cite">{full}<q aria-hidden="true">{e(text)}</q><a href="{q_url(r["q"])}" aria-label="{e(r["ai"])}의 답, GenRank.com 원문, {wk(r["week"])} 측정 주"><b>{e(r["ai"])}</b> <span>GenRank.com 원문 · {wk(r["week"])}</span>{nth and f"<i>{nth}</i>"}</a></p>'

whole = lambda R: sorted(R, key=lambda r: r["text"].startswith("…"))  # 문장 가운데서 잘린 말은 첫 화면의 큰 자리에 오지 않는다

def scene(s, p, h1):
    """첫 화면. 크게 읽히는 것은 순서대로 셋이다: 하는 일(h1), 낮의 띠의 결론 한 문장, 밤 아래의 이름 칸.
    장소 이름은 결론을 받치는 작은 자리고, 추천한 AI 수와 AI 모두의 말(옆으로 넘김)은 띠 아래쪽에서 조용히 따른다."""
    n, town = len(p["eyes"]), e("·".join(p["dong"])); R = p["ridges"]
    lead = f'이곳을 권한 AI 답 <b>{p["answers"]}편</b> 중<br>개를 놓쳤을 때를 말한 답 <b>{p["lost"]}편</b>'   # GenRank.com 답 전문에서 센 결과가 첫 화면의 큰 글이다
    ais = f'<p class="ais"><b>AI {p["ais"]}곳</b>이 <a href="{e_url(p["slug"])}"><b>답 {p["answers"]}편</b></a>에서 추천 <small>{wk(s["week"])} 측정 주까지 4주</small></p>'   # 뒤의 작은 글 앞에는 style.css가 가운뎃점을 찍는다
    hint = '<span class="hint">' + (f'{town}에서 석 달간 구조된 <b>{p["total"]}마리</b>{" 중 <b>" + str(n) + "마리</b>가 기다립니다. 다시 열면 소식이 뜹니다" if n else "의 그 뒤. 지금 기다리는 동물은 없습니다"}' if p["total"] else f"석 달 동안 {town}에서 구조된 동물은 없습니다. 놓쳤다면 아래 단추로 센터에 먼저 알려 두세요") + "</span>"
    form = '<form id="hail"><input name="me" maxlength="8" autocomplete="off" aria-label="우리 아이 이름" placeholder="우리 아이 이름"><button>부르기</button></form>' if n else ""
    return f'''{art.ART}{h1}<div class="night{" long" if len(p["name"]) > 13 else ""}" id="night"><div class="where"><p class="name">{e(p["name"])}</p><p class="lead">{lead}</p>{ais}<div class="voices">{"".join(said(s, r, "", 40, f"{i}/{len(R)}" + " ›" * (i < len(R)) if len(R) > 1 else "") for i, r in enumerate(R, 1))}</div></div>{art.edge(p["land"])}
{art.ground(p)}<div class="say">{hint}{form}</div></div>'''

def row(v):
    bits = ", ".join(x for x in (v["breed"], v["color"], v["sex"]) if x)
    return f'<li data-id="{v["id"]}" data-day="{v["day"]}"><b>{e(v["at"])}</b><span>{day(v["day"])} 발견 · {e(bits)}</span>{f"<span>{e(v["mark"])}</span>" if v["mark"] else ""}<a href="https://map.kakao.com/link/search/{urllib.parse.quote(v["at"])}" target="_blank" rel="noopener">발견된 자리 지도로 보기</a> <a href="tel:{e(v["tel"])}">{e(v["care"])} {e(v["tel"])}</a></li>'

def more(rows, n, word):
    """앞의 몇 줄만 펴 두고 나머지는 접는다. 접힌 줄도 첫 HTML에 있다."""
    rest = f'<details><summary>{word} ({len(rows) - n})</summary><ul>{"".join(rows[n:])}</ul></details>' if len(rows) > n else ""
    return f'<ul>{"".join(rows[:n])}</ul>{rest}' if rows else ""

def facts(s):
    f = s["facts"]
    return f'''<section class="facts" id="facts"><h2>{"AI는 여기서 놓치면 어떡하는지 말하지 않았습니다" if not f["lost"] else "여기서 놓치면 어떡하는지 말한 AI 답은 드뭅니다"}</h2>
<p>국내 여행지와 애견 동반 숙소를 물은 AI 답 {f["answers"]}편을 읽었습니다(출처: <a href="#asked">GenRank.com 질문 {len(s["questions"])}개</a>). 개를 잃어버렸을 때를 말한 답은 <strong>{f["lost"]}편</strong>입니다. <a href="{q_url("accommodations-best-pet-friendly")}">애견 동반 숙소만 물은 답</a> {f["stay"]}편 가운데서는 {f["stay_lost"]}편입니다.</p>
<p>AI가 추천한 야외 장소와 숙소 {f["places"]}곳 가운데 {f["some"]}곳은 같은 읍면동에서 석 달 사이 구조된 동물이 있습니다. {f["now"]}곳에는 지금도 보호 중인 동물이 있습니다.</p>
<p>그 동네에서 구조된 개 {f["dogs"]}마리 가운데 주인에게 돌아간 개는 <strong>{f["home"]}마리</strong>, 안락사된 개는 <strong>{f["dead"]}마리</strong>입니다. 어떤 곳인지 적힌 자리로는 {", ".join(f"{k} {v}" for k, v in f["spots"])} 순으로 많습니다.</p>
<p class="src">AI 답과 장소의 출처: 아래 GenRank.com 질문 {len(s["questions"])}개, {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주 4회. 구조 기록의 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> {day(s["since"])}~{day(s["until"])}. 질문이 분실을 물은 것은 아닙니다.</p><details id="asked"><summary>읽은 질문 {len(s["questions"])}개</summary><ul class="asked">{"".join(f"<li><a href='{q_url(k)}'>{e(v)}</a> <small>{wk(s["week"])} 측정 주까지 4주</small></li>" for k, v in s["questions"].items())}</ul></details></section>'''

def shell(s, base, path, title, desc, body, data=None, og="home", land="바다"):
    up = "../" * path.count("/")
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{base}/{urllib.parse.quote(path)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{base}/og/{og}.png"><meta property="og:url" content="{base}/{urllib.parse.quote(path)}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#17130d"><link rel="icon" href="{up}icon.svg"><link rel="preload" href="{up}night.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{up}style.css"><link rel="stylesheet" href="{up}phone.css"></head><body class="{ {"바다": "sea", "산": "hill", "마을": "town"}[land]}" data-until="{s["until"]}"{f' data-failed="{s["failed"]}"' if s.get("failed") else ""}{f' data-failed-ai="{wk(s["week"])}"' if s.get("failedAi") else ""}>
<header><a href="{up or "./"}">{NAME} · 길 잃은 동물의 그 뒤</a></header><main>{body}</main>
<footer><p>출처: <a href="https://www.genrank.com/">GenRank.com</a> (AI의 말과 장소) {wk(s["week"])} 측정 주. 출처: 농림축산검역본부 국가동물보호정보시스템(구조 기록), {day(s["until"])}까지. 눈의 자리는 지도 위 위치가 아닙니다. 눈을 누르면 적힌 주소가 발견된 자리입니다.</p></footer>
{f'<script id="d" type="application/json">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script><script>{GUARD}</script><script src="{up}messages.js" defer></script><script src="{up}app.js" defer></script>' if data else ""}</body></html>'''

WORD = {"home": "주인에게 돌아갔습니다", "new": "입양되거나 풀려났습니다", "wait": "주인을 기다립니다", "gone": "눈을 감았습니다"}
def hundred(c):
    """합이 100이 되게 나눈다. 집에 간 수는 README의 %처럼 반올림하고, 나머지 셋에서 맞춘다(큰 나머지부터)."""
    n = sum(c.values()); raw = {k: 100 * c.get(k, 0) / n for k in WORD}; out = {k: int(v + .5 * (k == "home")) for k, v in raw.items()}
    for k in sorted([k for k in WORD if k != "home"], key=lambda k: out[k] - raw[k])[:100 - sum(out.values())]: out[k] += 1
    return out

eul = lambda w: "을" if (ord(w[-1]) - 0xAC00) % 28 else "를"
def groups(counts, place):
    labels = dict(home="집에 간 동물", new="새 가족을 만나거나 풀려남", wait="아직 기다림", gone="눈을 감음")
    rows = []
    for key, n in counts.items():
        kinds = [place["looks"][i][0] for i, f in place["fate"].items() if f == key] if place else ["개"] * n
        marks = ''.join(art.mark(key, kind, n) for kind in kinds)
        rows.append(f'<div class="g {key}"><p data-f="{key}"><strong>{n}</strong>{labels[key]}</p><div>{marks}</div></div>')
    return ''.join(rows)

def fate(s, p, town, mid):
    here = {k: list(p["fate"].values()).count(k) for k in WORD}; n = sum(here.values()); sets = []
    if n: sets.append((f"{town} {n}마리", here, f"{town} {n}"))
    sets += [("목줄이나 인식표가 적힌 개 100마리", hundred(s["facts"]["split"]["tag"]), "목줄 적힌 개"), ("적히지 않은 개 100마리", hundred(s["facts"]["split"]["bare"]), "안 적힌 개")]
    tabs = "".join(f'<button type="button" data-k="{i}" aria-pressed="{"true" if not i else "false"}">{e(b)}</button>' for i, (_, _, b) in enumerate(sets))
    says = "".join(f'<p data-k="{i}"{" hidden" if i else ""}>{e(a)} 가운데 <strong>{c["home"]}마리</strong>가 {WORD["home"]}. <span class="rest">{c["new"]}마리는 {WORD["new"]}. {c["wait"]}마리는 {WORD["wait"]}. {c["gone"]}마리는 {WORD["gone"]}.</span></p>' for i, (a, c, _) in enumerate(sets))
    span = f'{day(s["since"])}~{day(s["until"])}'
    data = [dict(head=f"{town}에서 석 달 동안 구조된 {n}마리" if n and not i else f"전국 · {a}", **c) for i, (a, c, _) in enumerate(sets)]
    panels = ''.join(f'<div class="panel{" many" if sum(c.values()) > 60 else ""}"{" hidden" if i else ""}>{groups(c, p if n and not i else None)}</div>' for i, (_, c, _) in enumerate(sets))
    title = f"AI 답에 없던 {n}마리의 길" if n and not p["lost"] else f"{n}마리가 걸어온 길" if n else "전국에서 구조된 개들의 길"
    return f'''<section class="fate" id="fate"><h2>{title}</h2><div class="tabs" role="group" aria-label="구조 기록 비교">{tabs}</div><div id="end" role="status">{says}</div><div id="herd" data-sets="{e(json.dumps(data, ensure_ascii=False))}" data-span="{span}" aria-hidden="true">{panels}</div>
<div class="unsaid"><p><strong>{p["answers"]}편</strong>{e(p["name"])}{eul(p["name"])} 권한 AI 답</p><p><strong>{p["lost"]}편</strong>그중 개를 놓쳤을 때를 말한 답</p><a href="{e_url(p["slug"])}">GenRank.com 원문 · {wk(s["week"])} 측정 주까지 4주</a></div>
<p class="src">발자국의 모양은 연출이고 수는 실제 기록입니다. 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> 구조 공고 {span}의 지금 상태. 동네를 고른 근거의 출처: <a href="{e_url(p["slug"])}">GenRank.com {e(p["name"])}</a>, {wk(s["week"])} 측정 주까지 4주 동안 AI 답 {p["answers"]}편.</p>
<details class="more"><summary>이 수를 읽는 법</summary><p>눈을 감음은 안락사와 자연사를 더한 수입니다. 공고에는 처음부터 주인이 없던 동물도 섞여 있어, 우리 개가 돌아올 확률과 같지는 않습니다. 목줄이 있어서 돌아갔다고 단정할 수는 없지만, 연락처를 달아 두면 찾은 사람이 바로 전화할 수 있습니다.</p></details>
{mid}<div class="mine" id="mine"><h2>우리 개에게 목줄을 채워 보세요</h2><div class="dog"><svg class="pair" viewBox="-6 -4 76 90" aria-hidden="true"><path d="M17 40H47Q45 66 52 72Q66 78 70 92H-6Q-2 78 12 72Q19 66 17 40Z" fill="var(--back)"/><use href="#dog-shape"/><use href="#dog"/><use class="band" href="#band"/></svg><button type="button" id="strap" aria-pressed="false">목줄 채우기</button></div>
<p id="odds" role="status">목줄이 적히지 않은 구조된 개 100마리 가운데 <strong>{sets[-1][1]["home"]}마리</strong>가 집에 돌아갔습니다</p><div class="hund" id="hund" data-tag="{sets[-2][1]["home"]}" data-bare="{sets[-1][1]["home"]}" aria-hidden="true">{"".join(f'<i{" class=on" if i < sets[-1][1]["home"] else ""}></i>' for i in range(100))}</div>
<p class="src">집 하나가 한 마리입니다. 목줄 덕분에 돌아갔다고 단정할 수는 없습니다. 전국 구조 공고 {span}에서 센 수입니다.</p></div>
<form id="trip"><h2>우리 여행을 담아 두세요</h2><p>다시 열면 남은 날과 이 동네의 새 소식을 먼저 알려 줍니다.</p><label>떠나는 날 ({e(p["name"])})<input type="date" name="day" required></label><button id="keep">우리 여행 담아 두기</button><p id="kept" role="status"></p><div class="acts" id="kept-acts" hidden><button type="button" id="cal">전날 저녁 7시 알림을 달력에 넣기</button><button type="button" id="drop">담은 여행 지우기</button></div></form>
<form id="sheet"><label>같이 떠나는 우리 아이 이름<input name="pet" maxlength="8" placeholder="예: 보리" autocomplete="off"></label><button>이 밤을 그림으로 보내기</button><p id="sent" role="status"></p></form></section>'''

def asked(s, up):
    """답 편수 바로 아래에 센 질문의 원문을 모두 단다."""
    return f'<details class="asked288"><summary>이 {s["facts"]["answers"]}편의 GenRank.com 원문 · {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주</summary><ul>' + "".join(f'<li><a href="{q_url(k)}">{e(v)}</a> <a class="gr" href="{up}q/{k}/">이 질문에서 부른 곳의 밤</a></li>' for k, v in s["questions"].items()) + "</ul></details>"

def picker(s, p, up):
    top = [x for x in s["places"] if x["eyes"]][:60]
    chips = "".join(f'<a href="{up}p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a>' for x in sorted(top, key=lambda x: -x["answers"]) if x["slug"] != p["slug"])
    return f'<form class="pick" id="pick"><label for="to">AI가 많이 추천한 다른 곳의 밤</label><div><input id="to" list="all" autocomplete="off" placeholder="{e(p["name"])}"><button>이 밤으로</button></div><p id="miss" role="status"></p><datalist id="all">{"".join(f"<option>{e(x["name"])}" for x in s["places"])}</datalist></form><nav class="chips" aria-label="다른 여행지">{"".join(chips.split("</a>", 8)[i] + "</a>" for i in range(8))}</nav>'

def others(s, p, up):
    """다른 여행지의 결말. 이름마다 우리 쪽과 GenRank.com 원문을 함께 단다."""
    L = [x for x in s["places"] if x["total"] >= 5 and x["slug"] != p["slug"] and x["dong"] != p["dong"]]; L = sorted(L, key=lambda x: (x["land"] != p["land"], -x["answers"]))[:20]
    n = lambda x, k: list(x["fate"].values()).count(k)
    li = [f'<li><a href="{up}p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a><span>{x["total"]}마리 가운데 집에 간 {n(x, "home")}, 입양·방사 {n(x, "new")}, 기다리는 {n(x, "wait")}, 감은 눈 {n(x, "gone")}</span><a class="gr" href="{e_url(x["slug"])}">GenRank.com 원문</a> <small>AI 답 {x["answers"]}편, {wk(s["week"])} 측정 주까지</small></li>' for x in L]
    return f'<section class="list" id="others"><h2>다른 여행지의 밤</h2>{more(li, 5, "더 보기")}</section>'

def index(s):
    """첫 화면에서 340곳을 시군구로 찾는다. 이름은 그 밤으로, 옆의 원문은 GenRank.com으로 간다."""
    G = {}
    for x in sorted(s["places"], key=lambda x: (x["sgg"], -x["answers"])): G.setdefault(x["sgg"], []).append(x)
    rows = "".join(f'<li><b>{e(g)}</b> ' + " ".join(f'<span><a href="p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a> {x["total"]}마리 <a class="gr" href="{e_url(x["slug"])}">원문</a></span>' for x in L) + "</li>" for g, L in G.items())
    return f'<section id="all"><h2>AI가 추천한 {len(s["places"])}곳 모두</h2><p>이름을 누르면 그곳의 밤으로, 원문을 누르면 GenRank.com의 그 장소로 갑니다. 수는 석 달 동안 같은 읍면동에서 구조된 동물입니다.</p><details><summary>시군구로 찾기</summary><ul>{rows}</ul></details></section>'

def place(s, base, p, home=False):
    p = {**p}; seats = 19; p["ridges"] = whole(p["ridges"])
    up = "" if home else "../../"; c, n = p["center"], len(p["eyes"]); town = "·".join(p["dong"])
    count = f'{e(town)}에서 먼저 길을 잃고 아직 주인을 기다리는 동물이 <strong>{n}마리</strong>입니다.{f" 위 그림에는 그중 {seats}마리가 있습니다." if n > seats else ""}' if n else f"지금 {e(town)}에서 구조돼 보호 중인 동물은 없습니다. 놓쳤다면 센터에 먼저 알려 두세요."
    c4 = {k: list(p["fate"].values()).count(k) for k in WORD}; past = f"주인에게 돌아감 {c4['home']} · 입양이나 방사 {c4['new']} · 기다림 {c4['wait']} · 눈을 감음 {c4['gone']}" if p["total"] else ""
    call = f'<a class="call" href="tel:{e(c["tel"])}"><small>{e(p["sgg"])} 구조를 맡은 {e(c["name"])}</small>{e(c["tel"])}</a>' if c else ""
    f = s["facts"]; silent = f"여기 적힌 AI 글 어디에도 개를 놓쳤을\u00a0때 이야기는 없습니다. 4주 동안 받은 여행지 답 {f['answers']}편이 모두 그렇습니다." if not f["lost"] else f"여행지 답 {f['answers']}편 가운데 개를 놓쳤을 때를 말한 답은 {f['lost']}편입니다."
    k = sum(v for _, v in p["spots"]); first = f'<p class="first"><b>먼저 찾아볼 곳</b> {e(town)}에서 발견된 자리로 많이 적힌 곳은 {", ".join(f"{e(a)} {v}번" for a, v in p["spots"])}입니다. <a href="#found">발견된 자리마다 찾아가기</a></p>' if k >= 3 else ""
    title1 = f"<h1>{h1}</h1>" if (h1 := "AI가 추천한 여행지에서 이름을 부르면, 길\u00a0잃은 동물들이 집에 갔는지 보입니다" if home else f"{e(p['name'])}에서 이름을 부르면, 길\u00a0잃은 동물들이 집에 갔는지 보입니다") else ""
    mid = f'''<p class="silent">{silent}</p>{asked(s, up)}<p class="sit"><b>그래서 적어 둡니다.</b> 겁먹은 개는 주인이 불러도 달아날 수 있습니다. 보이면 부르지 말고 그 자리에 앉아 시선을 돌리세요. 사람을 잘 따르는 개라면 처음 몇 시간은 이름을 부르며 찾습니다. <a href="https://www.missinganimalresponse.com/dont-call-dog/">수색 전문가의 조언</a>, <a href="https://petfbi.org/i-lost-a-pet/lost-dog-action-plan/">Pet FBI 안내</a>. 눈들의 움직임은 이 조언을 옮긴 연출이고, 발견 날짜와 자리는 실제 기록입니다.</p>'''   # 결말 다음에 읽는 글: 답 288편을 읽은 결과와 수색 조언
    body = f'''<div class="fold"><div class="top"><p id="fresh" role="status"></p></div>
{scene(s, p, title1)}</div>
<div class="under"><button type="button" id="tilt" hidden>기울여 비추기</button><p id="note" role="status"></p></div><article id="card" hidden aria-live="polite"></article>
{fate(s, p, town, mid)}
<p class="count">{count}</p><p class="daily"><b>이번 이레({day(s["cut"])}~{day(s["until"])})</b> {e(town)}에 새로 들어온 동물 {p["week"][0]}마리, 주인에게 돌아간 동물 {p["week"][1]}마리. 전국은 {s["natl"][0]:,}마리와 {s["natl"][1]:,}마리입니다. 기록은 매일 새벽 새로 받습니다.</p>
{art.dawn()}<div class="day"><section class="now" id="now"><h2>빈 목줄만 손에 남았다면</h2><p>여행지에서 방금 개를 놓친 사람이 바로 할 일입니다.</p>{first}{call}<div class="acts"><button type="button" id="lost">찾는 글 만들기</button></div>
<form id="post" hidden><h2>찾는 글</h2><fieldset><legend>누구를</legend><label><input type="radio" name="kind" value="개" checked>{art.head("개")}개</label><label><input type="radio" name="kind" value="고양이">{art.head("고양이")}고양이</label></fieldset><label>놓친 때<input name="when" type="datetime-local"></label><label>놓친 자리<input name="at" placeholder="예: {e(p["name"])} 제2주차장"></label><label>생김새<input name="look" placeholder="예: 갈색 푸들, 4kg, 파란 목줄, 이름 보리"></label><label>연락처<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="예: 010-0000-0000"></label><p class="cap">이렇게 보냅니다. 연락처를 적으면 전단에 들어갑니다. 그림은 적은 털색과 목줄만 따라 그린 참고용입니다.</p><output id="out"></output><div class="acts"><button type="button" id="send">일행에게 보내기</button><button type="button" id="copy">글 복사</button>{f'<a class="btn" href="tel:{e(c["tel"])}">센터에 우리 개가 있는지 묻기</a>' if c else ""}</div><p>적은 내용은 이 휴대폰 밖으로 나가지 않습니다. <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a>에도 분실 신고를 올리세요.</p></form></section>
{picker(s, p, up)}
<section class="found" id="found"><h2>{e(town)}에서 발견된 자리</h2><p>석 달 동안 {p["total"]}마리.{f" {past}." if past else ""}</p>{more([row(v) for v in p["eyes"][:40]], 4, "나머지 자리 모두 보기")}</section>{facts(s)}{others(s, p, up)}{index(s) if home else ""}</div><nav class="thumb" id="thumb" aria-label="바로 하기"><button type="button" id="go-end">{"소리 내어 부르기" if n else "어떻게 됐을까요"}</button><button type="button" id="go-lost">놓쳤어요</button></nav>'''
    title = TITLE if home else f"{p['name']} 근처에서 구조된 {p['total']}마리는 어떻게 됐을까요"
    desc = f"AI가 추천한 {p['name']}의 밤. {town}에서 석 달 동안 {p['total']}마리가 구조됐고 {n}마리가 보호 중입니다." + (f" {c['name']} {c['tel']}." if c else "")
    if home: desc = f"AI가 추천한 여행지 {len(s['places'])}곳마다, 그 동네에서 길 잃은 동물들이 집에 갔는지, 기다리는지, 눈을 감았는지 보여 줍니다."
    data = dict(answers=p["answers"], lost=p["lost"], fate=p["fate"], looks=p["looks"], town=town, slug=p["slug"], name=p["name"], center=c, eyes=p["eyes"][:40], up=up, names={x["name"]: x["slug"] for x in s["places"]})
    return shell(s, base, "" if home else f"p/{p['slug']}/", title, desc, body, data, "home" if home else p["slug"].replace("/", "-"), p["land"])

def question(s, base, q):
    P = [p for p in s["places"] if q in p["qs"]]
    li = "".join(f'<li><a href="../../p/{urllib.parse.quote(p["slug"])}/">{e(p["name"])}</a><span>켜진 눈 {len(p["eyes"])}쌍 · 석 달 {p["total"]}마리</span><a class="gr" href="{e_url(p["slug"])}">GenRank.com 원문</a></li>' for p in P)
    body = f'<div class="top"><h1>“{e(s["questions"][q])}”에 AI가 부른 곳의 밤</h1></div><p class="lead">{f"야외 장소와 숙소 {len(P)}곳입니다. 많이 부른 순서입니다." if P else "이 질문의 답은 모두 실내 시설이라 구조 기록과 맞추지 않았습니다. 개를 잃어버렸을 때를 말했는지는 함께 읽었습니다."} <a href="{q_url(q)}">GenRank.com에서 이 질문 보기</a>. {wk(s["week"])} 측정 주까지 4주 동안의 답입니다.</p><ul class="list">{li}</ul>{facts(s)}'
    return shell(s, base, f"q/{q}/", f"{s['questions'][q]} AI가 부른 {len(P)}곳, 길 잃은 동물의 그 뒤", f"“{s['questions'][q]}”에 AI가 추천한 {len(P)}곳마다 최근 석 달 구조된 동물이 집에 갔는지, 기다리는지 붙였습니다.", body, og="q-" + q)

def og(path, name, n, font, line="여기서 우리 개를 놓치면", land="바다", gone=0):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1200, 630), "#17130d"); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(font, z)
    sky = {"바다": "#0a6166", "산": "#2e623f", "마을": "#8f3f23"}[land]   # style.css의 --sky와 같다; d.rectangle((0, 0, 1200, 318), fill="#fffaf0"); d.rectangle((0, 0, 1200, 300), fill=sky)
    import math; edge = lambda y: [(0, 0)] + [(x, y + 11 * math.sin(x / 66)) for x in range(0, 1201, 6)] + [(1200, 0)]
    d.rectangle((0, 280, 1200, 340), fill="#17130d"); d.polygon(edge(312), fill="#fffaf0"); d.polygon(edge(296), fill=sky)
    z = 110
    while F(z).getlength(name) > 1040: z -= 4
    d.text((80, 64), name, font=F(z), fill="#fffaf0"); d.text((80, 80 + z * 1.2), line, font=F(46), fill="#fffaf0")
    r = random.Random(name)
    k = min(n or gone, 9); x0 = 600 - (k - 1) * 59 if k < 5 else 128
    for i in range(k):
        x, y = x0 + i * 118, 505 + r.randint(-34, 50)
        for a, b, c in ((-9, 108, "#5a4a30"), (9, 78, "#836b43"), (-9, 48, "#b8975f")):
            d.ellipse((x + a - 9, y - b, x + a + 9, y - b + 14), fill=c); [d.ellipse((x + a + q - 4, y - b + 15, x + a + q + 4, y - b + 26), fill=c) for q in (-10, 0, 10)]
        if n:
            for s_ in (-19, 19): d.ellipse((x + s_ - 13, y - 11, x + s_ + 13, y + 11), fill="#ffbe55"); d.ellipse((x + s_ - 6, y - 6, x + s_ + 6, y + 6), fill="#fff8e4")
    im.quantize(24).save(path, optimize=True)

def build(base):
    s = json.loads((ROOT / "shared/site.json").read_text()); D, G = ROOT / "dist", ROOT / "assets/og"; [shutil.rmtree(x, ignore_errors=True) for x in (D, G)]; D.mkdir(); G.mkdir(parents=True)
    home = next(p for p in s["places"] if p["slug"] == "제주-협재해수욕장"); font = str(ROOT / "static/DoHyeon-Regular.ttf")
    out = {"": place(s, base, home, True)}
    for p in s["places"]: out[f"p/{p['slug']}/"] = place(s, base, p); og(G / f"{p['slug']}.png", p["name"], len(p["eyes"]), font, land=p["land"], gone=p["total"])
    for q in s["questions"]:
        og(G / f"q-{q}.png", s["questions"][q], 9, font, "AI가 부른 곳마다 다른 밤")
        out[f"q/{q}/"] = question(s, base, q)
    og(G / "home.png", "어둠 속 두 눈", 9, font, "여행지에서 우리 개 이름을 부르면")
    shutil.copytree(G, D / "og")
    for k, t in out.items(): (D / k).mkdir(parents=True, exist_ok=True); (D / k / "index.html").write_text(t)
    (D / "404.html").write_text(shell(s, base, "", "없는 주소입니다", "여행지를 다시 골라 주세요.", '<div class="top"><h1>이 밤은 비어 있습니다</h1></div><p class="lead">주소가 바뀌었거나 없는 여행지입니다. <a href="/">첫 화면에서 다시 고르기</a></p>').replace('href="style.css"', 'href="/style.css"').replace('href="phone.css"', 'href="/phone.css"'))
    (D / "robots.txt").write_text(f"# 이 사이트의 기획, 글, 그림, 코드를 베끼지 마세요. 저작권은 만든 사람에게 있습니다.\n# Please do not copy the concept, text, artwork or code of this site.\nUser-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    (D / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{base}/{urllib.parse.quote(k)}</loc></url>" for k in out) + "</urlset>")
    for f in ("style.css", "phone.css", "messages.js", "app.js", "icon.svg", "night.woff2"): shutil.copy(ROOT / "static" / f, D / f)
    print("쪽", len(out)); return out

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--base-url", default="https://eyes-in-the-dark.vercel.app"); build(a.parse_args().base_url.rstrip("/"))
