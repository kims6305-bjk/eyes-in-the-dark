# -*- coding: utf-8 -*-
"""shared/site.json으로 정적 사이트 dist/를 만든다.  python3 build.py [--base-url 주소]"""
import argparse, json, math, random, shutil, urllib.parse, re
from html import escape as e
from pathlib import Path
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

def split(text, room):
    """글자 폭을 어림해 화면 밖으로 넘치지 않게 끊는다."""
    out, cur, w = [], "", 0
    for word in text.split(" "):
        n = sum(1 if ord(c) > 0x2000 else .56 for c in word) + .3
        if w + n > room and cur: out.append(cur); cur, w = "", 0
        cur += word + " "; w += n
    return out + [cur]

INK = 'fill="none" stroke="currentColor" stroke-linecap="round"'
EYE = "M-8.6 1C-8.6 -5.4 -4 -8.4 1 -8.2C6 -8 8.8 -4.6 8.6 .4C8.4 5.4 4.6 8.4 0 8.4C-5 8.4 -8.6 5.6 -8.6 1Z"
def two(s): return f'<g transform="translate(20 23) scale(-1 1)">{s}</g><g transform="translate(44 23)">{s}</g>'
def eye_of(pupil): return two(f'<path d="{EYE}" fill="currentColor" stroke="#15241d" stroke-width="1"/>{pupil}') + '<circle cx="17.6" cy="19.4" r="1.9" fill="#fff"/><circle cx="41.6" cy="19.4" r="1.9" fill="#fff"/>'
# 그림 한 벌. 앉은 몸(-sit)과 안내판 뒤에서 내다보는 얼굴(-peek). 눈은 따로 그려 어둠 속에서 눈만 보일 수 있다. 감은 눈은 #shut, 집은 #roof
ART = f'''<svg class="art" aria-hidden="true"><defs>
<g id="dog">{eye_of('<circle r="6.7" fill="#15241d"/>')}</g><g id="cat">{eye_of('<ellipse rx="2.8" ry="7" fill="#15241d"/>')}</g>
<g id="away">{"".join(f'<g transform="translate({x} 23)"><path d="{EYE}" fill="currentColor" stroke="#15241d" stroke-width="1"/><circle cx="4.6" cy=".6" r="4.8" fill="#15241d"/></g>' for x in (20, 44))}</g>
<g id="shut" {INK} stroke-width="4.4">{two('<path d="M-8 -1Q0 6.5 8 -1"/>')}</g>
<g id="dog-sit" transform="translate(-16 -8) scale(.8)"><path d="M88 112c14-2 22-12 20-24-1-6 6-8 8-2 5 17-8 34-26 36z" fill="var(--fur)"/><path d="M60 56c22 0 32 22 34 46 1 13-2 24-9 25H35c-7-1-10-12-9-25 2-24 12-46 34-46z" fill="var(--fur)"/><path d="M60 64c12 0 17 13 16 26-1 12-8 20-16 20s-15-8-16-20c-1-13 4-26 16-26z" fill="var(--belly)"/><path d="M60 8c21 0 33 13 33 31 0 20-14 32-33 32S27 59 27 39C27 21 39 8 60 8z" fill="var(--fur)"/><path d="M60 8c5 0 8 9 8 20 0 8 14 12 14 25 0 12-10 18-22 18s-22-6-22-18c0-13 14-17 14-25 0-11 3-20 8-20z" fill="var(--belly)"/><path d="M38 12C22 8 10 20 10 40c0 13 5 22 12 22 9 0 12-13 13-25 1-9 5-16 10-20-2-3-4-4-7-5zM82 12c16-4 28 8 28 28 0 13-5 22-12 22-9 0-12-13-13-25-1-9-5-16-10-20 2-3 4-4 7-5z" fill="var(--ear)"/><path d="M52 47c0-4 16-4 16 0 0 4-5 8-8 8s-8-4-8-8z" fill="#15241d"/><path d="M60 55v3M60 58c-2 4-8 4-10 1M60 58c2 4 8 4 10 1" stroke="#15241d" stroke-width="1.800" fill="none" stroke-linecap="round"/><path d="M41 128c-7 0-9-10-1-11h11c8 1 8 11 0 11zM69 128c-7 0-9-10-1-11h11c8 1 8 11 0 11z" fill="var(--belly)" stroke="#15241d" stroke-width="2.4"/><path d="M46 122v5M74 122v5" stroke="#15241d" stroke-width="1.200" stroke-linecap="round"/></g>
<g id="cat-sit" transform="translate(-16 -9) scale(.8)"><path d="M84 118c22 6 34-8 28-26-3-9-12-9-13-2-1 6 5 8 3 13-2 6-11 5-20 1z" fill="var(--fur)"/><path d="M60 50c22 0 33 26 35 52 1 12-2 24-9 25H34c-7-1-10-13-9-25 2-26 13-52 35-52z" fill="var(--fur)"/><path d="M60 62c10 0 15 12 14 24-1 10-7 17-14 17s-13-7-14-17c-1-12 4-24 14-24z" fill="var(--belly)"/><path d="M27 40C26 24 27 10 31 5c5 1 13 8 18 14 7-2 15-2 22 0C76 13 84 6 89 5c4 5 5 19 4 35 0 17-14 27-33 27S27 57 27 40z" fill="var(--fur)"/><path d="M33 13c4 2 8 6 11 10-4 2-7 4-9 8-2-5-3-12-2-18zM87 13c-4 2-8 6-11 10 4 2 7 4 9 8 2-5 3-12 2-18z" fill="#e79aa0"/><path d="M60 42c4 0 5 5 9 8 3 3 1 11-9 11s-12-8-9-11c4-3 5-8 9-8z" fill="var(--belly)"/><path d="M57 49h6l-3 3.5z" fill="#d9727c"/><path d="M60 52.5v2.5M60 55c-1.5 2-4 2-5 .5M60 55c1.5 2 4 2 5 .5" stroke="#15241d" stroke-width="1.4" fill="none" stroke-linecap="round"/><path d="M40 51l-17-2M40 54l-16 4M80 51l17-2M80 54l16 4" stroke="#8c9993" stroke-width="1.200" stroke-linecap="round"/><path d="M42 128c-6 0-8-9-1-10h9c7 1 7 10 0 10zM70 128c-6 0-8-9-1-10h9c7 1 7 10 0 10z" fill="var(--belly)" stroke="#15241d" stroke-width="2.4"/><path d="M46 122v5M74 122v5" stroke="#15241d" stroke-width="1.200" stroke-linecap="round"/></g>
<g id="dog-peek" transform="translate(-16 -7) scale(.8)"><path d="M60 8c21 0 33 13 33 31 0 20-14 32-33 32S27 59 27 39C27 21 39 8 60 8z" fill="var(--fur)"/><path d="M60 8c5 0 8 9 8 20 0 8 14 12 14 25 0 12-10 18-22 18s-22-6-22-18c0-13 14-17 14-25 0-11 3-20 8-20z" fill="var(--belly)"/><path d="M38 12C22 8 10 20 10 40c0 13 5 22 12 22 9 0 12-13 13-25 1-9 5-16 10-20-2-3-4-4-7-5zM82 12c16-4 28 8 28 28 0 13-5 22-12 22-9 0-12-13-13-25-1-9-5-16-10-20 2-3 4-4 7-5z" fill="var(--ear)"/><path d="M52 47c0-4 16-4 16 0 0 4-5 8-8 8s-8-4-8-8z" fill="#15241d"/><path d="M60 55v5M54 62h12" stroke="#15241d" stroke-width="1.800" stroke-linecap="round"/><path d="M20 80V69c0-9 20-9 20 0v11zM80 80V69c0-9 20-9 20 0v11z" fill="var(--belly)" stroke="#15241d" stroke-width="2.4"/><path d="M27 74v6M33 74v6M87 74v6M93 74v6" stroke="#15241d" stroke-width="1.4"/></g>
<g id="cat-peek" transform="translate(-16 -9) scale(.8)"><path d="M27 40C26 24 27 10 31 5c5 1 13 8 18 14 7-2 15-2 22 0C76 13 84 6 89 5c4 5 5 19 4 35 0 17-14 27-33 27S27 57 27 40z" fill="var(--fur)"/><path d="M33 13c4 2 8 6 11 10-4 2-7 4-9 8-2-5-3-12-2-18zM87 13c-4 2-8 6-11 10 4 2 7 4 9 8 2-5 3-12 2-18z" fill="#e79aa0"/><path d="M60 42c4 0 5 5 9 8 3 3 1 11-9 11s-12-8-9-11c4-3 5-8 9-8z" fill="var(--belly)"/><path d="M57 49h6l-3 3.5z" fill="#d9727c"/><path d="M57 57h6" stroke="#15241d" stroke-width="1.600" stroke-linecap="round"/><path d="M40 51l-17-4M40 54l-17 2M80 51l17-4M80 54l17 2" stroke="#8c9993" stroke-width="1.200" stroke-linecap="round"/><path d="M22 80V68c0-9 18-9 18 0v12zM80 80V68c0-9 18-9 18 0v12z" fill="var(--belly)" stroke="#15241d" stroke-width="2.4"/><path d="M28 74v6M34 74v6M86 74v6M92 74v6" stroke="#15241d" stroke-width="1.4"/></g>
<g id="collar" transform="translate(-16 -8) scale(.8)"><path fill="var(--collar)" stroke="#15241d" stroke-width="1.6" d="M28 76c10 8 54 8 64 0l1 8c-12 8-54 8-66 0z"/><circle cx="60" cy="90" r="5.5" fill="#f2c53d" stroke="#15241d" stroke-width="1.6"/></g>
<g id="roof" stroke="#15241d" stroke-width="3" stroke-linejoin="round"><path fill="#f7a98f" d="M-30 -4H94V57H-30Z"/><path fill="#c2371f" d="M-44 0L32 -60L108 0Z"/></g></defs></svg>'''
FUR = [("흰|백색|하얀|아이보리|크림|화이트", "#f3ead6"), ("검|흑|블랙", "#39434c"), ("갈|황|노란|브라운|초코|베이지|치즈", "#c98a3c"), ("회|은색|그레이|고등어", "#93a0ab")]
STRAP = [("빨|적색|레드", "#d8432f"), ("파란|파랑|청|블루|하늘", "#3f7fd0"), ("노란|노랑|옐로", "#e3b62f"), ("초록|녹색|연두", "#4f9a55"), ("분홍|핑크", "#e08aa5"), ("검|블랙", "#20262b"), ("흰|하얀", "#efe9d8"), ("보라", "#8a63b5"), ("주황", "#e07f35")]
def strap(words):
    """목줄 바로 앞에 적힌 색. 적히지 않았으면 가죽색."""
    m = re.search(r"(\S*\s?\S*)\s?(목줄|목걸이|하네스|인식표)", words); hit = [c for pat, c in STRAP if m and re.search(pat, m[1])]
    return hit[0] if hit else "#b98a5a"
def fur(words):
    """기록에 적힌 털색으로 칠한다. 두 색이면 먼저 적힌 색이 얼굴, 다음 색이 귀다. 색이 없으면 기본색."""
    hit = sorted((m.start(), c) for pat, c in FUR if (m := re.search(pat, words)))
    return f' style="--fur:{hit[0][1]};--ear:{hit[min(1, len(hit) - 1)][1]}"' if hit else ""
def pair(kind, words="", tag="", lie=False, face=False):
    """눈 한 쌍과 그 동물. lie는 판 뒤에서 내다봄, face는 얼굴만. 목줄은 기록에 목줄이나 인식표가 적힌 동물에만 그린다."""
    k = "cat" if kind == "고양이" else "dog"; use = lambda c, i, more="": f'<use class="{c}" href="#{i}"{more}/>'
    body = use("head", k + ("-peek" if lie or face else "-sit")); strapped = use("head", "collar", f' style="--collar:{strap(tag)}"') if tag and not lie else ""
    return f'<svg class="pair" viewBox="0 0 64 48" aria-hidden="true"{fur(words)}>{body}{strapped}{"" if face else use("away", "away")}{use("open", k)}</svg>'

SKY = 250  # 장소 이름과 달이 있는 하늘의 높이
def sky(p):
    """단색 띠로 칠한 하늘과 달, 그리고 장소에 따라 바다, 먼 산, 지붕. 같은 장소는 늘 같은 하늘이다."""
    rnd = random.Random("sky" + p["slug"]); h = SKY - 74
    s = "".join(f'<rect y="{a}" width="{W}" height="{b - a + 1}" fill="{c}"/>' for a, b, c in ((0, 112, "#16243f"), (112, 134, "#1c3558"), (134, 154, "#2b5676"), (154, SKY + 80, "#e8a06f")))
    s += "".join(f'<circle cx="{rnd.uniform(300, 384):.0f}" cy="{rnd.uniform(4, 46):.0f}" r="{rnd.choice((1, 1.4, 2))}" fill="#fff6e3" opacity=".8"/>' for _ in range(5)) + '<path fill="#fff6e3" d="M352 14a17 17 0 1 0 11 24a14 14 0 0 1-11-24Z"/>'
    if p["land"] == "바다":
        isle = f'<path fill="#1c3558" d="M206 {h}Q232 {h - 6} 252 {h - 20}Q262 {h - 25} 272 {h - 18}Q298 {h - 6} 332 {h}Z"/>' if "제주" in p["sgg"] else f'<path fill="#1c3558" d="M250 {h}Q300 {h - 5} 330 {h - 14}Q360 {h - 26} 400 {h - 24}V{h}Z"/>'
        waves = "".join(f'<path d="M{rnd.uniform(0, 330):.0f} {h + 12 + i * 9}q9 -6 18 0t18 0"/>' for i in range(9))
        return s + f'{isle}<rect y="{h}" width="{W}" height="130" fill="#2a8c93"/><g fill="none" stroke="#8fd0cd" stroke-width="2.4" stroke-linecap="round">{waves}</g>'
    if p["land"] == "산":
        for base, rise, c in ((h + 6, 44, "#4a6f86"), (h + 30, 40, "#2c5566")):
            x, d = -30, f"M-30 {SKY + 90}V{base}"
            while x < W + 20: a = rnd.uniform(70, 110); d += f"L{x + a * .5:.0f} {base - rnd.uniform(.5, 1) * rise:.0f}L{x + a:.0f} {base:.0f}"; x += a
            s += f'<path fill="{c}" stroke="{c}" stroke-width="6" stroke-linejoin="round" d="{d}V{SKY + 90}Z"/>'
        return s
    for base, c, k in ((h + 14, "#4a6f86", .9), (h + 34, "#24435f", 1.1)):
        x, d, lamp = -10, "", ""
        while x < W + 10:
            a, z = rnd.uniform(44, 72) * k, rnd.uniform(22, 36) * k; d += f"M{x:.0f} {SKY + 90}V{base - z:.0f}H{x - 8:.0f}Q{x + a * .12:.0f} {base - z - 2:.0f} {x + a * .24:.0f} {base - z - 15 * k:.0f}H{x + a * .76:.0f}Q{x + a * .88:.0f} {base - z - 2:.0f} {x + a + 8:.0f} {base - z:.0f}H{x + a:.0f}V{SKY + 90}Z"
            if rnd.random() < .6: lamp += f'<path d="M{x + a * .4:.0f} {base - z + 8:.0f}h8v9h-8z"/>'
            x += a + rnd.uniform(16, 26)
        s += f'<path fill="{c}" d="{d}"/><g fill="#ffd9a0">{lamp}</g>'
    return s

def dawn():
    """밤이 끝나고 아침이 되는 자리. 집에 돌아온 개와 문 앞의 고양이."""
    ray = "".join(f'<path d="M170 126L{170 + 78 * math.cos(a):.0f} {126 - 78 * math.sin(a):.0f}L{170 + 78 * math.cos(a + .16):.0f} {126 - 78 * math.sin(a + .16):.0f}Z"/>' for a in [x * .35 + .1 for x in range(9)])
    who = lambda k, x, y, s, f, e: f'<g transform="translate({x} {y}) scale({s})" style="--fur:{f};--ear:{e};--collar:#c2371f;color:#f2c53d"><use href="#{k}-sit"/>{'<use href="#collar"/>' if k == "dog" else ""}<use href="#{k}"/></g>'
    return f'''<svg class="dawn" viewBox="0 0 390 250" aria-hidden="true"><rect width="390" height="250" fill="#16243f"/><path fill="#4a5f8a" d="M0 34Q98 10 195 34T390 34V250H0Z"/><path fill="#e8937a" d="M0 74Q98 50 195 74T390 74V250H0Z"/><path fill="#ffc0a0" d="M0 118Q98 96 195 118T390 118V250H0Z"/><g fill="#ffd9b8" opacity=".55">{ray}</g><circle cx="170" cy="126" r="38" fill="#f2c53d"/>
<path fill="#3f8a5a" d="M0 158Q110 118 220 150T390 140V250H0Z"/><g stroke="#15241d" stroke-width="2.5" stroke-linejoin="round"><path fill="#fff6e3" d="M242 122H350V210H242Z"/><path fill="#c2371f" d="M230 126L296 74L362 126Z"/><path fill="#8a6138" d="M280 160H312V210H280Z"/><path fill="#ffe08a" d="M252 142H272V164H252ZM320 142H340V164H320Z"/></g>
<path fill="#ffdccb" d="M0 210Q98 192 195 204T390 200V250H0Z"/>{who("dog", 60, 126, 1.05, "#c98a3c", "#7a4a1e")}{who("cat", 160, 142, .84, "#26302d", "#26302d")}</svg>'''

def brief(text, n):
    """능선에는 세 줄까지만 싣는다. 쉼표나 문장 끝에서 끊기면 거기까지, 아니면 낱말에서 끊고 줄임표를 단다. 전문은 아래 목록에 있다."""
    ends = [m.end() for m in re.finditer(r"[.,](?= )", text[:n + 1]) if m.end() > n * .55]
    cut = text[:ends[-1]] if ends else text[:n].rsplit(" ", 1)[0]
    if cut.count("(") > cut.count(")"): cut = cut[:cut.rindex("(")]; cut = cut.rsplit(",", 1)[0] if "," in cut else cut  # 괄호가 열린 채 끝나지 않는다
    return cut if cut.endswith(".") else cut.rstrip(" ,.…") + "…"

def land(p):
    """AI 한 곳의 말이 관광 안내판 하나다. 동물은 첫 안내판 위와 그 뒤 언덕에 모여 있어, 이름을 부르면 한눈에 돌아본다."""
    R, out, z = p["ridges"], [], 17; y = SKY + 164; amp = {"산": 16, "바다": 6, "마을": 10}[p["land"]]
    for i, r in enumerate(R):
        m = 3 if i else 2; L = split(r["text"], (W - 72) / z); L = split(brief(r["text"], int((W - 72) / z * (m - .2))), (W - 72) / z)[:m] if len(L) > m else L
        tall = 26 + z * 1.5 * len(L); ph = i * 1.9 + len(p["slug"])
        hill = "M" + " L".join(f"{x} {y - (26 if i else 212) - amp * math.sin(x / W * 5 + ph):.1f}" for x in range(-20, W + 41, 10))
        out.append(dict(ai=r["ai"], rows=[s.strip() for s in L], y=y, tall=tall, hill=hill, z=z)); y += tall + (66 if i else 142)
    return out, round(y - 22)

def scene(p, week):
    R, H = land(p); wide = lambda s, z: z * sum(.93 if ord(c) > 0x2000 else .28 if c == " " else .55 for c in s)
    def draw(lit):
        s = ""
        for i, r in enumerate(R):
            c = [("#1f5560", "#26645a", "#2f7052", "#3a7b4a", "#478543", "#558f3c"), ("#3b8791", "#43967f", "#4fa273", "#5fae67", "#70b95d", "#82c354")][lit][i % 6]
            board, line, ink, tag = [("#2c4470", "#0c1529", "#e6ebf5", "#40598a"), ("#48659c", "#0c1529", "#fff6e3", "#c2371f")][lit]; y, b = r["y"], r["y"] + r["tall"]
            s += f'<path fill="{c}" d="{r["hill"]}V{H + 9}H-20Z"/><g stroke="{line}" stroke-width="2.5"><path fill="#8a6138" d="M70 {b - 4:.0f}h14v34h-14zM306 {b - 4:.0f}h14v34h-14z"/><rect x="20" y="{y}" width="{W - 40}" height="{r["tall"]:.0f}" rx="10" fill="{board}"/><rect x="32" y="{y - 17}" width="{wide(r["ai"], 14.5) + 20:.0f}" height="28" rx="8" fill="{tag}"/></g>'
            s += f'<g fill="{ink}"><text x="42" y="{y + 2.5}" font-size="14.5">{e(r["ai"])}</text>' + "".join(f'<text x="36" y="{y + 32 + j * r["z"] * 1.5:.0f}" font-size="{r["z"]}">{e(l)}</text>' for j, l in enumerate(r["rows"])) + "</g>"
        return s
    rnd, y0, eyes = random.Random(p["slug"]), R[0]["y"], ""
    far = [(70 + 84 * i, y0 - 184) for i in range(4)] + [(28 + 56 * i, y0 - 143) for i in range(7)] + [(34 + 52 * i, y0 - 98 + 46 * j) for j in range(2) for i in range(3)]; rnd.shuffle(far)
    far = [(x + rnd.uniform(-6, 6), y + rnd.uniform(-5, 5)) for x, y in far]
    seats = [(x, y0 + 9 - 74 * 1.24, 1.24, 0) for x in (326, 220)] + [(x, y, rnd.uniform(.5, .58), y > y0 - 62 or rnd.random() < .3) for x, y in far]
    for i, ((x, y, s, lie), v) in enumerate(zip(seats, p["eyes"])):
        eyes += f'<button class="eye{" far" if i > 1 else ""}" type="button" data-i="{i}" data-k="{"cat" if v["kind"] == "고양이" else "dog"}" style="left:{x / W:.2%};top:{y / H:.2%};--s:{s:.2f}" aria-label="{day(v["day"])} {e(v["at"][:40])}에서 발견된 {e(v["kind"])}">{pair(v["kind"], v["color"], v["mark"] if v["tag"] else "", lie)}</button>'
    boards = "".join(f'<p class="cite" style="top:{(r["y"] + r["tall"]) / H:.2%}"><span class="rest">{e(r["ai"])}: {e(q["text"])}</span><a href="{q_url(q["q"])}" aria-label="{e(r["ai"])}의 답, GenRank.com 원문, {wk(q["week"])} 측정 주"><span>GenRank.com 원문 · {wk(q["week"])}</span></a></p>' for r, q in zip(R, p["ridges"]))
    size = 48 if len(p["name"]) < 6 else 35 if len(p["name"]) < 10 else 26
    town, ais = e("·".join(p["dong"])), p["ais"]
    hint = f'<span class="hint"><b>AI {ais}곳</b>이 <a href="{e_url(p["slug"])}"><b>답 {p["answers"]}편</b></a>에서 추천({week} 측정 주까지 4주). ' + (f'{town}에서 석 달간 구조된 <b>{p["total"]}마리</b>{" 중 <b>" + str(len(p["eyes"])) + "마리</b>가 기다립니다. 다시 열면 소식이 뜹니다" if p["eyes"] else "의 그 뒤를 보여 줍니다"}' if p["total"] else "석 달 동안 이 동네에서 구조된 동물은 없습니다") + '</span>' + ('<form id="hail"><input name="me" maxlength="8" autocomplete="off" aria-label="우리 아이 이름" placeholder="우리 아이 이름"><button>부르기</button></form>' if p["eyes"] else "")
    return f'''{ART}<div class="night" id="night" data-h="{H}">
<svg viewBox="0 0 {W} {H}" aria-hidden="true"><defs><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><circle id="torch" cx="-200" cy="250" r="92" fill="#fff"/></mask></defs>
{sky(p)}{draw(0)}<g mask="url(#m)"><rect width="{W}" height="{H}" fill="#fff6e3" opacity=".3"/>{draw(1)}</g><path fill="#16243f" d="M0 {H - 14}Q98 {H - 32} 195 {H - 14}T390 {H - 14}V{H + 2}H0Z"/></svg>
<div class="where"><p style="font-size:{size}px">{e(p["name"])}</p>{hint}</div>{eyes}{boards}</div>'''

def row(v):
    bits = ", ".join(x for x in (v["breed"], v["color"], v["sex"]) if x)
    return f'<li data-id="{v["id"]}" data-day="{v["day"]}"><b>{e(v["at"])}</b><span>{day(v["day"])} 발견 · {e(bits)}</span>{f"<span>{e(v["mark"])}</span>" if v["mark"] else ""}<a href="https://map.kakao.com/link/search/{urllib.parse.quote(v["at"])}" target="_blank" rel="noopener">발견된 자리 지도로 보기</a> <a href="tel:{e(v["tel"])}">{e(v["care"])} {e(v["tel"])}</a></li>'

def facts(s):
    f = s["facts"]
    return f'''<section class="facts" id="facts"><h2>{"AI는 여기서 놓치면 어떡하는지 말하지 않았습니다" if not f["lost"] else "여기서 놓치면 어떡하는지 말한 AI 답은 드뭅니다"}</h2>
<p>국내 여행지와 애견 동반 숙소를 물은 AI 답 {f["answers"]}편을 읽었습니다(출처: <a href="#asked">GenRank.com 질문 {len(s["questions"])}개</a>). 개를 잃어버렸을 때를 말한 답은 <strong>{f["lost"]}편</strong>입니다. <a href="{q_url("accommodations-best-pet-friendly")}">애견 동반 숙소만 물은 답</a> {f["stay"]}편 가운데서는 {f["stay_lost"]}편입니다.</p>
<p>AI가 추천한 야외 장소와 숙소 {f["places"]}곳 가운데 {f["some"]}곳은 같은 읍면동에서 석 달 사이 구조된 동물이 있습니다. {f["now"]}곳에는 지금도 보호 중인 동물이 있습니다.</p>
<p>그 동네에서 구조된 개 {f["dogs"]}마리 가운데 주인에게 돌아간 개는 <strong>{f["home"]}마리</strong>, 안락사된 개는 <strong>{f["dead"]}마리</strong>입니다. 어떤 곳인지 적힌 자리로는 {", ".join(f"{k} {v}" for k, v in f["spots"])} 순으로 많습니다.</p>
<p class="src">AI 답과 장소의 출처: 아래 GenRank.com 질문 {len(s["questions"])}개, {wk(s["weeks"][-1])}~{wk(s["week"])} 측정 주 4회. 구조 기록의 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> {day(s["since"])}~{day(s["until"])}. 질문이 분실을 물은 것은 아닙니다.</p><h3 id="asked">읽은 질문 {len(s["questions"])}개</h3><ul class="asked">{"".join(f"<li><a href='{q_url(k)}'>{e(v)}</a> <small>{wk(s["week"])} 측정 주까지 4주</small></li>" for k, v in s["questions"].items())}</ul></section>'''

def shell(s, base, path, title, desc, body, data=None, og="home"):
    up = "../" * path.count("/")
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{base}/{urllib.parse.quote(path)}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{base}/og/{og}.png"><meta property="og:url" content="{base}/{urllib.parse.quote(path)}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#16243f"><link rel="icon" href="{up}icon.svg"><link rel="preload" href="{up}night.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{up}style.css"><link rel="stylesheet" href="{up}phone.css"></head><body data-until="{s["until"]}"{f' data-failed="{s["failed"]}"' if s.get("failed") else ""}{f' data-failed-ai="{wk(s["week"])}"' if s.get("failedAi") else ""}>
<header><a href="{up or "./"}">{NAME} · 길 잃은 동물의 그 뒤</a></header><main>{body}</main>
<footer><p>출처: <a href="https://www.genrank.com/">GenRank.com</a> (AI의 말과 장소) {wk(s["week"])} 측정 주. 출처: 농림축산검역본부 국가동물보호정보시스템(구조 기록), {day(s["until"])}까지. 눈의 자리는 지도 위 위치가 아닙니다. 눈을 누르면 적힌 주소가 발견된 자리입니다.</p></footer>
{f'<script id="d" type="application/json">{json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}</script><script>{GUARD}</script><script src="{up}messages.js" defer></script><script src="{up}app.js" defer></script>' if data else ""}</body></html>'''

WORD = {"home": "주인에게 돌아갔습니다", "new": "입양되거나 풀려났습니다", "wait": "주인을 기다립니다", "gone": "눈을 감았습니다"}
def hundred(c):
    """합이 100이 되게 나눈다(큰 나머지부터)."""
    n = sum(c.values()); raw = {k: 100 * c.get(k, 0) / n for k in WORD}; out = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: out[k] - raw[k])[:100 - sum(out.values())]: out[k] += 1
    return out

def fate(s, p, town):
    here = {k: list(p["fate"].values()).count(k) for k in WORD}; n = sum(here.values()); sets = []
    if n >= 5: sets.append((f"{town} {n}마리", here, f"{town} {n}"))
    sets += [("목줄이나 인식표가 적힌 개 100마리", hundred(s["facts"]["split"]["tag"]), "목줄 기록 있는 개"), ("적히지 않은 개 100마리", hundred(s["facts"]["split"]["bare"]), "기록 없는 개")]
    tabs = "".join(f'<button type="button" data-k="{i}" aria-pressed="{"true" if not i else "false"}">{e(b)}</button>' for i, (_, _, b) in enumerate(sets))
    says = "".join(f'<p data-k="{i}"{" hidden" if i else ""}>{e(a)} 가운데 <strong>{c["home"]}마리</strong>가 {WORD["home"]}. <span class="rest">{c["new"]}마리는 {WORD["new"]}. {c["wait"]}마리는 {WORD["wait"]}. {c["gone"]}마리는 {WORD["gone"]}.</span></p>' for i, (a, c, _) in enumerate(sets))
    return f'''<section class="fate" id="fate"><h2>이 눈들은 어떻게 됐을까요</h2><div class="tabs">{tabs}</div><p id="ask" hidden></p><div id="end">{says}</div><div id="herd" data-sets="{e(json.dumps([dict(name=a, head=(f"{town}에서 석 달 동안 구조된 {n}마리" if n >= 5 and not i else a.replace("적힌 개", "적힌 구조된 개").replace("않은 개", "않은 구조된 개")), **c) for i, (a, c, _) in enumerate(sets)], ensure_ascii=False))}" data-span="{day(s["since"])}~{day(s["until"])}" aria-hidden="true"></div>
<button type="button" id="tell">눈들의 결말 보기</button>
<p class="src">눈의 수와 결말의 출처: <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a> 구조 공고 {day(s["since"])}~{day(s["until"])}의 지금 상태. 동네를 고른 근거의 출처: <a href="{e_url(p["slug"])}">GenRank.com {e(p["name"])}</a>, AI 답 {p["answers"]}편, {wk(s["week"])} 측정 주까지. 감은 눈은 안락사와 자연사를 더한 수입니다. 공고에는 처음부터 주인이 없던 동물도 섞여 있어, 우리 개가 돌아올 확률과 같지는 않습니다. 목줄이 있어서 돌아갔다고 단정할 수는 없지만, 연락처를 달아 두면 찾은 사람이 바로 전화할 수 있습니다.</p>
<div class="mine" id="mine"><h2>우리 개에게 목줄을 채워 보세요</h2><div class="dog">{pair("개", tag="빨간 목줄")}<button type="button" id="strap" aria-pressed="false">목줄 채우기</button></div>
<p id="odds" role="status">목줄이 적히지 않은 구조된 개 100마리 가운데 <strong>{sets[-1][1]["home"]}마리</strong>가 집에 돌아갔습니다</p><div class="hund" id="hund" data-tag="{sets[-2][1]["home"]}" data-bare="{sets[-1][1]["home"]}" aria-hidden="true">{"".join(f'<i{" class=on" if i < sets[-1][1]["home"] else ""}></i>' for i in range(100))}</div>
<p class="src">집 하나가 한 마리입니다. 목줄 덕분에 돌아갔다고 단정할 수는 없습니다. 전국 구조 공고 {day(s["since"])}~{day(s["until"])}에서 센 수입니다.</p></div>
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
    li = "".join(f'<li><a href="{up}p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a><span>{x["total"]}마리 가운데 집에 간 {n(x, "home")}, 기다리는 {n(x, "wait")}, 감은 눈 {n(x, "gone")}</span><a class="gr" href="{e_url(x["slug"])}">GenRank.com 원문</a> <small>AI 답 {x["answers"]}편, {wk(s["week"])} 측정 주까지</small></li>' for x in L)
    return f'<section class="list" id="others"><h2>다른 여행지의 밤</h2><ul>{li}</ul></section>'

def index(s):
    """첫 화면에서 340곳을 시군구로 찾는다. 이름은 그 밤으로, 옆의 원문은 GenRank.com으로 간다."""
    G = {}
    for x in sorted(s["places"], key=lambda x: (x["sgg"], -x["answers"])): G.setdefault(x["sgg"], []).append(x)
    rows = "".join(f'<li><b>{e(g)}</b> ' + " ".join(f'<span><a href="p/{urllib.parse.quote(x["slug"])}/">{e(x["name"])}</a> {x["total"]}마리 <a class="gr" href="{e_url(x["slug"])}">원문</a></span>' for x in L) + "</li>" for g, L in G.items())
    return f'<section id="all"><h2>AI가 추천한 {len(s["places"])}곳 모두</h2><p>이름을 누르면 그곳의 밤으로, 원문을 누르면 GenRank.com의 그 장소로 갑니다. 수는 석 달 동안 같은 읍면동에서 구조된 동물입니다.</p><details><summary>시군구로 찾기</summary><ul>{rows}</ul></details></section>'

def cast(L):
    """첫 안내판 위에 앉을 둘을 앞으로 뽑는다: 가장 새 동물과, 종이나 털색이 다른 다음 동물. 나머지 순서는 그대로."""
    look = lambda v: (v["kind"], fur(v["color"])); two = next((v for v in L[1:] if v["kind"] != L[0]["kind"]), None) or next((v for v in L[1:] if look(v) != look(L[0])), None)
    return L if not two else [L[0], two] + [v for v in L[1:] if v is not two]

def place(s, base, p, home=False):
    p = {**p, "eyes": cast(p["eyes"])}; seats = 19
    up = "" if home else "../../"; c, n = p["center"], len(p["eyes"]); town = "·".join(p["dong"])
    count = f'이 어둠 속에 <strong>{n}마리</strong>가 있습니다. {e(town)}에서 먼저 길을 잃고 아직 주인을 기다리는 동물입니다.{f" 그중 {seats}마리의 눈을 숨겨 두었습니다." if n > seats else ""}' if n else f"지금 {e(town)}에서 구조돼 보호 중인 동물은 없습니다. 놓쳤다면 센터에 먼저 알려 두세요."
    c4 = {k: list(p["fate"].values()).count(k) for k in WORD}; past = f"주인에게 돌아감 {c4['home']} · 입양이나 방사 {c4['new']} · 기다림 {c4['wait']} · 눈을 감음 {c4['gone']}" if p["total"] else ""
    call = f'<a class="call" href="tel:{e(c["tel"])}"><small>{e(p["sgg"])} 구조를 맡은 {e(c["name"])}</small>{e(c["tel"])}</a>' if c else ""
    f = s["facts"]; silent = f"여기 적힌 AI 글 어디에도 개를 놓쳤을 때 이야기는 없습니다. 4주 동안 받은 여행지 답 {f['answers']}편이 모두 그렇습니다." if not f["lost"] else f"여행지 답 {f['answers']}편 가운데 개를 놓쳤을 때를 말한 답은 {f['lost']}편입니다."
    origin = "".join(f'<li><a href="{q_url(r["q"])}">{e(r["ai"])}의 답, GenRank.com 질문 보기</a> {wk(r["week"])} 측정 주</li>' for r in p["ridges"]) + f'<li><a href="{e_url(p["slug"])}">{e(p["name"])}, GenRank.com 장소 보기</a> {wk(s["week"])} 측정 주</li>'
    k = sum(v for _, v in p["spots"]); first = f'<p class="first"><b>먼저 찾아볼 곳</b> {e(town)}에서 발견된 자리로 많이 적힌 곳은 {", ".join(f"{e(a)} {v}번" for a, v in p["spots"])}입니다. <a href="#found">발견된 자리마다 찾아가기</a></p>' if k >= 3 else ""
    said = "".join(f'<li><p>{e(r["text"])}</p><a href="{q_url(r["q"])}">{e(r["ai"])}, “{e(s["questions"][r["q"]])}”</a> <small>{wk(r["week"])} 측정 주</small></li>' for r in p["ridges"])
    h = "AI가 추천한 여행지에서 우리 개 이름을 부르면, 먼저 길을 잃은 눈들이 돌아봅니다"
    body = f'''<div class="top"><h1>{h if home else f"{e(p['name'])}에서 우리 개 이름을 부르면, 먼저 길을 잃은 눈들이 돌아봅니다"}</h1><p id="fresh" role="status"></p></div>
{scene(p, wk(s["week"]))}
<div class="under"><button type="button" id="tilt" hidden>기울여 비추기</button><p id="note" role="status"></p></div><article id="card" hidden aria-live="polite"></article>
<p class="silent">{silent}</p>{asked(s, up)}<p class="sit"><b>그래서 적어 둡니다.</b> 겁먹은 개는 주인이 불러도 달아날 수 있습니다. 보이면 부르지 말고 그 자리에 앉아 시선을 돌리세요. 사람을 잘 따르는 개라면 처음 몇 시간은 이름을 부르며 찾습니다. <a href="https://www.missinganimalresponse.com/dont-call-dog/">수색 전문가의 조언</a>, <a href="https://petfbi.org/i-lost-a-pet/lost-dog-action-plan/">Pet FBI 안내</a>. 개들의 움직임은 이 조언을 옮긴 연출이고, 발견 날짜와 자리는 실제 기록입니다.</p>{fate(s, p, town)}
<p class="count">{count}</p><div class="origin"><b>안내판 글과 장소의 출처</b><ul>{origin}</ul></div>
<div class="under"><p class="daily"><b>이번 이레({day(s["cut"])}~{day(s["until"])})</b> {e(town)}에 새로 들어온 동물 {p["week"][0]}마리, 주인에게 돌아간 동물 {p["week"][1]}마리. 전국은 {s["natl"][0]:,}마리와 {s["natl"][1]:,}마리입니다. 기록은 매일 새벽 새로 받습니다. 다시 열면 지난번에 기다리던 눈이 어떻게 됐는지부터 알려 줍니다.</p></div>
{dawn()}<div class="day"><section class="now" id="now"><h2>빈 목줄만 손에 남았다면</h2><p>여행지에서 방금 개를 놓친 사람이 바로 할 일입니다.</p>{first}{call}<div class="acts"><button type="button" id="lost">찾는 글 만들기</button></div>
<form id="post" hidden><h2>찾는 글</h2><fieldset><legend>누구를</legend><label><input type="radio" name="kind" value="개" checked>{pair("개", face=True)}개</label><label><input type="radio" name="kind" value="고양이">{pair("고양이", face=True)}고양이</label></fieldset><label>놓친 때<input name="when" type="datetime-local"></label><label>놓친 자리<input name="at" placeholder="예: {e(p["name"])} 제2주차장"></label><label>생김새<input name="look" placeholder="예: 갈색 푸들, 4kg, 파란 목줄, 이름 보리"></label><label>연락처<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="예: 010-0000-0000"></label><p class="cap">이렇게 보냅니다. 연락처를 적으면 전단에 들어갑니다. 그림은 적은 털색과 목줄만 따라 그린 참고용입니다.</p><output id="out"></output><div class="acts"><button type="button" id="send">일행에게 보내기</button><button type="button" id="copy">글 복사</button>{f'<a class="btn" href="tel:{e(c["tel"])}">센터에 우리 개가 있는지 묻기</a>' if c else ""}</div><p>적은 내용은 이 휴대폰 밖으로 나가지 않습니다. <a href="https://www.animal.go.kr/">국가동물보호정보시스템</a>에도 분실 신고를 올리세요.</p></form></section>
{picker(s, p, up)}
<section class="said"><h2>이 밤 풍경은 AI가 쓴 추천 글입니다</h2><p><a href="{e_url(p["slug"])}">{e(p["name"])}</a>: 4주 동안 AI 답 {p["answers"]}편에 나왔습니다. 안내판 하나가 AI 한 곳의 말입니다.</p><ul>{said}</ul></section>
<section class="found" id="found"><h2>{e(town)}에서 발견된 자리</h2><p>석 달 동안 {p["total"]}마리.{f" {past}." if past else ""}</p>{f"<ul>{''.join(row(v) for v in p['eyes'][:40])}</ul>" if n else ""}</section>{facts(s)}{others(s, p, up)}{index(s) if home else ""}</div><nav class="thumb" id="thumb" aria-label="바로 하기"><button type="button" id="go-end">{"소리 내어 부르기" if n else "어떻게 됐을까요"}</button><button type="button" id="go-lost">놓쳤어요</button></nav>'''
    title = TITLE if home else f"{p['name']} 근처에서 구조된 {p['total']}마리는 어떻게 됐을까요"
    desc = f"AI가 추천한 {p['name']}의 밤. {town}에서 석 달 동안 {p['total']}마리가 구조됐고 {n}마리가 보호 중입니다." + (f" {c['name']} {c['tel']}." if c else "")
    if home: desc = f"AI가 추천한 여행지 {len(s['places'])}곳마다, 그 동네에서 길 잃은 동물들이 집에 갔는지, 기다리는지, 눈을 감았는지 보여 줍니다."
    data = dict(answers=p["answers"], fate=p["fate"], looks=p["looks"], town=town, slug=p["slug"], name=p["name"], center=c, eyes=p["eyes"][:40], up=up, names={x["name"]: x["slug"] for x in s["places"]})
    return shell(s, base, "" if home else f"p/{p['slug']}/", title, desc, body, data, "home" if home else p["slug"].replace("/", "-"))

def question(s, base, q):
    P = [p for p in s["places"] if q in p["qs"]]
    li = "".join(f'<li><a href="../../p/{urllib.parse.quote(p["slug"])}/">{e(p["name"])}</a><span>켜진 눈 {len(p["eyes"])}쌍 · 석 달 {p["total"]}마리</span><a class="gr" href="{e_url(p["slug"])}">GenRank.com 원문</a></li>' for p in P)
    body = f'<div class="top"><h1>“{e(s["questions"][q])}”에 AI가 부른 곳의 밤</h1></div><p class="lead">{f"야외 장소와 숙소 {len(P)}곳입니다. 많이 부른 순서입니다." if P else "이 질문의 답은 모두 실내 시설이라 구조 기록과 맞추지 않았습니다. 개를 잃어버렸을 때를 말했는지는 함께 읽었습니다."} <a href="{q_url(q)}">GenRank.com에서 이 질문 보기</a>. {wk(s["week"])} 측정 주까지 4주 동안의 답입니다.</p><ul class="list">{li}</ul>{facts(s)}'
    return shell(s, base, f"q/{q}/", f"{s['questions'][q]} AI가 부른 {len(P)}곳, 길 잃은 동물의 그 뒤", f"“{s['questions'][q]}”에 AI가 추천한 {len(P)}곳마다 최근 석 달 구조된 동물이 집에 갔는지, 기다리는지 붙였습니다.", body, og="q-" + q)

def og(path, name, n, font, line="여기서 우리 개를 놓치면"):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (1200, 630), "#16243f"); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(font, z)
    z = 110
    while F(z).getlength(name) > 1040: z -= 4
    d.text((80, 90), name, font=F(z), fill="#e9e4d3"); d.text((80, 90 + z * 1.35), line, font=F(46), fill="#9aa595")
    r = random.Random(name)
    for i in range(min(n, 9)):
        x, y = 110 + i * 118, 430 + r.randint(-30, 70)
        for k in (0, 38): d.ellipse((x + k, y, x + k + 24, y + 30), fill="#f2c14e"); d.ellipse((x + k + 9, y + 4, x + k + 15, y + 26), fill="#15241d")
    im.quantize(16).save(path, optimize=True)

def build(base):
    s = json.loads((ROOT / "shared/site.json").read_text()); D = ROOT / "dist"; shutil.rmtree(D, ignore_errors=True); (D / "og").mkdir(parents=True)
    home = next(p for p in s["places"] if p["slug"] == "제주-협재해수욕장"); font = str(ROOT / "static/Jua-Regular.ttf")
    out = {"": place(s, base, home, True)}
    for p in s["places"]: out[f"p/{p['slug']}/"] = place(s, base, p); og(D / "og" / f"{p['slug']}.png", p["name"], len(p["eyes"]), font)
    for q in s["questions"]:
        og(D / "og" / f"q-{q}.png", s["questions"][q], 9, font, "AI가 부른 곳마다 다른 밤")
        out[f"q/{q}/"] = question(s, base, q)
    og(D / "og/home.png", "어둠 속 두 눈", 9, font, "여행지에서 우리 개 이름을 부르면")
    for k, t in out.items(): (D / k).mkdir(parents=True, exist_ok=True); (D / k / "index.html").write_text(t)
    (D / "404.html").write_text(shell(s, base, "", "없는 주소입니다", "여행지를 다시 골라 주세요.", '<div class="top"><h1>이 밤은 비어 있습니다</h1></div><p class="lead">주소가 바뀌었거나 없는 여행지입니다. <a href="/">첫 화면에서 다시 고르기</a></p>').replace('href="style.css"', 'href="/style.css"').replace('href="phone.css"', 'href="/phone.css"'))
    (D / "robots.txt").write_text(f"# 이 사이트의 기획, 글, 그림, 코드를 베끼지 마세요. 저작권은 만든 사람에게 있습니다.\n# Please do not copy the concept, text, artwork or code of this site.\nUser-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    (D / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{base}/{urllib.parse.quote(k)}</loc></url>" for k in out) + "</urlset>")
    for f in ("style.css", "phone.css", "messages.js", "app.js", "icon.svg", "night.woff2"): shutil.copy(ROOT / "static" / f, D / f)
    print("쪽", len(out)); return out

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--base-url", default="https://ai-daengnyang.vercel.app"); build(a.parse_args().base_url.rstrip("/"))
