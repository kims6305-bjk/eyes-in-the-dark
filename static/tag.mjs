// QR 이름표. 주인 화면(app.js)은 make()로 그림을 만들고, 찍은 사람의 화면(tag.html)은 이 파일이 그린다.
// 이름과 번호는 주소의 # 뒤에만 있다. # 뒤는 브라우저가 서버로 보내지 않는다.
export const digits = t => { const d = String(t).replace(/[\s().-]/g, ""); return /^0(10\d{8}|(1[16-9]|2|[3-6][1-5])\d{7,8}|70\d{8}|50\d{9})$/.test(d) ? d : "" };
export const pretty = d => d.replace(/^(02|050\d|0\d\d)(\d{3,4})(\d{4})$/, "$1-$2-$3");
export const pack = (name, tel) => btoa(String.fromCharCode(...new TextEncoder().encode(`${name.trim().slice(0, 8)}\n${digits(tel)}`))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
export function unpack(hash) {
  try { const [name, tel] = new TextDecoder("utf-8", { fatal: true }).decode(Uint8Array.from(atob(hash.replace(/^#/, "").replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0))).split("\n"); return name && name.length <= 8 && digits(tel) ? { name, tel: digits(tel) } : null } catch { return null }
}

// 이름표 그림: 제목 글꼴에는 화면에 쓰는 글자만 들어 있어, 어떤 이름이든 깨지지 않게 기기의 글꼴로 쓴다. 네모 칸이 정수 px이라 인쇄해도 흐려지지 않는다. QR이 긁혀도 연락되게 번호를 글로도 적는다
export async function make(name, tel, page) {
  const { default: qrcode } = await import("./qr.mjs"), link = `${page}#${pack(name, tel)}`, q = qrcode(0, "M"); q.addData(link); q.make(); 
  const n = q.getModuleCount(), cell = Math.floor(860 / (n + 8)), size = cell * (n + 8), c = document.createElement("canvas"), g = c.getContext("2d"); c.width = 1000; c.height = 1330;
  g.fillStyle = "#fffaf0"; g.fillRect(0, 0, 1000, 1330); g.fillStyle = "#17130d"; g.textAlign = "center";
  const put = (t, y, z) => { do g.font = `800 ${z}px "Apple SD Gothic Neo", "Noto Sans KR", sans-serif`; while (g.measureText(t).width > 900 && (z -= 2) > 20); g.fillText(t, 500, y) };
  put(name, 150, 130); put("저를 만나면 QR을 찍어 주세요", 225, 50); const x = Math.floor((1000 - size) / 2); g.fillStyle = "#fff"; g.fillRect(x, 260, size, size); g.fillStyle = "#17130d";
  for (let r = 0; r < n; r++) for (let k = 0; k < n; k++) if (q.isDark(r, k)) g.fillRect(x + (k + 4) * cell, 260 + (r + 4) * cell, cell, cell);
  put(pretty(digits(tel)), 1240, 96); return { link, canvas: c };
}

// 찍은 사람의 화면
if (document.body.dataset.tag !== undefined) {
  const $ = id => document.getElementById(id), show = () => {
    const t = unpack(location.hash), who = t?.name || (location.hash.length > 1 ? "" : "보리"); $("who").textContent = `${who && who + ", "}찾아 주셔서 고맙습니다`; document.title = who ? `${who}의 이름표` : "이름표";
    $("demo").hidden = !!t; $("demo").textContent = location.hash.length > 1 ? "이름표를 읽지 못했습니다. 이름표에 적힌 번호로 전화해 주세요." : "예시 화면입니다. 이름표를 찍으면 그 개의 이름과 연락처가 나옵니다."; $("here").disabled = !t; $("call").hidden = !t; $("sms").hidden = true; $("said").textContent = "";
    if (!t) return; $("call").href = `tel:${t.tel}`; $("num").textContent = pretty(t.tel);
    $("here").onclick = () => {
      $("said").textContent = "지금 있는 곳을 찾고 있습니다."; const from = location.hash, send = (where, say) => { if (location.hash !== from) return; const a = $("sms"); a.href = `sms:${t.tel}?&body=${encodeURIComponent(`${t.name}, 여기 있어요. ${where}`)}`; a.hidden = false; $("said").textContent = say; a.click() };
      if (!navigator.geolocation) return send("있는 곳: ", "위치를 읽지 못했습니다. 문자에 있는 곳을 적어 주세요.");
      navigator.geolocation.getCurrentPosition(p => send(`https://map.kakao.com/link/map/${encodeURIComponent(t.name)},${p.coords.latitude.toFixed(6)},${p.coords.longitude.toFixed(6)}`, "문자 앱이 열리면 보내기를 눌러 주세요."), () => send("있는 곳: ", "위치를 읽지 못했습니다. 문자에 있는 곳을 적어 주세요."), { enableHighAccuracy: true, timeout: 10000 });
    };
  };
  addEventListener("hashchange", show); show();
}
