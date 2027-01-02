"use strict";
const D = JSON.parse(document.getElementById("d").textContent), $ = i => document.getElementById(i);
const store = { get: k => { try { return JSON.parse(localStorage.getItem(k)) } catch { return null } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true } catch { return false } } };
const night = $("night"), ground = $("ground"), torch = $("torch"), eyes = [...document.querySelectorAll(".eye")].sort((a, b) => a.dataset.i - b.dataset.i), url = s => D.up + "p/" + encodeURIComponent(s) + "/";
const ko = d => `${+d.slice(4, 6)}월 ${+d.slice(6, 8)}일`;
const H = +ground.dataset.h; let x = 195, y = 120;

function shine(nx, ny) {
  x = Math.max(20, Math.min(370, nx)); y = Math.max(20, Math.min(H - 10, ny));
  torch.setAttribute("cx", x); torch.setAttribute("cy", y);
  for (const b of eyes) b.classList.toggle("on", b.classList.contains("kept") || Math.hypot(parseFloat(b.style.left) * 3.9 - x, parseFloat(b.style.top) * H / 100 - y) < 62);
}
const field = ground.firstElementChild, at = ev => { const r = field.getBoundingClientRect(); shine((ev.clientX - r.left) / r.width * 390, (ev.clientY - r.top) / r.height * H) };
ground.addEventListener("pointermove", at); ground.addEventListener("pointerdown", at);
// 처음에는 모두 어둠 속에서 딴 데를 본다. 부르거나 불빛을 끌어야 이쪽을 본다

const NS = "http://www.w3.org/2000/svg";
// 털색: art.py의 fur()와 같은 표
const FUR = [[/흰|백색|하얀|아이보리|크림|화이트/, "#f3ead6"], [/검|흑|블랙/, "#4a5258"], [/갈|황|노란|브라운|초코|베이지|치즈/, "#c98a3c"], [/회|은색|그레이|고등어/, "#93a0ab"]];
function fur(svg, words) {
  words = words.replace(/\S*\s?(목줄|목걸이|하네스|인식표)/g, "");  // 목줄 색은 털색이 아니다
  const hit = FUR.map(([p, c]) => [words.search(p), c]).filter(h => h[0] >= 0).sort((a, b) => a[0] - b[0]);
  if (hit.length) { svg.style.setProperty("--fur", hit[0][1]); svg.style.setProperty("--ear", (hit[1] || hit[0])[1]) }
  return svg;
}
const STRAP = [[/빨|적색|레드/, "#d8432f"], [/파란|파랑|청|블루|하늘/, "#3f7fd0"], [/노란|노랑|옐로/, "#e3b62f"], [/초록|녹색|연두/, "#4f9a55"], [/분홍|핑크/, "#e08aa5"], [/검|블랙/, "#20262b"], [/흰|하얀/, "#efe9d8"], [/보라/, "#8a63b5"], [/주황/, "#e07f35"]];
const strap = words => { const m = words.replace(/[^\s,]*\s?(목줄|목걸이|하네스|인식표)[은는이가도]?\s*(없|안 |미착용)\S*/g, "").match(/(\S*\s?\S*)\s?(목줄|목걸이|하네스|인식표)/); return m && (STRAP.find(([p]) => p.test(m[1])) || [0, "#b98a5a"])[1] };
const use = (id, cls) => { const u = document.createElementNS(NS, "use"); u.setAttribute("href", "#" + id); if (cls) u.setAttribute("class", cls); return u };
function svg(box, ...parts) { const s = document.createElementNS(NS, "svg"); s.setAttribute("viewBox", box); s.setAttribute("class", "pair"); s.append(...parts.filter(Boolean)); return s }
// 눈 카드와 찾는 글의 얼굴. 목줄은 기록이나 적은 글에 있을 때만 그린다
function pair(kind, tag) { const c = tag && use("collar"); if (c) c.style.setProperty("--collar", tag); return svg("0 0 100 114", c, use(kind === "고양이" ? "cat-face" : "dog-face")) }
// 이름을 부르면 눈들이 차례로 켜지며 돌아본다. 소리는 크기만 재고 저장하지도 보내지도 않는다
const hail = $("hail"), hint = document.querySelector(".hint"), wait = Object.values(D.fate).filter(f => f === "wait").length; let called = !hail;
const cry = n => { const c = n.charCodeAt(n.length - 1) - 0xac00; return n + (c < 0 || c > 11171 ? "" : c % 28 ? "아" : "야") + "!" };
function call(name) {
  called = true; night.classList.add("rang"); $("go-end").textContent = "어떻게 됐을까요"; if (name) { $("sheet").elements.pet.value = $("nametag").elements.pet.value = name; $("nametag").oninput(); hail.elements.me.value = name; store.set("me", name) }
  const all = Object.values(D.fate), home = all.filter(f => f === "home").length, big = s => Object.assign(document.createElement("b"), { textContent: s });
  const lead = document.querySelector(".where .lead");  // 띠의 결론 한 문장이 바뀐다: GenRank.com 답에 없던 것을 구조 기록이 이어 말한다
  lead.replaceChildren(...(D.lost ? ["구조된 "] : ["AI 답 ", big(`${D.answers}편`), "에 없던 이야기", document.createElement("br")]), big(`${all.length}마리`), " 중 집에 간 건 ", Object.assign(big(`${home}마리`), { className: "back" }));
  lead.setAttribute("role", "status"); hint.replaceChildren(...(name ? [Object.assign(big(`“${cry(name)}”`), { className: "cry" }), " 부르는 소리에 "] : ["부르는 소리에 "]), D.town + " ", ...(wait > eyes.length ? [`${wait}마리 가운데 `] : []), big(`${eyes.length}마리`), "가 돌아봤습니다", ...(dogs.length ? [". ", Object.assign(document.createElement("span"), { className: "again", textContent: "한\u00a0번\u00a0더 불러 보세요" })] : [])); hint.setAttribute("role", "status");
  eyes.forEach((b, i) => setTimeout(() => b.classList.add("kept", "on", "turn"), matchMedia("(prefers-reduced-motion:reduce)").matches ? 0 : 120 + i * 70));
  lastName = name; hush(9000); rest = null; setTimeout(reveal, 350);
}
// 낮은 휴대폰은 부르기 전에 앞줄 얼굴만 보인다. 부르면 무리가 다 펴지니, 이름 칸까지 단추 위로 올리되 바뀐 결론(집에 간 건 N마리)은 화면에 남긴다. 그래도 모자라면 이름 칸이 먼저다. 낮은 컴퓨터 화면은 동물이 이름 칸 아래에 있어 둘 가운데 더 낮은 쪽을 본다
let rest = null;   // 우리가 멈춰 둔 자리. 그 뒤에 사람이 화면을 움직였으면 저절로 다시 움직이지 않는다
function reveal() {
  if (calling()) place(false);
  if (rest !== null && Math.abs(scrollY - rest) > 4) return;
  const need = Math.max(hail.getBoundingClientRect().bottom, ground.getBoundingClientRect().bottom, document.querySelector(".near .tag")?.getBoundingClientRect().bottom ?? 0) - $("thumb").getBoundingClientRect().top, T = [".fold > h1", ".where", ".where .lead"].map(q => document.querySelector(q).getBoundingClientRect().top - (q === ".where" ? 0 : 4)), d = need > 0 ? T.find(t => t >= need) ?? need : 0; rest = scrollY + Math.max(0, d);  // 글줄 가운데서 멈추지 않는다
  if (d > 0) { hold = performance.now() + 900; scrollBy({ top: d, behavior: still ? "auto" : "smooth" }) }
}
// 겁먹은 개는 불러도 달아날 수 있다는 수색 전문가의 조언을 옮긴 장면. 또 부르면 개들이 물러나고, 가만히 있으면 다가온다. 고양이는 움직이지 않는다
const dogs = eyes.filter((b, i) => D.eyes[i].kind === "개"); let quiet = 0, lastName = "";
const hush = ms => { clearTimeout(quiet); if (dogs.length) quiet = setTimeout(come, ms) };
function flee() { if (!dogs.length) { hint.textContent = "고양이는 더 불러도 그 자리에 있습니다. 눈을 누르면 발견된 자리가 나옵니다"; return } night.classList.remove("near"); night.classList.add("flee"); hint.textContent = "개들이 물러났습니다. 이번에는 부르지 말고 가만히 기다려 보세요"; hush(3500); reveal() }
function come() {
  night.classList.remove("flee"); night.classList.add("near"); const b = dogs[0], v = D.eyes[eyes.indexOf(b)];
  if (!b.querySelector(".tag")) b.append(Object.assign(document.createElement("span"), { className: "tag" + (parseFloat(b.style.left) > 60 ? " r" : parseFloat(b.style.left) < 30 ? " l" : ""), textContent: `${ko(v.day)} 발견 ` })), b.querySelector(".tag").append(Object.assign(document.createElement("b"), { textContent: "자세히 보기", onanimationend: ev => ev.target.closest("svg").remove() })), b.querySelector(".tag b").append($("cal").querySelector("svg").cloneNode(true));   // 달력 단추와 같은 도는 빛 세 바퀴
  hint.replaceChildren("가만히 있으니 다가옵니다. ", Object.assign(document.createElement("b"), { textContent: "겁먹은 개는 불러도 달아날 수 있으니" }), " 보이면 부르지 말고 앉으세요"); reveal();
}
// 데리러 가기: 폰을 바닥에 내려놓으면 폰이 이 동네에서 실제로 구조된 그 개가 된다. 옆을 두드리기, 큰 소리, 덥석 집기에 달아난다
// ponytail: 폴드7 한 대, 바닥 한 곳에서 잰 고정 문턱값. 두드림 0.65~2.0, 살살 들기 5.2까지, 덥석 12.6. 발 구르기는 0이라 쓰지 않는다
const FEEL = { still: .35, step: .5, grab: 7, lift: 1.6, loud: .16, hold: 900, turn: 1, flat: 3.4 }, lair = $("lair"); let G = null;
const mk = (t, x, c, f) => Object.assign(document.createElement(t), { textContent: x, ...(c && { className: c }), ...(f && { type: "button", onclick: f }) });
const shake = x => { if (G && !matchMedia("(prefers-reduced-motion:reduce)").matches) { G.mute = performance.now() + [x].flat().reduce((a, b) => a + b) + 80; navigator.vibrate?.(x) } };   // 제 진동을 두드림으로 듣지 않는다
function leave() { if (!G) return; clearInterval(G.breath); clearTimeout(G.wait); clearTimeout(G.hug); removeEventListener("devicemotion", sense); navigator.vibrate?.(0); G.mic?.(); G.lock?.release().catch(() => {}); G = null }
function shutLair() { const back = G?.back ?? lair.back; leave(); lair.hidden = true; back?.focus({ preventScroll: true }) }
function scare(n, why) { if (G?.on !== "wild") return; G.fear = Math.min(100, G.fear + n); G.why[why] = (G.why[why] || 0) + n; $("lair-fear").value = G.fear; if (G.fear >= 100) caught(false) }
function sense(ev) {
  if (!G) return; const ok = a => a && a.x != null ? a : null, a = ok(ev.acceleration), r = ok(ev.accelerationIncludingGravity); if (!a && !r) return; G.felt = true; let m; const t = G.heard = performance.now(), muted = t < (G.mute || 0);
  const z = a || r, k = Math.hypot(z.x, z.y, z.z); G.base = G.base == null ? k : a ? Math.min(k, G.base * .99 + k * .01) : G.base * .95 + k * .05; m = Math.abs(k - G.base);   // 노트9는 가만히 둬도 0.32가 나온다. 폰마다 다른 치우침을 뺀다
  const w = ev.rotationRate, turn = w?.alpha != null && Math.hypot(w.alpha, w.beta, w.gamma) > FEEL.turn;   // 폴드7 실측: 바닥 0.14도 이하, 손 1.4도쯤
  if (G.on === "down") { if (m > FEEL.still || turn || r && Math.hypot(r.x, r.y) > FEEL.flat) G.calm = t;   // 손에 들고 안내를 읽는 동안에는 시작하지 않는다
    if (r) G.flat = [r.x, r.y]; if (t - G.calm > 2500) wild(); return }
  if (G.on !== "wild") return; const tilt = r && G.flat ? Math.hypot(r.x - G.flat[0], r.y - G.flat[1]) : 0;   // 기운 바닥도 평평하게 본다
  if (m > FEEL.grab) return scare(100, "덥석 집었습니다");
  // 손에 들렸나: 기울거나 떨리는 시간의 몫. 두드리면 흔들렸다 멎지만 손은 계속 떨린다
  const dt = Math.min(100, t - (G.then || t)); G.then = t; G.hand += ((tilt > FEEL.lift || turn ? 1 : 0) - G.hand) * (1 - Math.exp(-dt / 400));
  if (G.hand > .8) { G.up ||= t; if (t - G.up > FEEL.hold) return caught(true) } else G.up = 0;
  // 두드림: 짧게 튀고 곧 잠잠해진다. 길게 이어지면 들어 올리는 중이다
  if (m > FEEL.step && !muted) { G.hit ||= t; G.last = t } else if (G.hit && t - G.last > 80) { const short = G.last - G.hit < 250; G.hit = 0; if (short && !G.up) scare(22, "옆을 두드렸습니다") }
}
function wild() {
  Object.assign(G, { on: "wild", fear: 0, why: {}, last: 0, hit: 0, hand: 0, then: 0, up: 0, at: performance.now() }); $("lair-say").replaceChildren(mk("strong", "세 걸음 물러나세요"), "이제 놀라지 않게 데리러 오세요."); shake([60, 300, 60, 300, 60]);
  G.breath = setInterval(() => { shake([25, 120, 25]); G.fear = Math.max(0, G.fear - 2); $("lair-fear").value = G.fear }, 1400);
}
async function listen(g) {
  let s; try { s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }) } catch { return }
  if (G !== g) return s.getTracks().forEach(x => x.stop()); let c; try { c = new AudioContext(); const n = c.createAnalyser(), b = new Float32Array(n.fftSize); c.createMediaStreamSource(s).connect(n); const id = setInterval(() => { n.getFloatTimeDomainData(b); if (Math.sqrt(b.reduce((a, x) => a + x * x, 0) / b.length) > FEEL.loud) scare(4, "목소리가 컸습니다") }, 100); g.mic = () => { clearInterval(id); s.getTracks().forEach(x => x.stop()); c.close() } } catch { s.getTracks().forEach(x => x.stop()); c?.close() }
}
function fetchDog(i, back) {
  leave(); const v = D.eyes[i], g = G = { on: "down", i, calm: performance.now(), back }; lair.back = back; lair.classList.remove("ran", "held"); delete lair.dataset.end; $("lair-fear").value = 0; $("lair-bar").hidden = false;
  $("lair-dog").replaceChildren(eyes[i].querySelector("svg").cloneNode(true)); $("lair-say").replaceChildren(mk("strong", "폰을 바닥에 내려놓으세요"), `이제 이 폰이 ${ko(v.day)} ${D.town}에서 발견된 개입니다. 옆을 자꾸 두드리거나, 크게 부르거나, 덥석 집으면 달아납니다.`);
  const stop = mk("button", "그만하기", "", shutLair); $("lair-acts").replaceChildren(stop); lair.hidden = false; stop.focus({ preventScroll: true });
  let ask; try { ask = DeviceMotionEvent.requestPermission?.() } catch {} addEventListener("devicemotion", sense); navigator.wakeLock?.request("screen").then(w => G === g ? g.lock = w : w.release()).catch(() => {});
  Promise.resolve(ask).catch(() => {}).then(() => { if (G !== g) return; g.calm = performance.now(); g.asking = true; const heard = listen(g).finally(() => { g.asking = false; g.calm = performance.now() });
    Promise.race([heard, new Promise(r => setTimeout(r, 8000))]).then(() => { if (G === g) { const t0 = performance.now(); g.wait = setInterval(() => { const t = performance.now(); if (G !== g || g.on !== "down") clearInterval(g.wait); else if (t - Math.max(t0, g.heard || 0) > 1500 || t - t0 > 15000) byHand() }, 250) } }) });   // 신호가 없거나 끊겼거나, 15초가 지나도 못 내려놓았을 때
}
// 움직임 센서가 없거나 막혔을 때: 손을 얹고 기다린다
function byHand() {
  clearInterval(G.wait); removeEventListener("devicemotion", sense); wild(); $("lair-say").replaceChildren(mk("strong", "가만히 손을 얹어 주세요"), "3초 동안 떼지 않으면 마음을 놓습니다."); const g = G, b = mk("button", "여기에 손 얹기", "btn hug"), off = () => { if (G === g && g.hug) { clearTimeout(g.hug); g.hug = 0; scare(35, "금방 손을 뗐습니다") } }, on = () => { g.hug ||= setTimeout(() => { if (G === g) caught(true) }, 3000) };
  b.type = "button"; b.onpointerdown = ev => { ev.preventDefault(); try { b.setPointerCapture(ev.pointerId) } catch {} on() }; b.onblur = off; b.onpointerup = b.onpointercancel = b.onkeyup = off; b.onkeydown = ev => { if (ev.key === " " || ev.key === "Enter") { ev.preventDefault(); on() } }; b.onclick = ev => { if (!ev.detail) caught(true) }; b.oncontextmenu = ev => ev.preventDefault(); $("lair-acts").prepend(b); b.focus({ preventScroll: true });
}
function caught(ok) {
  if (G?.on !== "wild") return; const { i, at, why, back } = G, v = D.eyes[i], s = Math.max(1, Math.round((performance.now() - at) / 1000)), top = Object.entries(why).sort((a, b) => b[1] - a[1])[0]?.[0]; leave(); if (!matchMedia("(prefers-reduced-motion:reduce)").matches) navigator.vibrate?.(ok ? 80 : [300, 80, 500]);
  lair.classList.add(ok ? "held" : "ran"); lair.dataset.end = ok ? "ok" : top; $("lair-bar").hidden = true;
  const ai = !D.answers ? "" : D.lost ? "놓쳤을 때를 말한 AI 답은 드뭅니다." : `이곳을 권한 AI 답 ${D.answers}편 중 놓쳤을 때를 말한 답은 0편입니다.`;
  $("lair-say").replaceChildren(mk("strong", ok ? `${s}초 만에 안겼습니다` : `${s}초 만에 달아났습니다`), (ok ? "천천히, 낮게, 조용히. 진짜로 놓쳤을 때도 이렇게 합니다." : `${top}. 겁먹은 개는 아는 사람이 불러도 달아날 수 있습니다.`), mk("span", ai));
  const again = mk("button", "다시 데리러 가기", ok ? "" : "btn", () => fetchDog(i, back)), watchIt = palBtn(mk("button", "", ok ? "btn" : ""), i), say = `이 폰이 길 잃은 개입니다. 놀라게 하지 않고 데려올 수 있나요? 저는 ${s}초 만에 ${ok ? "데려왔습니다" : "놓쳤습니다"}. ${location.href.split(/[?#]/)[0]}`;
  watchIt.type = "button"; const send = mk("button", "친구에게 시켜 보기", "", async () => { try { if (navigator.share) return await navigator.share({ text: say }); await navigator.clipboard.writeText(say); send.textContent = "글을 복사했습니다" } catch (er) { if (er.name !== "AbortError") send.textContent = "보내지 못했습니다" } });
  $("lair-acts").replaceChildren(...(ok ? [watchIt, again] : [again, watchIt]), send, mk("button", "닫기", "", shutLair)); $("lair-acts").firstChild.focus({ preventScroll: true });
}
document.addEventListener("visibilitychange", () => { if (document.hidden && G && !G.asking) shutLair() });   // 마이크를 처음 허락하는 창이 뜨면 쪽이 잠깐 가려진다. 그때는 닫지 않는다
 addEventListener("keydown", ev => { if (ev.key === "Escape" && !lair.hidden) { ev.stopImmediatePropagation(); shutLair() } }, true);
// 목줄 잡기: 누르고 있는 동안만 쥔다. 글이 끝나면 누구나 놓친다
const grip = $("grip"), slipBox = $("slip"); let held = null;
function hold2() {
  if (held || !slipBox) return; const R = [...new Set([...document.querySelectorAll(".told q")].map(q => q.textContent.trim()))].join(" "), W = R.split(/\s+/).slice(0, 48), line = $("rope").firstElementChild, dog = $("rope").lastElementChild, calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
  slipBox.classList.remove("lost"); slipBox.hidden = false; const sec = document.createElement("strong"); sec.textContent = "0.0초"; $("leash").replaceChildren(Object.assign(document.createElement("p"), { textContent: "목줄을 잡고 있습니다. 손을 떼지 마세요" })); sec.setAttribute("aria-hidden", "true"); $("leash").firstChild.prepend(sec); $("pulled").textContent = "";
  held = { at: performance.now(), n: 0, buzz: 0 };
  const step = now => { if (!held) return; const s = Math.max(0, now - held.at) / 1000; sec.textContent = s.toFixed(1) + "초"; const k = Math.min(1, s / 12), n = Math.min(W.length, Math.floor(s * 4) + 1);
    if (n !== held.n) $("pulled").textContent = W.slice(0, held.n = n).join(" ");
    const pull = calm ? 0 : Math.max(0, Math.sin(s * 5)) * (10 + 60 * k), X = 195 + pull * Math.sin(s * 1.7), Y = 120 - 45 * k - pull * .3; line.setAttribute("d", `M195 252 Q${195 + pull} ${210 + (1 - k) * 50} ${X} ${Y + 50}`); dog.setAttribute("transform", `translate(${X} ${Y})`);
    if (!calm && s - held.buzz > .9 - .6 * k) { held.buzz = s; navigator.vibrate?.(40 + 120 * k) }
    if (s >= 12) letGo(true); else held.raf = requestAnimationFrame(step) };
  held.raf = requestAnimationFrame(step);
}
function letGo(out) {
  if (!held) return; const s = Math.max(.1, (performance.now() - held.at) / 1000).toFixed(1); cancelAnimationFrame(held.raf); held = null; navigator.vibrate?.(0);
  slipBox.classList.add("lost"); $("rope").firstElementChild.setAttribute("d", "M195 252 Q150 230 205 210 T190 170"); $("rope").lastElementChild.setAttribute("transform", "translate(320 40) scale(.45)");
  $("pulled").textContent = $("pulled").textContent.replace(/[.!?]*$/, "") + " …"; const who = hail?.elements.me.value.trim() || "우리 개", el = (t, x, f) => Object.assign(document.createElement(t), { textContent: x, ...(f ? { type: "button", onclick: f } : {}) }), p = el("p", "");
  p.append(el("strong", `${s}초 만에 놓쳤습니다`), D.lost ? "AI 답 대부분은 여기까지입니다." : `AI 답 ${D.answers}편은 여기까지입니다. 놓친 뒤를 말한 답은 0편입니다.`);
  const shut = f => () => { slipBox.hidden = true; f?.() }, go = el("button", hail ? "이름을 불러 보기" : "놓쳤을 때 할 일 보기", shut(() => hail ? hail.elements.me.focus() : $("go-lost").click())), say = `${D.name}에서 ${who} 목줄을 ${s}초 잡았습니다. 몇 초 버티나요? ${location.href.split(/[?#]/)[0]}`, send = el("button", "친구에게 도전 보내기", async () => { try { if (navigator.share) return await navigator.share({ text: say }); await navigator.clipboard.writeText(say); send.textContent = "글을 복사했습니다" } catch (er) { if (er.name !== "AbortError") send.textContent = "보내지 못했습니다" } });
  const chase = dogs.length && el("button", "폰을 내려놓고 데리러 가기", shut(() => fetchDog(eyes.indexOf(dogs[0]), grip))); (chase || go).className = "btn"; $("leash").replaceChildren(p, chase || go, send, el("button", "닫기", shut(() => grip.focus()))); (chase || go).focus({ preventScroll: true });
}
if (grip) {
  grip.onpointerdown = ev => { if (ev.button) return; ev.preventDefault(); try { grip.setPointerCapture(ev.pointerId) } catch {} hold2() };
  grip.onpointerup = grip.onpointercancel = grip.onblur = () => letGo(); grip.oncontextmenu = ev => ev.preventDefault();
  grip.onkeydown = ev => { if (ev.key === " " || ev.key === "Enter") { ev.preventDefault(); if (!ev.repeat) hold2() } }; grip.onkeyup = ev => { if (ev.key === " " || ev.key === "Enter") { ev.preventDefault(); letGo() } };
  grip.onclick = ev => { if (!ev.detail && !held && slipBox.hidden) { hold2(); setTimeout(letGo, 1500) } };   // 화면 읽기는 누르고 있을 수 없다
  addEventListener("blur", () => letGo()); document.addEventListener("visibilitychange", () => { if (document.hidden) letGo() }); addEventListener("keydown", ev => { if (ev.key === "Escape" && !held && slipBox && !slipBox.hidden) { slipBox.hidden = true; grip.focus() } });
}
async function hear() {
  const b = $("go-end"); let mic;
  try { mic = await navigator.mediaDevices.getUserMedia({ audio: true }) } catch { night.classList.add("said"); hint.textContent = SAY.noMic; hail.elements.me.focus(); return }
  b.textContent = "지금 크게 부르세요"; b.classList.add("ear");
  let ac, an; try { ac = new AudioContext(); an = ac.createAnalyser(); ac.createMediaStreamSource(mic).connect(an); await ac.resume() } catch { mic.getTracks().forEach(x => x.stop()); b.classList.remove("ear"); b.textContent = "소리 내어 부르기"; night.classList.add("said"); hint.textContent = SAY.noMic; return }
  const v = new Float32Array(an.fftSize);
  const t0 = performance.now(); let base = 0, n = 0, loud = 0, ok = false;
  // ponytail: 주변 소리의 세 배를 부르는 소리로 본다. 시끄러운 곳에서 틀리면 이 배수를 고친다
  while (!ok && performance.now() - t0 < 8000) {
    await new Promise(r => setTimeout(r, 40)); an.getFloatTimeDomainData(v); const rms = Math.sqrt(v.reduce((a, x) => a + x * x, 0) / v.length);
    if (n < 6) { base += Math.min(rms, .015) / 6; n++ }  // 누르자마자 불러도 그 소리를 주변 소리로 여기지 않는다
    if (rms > Math.max(.04, base * 3)) loud++; ok = loud >= 2;
  }
  b.classList.remove("ear"); const end = () => { mic.getTracks().forEach(x => x.stop()); ac.close() };
  if (ok) {
    call(hail.elements.me.value.trim());
    // ponytail: 조용해진 뒤 다시 큰 소리가 나면 또 부른 것으로 본다. 시끄러운 곳에서도 끝나게 한 번만 물러난다
    for (let calm = 0, up = 0, t1 = performance.now(); performance.now() - t1 < 8500;) { await new Promise(r => setTimeout(r, 40)); an.getFloatTimeDomainData(v); const rms = Math.sqrt(v.reduce((a, x) => a + x * x, 0) / v.length), high = rms > Math.max(.04, base * 3); if (calm < 12) calm = high ? 0 : calm + 1; else if (high && ++up >= 2) { flee(); break } }
    end();
  } else { end(); b.textContent = "소리 내어 부르기"; night.classList.add("said"); hint.textContent = SAY.quiet }
}
if (hail) hail.onsubmit = ev => { ev.preventDefault(); const n = hail.elements.me.value.trim(); if (!n) return hail.elements.me.focus(); hail.elements.me.blur(); if (called && n === lastName) { rest = null; flee() } else { night.classList.remove("flee", "near"); call(n) } };

// 한 마리 지켜보기: 고른 동물은 이 휴대폰에만 적어 둔다. 다시 열면 그 아이의 그 뒤가 맨 위에 뜬다
// ponytail: 한 번에 한 마리만. 여럿을 지켜보고 싶다는 사람이 생기면 목록으로 바꾼다
const goodPal = t => t && typeof t.id === "string" && Object.values(D.names).includes(t.slug) && /^\d{8}$/.test(t.day) && ["개가", "고양이가", "동물이"].includes(t.who) ? t : null;
let pal = goodPal(store.get("pal")), palNews = "";
// 지켜보는(없으면 단추가 가리키는) 한 마리에 테두리를 두른다
const ring = () => eyes.forEach((b, i) => b.classList.toggle("watched", pal ? D.eyes[i].id === pal.id : b === (dogs[0] ?? eyes[0])));
const palAt = () => { const k = pal ? D.eyes.findIndex(v => v.id === pal.id) : -1; return k >= 0 ? k : Math.max(0, eyes.indexOf(dogs[0])) };
const palBtn = (b, i) => { const v = D.eyes[i], mine = () => pal?.id === v.id, show = () => { b.textContent = mine() ? "지켜보는 중 · 그만하기" : `${ko(v.day)} 발견 ${v.kind === "기타" ? "동물" : v.kind} 지켜보기`; ring() };
  b.onclick = () => { pal = mine() ? null : { id: v.id, slug: D.slug, day: v.day, who: { 개: "개가", 고양이: "고양이가" }[v.kind] ?? "동물이" }; const ok = store.set("pal", pal); document.querySelectorAll(".pal").forEach(x => x.show()); if ($("pal") && b !== $("pal")) palBtn($("pal"), palAt()); if (palNews) { for (const x of $("fresh").childNodes) if (x.data?.includes(palNews)) x.data = x.data.replace(palNews, ""); palNews = "" } $("note").textContent = !pal ? ok ? "그만 지켜봅니다." : "이 브라우저가 저장을 막아 지우지 못했습니다." : ok ? "다시 열면 이 아이가 집에 갔는지부터 알려 드립니다." : "이 브라우저가 저장을 막아 다음에 알려 드리지 못합니다." };
  b.classList.add("pal"); b.show = show; show(); return b };
async function watch() {
  if (!pal) return; const mine = pal; let F = D.fate; if (pal.slug !== D.slug) try { F = (await load(pal.slug)).fate } catch { return }
  if (pal !== mine) return; const past = document.body.dataset.failed || old > 3, n = -days(pal.day.replace(/(....)(..)(..)/, "$1-$2-$3")), f = F[pal.id];
  palNews = `지켜보던 ${pal.slug === D.slug ? "" : placeOf(pal.slug) + " 근처의 "}${ko(pal.day)} 발견 ${pal.who} ` + ({ wait: past ? `${ko(u)} 기록까지 기다렸습니다.` : `아직 기다립니다. ${n}일째입니다.`, home: "주인에게 돌아갔습니다!", new: "입양, 기증되거나 풀려났습니다.", gone: "눈을 감았습니다." }[f] ?? "석 달이 지나 기록에서 빠졌습니다.");
  ring(); if (f !== "wait" && !past) { pal = null; store.set("pal", null); document.querySelectorAll(".pal").forEach(x => x.show()) }   // 결말은 한 번 전한다
  $("fresh").textContent = palNews;
}

function open(i) {
  const v = D.eyes[i], c = $("card"); c.replaceChildren(); eyes[i].classList.add("kept", "on");
  const h = document.createElement("h2"), p = document.createElement("p"), a = document.createElement("a");
  h.textContent = v.at; p.textContent = [ko(v.day) + "에 발견", v.breed, v.color, v.sex, v.mark].filter(Boolean).join(", ");
  a.className = "call"; a.href = "tel:" + v.tel; const s = document.createElement("small"); s.textContent = (document.body.dataset.failed || old > 3 ? `${ko(u)}에 데리고 있던 ` : "지금\u00a0데리고\u00a0있는 ") + v.care; a.append(s, v.tel);
  const m = document.createElement("a"); m.className = "btn"; m.target = "_blank"; m.rel = "noopener"; m.textContent = "발견된 자리 지도로 보기"; m.href = "https://map.kakao.com/link/search/" + encodeURIComponent(v.at);
  c.append(fur(pair(v.kind, v.tag && strap(v.mark)), v.color), h, p, ...(v.kind === "개" ? [mk("button", "이 아이 데리러 가기", "btn go-dog", () => fetchDog(i, eyes[i]))] : []), palBtn(Object.assign(document.createElement("button"), { type: "button" }), i), m, a); c.hidden = false; c.scrollIntoView({ block: "nearest" });
}
// 무리를 줄이면 누르는 자리(56x48)끼리 겹친다. 손가락에서 얼굴이 가장 가까운 동물을 연다. 자판으로 누르면 그 동물이다
const nearest = (px, py) => { const F = eyes.map(b => { const r = b.querySelector('[href$="-shape"]').getBoundingClientRect(); return Math.hypot(r.x + r.width / 2 - px, r.y + r.height / 2 - py) }); return F.indexOf(Math.min(...F)) };
eyes.forEach((b, i) => { b.addEventListener("click", ev => open(ev.detail && !ev.target.closest(".tag") ? nearest(ev.clientX, ev.clientY) : i)); b.addEventListener("focus", () => shine(parseFloat(b.style.left) * 3.9, parseFloat(b.style.top) * H / 100)) });

// 기울기: 처음 든 각도를 가운데로 삼는다
const tilt = $("tilt"); let zero = null, seen = false;
function lean(ev) { if (ev.beta == null) return; seen = true; zero ||= [ev.gamma, ev.beta]; shine(195 + (ev.gamma - zero[0]) * 7, 120 + (ev.beta - zero[1]) * 7) }
async function start() {
  try { if (DeviceOrientationEvent.requestPermission && await DeviceOrientationEvent.requestPermission() !== "granted") throw 0 }
  catch { $("note").textContent = SAY.noTilt; return }
  addEventListener("deviceorientation", lean); $("note").textContent = "폰을 기울여 비추세요.";
  setTimeout(() => { if (!seen) $("note").textContent = SAY.noSignal; else tilt.hidden = true }, 1200);
}
if ("DeviceOrientationEvent" in window && matchMedia("(pointer:coarse)").matches && D.eyes.length) { tilt.hidden = false; tilt.onclick = start }

// 지난번 뒤로 새로 켜진 눈, 그때 기다리던 눈의 결말
const u = document.body.dataset.until, old = Math.floor((Date.now() - new Date(`${u.slice(0, 4)}-${u.slice(4, 6)}-${u.slice(6)}T00:00`)) / 864e5);
const list = v => Array.isArray(v) ? v : null, last = list(store.get("eyes:" + D.slug)), ids = Object.keys(D.fate).filter(i => D.fate[i] === "wait");
function since(last, F) {
  const fresh = Object.keys(F).filter(i => F[i] === "wait" && !last.includes(i)).length, n = k => last.filter(i => F[i] === k).length, left = [[n("home"), "마리가 주인에게 돌아갔고"], [n("new"), "마리가 입양, 기증되거나 풀려났고"], [n("gone"), "마리가 눈을 감았고"]].filter(x => x[0]).map(x => x.join("")).join(", ");
  return fresh || left ? `지난번에 본 뒤로 ${left ? left + ", " : ""}${fresh}마리가 새로 들어왔습니다.` : n("wait") ? `지난번에 본 ${n("wait")}${document.body.dataset.failed || old > 3 ? SAY.seenUntil(u) : "마리가 아직 기다립니다."}` : "";
}
if (last) {
  const fresh = ids.filter(i => !last.includes(i)), s = since(last, D.fate); $("fresh").textContent = s && !fresh.length && !document.body.dataset.failed && old <= 3 ? s + " 기록은 매일 새벽 새로 받습니다." : s;
  D.eyes.forEach((v, k) => { if (fresh.includes(v.id) && eyes[k]) eyes[k].classList.add("new", "kept", "on") });
}
const keeps = store.set("eyes:" + D.slug, ids);
// 지난 기록을 보여 주는 날에는 첫 화면과 결말 아래의 말도 언제까지의 기록인지 밝힌다
if (document.body.dataset.failed || old > 3) for (const e of [document.querySelector(".hint"), document.querySelector(".count"), $("end"), ...document.querySelectorAll(".fate .src, .facts p")]) for (let w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), t; (t = w.nextNode());) t.data = t.data.replace("의 지금 상태", `의 ${ko(u)} 상태`).replace("에는 지금도 보호 중인", `에는 ${ko(u)} 기록에서 보호 중인`).replace(/가( 모두)? 기다립니다/, `가$1 ${ko(u)} 기록까지 기다렸습니다`).replace("주인을 기다립니다", `${ko(u)} 기록까지 주인을 기다렸습니다`).replace("아직 주인을 기다리는", `${ko(u)} 기록까지 주인을 기다리던`).replace(/^(.*)지금 /, `$1${ko(u)} 기록으로는 `);
if (document.body.dataset.failed || old > 3) document.querySelector(".daily")?.lastChild.replaceWith(document.querySelector(".daily").lastChild.data.replace(" 기록은 매일 새벽 새로 받습니다.", ""));
if (hail && typeof store.get("me") === "string") hail.elements.me.value = store.get("me").slice(0, 8);  // 지난번에 부른 이름. 이 휴대폰에만 있다

// 우리 여행: 담아 둔 여행지와 떠나는 날은 이 휴대폰에만 있다. 다시 열면 첫 화면 맨 위에 남은 날, 그 동네의 새 소식, 달라진 AI 추천 수가 먼저 뜬다
// ponytail: 여행은 하나만 담는다. 둘 이상 담고 싶다는 사람이 생기면 목록으로 바꾼다
const days = d => Math.round((Date.parse(d) - Date.parse(new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10))) / 864e5);
const placeOf = slug => Object.keys(D.names).find(k => D.names[k] === slug);
const goodTrip = t => t && Object.values(D.names).includes(t.slug) && /^\d{4}-\d\d-\d\d$/.test(t.day) && !isNaN(Date.parse(t.day)) && new Date(t.day).toISOString().slice(0, 10) === t.day ? t : null;
const live = () => trip && days(trip.day) >= 0, load = async slug => { const r = await fetch(url(slug)), d = JSON.parse(new DOMParser().parseFromString(await r.text(), "text/html").getElementById("d").textContent); if (!r.ok || d.slug !== slug) throw Error("다른 곳의 답"); return d };
let trip = goodTrip(store.get("trip"));
const jump = (to, say) => Object.assign(document.createElement("a"), { href: to, textContent: say }), who17 = () => ids.length && $("fresh").append(" ", jump("#found", "보기"));
async function remind() {
  if (!trip || D.up && trip.slug !== D.slug) return;
  const mine = trip;   // 늦게 온 답은 그사이 바뀐 여행에 쓰지 않는다
  const n = days(trip.day), who = hail?.elements.me.value || store.get("me"), bold = document.createElement("b"), before = trip.slug === D.slug ? last : list(store.get("eyes:" + trip.slug)); let d = D;
  if (n < 0) { store.set("trip", null); trip = null; $("fresh").prepend("담아 둔 여행은 잘 다녀왔나요? 다음 여행도 담아 두세요. "); kept(); $("kept").textContent = ""; return }
  if (trip.slug !== D.slug) try { d = await load(trip.slug) } catch { d = null }
  if (trip !== mine) return;
  bold.textContent = `${typeof who === "string" && who ? who.slice(0, 8) + "의 " : ""}${placeOf(trip.slug)} 여행${n > 1 ? `까지 ${n}일` : n ? "이 내일입니다" : ", 오늘 떠납니다"}`;
  const check = n < 2 && "목줄과 이름표부터 확인하세요.", news = [palNews || d && before && since(before, d.fate), d && trip.answers && trip.answers !== d.answers && `AI가 추천한 답은 ${trip.answers}편에서 ${d.answers}편이 됐습니다.`].filter(Boolean).join(" ");
  $("fresh").replaceChildren(bold, check || news ? document.createElement("br") : "", ...(check ? [trip.slug === D.slug ? jump("#nametag", check) : check, " "] : []), news); if (trip.slug !== D.slug) $("fresh").append(" ", Object.assign(document.createElement("a"), { href: url(trip.slug), textContent: "그 밤 열기" })); else if (n > 1 && news) who17();
}
const eve = () => { const t = new Date(trip.day + "T19:00"); t.setDate(t.getDate() - 1); return t };
function kept() {
  const here = trip && trip.slug === D.slug; $("kept-acts").hidden = !here; $("trip").elements.day.value = here ? trip.day : ""; $("keep").textContent = here ? "날짜 바꾸기" : "우리 여행 담아 두기";
  if (here) { $("cal").hidden = eve() < new Date(); $("kept").textContent = days(trip.day) ? `담았습니다. ${ko(trip.day.replace(/-/g, ""))}, 떠나는 날까지 ${days(trip.day)}일 남았습니다.${$("cal").hidden ? " 전날 저녁 7시가 지나 달력 알림은 넣을 수 없습니다. 지금 목줄과 이름표를 확인하세요." : ""}` : "담았습니다. 오늘 떠납니다. 목줄과 이름표부터 확인하세요." }
}
$("trip").elements.day.max = new Date(Date.now() + 366 * 864e5).toISOString().slice(0, 10); $("trip").elements.day.min = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
$("trip").onsubmit = ev => {
  ev.preventDefault(); if (keeps) trip = goodTrip(store.get("trip"));   // 다른 창에서 바꿨을 수 있다
  history.scrollRestoration = "manual";   // 담고 새로 열면 맨 위 소식부터 보인다
  const was = trip?.slug === D.slug && trip.day, other = live() && trip.slug !== D.slug ? trip : null; trip = goodTrip({ slug: D.slug, day: ev.target.elements.day.value, answers: D.answers }); if (!trip) return;
  if (other && !confirm(`담아 둔 ${placeOf(other.slug)} 여행(${ko(other.day.replace(/-/g, ""))})을 이 여행으로 바꿀까요? 달력에 넣은 알림은 달력에서 지워 주세요.`)) { trip = other; kept(); return }
  const saved = store.set("trip", trip); kept(); if (was && was !== trip.day) $("kept").textContent += " 달력에 넣었다면 다시 넣어 주세요."; remind(); if (!saved) $("kept").textContent = $("cal").hidden ? SAY.noKeep.split(". ")[0] + "." : SAY.noKeep; nextStep(); $("cal").classList.remove("nudge"); nudge.disconnect(); nudge.observe($("kept-acts")); ask4(); $("kept-acts").scrollIntoView({ block: "nearest" });   // 새 날짜는 아직 달력에 없다
};
$("drop").onclick = () => {
  const now = keeps && goodTrip(store.get("trip")); if (now && (now.slug !== D.slug || now.day !== trip?.day)) { trip = now; kept(); ask4(); return }   // 다른 창에서 담은 여행은 지우지 않는다
  trip = null; store.set("trip", null); kept(); ask4(); nextStep(); $("kept").textContent = store.get("trip") ? "이 브라우저가 저장을 막아 지우지 못했습니다." : "지웠습니다."; if (last) $("fresh").textContent = since(last, D.fate); else $("fresh").replaceChildren() };
// 달력 일정 하나. 휴대폰 달력이 그 시각에 알린다: 가기 전날 저녁 7시, 놓친 다음 날 아침 9시
function ics(a, id, title, desc, slug = D.slug) {
  const p2 = v => String(v).padStart(2, "0"), at = t => `${t.getFullYear()}${p2(t.getMonth() + 1)}${p2(t.getDate())}T${p2(t.getHours())}${p2(t.getMinutes())}00`, z = new Date(+a + 18e5), esc = s => s.replace(/[\\;,]/g, "\\$&").replace(/\n/g, "\\n");
  return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//eyes//ko", "BEGIN:VEVENT", `UID:${id}-${encodeURIComponent(slug || "none")}@eyes-in-the-dark`, `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, "")}`, `DTSTART:${at(a)}`, `DTEND:${at(z)}`, `SUMMARY:${esc(title)}`, `DESCRIPTION:${esc(desc + (slug ? "\n" + new URL(url(slug), location.href).href : ""))}`, "BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${esc(title)}`, "TRIGGER:PT0M", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n");
}
const alarm = (say, ...v) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([ics(...v)], { type: "text/calendar" })); a.download = "trip.ics"; a.click(); $(say).textContent = "받은 파일을 열면 휴대폰 달력에 들어갑니다." }, center = D.center ? `${D.center.name} ${D.center.tel}` : "국가동물보호정보시스템 www.animal.go.kr";
$("cal").onclick = () => alarm("kept", eve(), trip.day, `내일 ${D.name}: 목줄과 이름표 확인`, `이름표의 전화번호가 맞는지 보세요.\n놓쳤을 때: ${center}`);
kept(); if (last && $("fresh").textContent) who17(); if ($("go-dog")) $("go-dog").onclick = () => { const w = eyes.findIndex((x, k) => x.classList.contains("watched") && D.eyes[k].kind === "개"); fetchDog(w < 0 ? eyes.indexOf(dogs[0]) : w, $("go-dog")) };   // 지켜보는 개가 있으면 그 아이
if ($("pal")) palBtn($("pal"), palAt()); watch().then(remind);
// 달력 단추가 눈에 들어오면 빛이 테두리를 세 바퀴 돈다(5초 안). 한 번 누르면 그만둔다
const nudge = new IntersectionObserver(v => $("cal").classList.toggle("nudge", v[0].isIntersecting), { threshold: .5 }); nudge.observe($("kept-acts"));
$("cal").onanimationend = () => $("cal").classList.remove("nudge"); $("cal").addEventListener("click", () => { nudge.disconnect(); $("cal").classList.remove("nudge") });

// 눈들의 결말
const herd = $("herd"), sets = JSON.parse(herd.dataset.sets), KEYS = ["home", "new", "wait", "gone"], still = matchMedia("(prefers-reduced-motion:reduce)").matches;
let cur = 0;
const tabs = document.querySelectorAll(".tabs button");
tabs.forEach((button, k) => button.onclick = () => {
  cur = k;
  tabs.forEach((b, i) => {
    b.setAttribute("aria-pressed", i === k);
    herd.children[i].hidden = $("end").children[i].hidden = i !== k;
  });
  nextStep();
});

// 엄지 자리의 큰 단추: 어느 화면에서든 같은 자리에 있고, 부르기, 결말, 목줄, 여행, 그림 순서로 바뀐다
const top2 = (el, off = 12) => scrollTo({ top: el.getBoundingClientRect().top + scrollY - off, behavior: still ? "auto" : "smooth" });
function nextStep() {
  const on = $("mine").classList.contains("on"), past = $("end").getBoundingClientRect().top < innerHeight / 2;   // 결말이 화면 위쪽 절반까지 올라왔으면 읽은 것으로 본다
  const step = on ? trip?.slug === D.slug ? "sheet" : "trip" : past ? "mine" : called ? "fate" : "voice";
  const label = { voice: "소리 내어 부르기", fate: "어떻게 됐을까요", mine: "목줄 채워 보기", trip: "우리 여행 담아 두기", sheet: "우리 아이 그림 만들기" }[step];
  if (!$("go-end").classList.contains("ear") && $("go-end").textContent !== label) $("go-end").textContent = label;
  return step;
}
$("go-end").onclick = () => {
  const step = nextStep();
  if (step === "voice") return hear();
  if (step === "sheet") { top2($("sheet"), 120); return $("sheet").elements.pet.focus({ preventScroll: true }) }
  top2(step === "fate" ? document.querySelector(".tabs") : $(step));
};
// 목줄 채우기: 집으로 돌아가는 수가 구조 기록대로 바뀐다
$("strap").onclick = () => {
  const on = $("mine").classList.toggle("on"), h = $("hund"), n = +(on ? h.dataset.tag : h.dataset.bare); $("strap").setAttribute("aria-pressed", on); $("strap").textContent = on ? "목줄 풀기" : "목줄 채우기";
  [...h.children].forEach((x, i) => { x.style.transitionDelay = still ? "0s" : Math.max(0, i - 13) * 45 + "ms"; x.classList.toggle("on", i < n) });
  $("odds").replaceChildren(on ? "목줄·목걸이·하네스·인식표가 적힌 구조된 개 100마리 가운데 " : "목줄이 적히지 않은 구조된 개 100마리 가운데 ", Object.assign(document.createElement("strong"), { textContent: n + "마리" }), "가 집에 돌아갔습니다"); nextStep();
};
// 놓친 곳은 사람이 고른다. 전화, 찾는 글, 길, AI 부탁, 다시 알림이 모두 여기서 고른 하나(HERE)를 쓴다. 적은 글로 짐작하지 않는다
// 담아 둔 여행지가 이 쪽과 다르면 어느 곳인지 고르기 전까지 번호를 보이지 않는다. 틀린 번호보다 없는 번호가 낫다
const lostAt = $("lost-at"), callTo = document.querySelector("#now .call"), todoCall = document.querySelector(".todo a"), firstAt = document.querySelector("#now .first"), plain = todoCall.getAttribute("href"); const PLAN = document.querySelector(".plan").textContent; let HERE = D, turn = 0, picked = false;   // picked: 사람이 고른 곳. 여행을 담거나 지워도 바꾸지 않는다
function aim(why = "") {
  const c = HERE?.center, own = HERE === D; $("lost-name").textContent = HERE?.name ?? placeOf(lostAt.value) ?? (lostAt.value ? "목록에 없는 곳" : "아직 고르지 않은 곳"); if (firstAt) firstAt.hidden = !own;
  if (callTo) { callTo.hidden = !c; if (c) { callTo.href = "tel:" + c.tel; callTo.replaceChildren(Object.assign(document.createElement("small"), { textContent: `${HERE.sgg} 구조를 주로 맡은 ${c.name}` }), c.tel) } }
  todoCall.href = own ? plain : c ? "tel:" + c.tel : "#now";
  const tel = $("post").querySelector('.acts a[href^="tel:"]'), way = [...$("way").children]; if (tel) { tel.hidden = !c; if (c) tel.href = "tel:" + c.tel }
  const map = q => "https://map.kakao.com/link/search/" + encodeURIComponent(q); way.forEach(a => a.hidden = !HERE);
  if (HERE) { way.at(-1).href = map(`${HERE.sgg} ${HERE.town.split("·")[0]} 동물병원`); if (way.length > 1) { way[0].hidden = !c; if (c) way[0].href = map(c.addr.split(" (")[0]) } }
  $("far").replaceChildren(why, ...(why && lostAt.value === "none" ? [Object.assign(document.createElement("a"), { href: "https://www.animal.go.kr/", textContent: "국가동물보호정보시스템에서 찾기" })] : [])); if (!$("post").hidden) write();
}
lostAt.onchange = ev => { if (ev) { picked = true; f.at.value = "" } return match() };   // 자세한 자리는 앞서 고른 곳의 말이라 함께 비운다
addEventListener("pageshow", () => { if (lostAt.value !== (HERE?.slug ?? "")) { picked = true; match() } });   // 뒤로 오면 브라우저가 옛 선택을 되살린다
async function match() {
  const slug = lostAt.value, t = ++turn; HERE = slug === D.slug ? D : null;
  if (HERE || !slug) return aim(HERE ? "" : "놓친 곳을 고르면 그곳 보호센터 번호가 나옵니다."); if (slug === "none") return aim("목록에 없는 곳은 맡은 센터를 모릅니다. "); aim("그곳의 센터를 찾는 중입니다.");
  let d = null; try { d = await load(slug) } catch {} if (t !== turn) return; HERE = d; aim(d ? "" : "그곳의 센터를 받지 못했습니다. "); if (!d) $("far").append(Object.assign(document.createElement("button"), { type: "button", textContent: "다시 받기", onclick: match }));
}
function ask4() {
  const opt = (v, s) => new Option(s, v), away = live() && trip.slug !== D.slug ? trip.slug : ""; document.querySelector(".plan").textContent = live() && !away ? "담은 여행 보기" : PLAN; if (picked) return; turn++; HERE = away ? null : D;
  lostAt.replaceChildren(...(away ? [opt("", "놓친 곳을 골라 주세요"), opt(away, placeOf(away))] : []), opt(D.slug, D.name), opt("none", "목록에 없는 곳"), ...Object.keys(D.names).filter(n => ![away, D.slug].includes(D.names[n])).sort((a, b) => a.localeCompare(b, "ko")).map(n => opt(D.names[n], n)));
  aim(away ? "놓친 곳을 고르면 그곳 보호센터 번호가 나옵니다." : "");
}
for (const a of document.querySelectorAll('a[href="#trip"]')) a.onclick = ev => { ev.preventDefault(); top2($("trip")); $("trip").elements.day.focus({ preventScroll: true }) };   // 주소에 #trip을 남기지 않아 새로 열면 맨 위 소식부터 보인다
$("go-lost").onclick = ev => { ev.preventDefault(); top2($("now")); lostAt.focus({ preventScroll: true }) };

// QR 이름표: 번호는 저장하지 않는다. 적은 것이 바뀌면 앞서 만든 이름표를 치운다
let made = 0; $("nametag").oninput = () => { made++; $("tag-out").hidden = true; $("tagged").textContent = "" };
$("nametag").onsubmit = async ev => {
  ev.preventDefault(); const v = ev.target.elements, mine = ++made, say = t => { if (mine === made) $("tagged").textContent = t }; $("tag-out").hidden = true;
  try {
    const m = await import(new URL(`${D.up}tag.mjs`, location.href)); if (!v.pet.value.trim() || !m.digits(v.tel.value)) return say("이름과 전화번호를 확인해 주세요. 전화번호는 010-0000-0000처럼 적습니다.");
    const { link, canvas } = await m.make(v.pet.value.trim(), v.tel.value, new URL(`${D.up}tag.html`, location.href).href), png = canvas.toDataURL("image/png"); if (mine !== made) return;
    $("tag-out").querySelector("img").src = $("tag-save").href = png; $("tag-see").href = link; $("tag-out").hidden = false; say("이름표를 만들었습니다. 저장해서 뽑은 다음 목줄에 달아 주세요.");
  } catch { say("이름표를 만드는 파일을 받지 못했습니다. 연결을 확인하고 다시 눌러 주세요.") }
};
if (typeof store.get("me") === "string") $("nametag").elements.pet.value = String(store.get("me")).slice(0, 8);

const COLOR = { home: "#ffe9b0", new: "#fff1cf", wait: "#ffbe55", gone: "#a08a62" };
function picture(pet) {
  const c = document.createElement("canvas"), g = c.getContext("2d"), v = sets[cur], total = KEYS.reduce((a, k) => a + v[k], 0), css = getComputedStyle(document.body), sky = css.getPropertyValue("--sky"), sand = css.getPropertyValue("--sand"); c.width = 1080; c.height = 1350;
  g.fillStyle = sand; g.fillRect(0, 0, 1080, 1350);
  for (const [y, col] of [[262, "#fffaf0"], [244, sky]]) { g.fillStyle = col; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, y); for (let n = 0; n < 6; n++) g.quadraticCurveTo(n * 180 + 90, y + (n % 2 ? 26 : -22), n * 180 + 180, y); g.lineTo(1080, 0); g.fill() }
  const put = (t, y, z, col = "#fff6e3") => { g.fillStyle = col; do g.font = `${z}px Night, sans-serif`; while (g.measureText(t).width > 940 && (z -= 2) > 20); g.fillText(t, 70, y) };
  put(D.name, 118, 84); put(`${v.head}, ${herd.dataset.span}`, 190, 40);
  const list = KEYS.flatMap(k => Array(v[k]).fill(k)), col = total > 60 ? 12 : total > 24 ? 7 : 6, w = 940 / col, h = Math.min(w * .9, 690 / Math.ceil(total / col));
  list.forEach((f, i) => { const x = 70 + (i % col) * w + w / 2, y = 310 + Math.floor(i / col) * h + h / 2, z = Math.min(w, h) * .13;
    if (f !== "home") for (const [dx, dy, o] of [[-.9, -3.1, .5], [.9, -1.9, .8]]) { g.globalAlpha = f === "gone" ? o * .8 : o; g.fillStyle = css.getPropertyValue("--step"); g.beginPath(); g.ellipse(x + dx * z, y + dy * z, z * .42, z * .36, 0, 0, 7); g.fill(); for (const q of [-.5, 0, .5]) { g.beginPath(); g.arc(x + (dx + q) * z, y + (dy + .62) * z, z * .17, 0, 7); g.fill() } }
    g.globalAlpha = 1; if (f === "gone") return;
    for (const m of [-1, 1]) { g.fillStyle = COLOR[f]; g.beginPath(); g.ellipse(x + m * z * 1.3, y + z * .5, z * .85, z * .72, 0, 0, 7); g.fill(); g.fillStyle = "#fff8e4"; g.beginPath(); g.arc(x + m * z * 1.3, y + z * .5, z * .4, 0, 7); g.fill() }
    if (f === "home") { g.strokeStyle = "#e4572e"; g.lineWidth = 6; g.beginPath(); g.moveTo(x - w * .4, y - h * .2); g.lineTo(x, y - h * .46); g.lineTo(x + w * .4, y - h * .2); g.stroke() } });
  put(`집에 돌아간 ${v.home}마리`, 1085, 88, COLOR.home); put(`입양·기증·방사 ${v.new}  ·  아직 기다림 ${v.wait}  ·  눈을 감음 ${v.gone}`, 1150, 40);
  put(pet ? `${pet}, 이름과 연락처를 달고 떠나자` : "이름과 연락처를 달고 떠나자", 1245, 62); put("GenRank.com, 국가동물보호정보시스템", 1310, 28, "#d2c4a4"); return c;
}
$("sheet").onsubmit = async ev => {
  ev.preventDefault(); await document.fonts.load("40px Night");
  picture(ev.target.elements.pet.value.trim()).toBlob(async b => {
    const f = new File([b], "eyes.png", { type: "image/png" });
    try { if (navigator.canShare?.({ files: [f] })) return await navigator.share({ files: [f] }) } catch (er) { if (er.name === "AbortError") return }
    const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "eyes.png"; a.click(); $("sent").textContent = SAY.saved;
  });
};

// 찾는 글
const post = $("post"), f = post.elements, out = $("out");
// 적은 자리에 고른 곳이 아닌 다른 여행지의 이름이 있으면 그 이름. 그때는 어느 센터의 번호도 붙이지 않는다
// ponytail: 두 글자 이름(우도 등)은 흔한 말과 겹쳐 빼고, 목록에 있는 이름만 본다
const flat = s => s.replace(/\s/g, ""), other = () => { const at = flat(f.at.value), me = flat(HERE?.name ?? placeOf(lostAt.value) ?? ""); return Object.keys(D.names).filter(n => flat(n).length > 2 && at.includes(flat(n)) && !me.includes(flat(n)) && !flat(n).includes(me || "\0")).sort((a, b) => b.length - a.length)[0] };
const sure = () => other() ? null : HERE;
const coda = w => { const c = w.charCodeAt(w.length - 1) - 0xac00; return c < 0 || c > 11171 ? 0 : c % 28 }, josa = w => w + (coda(w) ? "이" : "가"), ro = w => coda(w) && coda(w) !== 8 ? "으로" : "로";
function write() {
  const w = f.when.value ? new Date(f.when.value) : null, when = w ? `${w.getMonth() + 1}월 ${w.getDate()}일 ${w.getHours()}시 ${String(w.getMinutes()).padStart(2, "0")}분쯤` : "";
  const at = f.at.value.trim(), name = HERE?.name ?? placeOf(lostAt.value) ?? "", spot = at.replace(/\s/g, "").includes(name.replace(/\s/g, "")) ? at : `${name} ${at}`.trim();
  const rest = [`${when} ${spot && spot + "에서 "}놓쳤습니다.`.trim(), f.look.value, f.tel.value && `보신 분은 연락 주세요: ${f.tel.value}`, sure()?.center && `이 지역 보호센터: ${HERE.center.name}\n${HERE.center.tel}`].filter(Boolean).join("\n"), title = document.createElement("b"); title.textContent = `${f.kind.value}를 찾습니다.\n`;
  out.replaceChildren(fur(pair(f.kind.value, strap(f.look.value)), f.look.value), title, rest); out.classList.toggle("need", !f.tel.value);
  $("copy").textContent = "글 복사"; $("post-said").textContent = "";
  const o = other(), c = sure()?.center, tel = post.querySelector('.acts a[href^="tel:"]'); if (tel) tel.hidden = !c; $("way").hidden = !!o;
  $("mixed").replaceChildren(...(o ? [`놓친 곳은 ${name || "아직 고르지 않은 곳"}인데 ${josa(o)} 적혀 있습니다. 번호가 섞이지 않게 센터를 뺐습니다. `, mk("button", `놓친 곳을 ${o}${ro(o)} 바꾸기`, "", () => { const at = f.at.value; lostAt.value = D.names[o]; Promise.resolve(lostAt.onchange({})).then(() => { f.at.value = at; write() }) })] : []));
}
$("lost").onclick = () => { post.hidden = false; f.when.value ||= new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 16); write(); (HERE ? post : $("now")).scrollIntoView({ block: "start" }); (HERE ? f.kind[0] : lostAt).focus({ preventScroll: true }) };
// 아래 단추는 글을 가리지 않는다: 내려 읽는 동안과 찾는 글을 쓰는 동안 비켜 서고, 위로 조금만 올리면 돌아온다
const thumb = $("thumb"); let was = scrollY, writing = false, hold = 0;
const place = down => { nextStep(); thumb.classList.toggle("away", writing || down && scrollY > 80 && !calling()) };
// 이름을 부른 장면이 앞에 있는 동안에는 다음 단추가 늘 있다. 자판이 화면을 밀어 올려도 숨지 않는다
const calling = () => called && hail && night.getBoundingClientRect().bottom > innerHeight / 3;
addEventListener("scroll", () => { const d = scrollY - was; if (performance.now() < hold) { was = scrollY; return } if (Math.abs(d) > 6) { place(d > 0); was = scrollY } }, { passive: true });
new IntersectionObserver(v => { writing = v[0].isIntersecting; place(true) }, { rootMargin: "0px 0px -45% 0px" }).observe(post);
ask4(); post.addEventListener("input", write); post.addEventListener("submit", ev => ev.preventDefault());
const copy = async () => { const sent = out.textContent; try { await navigator.clipboard.writeText(sent); if (out.textContent === sent) $("copy").textContent = "복사했습니다" } catch { getSelection().selectAllChildren(out); $("copy").textContent = SAY.noCopy } };
// 놓친 뒤에 이어지는 일: 결과 아래 단추에서 바로 열고, 길과 도움받을 곳과 알림을 AI 비서에게 한 번에 부탁한다
document.querySelector('.todo [href="#post"]').onclick = ev => { ev.preventDefault(); $("lost").click() };
// 자정을 넘겨 놓쳤으면 다음 날이 아니라 그날 아침이다
const morning = () => { const t = new Date(); if (t.getHours() >= 9) t.setDate(t.getDate() + 1); t.setHours(9, 0, 0, 0); return t }, when = () => `${new Date().getHours() < 9 ? "오늘" : "내일"} 아침 9시`;
$("again").onclick = () => alarm("post-said", morning(), "again-" + Date.now(), "센터에 우리 아이가 들어왔는지 다시 묻기", `놓친 곳: ${[HERE?.name ?? placeOf(lostAt.value), f.at.value.trim()].filter(Boolean).join(" ") || "적지 않음"}\n` + (sure()?.center ? `${HERE.center.name} ${HERE.center.tel}` : "센터를 모릅니다. 국가동물보호정보시스템 www.animal.go.kr"), other() ? null : HERE?.slug ?? (placeOf(lostAt.value) ? lostAt.value : null));
$("ask").onclick = async () => {
  const sent = out.textContent, c = sure()?.center, seen = sure() ? [...new Set(HERE.eyes.map(v => v.at))].slice(0, 3) : [], text = [`우리 ${f.kind.value}를 놓쳤어. 아래 내용을 보고 도와줘.`, out.textContent.trim(), "", `1. 지금 있는 곳에서 ${c ? `${c.name}(${c.addr})` : "가까운 보호센터"}까지 가는 길을 알려 줘.`, "2. 가까운 동물병원과 도움받을 수 있는 곳의 전화번호를 정리해 줘.", "3. 국가동물보호정보시스템(https://www.animal.go.kr/)에 올릴 분실 신고와, 동네 모임과 SNS에 올릴 글을 준비해 줘.", `4. ${when()}에 센터에 다시 전화하라고 알려 줘.`, seen.length && `5. 최근 다른 동물이 발견된 자리도 지도로 보여 줘: ${seen.join(" / ")}`, "", "모르는 것만 묻고 차례로 해 줘. 전화를 걸거나 신고하거나 글을 올리기 전에는 나에게 먼저 보여 줘."].filter(v => v !== 0).join("\n"), files = [new File([text], "lost-dog.txt", { type: "text/plain" })];
  try { if (navigator.share) return await navigator.share(navigator.canShare?.({ files }) ? { text, files } : { text }) } catch (er) { if (er.name === "AbortError") return }
  let said = "부탁하는 글을 복사했습니다. AI 비서 앱에 붙여 넣으세요."; try { await navigator.clipboard.writeText(text) } catch { said = text } if (out.textContent === sent) $("post-said").textContent = said;   // 그사이 글이 바뀌었으면 옛 글을 되살리지 않는다
};
$("copy").onclick = copy; $("send").onclick = async () => { if (!navigator.share) return copy(); try { await navigator.share({ text: out.textContent }) } catch (er) { if (er.name !== "AbortError") copy() } };

$("pick").onsubmit = ev => {
  ev.preventDefault(); const q = $("to").value.trim(); if (!q) return $("to").focus();
  const some = Object.keys(D.names).filter(n => flat(n).includes(flat(q))), hit = D.names[some.find(n => flat(n) === flat(q)) || some.length === 1 && some[0]];
  if (!hit && some.length) { $("miss").replaceChildren(`“${q}” 이름이 들어간 곳이 ${some.length}곳입니다. `, ...some.slice(0, 8).flatMap(n => [jump(url(D.names[n]), n), " "]), some.length > 8 ? "이름을 더 적어 보세요." : ""); return $("miss").scrollIntoView({ block: "nearest" }) }
  if (hit) location.href = url(hit); else { $("miss").textContent = SAY.noPlace(q); $("miss").scrollIntoView({ block: "nearest" }) }
};
if (document.body.dataset.failed) tellTop(SAY.failed(document.body.dataset.failed, u)); else if (old > 3) tellTop(SAY.old(old)); else if (document.body.dataset.failedAi) tellTop(SAY.failedAi(document.body.dataset.failedAi));
// 엄지 막대가 결말의 제목, 탭, 결론 문장, 무리 이름을 반만 가리지 않는다. 첫 화면에서 막대에 걸리는 것이 있으면 그 높이만큼만 결말 구역을 내려 막대 뒤에서 시작하게 한다
function clearBar() {
  const bar = innerHeight - thumb.offsetHeight, pick = $("pick"), Y = q => document.querySelector(q).getBoundingClientRect(); pick.style.paddingTop = "";
  const a = Y("#pick label").top + scrollY; if (a < bar && Y(".chips").bottom + scrollY > bar) pick.style.paddingTop = Math.ceil(bar - a) + "px";   // 여행지 고르기는 한 덩어리로 막대 위에 다 있거나 막대 아래에서 시작한다
  { const f = $("fate"); f.style.paddingTop = "";
  for (const e of f.querySelectorAll(":scope > h2:first-child, .tabs, #end p:not([hidden]), .panel:not([hidden]) .g p")) { const r = e.getBoundingClientRect(), top = r.top + scrollY; if (top < bar && top + r.height > bar) { f.style.paddingTop = Math.ceil(bar - top) + "px"; break } } }
}
clearBar(); document.fonts.ready.then(clearBar); let settle = 0; addEventListener("resize", () => { clearBar(); clearTimeout(settle); settle = setTimeout(() => { if (called && hail && scrollY < innerHeight) reveal() }, 300) });   // 창 크기가 다 바뀐 뒤 한 번만 맞춘다. 사람이 옮긴 화면은 그대로 둔다
window.READY = true; document.querySelectorAll("button:disabled").forEach(b => b.disabled = false); const slow = $("stale"); if (slow && slow.textContent.startsWith("4초")) slow.remove();
