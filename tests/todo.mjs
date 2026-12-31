// 결과 바로 아래의 할 일 넷과, 놓쳤을 때 이어지는 길·병원·AI 비서·다시 확인 알림을 눌러 본다. node tests/todo.mjs [주소]
import { createRequire } from "module"; import { readFileSync } from "node:fs"; const { chromium } = createRequire(process.env.PLAYWRIGHT_ROOT || import.meta.url)("playwright");
const base = process.argv[2] || "http://127.0.0.1:8000/", b = await chromium.launch(), S = JSON.parse(readFileSync(new URL("../shared/site.json", import.meta.url), "utf8")), C = S.places.find(p => p.slug === "제주-협재해수욕장").center; let n = 0;
const ok = (c, m) => { if (!c) { console.error("실패", m); process.exit(1) } n++ };
for (const [w, h] of [[320, 568], [360, 740], [390, 780], [430, 932], [667, 375], [1280, 800]]) {
  const x = await b.newContext({ viewport: { width: w, height: h }, isMobile: w < 1000, hasTouch: w < 1000, acceptDownloads: true }); await x.addInitScript(() => { navigator.canShare = () => true; navigator.share = async d => { window.SHARED = await d.files[0].text(); window.KIND = d.files[0].name } });
  const p = await x.newPage(); p.setDefaultTimeout(5000); await p.goto(base); await p.waitForFunction(() => window.READY); await p.evaluate(() => document.fonts.ready);
  ok(await p.locator(".todo a").count() === 4, `${w} 결과 아래 할 일이 넷`);
  await p.fill("[name=me]", "보리"); await p.click("#hail button"); await p.waitForTimeout(2600); await p.click("#go-end"); await p.waitForTimeout(1500);
  const r = await p.evaluate(() => { const E = document.querySelector("#end").getBoundingClientRect(), L = [...document.querySelectorAll(".todo a")].map(a => { const q = a.getBoundingClientRect(); return { top: q.top, bottom: q.bottom, h: q.height, cut: a.scrollWidth > a.clientWidth + 1, right: q.right, hit: document.elementFromPoint(q.x + q.width / 2, q.y + q.height / 2) === a } }); return { end: E.bottom, L, w: innerWidth, sw: document.documentElement.scrollWidth, h: innerHeight } });
  ok(r.w === w && r.sw <= w, `${w} 옆으로 넘치지 않음 ${JSON.stringify(r)}`); ok(r.L.every(q => q.h >= 44 && !q.cut && q.right <= w && q.top >= r.end), `${w} 단추 44px 이상, 글자 안 잘림 ${JSON.stringify(r)}`); if (h > 500) ok(r.L.every(q => q.bottom <= h && q.hit), `${w} 결과를 읽은 화면에서 바로 눌림 ${JSON.stringify(r)}`);
  ok(await p.locator(".todo a").first().getAttribute("href") === `tel:${C.tel}`, `${w} 첫 단추는 센터 전화`);
  await p.click('.todo a[href="#nametag"]'); await p.waitForTimeout(900); ok(await p.locator("#nametag [name=tel]").evaluate(e => { const q = e.getBoundingClientRect(); return q.top >= 0 && q.bottom <= innerHeight || innerHeight < 400 }), `${w} QR 이름표는 이름표 칸으로`);
  await p.click('.todo a[href="#trip"]'); await p.waitForTimeout(900); ok(await p.locator("[name=day]").evaluate(e => { const q = e.getBoundingClientRect(); return q.top >= 0 && q.bottom <= innerHeight }), `${w} 전날 알림은 떠나는 날 칸으로`);
  await p.click('.todo a[href="#post"]'); await p.waitForTimeout(900); ok(await p.locator("#post").isVisible(), `${w} 찾는 글이 열림`);
  const way = await p.locator("#way a").evaluateAll(L => L.map(a => decodeURIComponent(a.href))); ok(way.length === 2 && way[0].startsWith("https://map.kakao.com/link/search/") && way[0].includes(C.addr.split(" (")[0]) && way[1].endsWith("동물병원"), `${w} 센터 가는 길과 가까운 동물병원 ${way}`);
  await p.fill("[name=look]", "갈색 푸들"); await p.click("#ask"); await p.waitForFunction(() => window.KIND === "lost-dog.txt"); const t = await p.evaluate(() => window.SHARED); ok(["갈색 푸들", C.name, C.tel, C.addr, "가는 길", "동물병원", " 아침 9시에 센터", "분실 신고", "먼저 보여 줘"].every(k => t.includes(k)), `${w} AI 비서에게 보낼 부탁 ${t}`);
  const [d] = await Promise.all([p.waitForEvent("download"), p.click("#again")]), i = readFileSync(await d.path(), "utf8"), z = new Date(); if (z.getHours() >= 9) z.setDate(z.getDate() + 1); const day = `${z.getFullYear()}${String(z.getMonth() + 1).padStart(2, "0")}${String(z.getDate()).padStart(2, "0")}`;
  ok(i.includes(`DTSTART:${day}T090000\r\n`) && i.includes(C.tel) && i.includes("BEGIN:VALARM"), `${w} 내일 아침 9시 알림 ${i}`); ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${w} 찾는 글에서도 안 넘침`);
  if (process.argv[3]) { await p.screenshot({ path: `${process.argv[3]}/post${w}.png` }); await p.evaluate(() => document.querySelector(".tabs").scrollIntoView()); await p.waitForTimeout(700); await p.screenshot({ path: `${process.argv[3]}/todo${w}.png` }) } await x.close();
}
console.log("할 일 통과", n); await b.close();
