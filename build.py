# -*- coding: utf-8 -*-
"""shared/site.json으로 정적 사이트 dist/를 만든다.  python3 build.py [--base-url 주소]"""
import argparse, json, random, shutil, urllib.parse, re
import pages
from html import escape as e
from pathlib import Path
import art
from prepare import core
ROOT = Path(__file__).resolve().parent
NAME = "어둠 속 두 눈"
TITLE = NAME + ": 여행지에서 우리 개 이름을 부르면"
GR = "https://www.genrank.com/ko-kr/"
W = 390
SEATS = 19   # 그림에 앉는 가장 많은 수(art.py의 seats)
day = lambda s: f"{int(s[4:6])}월 {int(s[6:8])}일"
wk = lambda s: f"{int(s[5:7])}월 {int(s[8:])}일"
q_url = lambda s: GR + "q/" + s
e_url = lambda s: GR + "e/" + urllib.parse.quote(s)
josa = lambda w, a, b: w + (a if "가" <= w[-1] <= "힣" and (ord(w[-1]) - 0xAC00) % 28 else b)

# 화면 파일이 늦거나 끊기면 이 짧은 스크립트가 알린다. 바깥 파일보다 먼저 있어야 해서 HTML 안에 둔다.
GUARD = """function tellTop(s,again){if(!document.querySelector("main"))return addEventListener("DOMContentLoaded",()=>tellTop(s,again));let p=document.getElementById("stale");if(!p){p=document.createElement("p");p.id="stale";p.setAttribute("role","status");document.querySelector("main").prepend(p)}p.textContent=s+" ";if(again){const a=document.createElement("a");a.href="";a.textContent="다시 받기";p.append(a)}const fit=()=>document.documentElement.style.setProperty("--told",p.offsetHeight+8+"px");fit();addEventListener("resize",fit)}
addEventListener("error",ev=>{if(ev.target===window){if(!window.READY)tellTop("화면을 움직이는 파일이 깨져서 왔습니다. 전화와 아래 목록은 그대로 쓸 수 있습니다.",true);return}if(ev.target&&(ev.target.tagName==="SCRIPT"||ev.target.rel==="stylesheet")){if(ev.target.tagName==="SCRIPT"){document.querySelectorAll("button").forEach(b=>b.disabled=true);document.querySelectorAll(".plan,.todo a[href='#post']").forEach(a=>a.remove())}tellTop("화면을 "+(ev.target.tagName==="SCRIPT"?"움직이는":"꾸미는")+" 파일을 받지 못했습니다."+(window.READY===1?"":" 전화와 아래 목록은 그대로 쓸 수 있습니다."),true)}},true);
setTimeout(()=>{if(window.READY)return;document.querySelectorAll("button").forEach(b=>b.disabled=true);if(!document.getElementById("stale"))tellTop("4초가 넘었습니다. 연결이 느린 것 같습니다. 전화와 아래 목록은 지금도 쓸 수 있습니다.",true)},4000)"""

def near(text, n, key):
    """n자로 줄였을 때 그 장소가 안 보이면 장소가 든 토막의 처음부터, 그래도 안 보이면 그 낱말부터 줄인다."""
    fit = lambda t: brief(t, n) if len(t) > n else t
    i = text.find(key); s = fit(text)
    if i < 0 or key in s: return s
    word = text.rfind(" ", 0, i) + 1; k = max([m.end() for m in re.finditer(r"[.,:→&]\s|\s및\s", text[:i])] or [word])
    s = fit("… " + text[k:]); return s if key in s else fit("… " + text[word:])

def brief(text, n):
    """능선에는 세 줄까지만 싣는다. 쉼표나 문장 끝에서 끊기면 거기까지, 아니면 낱말에서 끊고 줄임표를 단다. 전문은 아래 목록에 있다."""
    ends = [m.end() for m in re.finditer(r"[.,](?= )", text[:n + 1]) if m.end() > n * .55]
    cut = text[:ends[-1]] if ends else text[:n].rsplit(" ", 1)[0]
    if cut.count("(") > cut.count(")"): cut = cut[:cut.rindex("(")]; cut = cut.rsplit(",", 1)[0] if "," in cut else cut  # 괄호가 열린 채 끝나지 않는다
    return cut if cut.endswith(".") else cut.rstrip(" ,.…") + "…"

def said(s, r, up, short=0, nth="", key=""):
    """AI 한 곳의 말과 바로 옆 GenRank.com 원문. short면 첫 화면에 맞게 줄이고 전문은 화면 낭독기와 검색이 읽는다."""
    text = near(r["text"], short, key) if short else r["text"]
    full = f'<span class="rest">{e(r["ai"])}: {e(r["text"])}</span>'
    return f'<p class="cite">{full}<q aria-hidden="true">{e(text)}</q><a href="{q_url(r["q"])}" aria-label="{e(r["ai"])}의 답, GenRank.com 원문, {wk(r["week"])} 측정 주"><b>{e(r["ai"])}{" · 이름만 추천" if r.get("bare") else ""}</b> <span>GenRank.com 원문 · {wk(r["week"])}</span>{nth and f"<i>{nth}</i>"}</a></p>'

whole = lambda R: sorted(R, key=lambda r: r["text"].startswith("…"))  # 문장 가운데서 잘린 말은 첫 화면의 큰 자리에 오지 않는다

def ahead(p):
    """이름 칸 위의 두 단추: 한 마리 지켜보기(한 번 누르면 다시 열 때 그 아이 소식부터 뜬다)와 데리러 가기."""
    if not p["eyes"]: return ""
    dog = '<button type="button" id="go-dog">데리러 가기</button>' if any(v["kind"] == "개" for v in p["eyes"]) else ""
    return f'<div class="ahead"><button type="button" id="pal">한 마리 지켜보기</button>{dog}<span>다시 열면 지켜보던 아이가 집에 갔는지부터 뜹니다.</span></div>'

def slip(p):
    """목줄을 쥔 동안과 놓친 뒤의 화면. 흐르는 글은 이곳을 권한 AI의 말 원문이다(app.js가 아래 .told의 인용에서 읽는다)."""
    return '''<div id="slip" hidden><p id="pulled" aria-hidden="true"></p><svg id="rope" viewBox="0 0 390 300" aria-hidden="true"><path/><circle cx="195" cy="274" r="22"/><g><svg class="pair" x="-62" y="-71" width="124" height="142" viewBox="0 0 100 114"><use href="#collar" style="--collar:#e3b62f"/><use href="#dog-face"/></svg></g></svg><div id="leash" role="status"></div></div>'''

def scene(s, p, h1):
    """첫 화면. 크게 읽히는 것은 순서대로 셋이다: 하는 일(h1), 낮의 띠의 결론 한 문장, 밤 아래의 이름 칸.
    장소 이름은 결론을 받치는 작은 자리고, 추천한 AI 수는 띠 아래쪽에서 조용히 따른다. AI 모두의 말은 장면 아래의 told()가 잇는다."""
    n, town = len(p["eyes"]), e("·".join(p["dong"]))
    lead = f'이곳을 권한 AI 답 <b>{p["answers"]}편</b> 중<br>개를 놓쳤을 때를 말한 답 <b>{p["lost"]}편</b>'   # GenRank.com 답 전문에서 센 결과가 첫 화면의 큰 글이다
    ais = f'<p class="ais"><b>AI {p["ais"]}곳</b>이 <a href="{e_url(p["slug"])}"><b>답 {p["answers"]}편</b></a>에서 추천 <small>{wk(s["week"])} 측정 주까지 4주</small></p>'   # 뒤의 작은 글 앞에는 style.css가 가운뎃점을 찍는다
    hint = '<span class="hint">' + (f'{town}에서 석 달간 구조된 <b>{p["total"]}마리</b>{(("가 기다립니다." if n == 1 else "가 모두 기다립니다.") if n == p["total"] else f" 중 <b>{n}마리</b>가 기다립니다.") + (f" 그림은 그중 {SEATS}마리입니다" if n > SEATS else "") if n else "의 그 뒤. 지금 기다리는 동물은 없습니다"}' if p["total"] else f"석 달 동안 {town}에서 구조된 동물은 없습니다. 놓쳤다면 아래 단추로 센터에 먼저 알려 두세요") + "</span>"
    form = '<form id="hail" method="dialog" onsubmit="return false"><input name="me" maxlength="8" autocomplete="off" aria-label="우리 아이 이름" placeholder="우리 아이 이름"><button>부르기</button></form>' if n else ""
    return f'''{art.ART}{h1}<div class="night{" long" if len(p["name"]) > 13 else ""}" id="night"><div class="where"><p class="name">{e(p["name"])}</p><p class="lead">{lead}</p>{ais}</div>{art.edge(p["land"])}
{art.ground(p)}<div class="say">{ahead(p)}{hint}{form}</div></div>'''

def told(s, p):
    """장면 바로 아래: 이곳을 권한 AI 모두의 말과 원문. 옆으로 넘긴다."""
    R = p["ridges"]
    return f'''<section class="told"><h2>AI는 이렇게 권했습니다</h2><div class="voices">{"".join(said(s, r, "", 40, f"{i}/{len(R)}" + " ›" * (i < len(R)) if len(R) > 1 else "", core(p["name"])) for i, r in enumerate(R, 1))}</div><p class="src">질문이 분실을 물은 것은 아닙니다.</p><button type="button" id="grip"><b>꾹 눌러 목줄 잡기</b> <small>AI의 말이 흐르는 동안 폰이 당깁니다. 몇 초 버티나요?</small></button></section>'''

def row(v):
    bits = ", ".join(x for x in (v["breed"], v["color"], v["sex"]) if x)
    return f'<li data-id="{v["id"]}" data-day="{v["day"]}"><b>{e(v["at"])}</b><span>{day(v["day"])} 발견 · {e(bits)}</span>{f"<span>{e(v["mark"])}</span>" if v["mark"] else ""}<a href="https://map.kakao.com/link/search/{urllib.parse.quote(v["at"])}" target="_blank" rel="noopener">발견된 자리 지도로 보기</a> <a href="tel:{e(v["tel"])}">{e(v["care"])} {e(v["tel"])}</a></li>'

def more(rows, n, word):
    """앞의 몇 줄만 펴 두고 나머지는 접는다. 접힌 줄도 첫 HTML에 있다."""
    rest = f'<details><summary>{word} ({len(rows) - n})</summary><ul>{"".join(rows[n:])}</ul></details>' if len(rows) > n else ""
    return f'<ul>{"".join(rows[:n])}</ul>{rest}' if rows else ""

def facts(s):
    f = s["facts"]; inn = [p for p in s["places"] if p["stay"] and "accommodations-best-pet-friendly" in p["qs"]]   # 애견 동반 숙소를 물은 답이 권한 숙소
    near = 100 * f["home"] / f["dogs"]; C = f["split"].values(); land = 100 * sum(c["home"] for c in C) / sum(sum(c.values()) for c in C)   # 추천한 곳의 동네와 전국에서 개가 주인에게 돌아간 비율
    half = f"로, 전국 {land:.1f}%의 절반입니다" if .45 < near / land < .55 else f"이고, 전국은 {land:.1f}%입니다"
    return f'''<section class="facts" id="facts"><h2>{"AI는 여기서 놓치면 어떡하는지 말하지 않았습니다" if not f["lost"] else "여기서 놓치면 어떡하는지 말한 AI 답은 드뭅니다"}</h2>
<p>여행지와 애견 동반 숙소를 물은 AI 답 {f["answers"]}편을 읽었습니다(출처: <a href="#asked">GenRank.com 질문 {len(s["questions"])}개</a>). 개를 잃어버렸을 때를 말한 답은 <strong>{f["lost"]}편</strong>입니다. <a href="{q_url("accommodations-best-pet-friendly")}">애견 동반 숙소만 물은 답</a> {f["stay"]}편 가운데서는 {f["stay_lost"]}편입니다. 그 답이 권한 숙소 {len(inn)}곳 가운데 {sum(p["total"] > 0 for p in inn)}곳은 같은 읍면동에 구조 기록이 있습니다.</p>
<p>AI가 추천한 야외 장소와 숙소 {f["places"]}곳 가운데 {f["some"]}곳은 같은 읍면동에서 석 달 사이 구조된 동물이 있습니다. {f["now"]}곳에는 {day(s["until"]) + " 기록에서" if s.get("failed") else "지금도"} 보호 중인 동물이 있습니다.</p>
<p>그 동네에서 구조된 개 {f["dogs"]}마리 가운데 주인에게 돌아간 개는 <strong>{f["home"]}마리</strong>, 안락사된 개는 <strong>{f["dead"]}마리</strong>입니다. 어떤 곳인지 적힌 자리로는 {", ".join(f"{k} {v}" for k, v in f["spots"])} 순으로 많습니다.</p>
<p>AI가 추천한 곳의 동네에서 개가 주인에게 돌아간 비율은 <strong>{near:.1f}%</strong>{half}. 왜 낮은지는 이 기록만으로 알 수 없습니다.</p>
<p class="src">AI 답과 장소의 출처: 아래 GenRank.com 질문 {len(s["questions"])}개, {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주 4회. 구조 기록의 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> {day(s["since"])}~{day(s["until"])}. 질문이 분실을 물은 것은 아닙니다.</p><details id="asked"><summary>읽은 질문 {len(s["questions"])}개</summary><ul class="asked">{"".join(f"<li><a href='{q_url(k)}'>{e(v)}</a> <small>{wk(s["week"])} 측정 주까지 4주</small></li>" for k, v in s["questions"].items())}</ul></details></section>'''

def first_layout():
    """첫 HTML 안에도 화면 크기 규칙을 둔다: 꾸밈 파일이 늦어도 첫 배치가 폰 크기에 맞는다. phone.css 맨 앞의 세 규칙을 그대로 꺼내고 설명글만 뺀다."""
    css = re.sub(r"/\*.*?\*/", "", (ROOT / "static/phone.css").read_text(), flags=re.S)
    css = css[css.index("@media (max-width: 699px) {"):css.index("@media (max-width: 699px), (max-height: 840px)")]
    return "\n".join(l.rstrip() for l in css.split("\n") if l.strip())

def shell(s, base, path, title, desc, body, data=None, og="home", land="바다"):
    up = "../" * path.count("/")
    late = f'<p id="stale" role="status">{day(s["failed"].replace("-", ""))} 새벽 자료를 받지 못했습니다. 지금 보이는 것은 {day(s["until"])}까지의 지난 기록입니다.</p>' if s.get("failed") and not data else ""   # 스크립트가 없는 쪽(질문)에는 글로 넣는다. 나머지는 app.js가 띄운다
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{pages.head(base, path, title, desc, og)}<meta name="theme-color" content="#17130d"><link rel="icon" href="{up}icon.svg"><link rel="preload" href="{up}night.woff2" as="font" type="font/woff2" crossorigin><script>{"" if data else "READY=1;"}{GUARD}</script>{f"<style>{first_layout()}</style>" if data else ""}<link rel="stylesheet" href="{up}style.css"><link rel="stylesheet" href="{up}phone.css"></head><body class="{ {"바다": "sea", "산": "hill", "마을": "town"}[land]}" data-until="{s["until"]}"{f' data-failed="{s["failed"]}"' if s.get("failed") else ""}{f' data-failed-ai="{wk(s["week"])}"' if s.get("failedAi") else ""}>
<header><a href="{up or "./"}">{NAME}{"" if data else " · 길 잃은 동물의 그 뒤"}</a>{'<a class="plan" href="#trip">떠나는 날 담고 전날 알림 받기</a>' if data else ""}</header><main>{late}{body}</main>
<footer><p>출처: <a href="https://www.genrank.com/">GenRank.com</a> (AI의 말과 장소) {wk(s["week"])} 측정 주. 출처: 농림축산검역본부 국가동물보호정보시스템(구조 기록), {day(s["until"])}까지. 눈의 자리는 지도 위 위치가 아닙니다. 눈을 누르면 적힌 주소가 발견된 자리입니다.</p></footer>
{f'<script id="d" type="application/json">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script><script>{(ROOT / "static/messages.js").read_text()}document.querySelectorAll("button").forEach(b => b.disabled = true);   // app.js가 다 오면 켠다</script><script src="{up}app.js" defer></script>' if data else ""}</body></html>'''

WORD = {"home": "주인에게 돌아갔습니다", "new": "입양, 기증되거나 풀려났습니다", "wait": "주인을 기다립니다", "gone": "눈을 감았습니다"}
def hundred(c):
    """합이 100이 되게 나눈다. 집에 간 수는 README의 %처럼 반올림하고, 나머지 셋에서 맞춘다(큰 나머지부터)."""
    n = sum(c.values()); raw = {k: 100 * c.get(k, 0) / n for k in WORD}; out = {k: int(v + .5 * (k == "home")) for k, v in raw.items()}
    for k in sorted([k for k in WORD if k != "home"], key=lambda k: out[k] - raw[k])[:100 - sum(out.values())]: out[k] += 1
    return out

eul = lambda w: "을" if (ord(w[-1]) - 0xAC00) % 28 else "를"
def groups(counts, place):
    labels = dict(home="집에 간 동물", new="입양, 기증되거나 풀려남", wait="아직 기다림", gone="눈을 감음")
    rows = []
    for key, n in counts.items():
        kinds = [place["looks"][i][0] for i, f in place["fate"].items() if f == key] if place else ["개"] * n
        marks = ''.join(art.mark(key, kind, n) for kind in kinds)
        rows.append(f'<div class="g {key}"><p data-f="{key}"><strong>{n}</strong>{labels[key]}</p><div>{marks}</div></div>')
    return ''.join(rows)

def todo(p):
    """결과를 읽은 자리에서 바로 이어 할 일 넷"""
    c = p["center"]; first = f'<a class="btn" href="tel:{e(c["tel"])}">센터에 전화</a>' if c else '<a class="btn" href="https://www.animal.go.kr/">분실 신고</a>'
    return f'<div class="todo"><h3>이어서 바로 할 일</h3><nav aria-label="이어서 바로 할 일">{first}<a class="btn" href="#post">찾는 글</a><a class="btn" href="#nametag">QR 이름표</a><a class="btn" href="#trip">여행 알림</a></nav></div>'

def way(p):
    """센터까지 가는 길과 가까운 동물병원. 자료를 옮겨 담지 않고 카카오맵 검색을 연다"""
    m = lambda q, w: f'<a class="btn" href="https://map.kakao.com/link/search/{urllib.parse.quote(q)}" target="_blank" rel="noopener">{w}</a>'; c = p["center"]
    return f'<div class="acts" id="way">{m(c["addr"].split(" (")[0], "센터 가는 길") if c else ""}{m(p["sgg"] + " " + p["dong"][0] + " 동물병원", "가까운 동물병원")}</div>'

def nametag():
    """진짜 목줄에 달 QR 이름표. 그림과 찍은 사람의 화면은 static/tag.mjs"""
    return '''<form id="nametag" method="dialog" onsubmit="return false"><h2>진짜 목줄에 달 QR 이름표</h2><p>발견한 사람이 찍고 누르면 우리 개가 있는 곳을 담은 문자가 준비되고, 보내기를 누르면 나에게 옵니다. 부르지 말고 앉아 달라는 안내가 먼저 뜹니다.</p><label>우리 아이 이름<input name="pet" maxlength="8" placeholder="예: 보리" autocomplete="off" required></label><label>내 전화번호<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="예: 010-0000-0000" required></label><button>QR 이름표 만들기</button><p id="tagged" role="status"></p><div id="tag-out" hidden><img alt="QR 이름표 그림"><div class="acts"><a class="btn" id="tag-save" download="nametag.png">그림 저장</a><a class="btn" id="tag-see" target="_blank" rel="noopener">찍으면 뜨는 화면</a></div></div><p class="src">번호는 이름표 안에만 있고 이 사이트로 보내거나 저장하지 않습니다. 이름표를 본 사람은 누구나 번호를 알 수 있습니다. 가로 4cm보다 크게 뽑아 찍어 보고 다세요.</p></form>'''

def tag(s, base):
    """이름표를 찍은 사람의 화면. 주소의 # 뒤에 든 이름과 번호를 그 휴대폰에서만 읽는다"""
    body = art.ART + '''<div class="found-you"><svg class="pair" viewBox="-6 -4 76 90" aria-hidden="true"><use href="#dog-shape"/><use href="#dog"/><use href="#band"/></svg><h1 id="who">찾아 주셔서 고맙습니다</h1><p id="demo" role="status">연락처를 읽고 있습니다. 이 글이 그대로면 이름표에 적힌 번호로 전화하거나 <a href="javascript:location.reload()">다시 열어</a> 주세요.</p><p id="sit"><b>부르지 말고 옆에 앉아 주세요.</b> 겁먹은 동물은 이름을 불러도 달아날 수 있습니다.</p><button type="button" id="here" disabled>내 위치를 가족에게 문자로 보내기</button><p id="said" role="status"></p><a class="btn" id="sms" hidden>문자 앱 열기</a><a class="call" id="call" hidden><small>가족에게 전화하기</small><span id="num"></span></a><p class="src">위치는 단추를 누를 때만 읽어 문자 앱으로 넘기고, 이 사이트에는 남기지 않습니다. 가족이 받지 않으면 <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a>에서 가까운 보호센터를 찾을 수 있습니다.</p></div>'''
    t = shell(s, base, "tag.html", "우리 개 QR 이름표를 찍으면 뜨는 화면", "발견한 사람이 찍으면 개가 있는 곳을 가족에게 문자로 보낼 수 있습니다.", body)
    i, j = t.index("<footer>"), t.index("</footer>"); t = t[:i] + '<footer><p>어둠 속 두 눈에서 만든 이름표입니다. <a href="./">우리 개 이름표 만들기</a></p>' + t[j:]
    return t.replace('<body class="', '<body data-tag class="').replace("</body>", '<script type="module" src="tag.mjs"></script></body>')

def fate(s, p, town, mid):
    here = {k: list(p["fate"].values()).count(k) for k in WORD}; n = sum(here.values()); sets = []
    if n: sets.append((f"{town} {n}마리", here, f"{town} {n}"))
    sets += [("목줄·목걸이·하네스·인식표가 적힌 개 100마리", hundred(s["facts"]["split"]["tag"]), "목줄 적힌 개"), ("적히지 않은 개 100마리", hundred(s["facts"]["split"]["bare"]), "안 적힌 개")]
    tabs = "".join(f'<button type="button" data-k="{i}" aria-pressed="{"true" if not i else "false"}">{e(b)}</button>' for i, (_, _, b) in enumerate(sets))
    says = "".join(f'<p data-k="{i}"{" hidden" if i else ""}>{e(a)} 가운데 <strong>{c["home"]}마리</strong>가 {WORD["home"]}. <span class="rest">{c["new"]}마리는 {WORD["new"]}. {c["wait"]}마리는 {WORD["wait"]}. {c["gone"]}마리는 {WORD["gone"]}.</span></p>' for i, (a, c, _) in enumerate(sets))
    span = f'{day(s["since"])}~{day(s["until"])}'
    data = [dict(head=f"{town}에서 석 달 동안 구조된 {n}마리" if n and not i else f"전국 · {a}", **c) for i, (a, c, _) in enumerate(sets)]
    panels = ''.join(f'<div class="panel{" many" if sum(c.values()) > 60 else ""}"{" hidden" if i else ""}>{groups(c, p if n and not i else None)}</div>' for i, (_, c, _) in enumerate(sets))
    title = f"AI 답에 없던 {n}마리의 길" if n and not p["lost"] else f"{n}마리가 걸어온 길" if n else "전국에서 구조된 개들의 길"
    return f'''<section class="fate" id="fate"><h2>{title}</h2><div class="tabs" role="group" aria-label="구조 기록 비교">{tabs}</div><div id="end" role="status">{says}</div>{todo(p)}<div id="herd" data-sets="{e(json.dumps(data, ensure_ascii=False))}" data-span="{span}" aria-hidden="true">{panels}</div>
<div class="unsaid"><p><strong>{p["answers"]}편</strong>{e(p["name"])}{eul(p["name"])} 권한 AI 답</p><p><strong>{p["lost"]}편</strong>그중 개를 놓쳤을 때를 말한 답</p><a href="{e_url(p["slug"])}">GenRank.com 원문 · {wk(s["week"])} 측정 주까지 4주</a></div>
<p class="src">발자국의 모양은 연출이고 수는 실제 기록입니다. 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> 구조 공고 {span}의 지금 상태. 동네를 고른 근거의 출처: <a href="{e_url(p["slug"])}">GenRank.com {e(p["name"])}</a>, {wk(s["week"])} 측정 주까지 4주 동안 AI 답 {p["answers"]}편.</p>
<details class="more"><summary>이 수를 읽는 법</summary><p>눈을 감음은 안락사와 자연사를 더한 수입니다. 공고에는 처음부터 주인이 없던 동물도 섞여 있어, 우리 개가 돌아올 확률과 같지는 않습니다. 목줄이 있어서 돌아갔다고 단정할 수는 없지만, 연락처를 달아 두면 찾은 사람이 바로 전화할 수 있습니다.</p></details>
{mid}<div class="mine" id="mine"><h2>우리 개에게 목줄을 채워 보세요</h2><div class="dog"><svg class="pair" viewBox="-6 -4 76 90" aria-hidden="true"><path d="M17 40H47Q45 66 52 72Q66 78 70 92H-6Q-2 78 12 72Q19 66 17 40Z" fill="var(--back)"/><use href="#dog-shape"/><use href="#dog"/><use class="band" href="#band"/></svg><button type="button" id="strap" aria-pressed="false">목줄 채우기</button></div>
<p id="odds" role="status">목줄이 적히지 않은 구조된 개 100마리 가운데 <strong>{sets[-1][1]["home"]}마리</strong>가 집에 돌아갔습니다</p><div class="hund" id="hund" data-tag="{sets[-2][1]["home"]}" data-bare="{sets[-1][1]["home"]}" aria-hidden="true">{"".join(f'<i{" class=on" if i < sets[-1][1]["home"] else ""}></i>' for i in range(100))}</div>
<p class="src">집 하나가 한 마리입니다. 목걸이나 하네스만 적힌 개도 적힌 개로 셉니다. 목줄 덕분에 돌아갔다고 단정할 수는 없습니다. 전국 구조 공고 {span}에서 센 수입니다.</p></div>
{nametag()}
<form id="trip" method="dialog"><h2>우리 여행을 담아 두세요</h2><p>담으면 전날 저녁 알림을 휴대폰 달력에 넣을 수 있습니다. 다시 열면 남은 날과 이 동네의 새 소식이 먼저 뜹니다.</p><label>떠나는 날 ({e(p["name"])})<input type="date" name="day" required></label><button id="keep">우리 여행 담아 두기</button><p id="kept" role="status"></p><div class="acts" id="kept-acts" hidden><button type="button" id="cal">전날 저녁 7시 알림을 달력에 넣기<svg aria-hidden="true"><rect width="100%" height="100%"/><rect width="100%" height="100%" pathLength="100"/></svg></button><button type="button" id="drop">담은 여행 지우기</button></div></form>
<form id="sheet" method="dialog"><label>같이 떠나는 우리 아이 이름<input name="pet" maxlength="8" placeholder="예: 보리" autocomplete="off"></label><button>이 밤을 그림으로 보내기</button><p id="sent" role="status"></p></form></section>'''

def asked(s, up):
    """답 편수 바로 아래에 센 질문의 원문을 모두 단다."""
    return f'<details class="asked288"><summary>이 {s["facts"]["answers"]}편의 GenRank.com 원문 · {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주</summary><ul>' + "".join(f'<li><a href="{q_url(k)}">{e(v)}</a> <a class="gr" href="{up}q/{k}/">이 질문에서 부른 곳의 밤</a></li>' for k, v in s["questions"].items()) + "</ul></details>"

def picker(s, p, up):
    top = [x for x in s["places"] if x["eyes"]][:60]
    chips = "".join(f'<a href="{up}p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}<small>답 {x["answers"]}편 · 구조 {x["total"]}마리</small></a>' for x in sorted(top, key=lambda x: -x["answers"]) if x["slug"] != p["slug"])
    return f'<form class="pick" id="pick" method="dialog" onsubmit="return false"><label for="to">다른 여행지로 바꿔 보기</label><div><input id="to" list="all-names" autocomplete="off" placeholder="{e(p["name"])}"><button>바꾸기</button></div><p id="miss" role="status"></p></form><nav class="chips" aria-label="다른 여행지">{"".join(chips.split("</a>", 8)[i] + "</a>" for i in range(8))}</nav><p class="src">답 수의 출처: <a href="#asked">GenRank.com 질문 {len(s["questions"])}개</a>, {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주</p>'

def others(s, p, up):
    """다른 여행지의 결말. 이름마다 우리 쪽과 GenRank.com 원문을 함께 단다."""
    L = [x for x in s["places"] if x["total"] >= 5 and x["slug"] != p["slug"] and x["dong"] != p["dong"]]; L = sorted(L, key=lambda x: (x["land"] != p["land"], -x["answers"]))[:20]
    n = lambda x, k: list(x["fate"].values()).count(k)
    li = [f'<li><a href="{up}p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a><span>{x["total"]}마리 가운데 집에 간 {n(x, "home")}, 입양·기증·방사 {n(x, "new")}, 기다리는 {n(x, "wait")}, 감은 눈 {n(x, "gone")}</span><a class="gr" href="{e_url(x["slug"])}">GenRank.com 원문</a> <small>AI 답 {x["answers"]}편, {wk(s["week"])} 측정 주까지</small></li>' for x in L]
    return f'<section class="list" id="others"><h2>다른 여행지의 밤</h2>{more(li, 5, "더 보기")}</section>'

def index(s):
    """첫 화면에서 모든 곳을 시군구로 찾는다. 이름은 그 밤으로, 옆의 원문은 GenRank.com으로 간다."""
    G = {}
    for x in sorted(s["places"], key=lambda x: (x["sgg"], -x["answers"])): G.setdefault(x["sgg"], []).append(x)
    rows = "".join(f'<li><b>{e(g)}</b> ' + " ".join(f'<span><a href="p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a> {x["total"]}마리 <a class="gr" href="{e_url(x["slug"])}">원문</a></span>' for x in L) + "</li>" for g, L in G.items())
    return f'<section id="all"><h2>AI가 추천한 {len(s["places"])}곳 모두</h2><p>이름을 누르면 그곳의 밤으로, 원문을 누르면 GenRank.com의 그 장소로 갑니다. 수는 석 달 동안 같은 읍면동에서 구조된 동물입니다.</p><details><summary>시군구로 찾기</summary><ul>{rows}</ul></details></section>'

def place(s, base, p, home=False):
    p = {**p}; p["ridges"] = whole(p["ridges"])
    up = "" if home else "../../"; c, n = p["center"], len(p["eyes"]); town = "·".join(p["dong"])
    count = f'{e(town)}에서 먼저 길을 잃고 아직 주인을 기다리는 동물이 <strong>{n}마리</strong>입니다.{f" 위 그림에는 그중 {SEATS}마리가 있습니다." if n > SEATS else ""}' if n else f"지금 {e(town)}에서 구조돼 보호 중인 동물은 없습니다. 놓쳤다면 센터에 먼저 알려 두세요."
    c4 = {k: list(p["fate"].values()).count(k) for k in WORD}; past = f"주인에게 돌아감 {c4['home']} · 입양, 기증, 방사 {c4['new']} · 기다림 {c4['wait']} · 눈을 감음 {c4['gone']}" if p["total"] else ""
    call = f'<a class="call" href="tel:{e(c["tel"])}"><small>{e(p["sgg"])} 구조를 주로 맡은 {e(c["name"])}</small>{e(c["tel"])}</a>' if c else ""
    f = s["facts"]; silent = f"여기 적힌 AI 글 어디에도 개를 놓쳤을\u00a0때 이야기는 없습니다. 4주 동안 받은 여행지 답 {f['answers']}편이 모두 그렇습니다." if not f["lost"] else f"여행지 답 {f['answers']}편 가운데 개를 놓쳤을 때를 말한 답은 {f['lost']}편입니다."
    k = sum(v for _, v in p["spots"]); first = f'<p class="first"><b>먼저 찾아볼 곳</b> {e(town)}에서 발견된 자리로 많이 적힌 곳은 {", ".join(f"{e(a)} {v}번" for a, v in p["spots"])}입니다. <a href="#found">발견된 자리마다 찾아가기</a></p>' if k >= 3 else ""
    title1 = f"<h1>{h1}</h1>" if (h1 := "AI가 추천한 여행지에서 이름을 부르면, 길\u00a0잃은 동물들이 집에 갔는지 보입니다" if home else f"{e(p['name'])}에서 이름을 부르면, 길\u00a0잃은 동물들이 집에 갔는지 보입니다" if n else f"{e(p['name'])} 근처에서 구조된 동물 {p['total']}마리가 집에 갔는지 보입니다" if p["total"] else f"{e(p['name'])}에서 우리 개를 놓치면 어디에 먼저 알릴지 보입니다") else ""
    lair = f"폰을 바닥에 내려놓으면 이 폰이 {e(town)}에서 실제로 구조된 개가 됩니다. 옆을 자꾸 두드리거나, 크게 부르거나, 덥석 집으면 달아나고 천천히 들어 올리면 안깁니다." if any(v["kind"] == "개" for v in p["eyes"]) else ""   # 누르면 app.js가 그 개의 글로 바꾼다
    mid = f'''<p class="silent">{silent}</p><p class="src">유실, 실종, 잃어버(린, 렸), 목줄, 리드줄, 인식표, 보호소, 동물보호센터, 동물등록 가운데 하나라도 적힌 답을 찾은 결과입니다.</p>{asked(s, up)}<p class="sit"><b>그래서 적어 둡니다.</b> 겁먹은 개는 주인이 불러도 달아날 수 있습니다. 보이면 부르지 말고 그 자리에 앉아 시선을 돌리세요. 사람을 잘 따르는 개라면 처음 몇 시간은 이름을 부르며 찾습니다. <a href="https://www.missinganimalresponse.com/dont-call-dog/">수색 전문가의 조언</a>, <a href="https://petfbi.org/i-lost-a-pet/lost-dog-action-plan/">Pet FBI 안내</a>. 눈들의 움직임은 이 조언을 옮긴 연출이고, 발견 날짜와 자리는 실제 기록입니다.</p>'''   # 결말 다음에 읽는 글: 답 288편을 읽은 결과와 수색 조언
    body = f'''<div class="fold"><div class="top"><p id="fresh" role="status"></p></div>
{scene(s, p, title1)}</div>
<div class="under"><button type="button" id="tilt" hidden>기울여 비추기</button><p id="note" role="status"></p></div><article id="card" hidden aria-live="polite"></article>
{told(s, p)}
{picker(s, p, up)}
{fate(s, p, town, mid)}
<p class="count">{count}</p><p class="daily"><b>이번 이레({day(s["cut"])}~{day(s["until"])})</b> {e(town)}에 새로 들어온 동물 {p["week"][0]}마리, 주인에게 돌아간 동물 {p["week"][1]}마리. 전국은 {s["natl"][0]:,}마리와 {s["natl"][1]:,}마리입니다. 기록은 매일 새벽 새로 받습니다.</p>
{art.dawn()}<div class="day"><section class="now" id="now"><h2>빈 목줄만 손에 남았다면</h2><p>여행지에서 방금 개를 놓친 사람이 바로 할 일입니다.</p><label id="where">놓친 곳<select id="lost-at" autocomplete="off"><option value="{e(p["slug"])}">{e(p["name"])}</option></select></label><p id="far" role="status"></p>{first}{call}<div class="acts"><button type="button" id="lost">찾는 글 만들기</button></div>
<form id="post" method="dialog" hidden><h2>찾는 글</h2><p><b id="lost-name">{e(p["name"])}</b>에서 놓친 글입니다. <a href="#lost-at">놓친 곳 바꾸기</a></p><fieldset><legend>누구를</legend><label><input type="radio" name="kind" value="개" checked>{art.head("개")}개</label><label><input type="radio" name="kind" value="고양이">{art.head("고양이")}고양이</label></fieldset><label>놓친 때<input name="when" type="datetime-local"></label><label>놓친 자리<input name="at" autocomplete="off" placeholder="예: 제2주차장 앞"></label><p id="mixed" role="status"></p><label>생김새<input name="look" placeholder="예: 갈색 푸들, 4kg, 파란 목줄, 이름 보리"></label><label>연락처<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="예: 010-0000-0000"></label><p class="cap">이렇게 보냅니다. 연락처를 적으면 전단에 들어갑니다. 그림은 적은 털색과 목줄만 따라 그린 참고용입니다.</p><output id="out"></output><div class="acts"><button type="button" id="send">일행에게 보내기</button><button type="button" id="copy">글 복사</button>{f'<a class="btn" href="tel:{e(c["tel"])}">센터에 우리 아이가 있는지 묻기</a>' if c else ""}</div>{way(p)}<div class="acts"><button type="button" id="again">아침 9시에 다시 알림</button><button type="button" id="ask">AI 비서에게 부탁하기</button></div><p id="post-said" role="status"></p><p>AI 비서에게 부탁하기는 가는 길, 도움받을 곳, 분실 신고, 알림을 파일 하나로 정리합니다. 피클 같은 비서 앱을 골라 보내면 이어서 해 줍니다. 보내기 전에는 적은 내용이 이 휴대폰 밖으로 나가지 않습니다. <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a>에도 분실 신고를 올리세요.</p><figure class="handoff"><a href="{up}handoff.webp"><img src="{up}handoff.webp" width="1080" height="2182" loading="lazy" alt="갤럭시 폴드7에서 실제로 넘긴 네 장면. AI 비서에게 부탁하기를 누르고, 공유 창에서 피클을 고르고, 글과 lost-dog.txt가 입력창에 붙고, 피클이 할 일 다섯 가지의 순서를 세운다"></a><figcaption>그림을 누르면 크게 보입니다. 12월 31일 갤럭시 폴드7에서 피클에 넘긴 시연이고, 보내기 전에 전화나 신고는 하지 말고 순서만 말해 달라고 덧붙였습니다.</figcaption></figure></form></section>
<section class="found" id="found"><h2>{e(town)}에서 발견된 자리</h2><p>석 달 동안 {p["total"]}마리.{f" {past}." if past else ""}</p>{more([row(v) for v in p["eyes"][:40]], 4, "나머지 자리 모두 보기")}</section>{facts(s)}{others(s, p, up)}{index(s) if home else ""}</div><datalist id="all-names">{"".join(f"<option>{e(x["name"])}" for x in s["places"])}</datalist>{slip(p) if p["answers"] else ""}<div id="lair" role="dialog" aria-label="데리러 가기" hidden><p id="lair-say" role="status">{lair}</p><div id="lair-dog" aria-hidden="true"></div><label id="lair-bar">겁먹은 정도<progress id="lair-fear" max="100" value="0"></progress></label><div id="lair-acts"></div></div><nav class="thumb" id="thumb" aria-label="바로 하기"><button type="button" id="go-end">{"소리 내어 부르기" if n else "어떻게 됐을까요"}</button><a id="go-lost" href="#now">놓쳤어요</a></nav>'''
    title, desc = pages.words(p, town, n)
    if home: title, desc = TITLE, f"AI가 추천한 여행지 {len(s['places'])}곳마다, 그 동네에서 길 잃은 동물들이 집에 갔는지, 기다리는지, 눈을 감았는지 보여 줍니다."
    data = dict(answers=p["answers"], lost=p["lost"], fate=p["fate"], looks=p["looks"], town=town, slug=p["slug"], name=p["name"], sgg=p["sgg"], center=c, eyes=p["eyes"][:40], up=up, names={x["name"]: x["slug"] for x in s["places"]})
    return shell(s, base, "" if home else f"p/{p['slug']}/", title, desc, body, data, "home" if home else p["slug"].replace("/", "-"), p["land"])

def question(s, base, q):
    P = sorted((p for p in s["places"] if q in p["qs"]), key=lambda p: -p["qs"][q])
    li = "".join(f'<li><a href="../../p/{urllib.parse.quote(p["slug"])}/">{e(p["name"])}</a><span>이 질문의 답 {p["qs"][q]}편 · 석 달 동안 구조된 {p["total"]}마리 중 {len(p["eyes"])}마리가 기다림</span><a class="gr" href="{e_url(p["slug"])}">GenRank.com 원문</a></li>' for p in P)
    body = f'<div class="top"><h1>“{e(s["questions"][q])}”에 AI가 부른 곳의 밤</h1></div><p class="lead">{f"야외 장소와 숙소 {len(P)}곳입니다. 이 질문의 답에서 많이 부른 순서입니다." if P else "이 질문의 답은 모두 실내 시설이라 구조 기록과 맞추지 않았습니다. 개를 잃어버렸을 때를 말했는지는 함께 읽었습니다."} <a href="{q_url(q)}">GenRank.com에서 이 질문 보기</a>. {wk(s["week"])} 측정 주까지 4주 동안의 답입니다.</p><ul class="list">{li}</ul>{facts(s)}'
    return shell(s, base, f"q/{q}/", *pages.asked(s["questions"][q], len(P)), body, og="q-" + q)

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
    s = json.loads((ROOT / "shared/site.json").read_text()); bad = ROOT / "shared/failed.json"; bad = json.loads(bad.read_text()) if bad.exists() else {}; s["failed"] = bad.get("on") if "animals" in bad.get("what", ["animals"]) else None; D, G = ROOT / "dist", ROOT / "assets/og"; [shutil.rmtree(x, ignore_errors=True) for x in (D, G)]; D.mkdir(); G.mkdir(parents=True)
    home = next(p for p in s["places"] if p["slug"] == "제주-협재해수욕장"); font = str(ROOT / "static/DoHyeon-Regular.ttf")
    out = pages.addresses(s, home, lambda p, first=False: place(s, base, p, first), lambda q: question(s, base, q))   # 주소는 pages.py가 정한다
    for p in s["places"]: og(G / f"{p['slug']}.png", p["name"], len(p["eyes"]), font, land=p["land"], gone=p["total"])
    for q in s["questions"]:
        og(G / f"q-{q}.png", s["questions"][q], 9, font, "AI가 부른 곳마다 다른 밤")
    og(G / "home.png", "어둠 속 두 눈", 9, font, "여행지에서 우리 개 이름을 부르면")
    shutil.copytree(G, D / "og")
    pages.save(D, base, out)
    (D / "tag.html").write_text(tag(s, base))
    (D / "404.html").write_text(shell(s, base, "", "없는 주소입니다", "여행지를 다시 골라 주세요.", '<div class="top"><h1>이 밤은 비어 있습니다</h1></div><p class="lead">주소가 바뀌었거나 없는 여행지입니다. <a href="/">첫 화면에서 다시 고르기</a></p>').replace('href="style.css"', 'href="/style.css"').replace('href="phone.css"', 'href="/phone.css"').replace('href="./"', 'href="/"').replace('href="icon.svg"', 'href="/icon.svg"').replace('href="night.woff2"', 'href="/night.woff2"').replace(f'<link rel="canonical" href="{base}/">', ""))
    (D / "robots.txt").write_text(f"# 이 사이트의 기획, 글, 그림, 코드를 베끼지 마세요. 저작권은 만든 사람에게 있습니다.\n# Please do not copy the concept, text, artwork or code of this site.\nUser-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    for f in ("style.css", "phone.css", "app.js", "tag.mjs", "qr.mjs", "icon.svg", "night.woff2", "handoff.webp", "qrcode-LICENSE.txt"): shutil.copy(ROOT / "static" / f, D / f)
    print("쪽", len(out)); return out

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--base-url", default="https://eyes-in-the-dark.vercel.app"); build(a.parse_args().base_url.rstrip("/"))
