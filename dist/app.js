"use strict";
const D = JSON.parse(document.getElementById("d").textContent), $ = i => document.getElementById(i);
const store = { get: k => { try { return JSON.parse(localStorage.getItem(k)) } catch { return null } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true } catch { return false } } };
const night = $("night"), torch = $("torch"), eyes = [...document.querySelectorAll(".eye")], url = s => D.up + "p/" + encodeURIComponent(s) + "/";
const ko = d => `${+d.slice(4, 6)}월 ${+d.slice(6, 8)}일`;
const H = +night.dataset.h; let x = 195, y = 250;

function shine(nx, ny) {
  x = Math.max(20, Math.min(370, nx)); y = Math.max(250, Math.min(H - 10, ny));  // 불빛이 위쪽 글을 덮지 않는다
  torch.setAttribute("cx", x); torch.setAttribute("cy", y);
  for (const b of eyes) b.classList.toggle("on", b.classList.contains("kept") || Math.hypot(parseFloat(b.style.left) * 3.9 - x, parseFloat(b.style.top) * H / 100 - y) < 78);
}
const at = ev => { if (ev.target.closest("form")) return; const r = night.getBoundingClientRect(); shine((ev.clientX - r.left) / r.width * 390, (ev.clientY - r.top) / r.height * H) };
night.addEventListener("pointermove", at); night.addEventListener("pointerdown", at);
// 처음에는 모두 어둠 속에서 딴 데를 본다. 부르거나 불빛을 끌어야 이쪽을 본다

const NS = "http://www.w3.org/2000/svg";
// 털색: build.py의 fur()와 같은 표
const FUR = [[/흰|백색|하얀|아이보리|크림|화이트/, "#f3ead6"], [/검|흑|블랙/, "#39434c"], [/갈|황|노란|브라운|초코|베이지|치즈/, "#c98a3c"], [/회|은색|그레이|고등어/, "#93a0ab"]];
function fur(svg, words) {
  words = words.replace(/\S*\s?(목줄|목걸이|하네스|인식표)/g, "");  // 목줄 색은 털색이 아니다
  const hit = FUR.map(([p, c]) => [words.search(p), c]).filter(h => h[0] >= 0).sort((a, b) => a[0] - b[0]);
  if (hit.length) { svg.style.setProperty("--fur", hit[0][1]); svg.style.setProperty("--ear", (hit[1] || hit[0])[1]) }
  return svg;
}
const STRAP = [[/빨|적색|레드/, "#d8432f"], [/파란|파랑|청|블루|하늘/, "#3f7fd0"], [/노란|노랑|옐로/, "#e3b62f"], [/초록|녹색|연두/, "#4f9a55"], [/분홍|핑크/, "#e08aa5"], [/검|블랙/, "#20262b"], [/흰|하얀/, "#efe9d8"], [/보라/, "#8a63b5"], [/주황/, "#e07f35"]];
const strap = words => { const m = words.match(/(\S*\s?\S*)\s?(목줄|목걸이|하네스|인식표)/); return m && (STRAP.find(([p]) => p.test(m[1])) || [0, "#b98a5a"])[1] };
function pair(kind, roof, tag) {
  const s = document.createElementNS(NS, "svg"), k = kind === "고양이" ? "cat" : "dog"; s.setAttribute("viewBox", roof !== undefined && kind ? "-12 -8 88 66" : "-18 -14 100 112"); s.setAttribute("class", "pair");
  const parts = roof !== undefined && kind ? [roof && ["roof", "roof"], ["head", k + "-peek"], ["open", k], ["lid", "shut"]] : kind ? [["head", k + "-sit"], tag && ["head", "collar"], ["open", k]] : [roof && ["roof", "roof"], ["open", k], ["lid", "shut"]];
  for (const [c, h] of parts.filter(Boolean)) { const u = document.createElementNS(NS, "use"); u.setAttribute("class", c); u.setAttribute("href", "#" + h); if (h === "collar") u.style.setProperty("--collar", tag); s.append(u) }
  return s;
}
// 이름을 부르면 눈들이 한꺼번에 켜지며 돌아본다. 소리는 크기만 재고 저장하지도 보내지도 않는다
const hail = $("hail"), hint = document.querySelector(".hint"), wait = Object.values(D.fate).filter(f => f === "wait").length; let called = !hail;
const cry = n => { const c = n.charCodeAt(n.length - 1) - 0xac00; return n + (c < 0 || c > 11171 ? "" : c % 28 ? "아" : "야") + "!" };
function call(name) {
  called = true; night.classList.add("rang"); $("go-end").textContent = "어떻게 됐을까요"; if (name) { $("sheet").elements.pet.value = name; hail.elements.me.value = name; store.set("me", name) }
  const all = Object.values(D.fate), home = all.filter(f => f === "home").length, big = s => Object.assign(document.createElement("b"), { textContent: s });
  hint.replaceChildren(name ? `“${cry(name)}” 부르는 소리에 ` : "부르는 소리에 ", big(`${eyes.length}마리`), "가 돌아봤습니다. 구조된 ", big(`${all.length}마리`), " 가운데 집에 돌아간 건 ", big(`${home}마리`), "입니다", dogs.length ? ". 한 번 더 불러 보세요" : ""); hint.setAttribute("role", "status");
  eyes.forEach((b, i) => setTimeout(() => b.classList.add("kept", "on", "turn"), matchMedia("(prefers-reduced-motion:reduce)").matches ? 0 : 120 + i * 70));
  lastName = name; hush(9000);
}
// 겁먹은 개는 불러도 달아날 수 있다는 수색 전문가의 조언을 옮긴 장면. 또 부르면 개들이 물러나고, 가만히 있으면 다가온다. 고양이는 움직이지 않는다
const dogs = eyes.filter((b, i) => D.eyes[i].kind === "개"); let quiet = 0, lastName = "";
const hush = ms => { clearTimeout(quiet); if (dogs.length) quiet = setTimeout(come, ms) };
function flee() { if (!dogs.length) return; night.classList.remove("near"); night.classList.add("flee"); hint.textContent = "개들이 물러났습니다. 이번에는 부르지 말고 가만히 기다려 보세요"; hush(3500) }
function come() {
  night.classList.remove("flee"); night.classList.add("near"); const b = dogs[0], v = D.eyes[eyes.indexOf(b)];
  if (!b.querySelector(".tag")) b.append(Object.assign(document.createElement("span"), { className: "tag" + (parseFloat(b.style.left) > 60 ? " r" : parseFloat(b.style.left) < 30 ? " l" : ""), textContent: `이 개는 ${ko(v.day)}에 발견됐습니다` }));
  hint.replaceChildren("가만히 있으니 다가옵니다. ", Object.assign(document.createElement("b"), { textContent: "겁먹은 개는 불러도 달아날 수 있으니" }), " 보이면 부르지 말고 앉으세요");
}
async function hear() {
  const b = $("go-end"); let mic;
  try { mic = await navigator.mediaDevices.getUserMedia({ audio: true }) } catch { hint.textContent = SAY.noMic; hail.elements.me.focus(); return }
  b.textContent = "지금 크게 부르세요"; b.classList.add("ear");
  const ac = new AudioContext(), an = ac.createAnalyser(), v = new Float32Array(an.fftSize); ac.createMediaStreamSource(mic).connect(an); await ac.resume();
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
if (hail) hail.onsubmit = ev => { ev.preventDefault(); const n = hail.elements.me.value.trim(); if (!n) return hail.elements.me.focus(); hail.elements.me.blur(); if (called && n === lastName) flee(); else { night.classList.remove("flee", "near"); call(n) } };

function open(i) {
  const v = D.eyes[i], c = $("card"); c.replaceChildren(); eyes[i].classList.add("kept", "on");
  const h = document.createElement("h2"), p = document.createElement("p"), a = document.createElement("a");
  h.textContent = v.at; p.textContent = [ko(v.day) + "에 발견", v.breed, v.color, v.sex, v.mark].filter(Boolean).join(", ");
  a.className = "call"; a.href = "tel:" + v.tel; const s = document.createElement("small"); s.textContent = "지금\u00a0데리고\u00a0있는 " + v.care; a.append(s, v.tel);
  const m = document.createElement("a"); m.className = "btn"; m.target = "_blank"; m.rel = "noopener"; m.textContent = "발견된 자리 지도로 보기"; m.href = "https://map.kakao.com/link/search/" + encodeURIComponent(v.at);
  c.append(fur(pair(v.kind, undefined, v.tag && strap(v.mark)), v.color), h, p, m, a); c.hidden = false; c.scrollIntoView({ block: "nearest" });
}
eyes.forEach((b, i) => { b.addEventListener("click", () => open(i)); b.addEventListener("focus", () => shine(parseFloat(b.style.left) * 3.9, parseFloat(b.style.top) * H / 100)) });

// 기울기: 처음 든 각도를 가운데로 삼는다
const tilt = $("tilt"); let zero = null, seen = false;
function lean(ev) { if (ev.beta == null) return; seen = true; zero ||= [ev.gamma, ev.beta]; shine(195 + (ev.gamma - zero[0]) * 7, 270 + (ev.beta - zero[1]) * 7) }
async function start() {
  try { if (DeviceOrientationEvent.requestPermission && await DeviceOrientationEvent.requestPermission() !== "granted") throw 0 }
  catch { $("note").textContent = SAY.noTilt; return }
  addEventListener("deviceorientation", lean); $("note").textContent = "폰을 기울여 비추세요.";
  setTimeout(() => { if (!seen) $("note").textContent = SAY.noSignal; else tilt.hidden = true }, 1200);
}
if ("DeviceOrientationEvent" in window && matchMedia("(pointer:coarse)").matches) { tilt.hidden = false; tilt.onclick = start }

// 지난번 뒤로 새로 켜진 눈, 그때 기다리던 눈의 결말
const last = store.get("eyes:" + D.slug), ids = Object.keys(D.fate).filter(i => D.fate[i] === "wait");
function since(last, F) {
  const fresh = Object.keys(F).filter(i => F[i] === "wait" && !last.includes(i)).length, n = k => last.filter(i => F[i] === k).length, left = [[n("home"), "마리가 주인에게 돌아갔고"], [n("new"), "마리가 입양되거나 풀려났고"], [n("gone"), "마리가 눈을 감았고"]].filter(x => x[0]).map(x => x.join("")).join(", ");
  return fresh || left ? `지난번에 본 뒤로 ${left ? left + ", " : ""}${fresh}마리가 새로 들어왔습니다.` : n("wait") ? `지난번에 본 ${n("wait")}마리가 아직 기다립니다.` : "";
}
if (last) {
  const fresh = ids.filter(i => !last.includes(i)), s = since(last, D.fate); $("fresh").textContent = s && !fresh.length ? s + " 기록은 매일 새벽 새로 받습니다." : s;
  D.eyes.forEach((v, k) => { if (fresh.includes(v.id) && eyes[k]) eyes[k].classList.add("new", "kept", "on") });
}
store.set("eyes:" + D.slug, ids);
if (hail && typeof store.get("me") === "string") hail.elements.me.value = store.get("me").slice(0, 8);  // 지난번에 부른 이름. 이 휴대폰에만 있다

// 우리 여행: 담아 둔 여행지와 떠나는 날은 이 휴대폰에만 있다. 다시 열면 첫 화면 맨 위에 남은 날, 그 동네의 새 소식, 달라진 AI 추천 수가 먼저 뜬다
// ponytail: 여행은 하나만 담는다. 둘 이상 담고 싶다는 사람이 생기면 목록으로 바꾼다
const days = d => Math.round((Date.parse(d) - Date.parse(new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10))) / 864e5);
const goodTrip = t => t && Object.values(D.names).includes(t.slug) && /^\d{4}-\d\d-\d\d$/.test(t.day) && !isNaN(Date.parse(t.day)) ? t : null;
let trip = goodTrip(store.get("trip"));
async function remind() {
  if (!trip || D.up && trip.slug !== D.slug) return;
  const n = days(trip.day), who = hail?.elements.me.value || store.get("me"), bold = document.createElement("b"), before = trip.slug === D.slug ? last : store.get("eyes:" + trip.slug); let d = D;
  if (n < 0) { store.set("trip", null); trip = null; $("fresh").prepend("담아 둔 여행은 잘 다녀왔나요? 다음 여행도 담아 두세요. "); return }
  if (trip.slug !== D.slug) try { d = JSON.parse(new DOMParser().parseFromString(await (await fetch(url(trip.slug))).text(), "text/html").getElementById("d").textContent) } catch { d = null }
  bold.textContent = `${typeof who === "string" && who ? who.slice(0, 8) + "의 " : ""}${Object.keys(D.names).find(k => D.names[k] === trip.slug)} 여행${n > 1 ? `까지 ${n}일` : n ? "이 내일입니다" : ", 오늘 떠납니다"}`;
  const news = [n < 2 && "목줄과 이름표부터 확인하세요.", d && before && since(before, d.fate), d && trip.answers && trip.answers !== d.answers && `AI가 추천한 답은 ${trip.answers}편에서 ${d.answers}편이 됐습니다.`].filter(Boolean).join(" ");
  $("fresh").replaceChildren(bold, news && document.createElement("br"), news); if (trip.slug !== D.slug) $("fresh").append(" ", Object.assign(document.createElement("a"), { href: url(trip.slug), textContent: "그 밤 열기" }));
}
const eve = () => { const t = new Date(trip.day + "T19:00"); t.setDate(t.getDate() - 1); return t };
function kept() {
  const here = trip && trip.slug === D.slug; $("kept-acts").hidden = !here; $("trip").elements.day.value = here ? trip.day : ""; $("keep").textContent = here ? "날짜 바꾸기" : "우리 여행 담아 두기";
  if (here) { $("cal").hidden = eve() < new Date(); $("kept").textContent = days(trip.day) ? `담았습니다. ${ko(trip.day.replace(/-/g, ""))}, 떠나는 날까지 ${days(trip.day)}일 남았습니다.` : "담았습니다. 오늘 떠납니다. 목줄과 이름표부터 확인하세요." }
}
$("trip").elements.day.min = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
$("trip").onsubmit = ev => {
  ev.preventDefault(); trip = goodTrip({ slug: D.slug, day: ev.target.elements.day.value, answers: D.answers }); if (!trip) return;
  const saved = store.set("trip", trip); kept(); if (!saved) $("kept").textContent = SAY.noKeep; if ($("mine").classList.contains("on")) $("go-end").textContent = "우리 아이 그림 만들기";
};
$("drop").onclick = () => { trip = null; store.set("trip", null); kept(); $("kept").textContent = "지웠습니다."; if (last) $("fresh").textContent = since(last, D.fate); else $("fresh").replaceChildren() };
// 가기 전날 저녁 7시 일정 하나. 휴대폰 달력이 그 시각에 알린다
function ics() {
  const p2 = v => String(v).padStart(2, "0"), at = t => `${t.getFullYear()}${p2(t.getMonth() + 1)}${p2(t.getDate())}T${p2(t.getHours())}${p2(t.getMinutes())}00`, a = eve(), z = new Date(+a + 18e5), esc = s => s.replace(/[\\;,]/g, "\\$&").replace(/\n/g, "\\n");
  return ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//eyes//ko", "BEGIN:VEVENT", `UID:${trip.day}-${encodeURIComponent(trip.slug)}@ai-daengnyang`, `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, "")}`, `DTSTART:${at(a)}`, `DTEND:${at(z)}`, `SUMMARY:${esc(`내일 ${D.name}: 목줄과 이름표 확인`)}`, `DESCRIPTION:${esc(`이름표의 전화번호가 맞는지 보세요.${D.center ? `\n놓쳤을 때: ${D.center.name} ${D.center.tel}` : ""}\n${new URL(url(D.slug), location.href).href}`)}`, "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:목줄과 이름표 확인", "TRIGGER:PT0M", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""].join("\r\n");
}
$("cal").onclick = () => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([ics()], { type: "text/calendar" })); a.download = "trip.ics"; a.click(); $("kept").textContent = "받은 파일을 열면 휴대폰 달력에 들어갑니다." };
kept(); remind();

// 눈들의 결말
const herd = $("herd"), sets = JSON.parse(herd.dataset.sets), KEYS = ["home", "new", "wait", "gone"], LABEL = { home: "주인에게 돌아감", new: "입양되거나 풀려남", wait: "주인을 기다림", gone: "눈을 감음" }, still = matchMedia("(prefers-reduced-motion:reduce)").matches; let cur = 0;
$("end").classList.add("shut");
function gather(k) {
  cur = k; herd.className = ""; $("ask").textContent = sets[k].head; $("ask").hidden = false; $("end").classList.add("shut"); const list = KEYS.flatMap(f => Array(sets[k][f]).fill(f)); let s = 7;
  for (let i = list.length - 1; i > 0; i--) { s = s * 16807 % 2147483647; const m = s % (i + 1); [list[i], list[m]] = [list[m], list[i]] }
  const pool = { home: [], new: [], wait: [], gone: [] }; if (!k) for (const i in D.looks) pool[D.fate[i]].push(D.looks[i]);  // 그 동네의 눈은 기록에 적힌 종과 털색을 따른다
  herd.replaceChildren(...list.map((f, i) => { const b = document.createElement("span"); b.dataset.f = f; const [kind, color] = k || sets.length < 3 ? ["개", ""] : pool[f].pop(); b.append(fur(pair(kind, f === "home"), color)); return b }));
  herd.classList.toggle("many", list.length > 60);
  document.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-pressed", +b.dataset.k === k)); $("end").querySelectorAll("p").forEach(p => p.hidden = +p.dataset.k !== k);
}
// 흩어진 눈이 결말끼리 모인다. 눈은 제자리에서 출발해 자기 무리로 옮겨 가고, 무리마다 이름과 수가 붙는다
function tell() {
  const all = [...herd.querySelectorAll("span")], from = new Map(all.map(b => [b, b.getBoundingClientRect()])), y0 = herd.getBoundingClientRect().top;
  herd.classList.add("told"); $("tell").hidden = true; $("ask").hidden = true; $("end").classList.remove("shut"); $("go-end").textContent = "목줄 채워 보기";
  const moved = herd.getBoundingClientRect().top - y0;
  herd.replaceChildren(...KEYS.filter(f => f === "home" || sets[cur][f]).map(f => { const g = document.createElement("div"), p = document.createElement("p"), n = document.createElement("strong"); g.className = "g " + f; p.dataset.f = f; n.textContent = sets[cur][f]; p.append(LABEL[f], n); g.append(p, ...all.filter(b => b.dataset.f === f)); return g }));
  herd.querySelectorAll(".home svg").forEach(s => s.setAttribute("viewBox", "-46 -62 156 122"));  // 집은 결말을 본 뒤에만 자리를 차지한다
  if (!still) all.forEach((b, i) => { const o = from.get(b), n = b.getBoundingClientRect(); b.animate([{ transform: `translate(${o.left - n.left}px,${o.top - n.top + moved}px)` }, { transform: "none" }], { duration: 900, delay: i * 500 / all.length, easing: "cubic-bezier(.3,0,.1,1)", fill: "backwards" }) });
}
gather(0); $("tell").onclick = tell;
document.querySelectorAll(".tabs button").forEach(b => b.onclick = () => { const was = herd.classList.contains("told"); gather(+b.dataset.k); if (was) requestAnimationFrame(() => requestAnimationFrame(tell)) });

// 엄지 자리의 큰 단추: 어느 화면에서든 같은 자리에 있고, 부르기, 결말, 목줄, 여행, 그림 순서로 바뀐다
const top2 = (el, off = 12) => scrollTo({ top: el.getBoundingClientRect().top + scrollY - off, behavior: still ? "auto" : "smooth" });
$("go-end").onclick = () => {
  if (!called) return hear();
  if ($("mine").classList.contains("on") && !trip) return top2($("trip"));
  if ($("mine").classList.contains("on")) { top2($("sheet"), 120); return $("sheet").elements.pet.focus({ preventScroll: true }) }
  if (herd.classList.contains("told")) return top2($("mine"));
  top2($("fate")); setTimeout(tell, still ? 0 : 650);
};
// 목줄 채우기: 집으로 돌아가는 수가 구조 기록대로 바뀐다
$("strap").onclick = () => {
  const on = $("mine").classList.toggle("on"), h = $("hund"), n = +(on ? h.dataset.tag : h.dataset.bare); $("strap").setAttribute("aria-pressed", on); $("strap").textContent = on ? "목줄 풀기" : "목줄 채우기";
  [...h.children].forEach((x, i) => { x.style.transitionDelay = still ? "0s" : Math.max(0, i - 13) * 45 + "ms"; x.classList.toggle("on", i < n) });
  $("odds").replaceChildren(on ? "목줄이나 인식표가 적힌 구조된 개 100마리 가운데 " : "목줄이 적히지 않은 구조된 개 100마리 가운데 ", Object.assign(document.createElement("strong"), { textContent: n + "마리" }), "가 집에 돌아갔습니다"); if (on) $("go-end").textContent = trip ? "우리 아이 그림 만들기" : "우리 여행 담아 두기";
};
$("go-lost").onclick = () => top2($("now"));

const COLOR = { home: "#fff3c9", new: "#8ccf9b", wait: "#f2c14e", gone: "#93a393" };
function picture(pet) {
  const c = document.createElement("canvas"), g = c.getContext("2d"), v = sets[cur], total = KEYS.reduce((a, k) => a + v[k], 0); c.width = 1080; c.height = 1350;
  for (const [y, c] of [[0, "#16243f"], [270, "#1c3558"], [960, "#e8a06f"], [975, "#c2371f"]]) { g.fillStyle = c; g.fillRect(0, y, 1080, 1350) }
  const put = (t, y, z, col = "#fff6e3") => { g.fillStyle = col; do g.font = `${z}px Night, sans-serif`; while (g.measureText(t).width > 940 && (z -= 2) > 20); g.fillText(t, 70, y) };
  put(D.name, 140, 84); put(`${v.head}, ${herd.dataset.span}`, 225, 42, "#cfd9ea");
  const list = [...herd.querySelectorAll("span")].map(b => b.dataset.f).sort((a, b) => KEYS.indexOf(a) - KEYS.indexOf(b)), col = total > 60 ? 12 : total > 24 ? 9 : 6, w = 940 / col, h = Math.min(w * .82, 680 / Math.ceil(total / col));
  list.forEach((f, i) => { const x = 70 + (i % col) * w + w / 2, y = 300 + Math.floor(i / col) * h + h / 2, z = Math.min(w, h) * .2;
    for (const m of [-1, 1]) { g.save(); g.translate(x + m * z * 1.45, y); g.scale(m * z / 9, z / 9);
      if (f === "gone") { g.strokeStyle = COLOR.gone; g.lineWidth = 2.4; g.lineCap = "round"; g.stroke(new Path2D("M-8 -1Q0 6.5 8 -1")) } else { g.fillStyle = COLOR[f]; g.fill(new Path2D("M-8.6 1C-8.6 -5.4 -4 -8.4 1 -8.2C6 -8 8.8 -4.6 8.6 .4C8.4 5.4 4.6 8.4 0 8.4C-5 8.4 -8.6 5.6 -8.6 1Z")); g.fillStyle = "#15241d"; g.beginPath(); g.arc(0, 0, 6.1, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(m * -2.4, -3.6, 1.7, 0, 7); g.fill() } g.restore() }
    if (f === "home") { g.strokeStyle = "#fff3c9"; g.lineWidth = 4; g.beginPath(); g.moveTo(x - w * .42, y - h * .16); g.lineTo(x, y - h * .48); g.lineTo(x + w * .42, y - h * .16); g.stroke() } });
  put(`집에 돌아간 ${v.home}마리`, 1055, 88, "#fff3c9"); put(`입양이나 방사 ${v.new}  ·  주인을 기다림 ${v.wait}  ·  감은 눈 ${v.gone}`, 1125, 40, "#cfd9ea");
  put(pet ? `${pet}, 이름과 연락처를 달고 떠나자` : "이름과 연락처를 달고 떠나자", 1235, 62); put("GenRank.com, 국가동물보호정보시스템", 1305, 26, "#cfd9ea"); return c;
}
$("sheet").onsubmit = async ev => {
  ev.preventDefault(); await document.fonts.load("40px Night"); if (!herd.classList.contains("told")) tell();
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
  const rest = [`${when} ${f.at.value || D.name}에서 놓쳤습니다.`.trim(), f.look.value, f.tel.value && `보신 분은 ${f.tel.value}로 연락 주세요.`, D.center && `이 지역 보호센터: ${D.center.name}\n${D.center.tel}`].filter(Boolean).join("\n"), title = document.createElement("b"); title.textContent = `${f.kind.value}를 찾습니다.\n`;
  out.replaceChildren(fur(pair(f.kind.value, undefined, strap(f.look.value)), f.look.value), title, rest); out.classList.toggle("need", !f.tel.value);
}
$("lost").onclick = () => { post.hidden = false; f.when.value ||= new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 16); write(); post.scrollIntoView({ block: "start" }) };
// 아래 단추는 글을 가리지 않는다: 내려 읽는 동안과 찾는 글을 쓰는 동안 비켜 서고, 위로 조금만 올리면 돌아온다
const thumb = $("thumb"); let was = scrollY, writing = false;
const place = down => thumb.classList.toggle("away", writing || down && scrollY > 80);
addEventListener("scroll", () => { const d = scrollY - was; if (Math.abs(d) > 6) { place(d > 0); was = scrollY } }, { passive: true });
new IntersectionObserver(v => { writing = v[0].isIntersecting; place(true) }, { rootMargin: "0px 0px -45% 0px" }).observe(post);
post.addEventListener("input", write); post.addEventListener("submit", ev => ev.preventDefault());
const copy = async () => { try { await navigator.clipboard.writeText(out.textContent); $("copy").textContent = "복사했습니다" } catch { getSelection().selectAllChildren(out); $("copy").textContent = SAY.noCopy } };
$("copy").onclick = copy; $("send").onclick = async () => { if (!navigator.share) return copy(); try { await navigator.share({ text: out.textContent }) } catch (er) { if (er.name !== "AbortError") copy() } };

$("pick").onsubmit = ev => {
  ev.preventDefault(); const q = $("to").value.trim(), flat = s => s.replace(/\s/g, ""); if (!q) return $("to").focus();
  const hit = D.names[q] || D.names[Object.keys(D.names).find(n => flat(n).includes(flat(q)))];
  if (hit) location.href = url(hit); else $("miss").textContent = SAY.noPlace(q);
};
const u = document.body.dataset.until, old = Math.floor((Date.now() - new Date(`${u.slice(0, 4)}-${u.slice(4, 6)}-${u.slice(6)}T00:00`)) / 864e5);
if (document.body.dataset.failed) tellTop(SAY.failed(document.body.dataset.failed, u)); else if (old > 3) tellTop(SAY.old(old)); else if (document.body.dataset.failedAi) tellTop(SAY.failedAi(document.body.dataset.failedAi));
window.READY = true; const slow = $("stale"); if (slow && slow.textContent.startsWith("4초")) slow.remove();
