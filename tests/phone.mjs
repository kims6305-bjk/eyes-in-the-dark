// 일곱 휴대폰 크기에서 실제로 재서 docs/phone.md를 쓴다. 기준을 벗어나면 실패한다.  node tests/phone.mjs 주소
import { createRequire } from "module"; import { writeFileSync } from "fs"; const { chromium } = createRequire(process.env.PLAYWRIGHT_ROOT || import.meta.url)("playwright");
const base = process.argv[2] || "http://127.0.0.1:8000/", b = await chromium.launch(), A = [], B = [];
for (const [w, h] of [[320, 568], [360, 640], [360, 740], [375, 667], [390, 844], [412, 915], [430, 932]]) {
  const p = await (await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true })).newPage(); await p.goto(base); await p.evaluate(() => document.fonts.ready);
  const m = () => p.evaluate(w => { const r = q => document.querySelector(q).getBoundingClientRect(), seen = e => e.offsetParent && e.getBoundingClientRect().height, T = [...document.querySelectorAll("button, .btn, .call, input:not([type=radio]), .chips a, .cite a")].filter(seen).map(e => e.getBoundingClientRect().height);
    const F = [...document.querySelectorAll("p, a, b, span, li, button, label, small")].filter(e => seen(e) && !e.closest(".rest") && [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())).map(e => parseFloat(getComputedStyle(e).fontSize));
    const G = r("#ground"), chin = Math.min(...[...document.querySelectorAll('.eye use[href$="-shape"]')].map(u => u.getBoundingClientRect()).filter(q => q.top < G.bottom - 4).map(q => G.bottom - q.bottom));   // 턱에서 바닥 끝까지. 음수면 잘린 것
    const cut = [...document.querySelectorAll(".eye .steps")].filter(s => getComputedStyle(s).visibility !== "hidden").map(s => s.getBoundingClientRect()).filter(q => q.bottom > G.top + 1 && q.top < G.top - 1).length;   // 물결에 걸려 반만 보이는 발자국
    return { cut, chin, over: document.documentElement.scrollWidth - w, night: Math.round(r("#night").top), thumb: Math.round(r("#go-end").top), high: Math.round(r("#go-end").height), gap: Math.round(innerHeight - r("#go-end").bottom), lines: Math.round(r("h1").height / parseFloat(getComputedStyle(document.querySelector("h1")).lineHeight)), board: Math.round(document.querySelector(".ais a").getBoundingClientRect().top), tap: Math.round(Math.min(...T)), font: Math.min(...F) } }, w);
  const a = await m(); await p.fill("[name=me]", "보리"); await p.click("#hail button"); await p.waitForTimeout(2600);
  // 한 번 부른 뒤, 물러난 뒤, 다가온 뒤 모두 부르기 단추 가운데를 누르면 부르기가 눌린다(막대의 놓쳤어요가 아니라)
  const free = () => p.evaluate(() => { const q = document.querySelector("#hail button").getBoundingClientRect(), t = document.querySelector("#thumb").getBoundingClientRect(); return !!document.elementFromPoint(q.x + q.width / 2, q.y + q.height / 2)?.closest("#hail") && q.bottom <= t.top + 1 });
  if (!await p.evaluate(() => eyes.length > 1 && eyes.every((b, i) => { const r = b.querySelector('[href$="-shape"]').getBoundingClientRect(); return nearest(r.x + r.width / 2, r.y + r.height / 2) === i }))) throw Error(`${w}x${h} 누른 얼굴과 다른 동물이 열림`);
  if (!await free()) throw Error(`${w}x${h} 부른 뒤 부르기 단추가 막대에 가림`);
  const [hid, all] = await p.evaluate(() => { const bar = document.querySelector("#thumb").getBoundingClientRect().top, E = [...document.querySelectorAll(".eye")]; return [E.filter(e => { const r = e.getBoundingClientRect(); return r.top + r.height * .62 > bar }).length, E.length] }); if (hid) throw Error(`${w}x${h} 단추에 가린 눈 ${hid}/${all}`);
  await p.evaluate(() => scrollTo({ top: 0, behavior: "instant" })); await p.waitForTimeout(500); const c = await m();
  if (a.cut || c.cut || a.chin < 0 || c.chin < 0 || a.over > 0 || c.over > 0 || a.thumb !== c.thumb || a.lines > 2 || a.tap < 44 || a.font < 14 || a.high < 48) throw Error(`${w}x${h} ${JSON.stringify([a, c])}`);
  // 여행을 담고 다시 연 화면. 소식이 가장 길 때(떠나기 전날, 새로 온 동물, 떠난 동물)도 동물이 처음 온 화면의 80%보다 작아지지 않는다. 소식이 두 줄이면(사흘 전) 폭 360px부터 이름 칸도 막대 위에 있다
  const page = await (await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true })).newPage(); await page.goto(base); await page.evaluate(() => document.fonts.ready); const big = q => q.evaluate(() => { const G = document.querySelector("#ground").getBoundingClientRect(), L = [...document.querySelectorAll('.eye use[href$="-shape"]')].map(u => u.getBoundingClientRect()).filter(r => r.bottom <= G.bottom + 1 && r.top >= G.top); return { face: Math.max(0, ...L.map(r => r.width)), free: Math.round(document.querySelector("#thumb").getBoundingClientRect().top - document.querySelector("#hail").getBoundingClientRect().bottom), news: Math.round(document.querySelector("#fresh").getBoundingClientRect().height) } }), one = await big(page);
  for (const n of [3, 1]) { await page.evaluate(n => { const F = D.fate, W = Object.keys(F).filter(i => F[i] === "wait"), E = Object.keys(F).filter(i => F[i] === "gone"), t = new Date(Date.now() + n * 864e5 - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10); localStorage.clear(); localStorage.setItem("eyes:" + D.slug, JSON.stringify(n === 1 ? [...W.slice(2), E[0]] : W)); localStorage.setItem("me", JSON.stringify("보리")); localStorage.setItem("trip", JSON.stringify({ slug: D.slug, day: t, answers: D.answers })) }, n); await page.reload(); await page.waitForTimeout(700); const two = await big(page); if (process.env.SHOW) console.log(`${w}x${h}`, n, JSON.stringify([one, two])); else if (!two.news || two.face < one.face * .8 || (n === 3 && w > 350 && two.free < 0)) throw Error(`${w}x${h} 다시 연 화면 ${JSON.stringify([one, two])}`) }
  await page.context().close(); A.push(`| ${w}x${h} | ${a.lines}줄 | ${a.night} | ${a.board} | ${a.thumb} / ${c.thumb} | ${a.high} | ${a.gap} |`); B.push(`| ${w}x${h} | ${a.over} | ${a.tap} | ${a.font} | ${Math.round((h - a.night) / h * 100)}% | ${hid} / ${all} |`); await p.context().close();
}
// 눕힌 휴대폰: 기다리는 동물과 이름 칸이 첫 화면에 함께 있고 옆으로 넘치지 않는다
for (const [w, h] of [[667, 375], [740, 360], [844, 390]]) { const p = await (await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true })).newPage(); await p.goto(base); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400); const r = await p.evaluate(w => { const bar = document.querySelector("#thumb").getBoundingClientRect().top, F = [...document.querySelectorAll('.eye use[href$="-shape"]')].map(u => u.getBoundingClientRect()); return innerWidth === w && document.querySelector("#hail").getBoundingClientRect().bottom <= bar && F.length > 0 && F.every(q => q.top >= 0 && q.bottom <= bar && q.left >= 0 && q.right <= w) }, w); if (!r) throw Error(`${w}x${h} 눕힌 화면에서 동물이나 이름 칸이 밀림`); await p.context().close() }
writeFileSync(new URL("../docs/phone.md", import.meta.url), `# 휴대폰 화면을 잰 기록

\`node tests/phone.mjs\`가 첫 화면을 일곱 크기로 열어 재고 이 파일을 씁니다. 크기를 맞춘 Chromium에서 쟀고, 실제 갤럭시 노트9에서 확인한 것은 [device.md](device.md)에 따로 있습니다.

## 자리

| 화면 크기 | 제목 | 밤 풍경의 위(px) | 첫 GenRank.com 원문 링크 위(px) | 엄지 단추의 위: 처음 / 이름을 부른 뒤(px) | 엄지 단추 높이(px) | 단추와 화면 끝 사이(px) |
|---|---|---|---|---|---|---|
${A.join("\n")}

## 넘침과 크기

| 화면 크기 | 옆으로 넘친 폭(px) | 가장 낮은 단추와 칸(px) | 가장 작은 글자(px) | 밤 풍경이 첫 화면에서 차지하는 몫 | 이름을 부른 뒤 단추에 가린 눈 / 모두 |
|---|---|---|---|---|---|
${B.join("\n")}

옆으로 넘치거나, 제목이 두 줄을 넘거나, 이름을 부른 뒤 엄지 단추가 움직이거나 돌아본 눈이나 부르기 단추를 하나라도 가리거나, 발자국이 물결에 반쯤 잘리거나, 단추가 44px보다 낮거나, 글자가 14px보다 작으면 이 명령이 실패합니다. 문장 안에 든 글자 링크의 높이는 빼고 쟀습니다.

규칙은 [static/phone.css](../static/phone.css) 한 파일에 있습니다.
`); console.log("일곱 크기 통과"); await b.close();
