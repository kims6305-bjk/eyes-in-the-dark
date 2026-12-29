# -*- coding: utf-8 -*-
"""그림 한 벌. 발자국 끝에 두 눈이 있다. 발자국은 거기까지 걸어온 마지막 걸음이고, 오래된 걸음일수록 흐리다.
길의 모양은 연출이고 눈의 수, 종, 털색, 목줄은 구조 공고의 기록이다."""
import math, random, re
from html import escape as e

PAW = '<path d="M0 0C3 0 5.5 3.5 4.6 6.500C3.8 9 1.5 7.5 0 7.5S-3.800 9 -4.600 6.5C-5.500 3.5 -3 0 0 0Z"/><ellipse cx="-7" rx="1.900" ry="2.700" transform="rotate(-24 -7 0)"/><ellipse cx="-2.900" cy="-5" rx="1.900" ry="2.900"/><ellipse cx="2.900" cy="-5" rx="1.900" ry="2.900"/><ellipse cx="7" rx="1.900" ry="2.700" transform="rotate(24 7 0)"/>'
# 세 걸음. 위가 먼저 디딘 자리, 아래로 갈수록 눈에 가깝다. 줄이 촘촘한 곳에서는 뒷줄 동물의 머리에 닿지 않게 가까운 걸음만 그린다
WALK = ((4, -44, .55), (-4, -31, .78), (4, -18, 1))
steps = lambda k: "".join(f'<g transform="translate({32 + x} {y}) rotate(180) scale(.62)" opacity="{o}">{PAW}</g>' for x, y, o in WALK[3 - k:])
two = lambda s: f'<g transform="translate(21 23)">{s}</g><g transform="translate(43 23)">{s}</g>'
halo = '<circle r="16" fill="currentColor" opacity=".08"/><circle r="10.500" fill="currentColor" opacity=".18"/>'
# 얼굴 둘은 찾는 글과 눈 카드에만 쓴다. 털색은 기록이나 적은 글을 따른다
face = lambda ears, head, nose, mouth: f'<g stroke="#17130d" stroke-width="2.400" stroke-linejoin="round"><path fill="var(--ear)" d="{ears}"/><path fill="var(--fur)" d="{head}"/></g>' + "".join(f'<circle cx="{x}" cy="46" r="8.500" fill="#fff"/><circle cx="{x}" cy="46" r="5" fill="#17130d"/>' for x in (37, 63)) + f'<ellipse cx="50" cy="{nose}" rx="6" ry="4.400" fill="#17130d"/><path d="M50 {nose + 4}v{mouth}" stroke="#17130d" stroke-width="2.400" stroke-linecap="round"/>'
# 어둠 속의 머리. 귀까지의 윤곽(SHAPE)은 한 톤 어둡고 얼굴(FACE)은 한 톤 밝아서 귀가 따로 읽힌다
SHAPE = {"dog": "M50 16C58 16 64 18 69 20C92 14 98 40 90 66C84 69 79 66 75 60C71 66 68 72 66 80C64 90 36 90 34 80C32 72 29 66 25 60C21 66 16 69 10 66C2 40 8 14 31 20C36 18 42 16 50 16Z", "cat": "M20 44L18 4L44 21Q50 20 56 21L82 4L80 44Q84 54 80 63Q71 80 50 80T20 63Q16 54 20 44Z"}
FACE = {"dog": "M50 16C72 16 82 32 80 50C79 64 68 68 66 78C64 90 36 90 34 78C32 68 21 64 20 50C18 32 28 16 50 16Z", "cat": "M50 20C70 20 83 33 83 50S70 80 50 80S17 67 17 50S30 20 50 20Z"}
shape = lambda k: f'<g transform="translate(-8 -13.800) scale(.8)"><path d="{SHAPE[k]}" fill="var(--back)"/><path d="{FACE[k]}" fill="var(--shade)"/></g><ellipse cx="32" cy="{41 if k == "dog" else 36}" rx="3.600" ry="2.600" fill="var(--sand)"/>'
ART = f"""<svg class="art" aria-hidden="true"><defs>
<g id="print">{PAW}</g><g id="steps">{steps(3)}</g><g id="steps2">{steps(2)}</g><g id="steps1">{steps(1)}</g>
<g id="dog">{two(halo + '<ellipse rx="6.600" ry="5.600" fill="currentColor"/><ellipse rx="3.400" ry="3.200" fill="#fff8e4"/>')}</g>
<g id="cat">{two(halo + '<ellipse rx="6.400" ry="6.200" fill="currentColor"/><ellipse rx="1.500" ry="5" fill="#17130d"/>')}</g>
<g id="aside">{two('<ellipse rx="5.600" ry="4.600" fill="currentColor" opacity=".9"/><ellipse cx="-2.600" rx="2.600" ry="4" fill="var(--shade)"/>')}</g>
<g id="dog-shape">{shape("dog")}</g><g id="cat-shape">{shape("cat")}</g>
<g id="dog-face">{face("M30 20C8 14 2 40 10 66C22 72 30 52 34 36ZM70 20C92 14 98 40 90 66C78 72 70 52 66 36Z", "M50 16C72 16 82 32 80 50C79 64 68 68 66 78C64 90 36 90 34 78C32 68 21 64 20 50C18 32 28 16 50 16Z", 68, 6)}</g>
<g id="cat-face">{face("M20 44L18 4L46 24ZM80 44L82 4L54 24Z", "M50 20C70 20 83 33 83 50S70 80 50 80S17 67 17 50S30 20 50 20Z", 60, 5)}</g>
<g id="collar"><path d="M27 74q23 16 46 0v12q-23 16 -46 0Z" fill="var(--collar)" stroke="#17130d" stroke-width="2"/><circle cx="50" cy="99" r="7" fill="#ffbe55" stroke="#17130d" stroke-width="2"/></g>
<g id="band"><path d="M12 57q20 11 40 0v9q-20 11 -40 0Z" fill="#d8432f"/><circle cx="32" cy="77" r="6.500" fill="#ffbe55"/><circle cx="32" cy="75" r="1.400" fill="#17130d"/></g>
<g id="roof"><path d="M10 7L32 -7L54 7" fill="none" stroke="#e4572e" stroke-width="4.400" stroke-linejoin="round" stroke-linecap="round"/></g>
<g id="house"><path d="M0 26L34 0L68 26V74H0Z" fill="#ffd98a"/><path d="M-7 30L34 -2L75 30" fill="none" stroke="#e4572e" stroke-width="8"/><path d="M26 40h18v34h-18z" fill="#17130d"/></g></defs></svg>"""

FUR = [("흰|백색|하얀|아이보리|크림|화이트", "#f3ead6"), ("검|흑|블랙", "#4a5258"), ("갈|황|노란|브라운|초코|베이지|치즈", "#c98a3c"), ("회|은색|그레이|고등어", "#93a0ab")]
def fur(words):
    """기록에 적힌 털색으로 칠한다. 두 색이면 먼저 적힌 색이 얼굴, 다음 색이 귀다. 색이 없으면 기본색."""
    hit = sorted((m.start(), c) for pat, c in FUR if (m := re.search(pat, words)))
    return f' style="--fur:{hit[0][1]};--ear:{hit[min(1, len(hit) - 1)][1]}"' if hit else ""

def head(kind):
    """찾는 글에서 종을 고르는 얼굴."""
    return f'<svg class="pair" viewBox="0 0 100 92" aria-hidden="true"><use href="#{"cat" if kind == "고양이" else "dog"}-face"/></svg>'

# 바닥 셋. 낮의 띠와 밤이 만나는 선이 바다는 파도, 산은 능선, 마을은 지붕이다
def edge(land):
    if land == "바다":
        w = lambda y, c: f'<path fill="{c}" d="M0 0H390V{y}' + "".join(f"Q{390 - n * 65 - 32} {y + (13 if n % 2 else -9)} {390 - n * 65 - 65} {y + (3 if n % 2 else 0)}" for n in range(6)) + 'Z"/>'
        body = w(28, "#fffaf0") + w(16, "var(--sky)")
    elif land == "산":
        R = [(0, 14), (22, 21), (58, 4), (96, 20), (128, 7), (168, 27), (214, 12), (246, 22), (286, 3), (330, 19), (352, 9), (390, 24)]; caps = ""
        for (a, b), (x, y), (c, d) in zip(R, R[1:], R[2:]):   # 눈은 봉우리에만 쌓인다
            if y < min(b, d): m = lambda u, v, k: f"{x + (u - x) * k:.1f} {y + (v - y) * k:.1f}"; caps += f"M{x} {y}L{m(a, b, .5)}L{x - 3} {y + 5}L{x + 3} {y + 8}L{m(c, d, .5)}Z"
        body = f'<path fill="var(--sky)" d="M0 -9H390V24{"".join(f"L{x} {y}" for x, y in R[::-1])}Z"/><path fill="#fffaf0" d="{caps}"/>'
    else:
        rnd = random.Random("지붕"); x, d = 0, "M0 0H390V34H0Z"; roofs = ""
        while x < 390:
            a, h = rnd.randint(38, 62), rnd.randint(12, 26); roofs += f"M{x} {37 - h}L{x + a / 2:.0f} {28 - h}L{x + a} {37 - h}V36H{x}V{37 - h}Z"
            rnd.random()   # 창을 그리던 자리. 지붕의 모양이 바뀌지 않게 난수 차례만 지킨다
            x += a + rnd.randint(6, 16)
        body = f'<path fill="var(--sky)" d="{d}"/><path fill="var(--sand)" d="M0 25H390V37H0Z{roofs}"/>'
    return f'<svg class="edge" viewBox="0 0 390 36" aria-hidden="true">{body}</svg>'

# 자리의 셈. 한 쌍의 그림은 64x48 칸이고 화면 폭 390에서 .875배로 놓인다. 크기는 칸 높이의 80%인 점(PIVOT)을 붙들고 변한다
UNIT, PIVOT = .875, 38.4
HEAD = (-2.7, 66.7, -10.6, 56.2)                     # 머리 윤곽이 칸에서 차지하는 자리: 왼쪽, 오른쪽, 위(고양이 귀), 아래(개의 턱)
TRAIL = {3: -49.2, 2: -36.2, 1: -23.2}               # 걸음 수마다 가장 먼 발자국의 위
ROWS = {1: [(.94, 3)], 2: [(.78, 3), (.94, 3)], 3: [(.6, 1), (.76, 2), (.92, 2)]}   # 뒷줄부터 (크기, 걸음 수). 세 줄이면 걸음을 줄여야 뒷줄 머리에 닿지 않는다
INSET, PAD, ROOM, NEAR = 30, 8, 4, 1.12              # 본문 여백선 안쪽, 위아래 숨, 앞줄 발자국과 뒷줄 턱 사이, 개가 다가올 때 커지는 배율(style.css의 .near와 같다)
def seats(n):
    """바닥의 높이와 앉을 자리. 수에 맞춰 한 줄에서 세 줄까지 가운데로 모은다. 자리는 앞줄부터 (x, y, 크기, 걸음 수, 흔들 폭).
    줄 사이는 다가오며 커진 앞줄의 발자국이 커진 뒷줄의 턱에 닿지 않을 만큼 띈다."""
    n = min(n, 19); rows = ROWS[1 if n <= 5 else 2 if n <= 11 else 3]; near, mid = round(n * 5 / 19), round(n * 6 / 19)
    count = [n] if len(rows) == 1 else [n - n // 2, n // 2] if len(rows) == 2 else [n - mid - near, mid, near]
    out, top, chin = [], PAD - ROOM, 0   # 맨 뒷줄 위에는 남의 턱이 없으니 숨만 둔다
    for (s, k), c in zip(rows, count):
        reach = (PIVOT - TRAIL[k]) * UNIT * s; y = top + reach * NEAR + ROOM; wide = (HEAD[1] - HEAD[0]) * UNIT * s
        gap = min(wide + 12, (390 - 2 * INSET - wide) / max(c - 1, 1)); sway = max(0, min(4, (gap - wide - 3) / 2))
        out = [(195 + (i - (c - 1) / 2) * gap, y - 9.6, s, k, sway) for i in range(c)] + out
        chin = (HEAD[3] - PIVOT) * UNIT * s; top = y + chin * NEAR
    return round(y + chin * NEAR + PAD), out

def paths(n):
    """떠난 동물의 발자국만 남은 곳. 열 마리까지 한 줄, 더 많으면 엇갈린 두 줄. 세 걸음이 한 마리이고, 걸음이 읽히는 크기(1.25배)로 놓는다.
    바닥의 높이는 걸음의 키에 위아래 숨만 더한 것이라 빈 자리가 없다."""
    n = min(n, 19); rows = [n] if n <= 10 else [n - n // 2, n // 2]; s = 1.25
    far, tall = (PIVOT - TRAIL[3]) * UNIT * s, (TRAIL[1] - TRAIL[3] + 11) * UNIT * s; step = tall + PAD   # 먼 걸음의 위에서 가까운 걸음의 아래까지
    return round(2 * PAD + tall + step * (len(rows) - 1)), [(195 + (i - (c - 1) / 2) * 34 + (r * 2 + 1 - len(rows)) * 8.5, PAD + far - 14.4 + r * step, s) for r, c in enumerate(rows) for i in range(c)]

day = lambda s: f"{int(s[4:6])}월 {int(s[6:8])}일"
def ground(p):
    """기다리는 동물이 여기 있다. 없는 곳에는 떠난 동물의 발자국만 남는다."""
    rnd = random.Random(p["slug"]); L = p["eyes"]; H, Z = seats(len(L)) if L else paths(p["total"])
    # 낮은 휴대폰은 부르기 전에 앞줄의 얼굴만 보인다. 앞줄의 귀 위에서 바닥 끝까지의 높이를 적어 둔다. 그림판의 높이(--h)는 남은 높이에 맞춰 줄일 때 쓴다
    tops = sorted({round(y + 9.6 - (PIVOT - HEAD[2]) * UNIT * s - 3) for x, y, s, k, w in Z}) if L else [0]; front = H - tops[-1]
    out = f'<svg class="light" viewBox="0 0 390 {H}" preserveAspectRatio="none" aria-hidden="true"><circle id="torch" cx="-200" cy="120" r="62"/></svg>'
    at = lambda x, y, s, a: f"left:{x / 390:.2%};top:{y / H:.2%};--s:{s:.2f};--a:{a:.0f}deg"
    row = []  # 뒷줄부터 적는다: 앞줄이 위에 그려지고, 낮은 휴대폰에서 가려지지 않는 앞줄이 마지막에 온다
    for i, ((x, y, s, k, sway), v) in enumerate(zip(Z if L else [], L)):
        kind = "cat" if v["kind"] == "고양이" else "dog"
        row += [f'<button class="eye" type="button" data-i="{i}" data-k="{kind}" style="{at(x + rnd.uniform(-sway, sway), y + rnd.uniform(-1, 1), s, rnd.uniform(-1.5, 1.5) * sway)}" aria-label="{day(v["day"])} {e(v["at"][:40])}에서 발견된 {e(v["kind"])}"><svg class="pair" viewBox="0 0 64 48" aria-hidden="true"><use class="steps" href="#steps{k if k < 3 else ""}"/><use href="#{kind}-shape"/><use class="aside" href="#aside"/><use class="open" href="#{kind}"/></svg></button>']
    out += "".join(row[::-1])
    if not L: out += "".join(f'<svg class="gone-by" style="{at(x, y, s, rnd.uniform(-6, 6))}" viewBox="0 0 64 48" aria-hidden="true"><use class="steps" href="#steps"/></svg>' for x, y, s in Z)
    return f'<div class="ground" id="ground" data-h="{H}" style="--front:{front}"><div class="field" style="aspect-ratio:390/{H};--h:{H}">{out}</div></div>'

FEW = 3  # 집에 간 동물이 이보다 많으면 집을 줄여 눈 위의 지붕으로 그린다
def mark(key, kind, n):
    """결말 무리의 그림 하나. 집에 간 눈은 늘 집과 한 덩어리다: 셋까지는 발자국이 닿은 집 한 채씩, 더 많으면 눈마다 지붕 하나씩."""
    animal = "cat" if kind == "고양이" else "dog"; box = "6 5 52 36"; drawing = f'<use class="open" href="#{animal}"/>'
    if key == "gone": box, drawing = "-14 -11 28 22", '<use class="steps" href="#print"/>'
    elif key == "home" and n <= FEW: box = "4 -54 140 96"; drawing += '<use class="steps" href="#steps"/><use href="#house" x="64" y="-38"/>'
    elif key == "home": box = "6 -11 52 52"; drawing += '<use href="#roof"/>'
    return f'<span data-f="{key}" data-k="{kind}"><svg class="pair" viewBox="{box}">{drawing}</svg></span>'

def dawn():
    """집에 닿은 발자국 하나. 여기서 밤이 끝나고 아침 모래밭이 시작된다."""
    way = "".join(f'<g transform="translate({28 + m * 21} {126 + (5 if m % 2 else -5)}) rotate(90) scale(.86)">{PAW}</g>' for m in range(11))
    return f'<svg class="dawn" viewBox="0 0 390 190" aria-hidden="true"><g fill="var(--step)">{way}</g><use href="#house" x="298" y="66"/><circle cx="92" cy="176" r="42" fill="#ffbe55"/><path fill="#fffaf0" d="M0 142Q32 130 65 142T130 142T195 142T260 142T325 142T390 142V190H0Z"/><path fill="#edd5a3" d="M0 156Q32 144 65 156T130 156T195 156T260 156T325 156T390 156V191H0Z"/></svg>'
