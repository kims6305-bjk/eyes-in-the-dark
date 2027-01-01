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
// 이름을 부르면 눈들이 한꺼번에 켜지며 돌아본다. 소리는 크기만 재고 저장하지도 보내지도 않는다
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
async function hear() {
  const b = $("go-end"); let mic;
  try { mic = await navigator.mediaDevices.getUserMedia({ audio: true }) } catch { hint.textContent = SAY.noMic; hail.elements.me.focus(); return }
  b.textContent = "지금 크게 부르세요"; b.classList.add("ear");
  let ac, an; try { ac = new AudioContext(); an = ac.createAnalyser(); ac.createMediaStreamSource(mic).connect(an); await ac.resume() } catch { mic.getTracks().forEach(x => x.stop()); b.classList.remove("ear"); b.textContent = "소리 내어 부르기"; hint.textContent = SAY.noMic; return }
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
  } else { end(); b.textContent = "소리 내어 부르기"; hint.textContent = SAY.quiet }
}
if (hail) hail.onsubmit = ev => { ev.preventDefault(); const n = hail.elements.me.value.trim(); if (!n) return hail.elements.me.focus(); hail.elements.me.blur(); if (called && n === lastName) { rest = null; flee() } else { night.classList.remove("flee", "near"); call(n) } };

function open(i) {
  const v = D.eyes[i], c = $("card"); c.replaceChildren(); eyes[i].classList.add("kept", "on");
  const h = document.createElement("h2"), p = document.createElement("p"), a = document.createElement("a");
  h.textContent = v.at; p.textContent = [ko(v.day) + "에 발견", v.breed, v.color, v.sex, v.mark].filter(Boolean).join(", ");
  a.className = "call"; a.href = "tel:" + v.tel; const s = document.createElement("small"); s.textContent = (document.body.dataset.failed || old > 3 ? `${ko(u)}에 데리고 있던 ` : "지금\u00a0데리고\u00a0있는 ") + v.care; a.append(s, v.tel);
  const m = document.createElement("a"); m.className = "btn"; m.target = "_blank"; m.rel = "noopener"; m.textContent = "발견된 자리 지도로 보기"; m.href = "https://map.kakao.com/link/search/" + encodeURIComponent(v.at);
  c.append(fur(pair(v.kind, v.tag && strap(v.mark)), v.color), h, p, m, a); c.hidden = false; c.scrollIntoView({ block: "nearest" });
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
store.set("eyes:" + D.slug, ids);
// 지난 기록을 보여 주는 날에는 첫 화면과 결말 아래의 말도 언제까지의 기록인지 밝힌다
if (document.body.dataset.failed || old > 3) for (const e of [document.querySelector(".hint"), document.querySelector(".count"), $("end"), ...document.querySelectorAll(".fate .src, .facts p")]) for (let w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), t; (t = w.nextNode());) t.data = t.data.replace("의 지금 상태", `의 ${ko(u)} 상태`).replace("에는 지금도 보호 중인", `에는 ${ko(u)} 기록에서 보호 중인`).replace(/가( 모두)? 기다립니다/, `가$1 ${ko(u)} 기록까지 기다렸습니다`).replace("주인을 기다립니다", `${ko(u)} 기록까지 주인을 기다렸습니다`).replace("아직 주인을 기다리는", `${ko(u)} 기록까지 주인을 기다리던`).replace(/^(.*)지금 /, `$1${ko(u)} 기록으로는 `);
if (document.body.dataset.failed || old > 3) document.querySelector(".daily")?.lastChild.replaceWith(document.querySelector(".daily").lastChild.data.replace(" 기록은 매일 새벽 새로 받습니다.", ""));
if (hail && typeof store.get("me") === "string") hail.elements.me.value = store.get("me").slice(0, 8);  // 지난번에 부른 이름. 이 휴대폰에만 있다

// 우리 여행: 담아 둔 여행지와 떠나는 날은 이 휴대폰에만 있다. 다시 열면 첫 화면 맨 위에 남은 날, 그 동네의 새 소식, 달라진 AI 추천 수가 먼저 뜬다
// ponytail: 여행은 하나만 담는다. 둘 이상 담고 싶다는 사람이 생기면 목록으로 바꾼다
const days = d => Math.round((Date.parse(d) - Date.parse(new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10))) / 864e5);
const goodTrip = t => t && Object.values(D.names).includes(t.slug) && /^\d{4}-\d\d-\d\d$/.test(t.day) && !isNaN(Date.parse(t.day)) ? t : null;
let trip = goodTrip(store.get("trip"));
const jump = (to, say) => Object.assign(document.createElement("a"), { href: to, textContent: say }), who17 = () => ids.length && $("fresh").append(" ", jump("#found", "보기"));
async function remind() {
  if (!trip || D.up && trip.slug !== D.slug) return;
  const n = days(trip.day), who = hail?.elements.me.value || store.get("me"), bold = document.createElement("b"), before = trip.slug === D.slug ? last : list(store.get("eyes:" + trip.slug)); let d = D;
  if (n < 0) { store.set("trip", null); trip = null; $("fresh").prepend("담아 둔 여행은 잘 다녀왔나요? 다음 여행도 담아 두세요. "); kept(); $("kept").textContent = ""; return }
  if (trip.slug !== D.slug) try { d = JSON.parse(new DOMParser().parseFromString(await (await fetch(url(trip.slug))).text(), "text/html").getElementById("d").textContent) } catch { d = null }
  bold.textContent = `${typeof who === "string" && who ? who.slice(0, 8) + "의 " : ""}${Object.keys(D.names).find(k => D.names[k] === trip.slug)} 여행${n > 1 ? `까지 ${n}일` : n ? "이 내일입니다" : ", 오늘 떠납니다"}`;
  const check = n < 2 && "목줄과 이름표부터 확인하세요.", news = [d && before && since(before, d.fate), d && trip.answers && trip.answers !== d.answers && `AI가 추천한 답은 ${trip.answers}편에서 ${d.answers}편이 됐습니다.`].filter(Boolean).join(" ");
  $("fresh").replaceChildren(bold, check || news ? document.createElement("br") : "", ...(check ? [trip.slug === D.slug ? jump("#nametag", check) : check, " "] : []), news); if (trip.slug !== D.slug) $("fresh").append(" ", Object.assign(document.createElement("a"), { href: url(trip.slug), textContent: "그 밤 열기" })); else if (n > 1 && news) who17();
}
const eve = () => { const t = new Date(trip.day + "T19:00"); t.setDate(t.getDate() - 1); return t };
function kept() {
  const here = trip && trip.slug === D.slug; $("kept-acts").hidden = !here; $("trip").elements.day.value = here ? trip.day : ""; $("keep").textContent = here ? "날짜 바꾸기" : "우리 여행 담아 두기";
  if (here) { $("cal").hidden = eve() < new Date(); $("kept").textContent = days(trip.day) ? `담았습니다. ${ko(trip.day.replace(/-/g, ""))}, 떠나는 날까지 ${days(trip.day)}일 남았습니다.` : "담았습니다. 오늘 떠납니다. 목줄과 이름표부터 확인하세요." }
}
$("trip").elements.day.min = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
$("trip").onsubmit = ev => {
  ev.preventDefault(); const was = trip?.slug === D.slug && trip.day; trip = goodTrip({ slug: D.slug, day: ev.target.elements.day.value, answers: D.answers }); if (!trip) return;
  const saved = store.set("trip", trip); kept(); if (was && was !== trip.day) $("kept").textContent += " 달력에 넣었다면 다시 넣어 주세요."; remind(); if (!saved) $("kept").textContent = SAY.noKeep; nextStep(); $("cal").classList.remove("nudge"); nudge.disconnect(); nudge.observe($("kept-acts"));   // 새 날짜는 아직 달력에 없다
};
$("drop").onclick = () => { trip = null; store.set("trip", null); kept(); nextStep(); $("kept").textContent = "지웠습니다."; if (last) $("fresh").textContent = since(last, D.fate); else $("fresh").replaceChildren() };
// 달력 일정 하나. 휴대폰 달력이 그 시각에 알린다: 가기 전날 저녁 7시, 놓친 다음 날 아침 9시
function ics(a, id, title, desc) {
  const p2 = v => String(v).padStart(2, "0"), at = t => `${t.getFullYear()}${p2(t.getMonth() + 1)}${p2(t.getDate())}T${p2(t.getHours())}${p2(t.getMinutes())}00`, z = new Date(+a + 18e5), esc = s => s.replace(/[\\;,]/g, "\\$&").replace(/\n/g, "\\n");
  return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//eyes//ko", "BEGIN:VEVENT", `UID:${id}-${encodeURIComponent(D.slug)}@eyes-in-the-dark`, `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, "")}`, `DTSTART:${at(a)}`, `DTEND:${at(z)}`, `SUMMARY:${esc(title)}`, `DESCRIPTION:${esc(`${desc}\n${new URL(url(D.slug), location.href).href}`)}`, "BEGIN:VALARM", "ACTION:DISPLAY", `DESCRIPTION:${esc(title)}`, "TRIGGER:PT0M", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n");
}
const alarm = (say, ...v) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([ics(...v)], { type: "text/calendar" })); a.download = "trip.ics"; a.click(); $(say).textContent = "받은 파일을 열면 휴대폰 달력에 들어갑니다." }, center = D.center ? `${D.center.name} ${D.center.tel}` : "국가동물보호정보시스템 www.animal.go.kr";
$("cal").onclick = () => alarm("kept", eve(), trip.day, `내일 ${D.name}: 목줄과 이름표 확인`, `이름표의 전화번호가 맞는지 보세요.\n놓쳤을 때: ${center}`);
kept(); if (last && $("fresh").textContent) who17(); remind();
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
  $("odds").replaceChildren(on ? "목줄이나 인식표가 적힌 구조된 개 100마리 가운데 " : "목줄이 적히지 않은 구조된 개 100마리 가운데 ", Object.assign(document.createElement("strong"), { textContent: n + "마리" }), "가 집에 돌아갔습니다"); nextStep();
};
$("go-lost").onclick = ev => { ev.preventDefault(); top2($("now")) };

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
if (store.get("me")) $("nametag").elements.pet.value = String(store.get("me")).slice(0, 8);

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
function write() {
  const w = f.when.value ? new Date(f.when.value) : null, when = w ? `${w.getMonth() + 1}월 ${w.getDate()}일 ${w.getHours()}시 ${String(w.getMinutes()).padStart(2, "0")}분쯤` : "";
  const rest = [`${when} ${f.at.value || D.name}에서 놓쳤습니다.`.trim(), f.look.value, f.tel.value && `보신 분은 연락 주세요: ${f.tel.value}`, D.center && `이 지역 보호센터: ${D.center.name}\n${D.center.tel}`].filter(Boolean).join("\n"), title = document.createElement("b"); title.textContent = `${f.kind.value}를 찾습니다.\n`;
  out.replaceChildren(fur(pair(f.kind.value, strap(f.look.value)), f.look.value), title, rest); out.classList.toggle("need", !f.tel.value);
}
$("lost").onclick = () => { post.hidden = false; f.when.value ||= new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 16); write(); post.scrollIntoView({ block: "start" }) };
// 아래 단추는 글을 가리지 않는다: 내려 읽는 동안과 찾는 글을 쓰는 동안 비켜 서고, 위로 조금만 올리면 돌아온다
const thumb = $("thumb"); let was = scrollY, writing = false, hold = 0;
const place = down => { nextStep(); thumb.classList.toggle("away", writing || down && scrollY > 80 && !calling()) };
// 이름을 부른 장면이 앞에 있는 동안에는 다음 단추가 늘 있다. 자판이 화면을 밀어 올려도 숨지 않는다
const calling = () => called && hail && night.getBoundingClientRect().bottom > innerHeight / 3;
addEventListener("scroll", () => { const d = scrollY - was; if (performance.now() < hold) { was = scrollY; return } if (Math.abs(d) > 6) { place(d > 0); was = scrollY } }, { passive: true });
new IntersectionObserver(v => { writing = v[0].isIntersecting; place(true) }, { rootMargin: "0px 0px -45% 0px" }).observe(post);
post.addEventListener("input", write); post.addEventListener("submit", ev => ev.preventDefault());
const copy = async () => { try { await navigator.clipboard.writeText(out.textContent); $("copy").textContent = "복사했습니다" } catch { getSelection().selectAllChildren(out); $("copy").textContent = SAY.noCopy } };
// 놓친 뒤에 이어지는 일: 결과 아래 단추에서 바로 열고, 길과 도움받을 곳과 알림을 AI 비서에게 한 번에 부탁한다
document.querySelector('.todo [href="#post"]').onclick = ev => { ev.preventDefault(); $("lost").click() };
// 자정을 넘겨 놓쳤으면 다음 날이 아니라 그날 아침이다
const morning = () => { const t = new Date(); if (t.getHours() >= 9) t.setDate(t.getDate() + 1); t.setHours(9, 0, 0, 0); return t }, when = () => `${new Date().getHours() < 9 ? "오늘" : "내일"} 아침 9시`;
$("again").onclick = () => alarm("post-said", morning(), "again-" + Date.now(), "센터에 우리 아이가 들어왔는지 다시 묻기", center);
$("ask").onclick = async () => {
  const c = D.center, seen = [...new Set(D.eyes.map(v => v.at))].slice(0, 3), text = [`우리 ${f.kind.value}를 놓쳤어. 아래 내용을 보고 도와줘.`, out.textContent.trim(), "", `1. 지금 있는 곳에서 ${c ? `${c.name}(${c.addr})` : "가까운 보호센터"}까지 가는 길을 알려 줘.`, "2. 가까운 동물병원과 도움받을 수 있는 곳의 전화번호를 정리해 줘.", "3. 국가동물보호정보시스템(https://www.animal.go.kr/)에 올릴 분실 신고와, 동네 모임과 SNS에 올릴 글을 준비해 줘.", `4. ${when()}에 센터에 다시 전화하라고 알려 줘.`, seen.length && `5. 최근 다른 동물이 발견된 자리도 지도로 보여 줘: ${seen.join(" / ")}`, "", "모르는 것만 묻고 차례로 해 줘. 전화를 걸거나 신고하거나 글을 올리기 전에는 나에게 먼저 보여 줘."].filter(v => v !== 0).join("\n"), files = [new File([text], "lost-dog.txt", { type: "text/plain" })];
  try { if (navigator.share) return await navigator.share(navigator.canShare?.({ files }) ? { text, files } : { text }) } catch (er) { if (er.name === "AbortError") return }
  try { await navigator.clipboard.writeText(text); $("post-said").textContent = "부탁하는 글을 복사했습니다. AI 비서 앱에 붙여 넣으세요." } catch { $("post-said").textContent = text }
};
$("copy").onclick = copy; $("send").onclick = async () => { if (!navigator.share) return copy(); try { await navigator.share({ text: out.textContent }) } catch (er) { if (er.name !== "AbortError") copy() } };

$("pick").onsubmit = ev => {
  ev.preventDefault(); const q = $("to").value.trim(), flat = s => s.replace(/\s/g, ""); if (!q) return $("to").focus();
  const hit = D.names[Object.keys(D.names).find(n => n === q) || Object.keys(D.names).find(n => flat(n).includes(flat(q)))];
  if (hit) location.href = url(hit); else $("miss").textContent = SAY.noPlace(q);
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
window.READY = true; const slow = $("stale"); if (slow && slow.textContent.startsWith("4초")) slow.remove();
