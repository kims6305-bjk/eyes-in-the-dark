"""장소마다, 질문마다 따로 열리는 주소를 만든다. 주소 하나가 완성된 HTML 파일 하나다.

/                첫 화면
/p/<장소>/       AI가 추천한 장소마다 한 쪽. 예: /p/담양-죽녹원/
/q/<질문>/       GenRank.com 질문마다 한 쪽. 예: /q/beaches-families-ko/
/sitemap.xml     위의 주소 모두
"""
import urllib.parse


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
