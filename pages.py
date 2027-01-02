"""장소마다, 질문마다 따로 열리는 주소와, 쪽마다 다른 제목, 설명, 공유 그림을 만든다. 주소 하나가 완성된 HTML 파일 하나다.

/                첫 화면
/p/<장소>/       AI가 추천한 장소마다 한 쪽. 예: /p/담양-죽녹원/
/q/<질문>/       GenRank.com 질문마다 한 쪽. 예: /q/beaches-families-ko/
/sitemap.xml     위의 주소 모두
"""
import urllib.parse
from html import escape as e


def words(p, town, waiting):
    """장소 쪽마다 다른 제목과 설명. p는 장소 한 곳(이름, 구조된 수, 센터)이다."""
    title = f"{p['name']} 근처에서 구조된 {p['total']}마리는 어떻게 됐을까요" if p["total"] else f"{p['name']}에서 우리 개를 놓치면 어디에 먼저 알릴까요"
    desc = f"AI가 추천한 {p['name']}의 밤. {town}에서 석 달 동안 {p['total']}마리가 구조됐고 {waiting}마리가 보호 중입니다."
    return title, desc + (f" {p['center']['name']} {p['center']['tel']}." if p["center"] else "")


def asked(text, places):
    """질문 쪽마다 다른 제목과 설명"""
    if not places:   # 답이 모두 실내 시설인 질문
        return f"{text} AI 답이 말하지 않은 길 잃은 동물", f"“{text}”의 답은 모두 실내 시설이라 구조 기록과 맞추지 않았습니다. 개를 잃어버렸을 때를 말했는지 함께 읽었습니다."
    return (f"{text} AI가 부른 {places}곳, 길 잃은 동물의 그 뒤",
            f"“{text}”에 AI가 추천한 {places}곳마다 최근 석 달 구조된 동물이 집에 갔는지, 기다리는지 붙였습니다.")


def head(base, path, title, desc, picture):
    """쪽마다 제 제목, 설명, 공유 그림을 <head>에 넣는다."""
    url = f"{base}/{urllib.parse.quote(path)}"
    return (f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">'
            f'<link rel="canonical" href="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:image" content="{base}/og/{picture}.png">'
            f'<meta property="og:url" content="{url}">'
            '<meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">')


def addresses(site, home, place, question):
    """주소 -> 그 주소의 HTML. place와 question은 build.py가 쪽을 그리는 함수다."""
    pages = {"": place(home, True)}
    for p in site["places"]: pages[f"p/{p['slug']}/"] = place(p)
    for q in site["questions"]: pages[f"q/{q}/"] = question(q)
    return pages


def save(dist, base, pages):
    for path, html in pages.items():
        (dist / path).mkdir(parents=True, exist_ok=True); (dist / path / "index.html").write_text(html)
    urls = "".join(f"<url><loc>{base}/{urllib.parse.quote(path)}</loc></url>" for path in pages)
    (dist / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + "</urlset>")
