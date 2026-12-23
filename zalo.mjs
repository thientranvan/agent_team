// Cầu nối Zalo tài khoản cá nhân qua zca-js (không chính thức: Zalo có thể khóa tài khoản dùng công cụ này).
//   node zalo.mjs login   quét QR → lưu phiên vào state/zalo/creds.json
//   node zalo.mjs logout  đăng xuất phiên phía Zalo (gỡ khỏi danh sách thiết bị)
//   node zalo.mjs serve   nghe tin: ghi mọi tin vào msgs.jsonl; tin đầu mối nhắn → stdout (gateway chuyển trợ lý);
//                         gửi tin qua HTTP 127.0.0.1 (cổng + token trong port.json, chỉ máy này)
// Mỗi tài khoản chỉ 1 kết nối kiểu Zalo Web: mở Zalo Web/công cụ khác cùng tài khoản là phiên này bị đá ra.
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { Zalo, ThreadType, LoginQRCallbackEventType as Q } from "zca-js";

const DIR = process.env.ZALO_DIR || path.join(path.dirname(fileURLToPath(import.meta.url)), "state", "zalo");
const F = n => path.join(DIR, n);
const BOT = "🤖";  // tin hệ thống gửi đều mở đầu bằng dấu này: chat với chính mình (Cloud của tôi) không tự nghe lại
fs.mkdirSync(DIR, {recursive: true});
const readJSON = (n, d) => { try { return JSON.parse(fs.readFileSync(F(n), "utf8")); } catch { return d; } };
const writeSecret = (n, s) => { fs.writeFileSync(F(n) + ".tmp", s, {mode: 0o600}); fs.renameSync(F(n) + ".tmp", F(n)); };
const status = s => writeSecret("status.json", JSON.stringify({...readJSON("status.json", {}), ...s, t: Date.now() / 1000}));
const emit = e => process.stdout.write(JSON.stringify(e) + "\n");

// kích thước ảnh PNG/JPEG/GIF (zca-js cần khi gửi ảnh; khỏi cài thêm thư viện xử lý ảnh)
function imageMetadataGetter(p) {
  const b = fs.readFileSync(p), size = b.length;
  if (b.readUInt32BE(0) === 0x89504e47) return {width: b.readUInt32BE(16), height: b.readUInt32BE(20), size};
  if (b.toString("latin1", 0, 3) === "GIF") return {width: b.readUInt16LE(6), height: b.readUInt16LE(8), size};
  for (let i = 2; b[0] === 0xff && b[1] === 0xd8 && i + 9 < size; i += 2 + b.readUInt16BE(i + 2)) {
    const m = b[i + 1];
    if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return {width: b.readUInt16BE(i + 7), height: b.readUInt16BE(i + 5), size};
  }
  return null;
}
// Máy/IP lạ: quét mã 1 xong Zalo bắt quét thêm mã 2 trong vài giây (waiting-scan trả data.status 4 kèm mã mới).
// zca-js 2.4.0 chưa xử lý: hiện mã mới, đổi sang mã mới trong các lần hỏi sau, báo zca-js "chưa quét" để nó hỏi tiếp.
let qrCode = "", qrNext = "", qrFail = "";
async function fetch2(url, opt = {}) {
  if (qrNext && opt.body instanceof URLSearchParams && opt.body.get("code") === qrCode) opt.body.set("code", qrNext);
  const res = await fetch(url, opt);
  if (!String(url).includes("/qr/waiting-scan")) return res;
  const d = (await res.clone().json().catch(() => null))?.data;
  if (d?.status == 4 && d.code) {
    qrNext = d.code;
    if (d.image) fs.writeFileSync(F("qr.png"), Buffer.from(String(d.image).replace(/^data:image\/png;base64,/, ""), "base64"));
    console.log("Zalo cần quét thêm mã thứ 2 (máy lạ)");
    status({state: "qr2"});
    return Response.json({error_code: 8, error_message: "", data: null});
  }
  if (d?.status == 5) { qrFail = "Zalo từ chối ở bước mã thứ 2, bấm đăng nhập lại"; return Response.json({error_code: -1, data: null}); }
  return res;
}
const zalo = new Zalo({selfListen: true, checkUpdate: false, logging: false, imageMetadataGetter, polyfill: fetch2});

if (process.argv[2] === "selftest") {  // node zalo.mjs selftest: kiểm phần đọc kích thước ảnh, không cần mạng
  const t = path.join(DIR, ".t.png"), png = Buffer.alloc(24); png.writeUInt32BE(0x89504e47, 0); png.writeUInt32BE(640, 16); png.writeUInt32BE(480, 20);
  fs.writeFileSync(t, png); const r = imageMetadataGetter(t); fs.unlinkSync(t);
  if (r.width !== 640 || r.height !== 480) throw new Error("png");
  // mã thứ 2: Zalo trả status 4 + mã mới → zca-js nhận "chưa quét", các lần hỏi sau đi bằng mã mới
  const seen = [], real = globalThis.fetch;
  globalThis.fetch = async (u, o) => { seen.push(o.body.get("code")); return Response.json(seen.length === 1 ? {error_code: 0, data: {status: 4, code: "B"}} : {error_code: 0, data: {display_name: "x"}}); };
  qrCode = "A"; const ask = () => fetch2("https://id.zalo.me/account/authen/qr/waiting-scan", {body: new URLSearchParams({code: "A"})}).then(r => r.json());
  const a = await ask(), b = await ask();
  globalThis.fetch = real; fs.rmSync(F("status.json"), {force: true});
  if (a.error_code !== 8 || b.data.display_name !== "x" || seen.join() !== "A,B") throw new Error("qr2 " + JSON.stringify([a, b, seen]));
  console.log("ok"); process.exit(0);
}

if (process.argv[2] === "login") {
  let tries = 0;
  status({state: "qr", err: "", name: ""});
  await zalo.loginQR({}, ev => {
    if (ev.type === Q.QRCodeGenerated) { qrCode = ev.data.code; qrNext = ""; fs.writeFileSync(F("qr.png"), Buffer.from(ev.data.image, "base64")); console.log(`Quét mã QR bằng app Zalo: ${F("qr.png")}`); status({state: "qr"}); }
    else if (ev.type === Q.QRCodeExpired) { if (++tries < 3) ev.actions.retry(); else { status({state: "off", err: "mã QR hết hạn, bấm đăng nhập lại"}); ev.actions.abort(); } }
    else if (ev.type === Q.QRCodeScanned) status({state: "scanned", name: ev.data.display_name});
    else if (ev.type === Q.QRCodeDeclined) { status({state: "off", err: "đã từ chối trên điện thoại"}); ev.actions.abort(); }
    else if (ev.type === Q.GotLoginInfo) writeSecret("creds.json", JSON.stringify(ev.data));
  }).then(() => {
    fs.rmSync(F("qr.png"), {force: true});
    writeSecret("sync.req", JSON.stringify({days: 30}));  // vừa đăng nhập: xin điện thoại chuyển tin cũ sang
    status({state: "starting", err: ""}); console.log("Đăng nhập Zalo xong."); process.exit(0);
  }, e => {
    fs.rmSync(F("qr.png"), {force: true});
    if (readJSON("status.json", {}).state !== "off" || qrFail) status({state: "off", err: qrFail || String(e.message || e)});
    console.error(qrFail || String(e.message || e)); process.exit(1);
  });
} else if (process.argv[2] === "logout") {
  const creds = readJSON("creds.json");
  if (creds) try { await (await zalo.login(creds)).logout(); } catch (e) { console.error("đăng xuất phía Zalo lỗi:", e.message || e); }
  process.exit(0);
} else if (process.argv[2] === "serve") {
  const creds = readJSON("creds.json");
  if (!creds) { status({state: "off", err: "chưa đăng nhập"}); process.exit(3); }
  let api;
  try { api = await zalo.login(creds); }
  catch (e) { status({state: "off", err: "phiên hết hạn, đăng nhập lại: " + (e.message || e)}); process.exit(3); }
  const me = api.getOwnId();
  let myName = "";
  try { myName = (await api.fetchAccountInfo()).profile.displayName; } catch {}
  let owner = readJSON("owner.json", {}).id || "";
  const pair = owner ? "" : String(crypto.randomInt(100000, 1000000));
  let threads = readJSON("threads.json", {});
  async function loadThreads() {
    const t = {};
    try { for (const u of await api.getAllFriends()) t[u.userId] = {name: u.displayName || u.zaloName}; } catch (e) { console.error("bạn bè:", e.message); }
    try {
      const ids = Object.keys((await api.getAllGroups()).gridVerMap || {});
      for (let i = 0; i < ids.length; i += 50)
        for (const [id, g] of Object.entries((await api.getGroupInfo(ids.slice(i, i + 50))).gridInfoMap || {})) t[id] = {name: g.name, group: true};
    } catch (e) { console.error("nhóm:", e.message); }
    if (Object.keys(t).length) { threads = t; writeSecret("threads.json", JSON.stringify(t)); }
    return threads;
  }
  loadThreads();

  const log = r => {
    const f = F("msgs.jsonl");
    try { if (fs.statSync(f).size > 20 * 2 ** 20) fs.renameSync(f, f + ".1"); } catch {}
    fs.appendFileSync(f, JSON.stringify(r) + "\n", {mode: 0o600});
  };
  const sent = new Set();  // msgId tin hệ thống vừa gửi: đầu mối là chính mình thì Zalo dội lại, không coi là lệnh
  async function send(thread, text, files = [], group) {
    const type = (group ?? threads[thread]?.group) ? ThreadType.Group : ThreadType.User;
    const parts = []; for (let s = text || ""; s || !parts.length; s = s.slice(2000)) parts.push(s.slice(0, 2000));  // tin quá dài thì cắt
    let r;
    for (const [i, msg] of parts.entries()) {
      r = await api.sendMessage({msg, attachments: i === parts.length - 1 ? files : []}, thread, type);
      for (const x of [r.message, ...(r.attachment || [])]) if (x?.msgId) sent.add(String(x.msgId));
    }
    return r;
  }
  const say = text => owner && send(owner, `${BOT} ${text}`).catch(e => console.error("gửi đầu mối lỗi:", e.message));

  api.listener.on("message", m => {
    const d = m.data, c = d.content, group = m.type === ThreadType.Group;
    const text = typeof c === "string" ? c : [c?.title, c?.description].filter(x => typeof x === "string" && x).join(" · ");
    const url = typeof c === "object" && c ? c.href || "" : "";
    log({t: +d.ts / 1000, id: d.msgId, thread: m.threadId, group, tname: threads[m.threadId]?.name || (group ? "" : d.dName),
         from: d.uidFrom, name: m.isSelf ? myName : d.dName, self: m.isSelf, type: d.msgType, text, url, quote: d.quote?.msg || undefined});
    // người nhắn trong chat 1-1; tin mình gửi người khác (kể cả tin hệ thống gửi đầu mối) không tính
    const sender = group || text.startsWith(BOT) ? "" : m.isSelf ? (m.threadId === me ? me : "") : m.threadId;
    if (!sender) return;
    // ghép đầu mối: ai nhắn đúng mã ghép (kể cả chính mình trong «Cloud của tôi») thành người ra lệnh duy nhất
    if (!owner && pair && text.trim() === pair) {
      owner = sender;
      writeSecret("owner.json", JSON.stringify({id: owner, name: m.isSelf ? myName : d.dName}));
      status({owner, owner_name: m.isSelf ? myName : d.dName, pair: ""});
      return say("Đã ghép. Từ giờ nhắn ở đây là giao việc cho trợ lý.");
    }
    if (sender === owner)  // chờ chút: kết quả gửi (msgId) có thể về sau tin dội lại
      setTimeout(() => sent.has(String(d.msgId)) || emit({ev: "cmd", text: typeof c === "string" ? c : "", url,
        file: typeof c === "object" && c ? c.title || "" : "", type: d.msgType, quote: d.quote?.msg || ""}), m.isSelf ? 2500 : 0);
  });
  // tin cũ: Zalo không giữ tin 1-1 trên máy chủ, phải xin điện thoại chuyển sang (như nút "Đồng bộ tin nhắn" của Zalo Web)
  let syncing = null, ready = false;
  function saveSynced(convs) {
    const seen = new Set();
    try { for (const l of fs.readFileSync(F("msgs.jsonl"), "utf8").split("\n")) { const id = l.match(/"id":"([^"]+)"/)?.[1]; if (id) seen.add(id); } } catch {}
    let n = 0;
    for (const c of convs) {
      if (!c.threadId) continue;
      for (const m of c.messages) {
        const id = m.msgId !== "0" ? m.msgId : "c" + m.cliMsgId;
        if (seen.has(id)) continue;
        let text = m.content, url = "";
        try { const o = JSON.parse(m.content); if (o && typeof o === "object") { text = [o.title, o.description].filter(x => typeof x === "string" && x).join(" · "); url = o.href || ""; } } catch {}
        const a = m.meta?.attachs?.[0];
        if (a && !url) { url = a.href || ""; text = text || a.title || ""; }
        log({t: m.ts / 1000, id, thread: c.threadId, group: c.type === ThreadType.Group, tname: threads[c.threadId]?.name || "", from: m.uidFrom,
             name: m.uidFrom === me ? myName : threads[m.uidFrom]?.name || "", self: m.uidFrom === me, type: m.msgType, text, url, quote: m.meta?.quote?.msg || undefined, old: true});
        n++;
      }
    }
    return n;
  }
  const DEV = {3: "chờ bạn bấm đồng ý trên điện thoại", 6: "đã từ chối trên điện thoại", 7: "đã hủy trên điện thoại", 8: "điện thoại đang bận", 9: "điện thoại hết bộ nhớ"};
  function sync(days = 30) {
    if (syncing) return syncing;
    fs.rmSync(F("sync.req"), {force: true});
    status({sync: "đang xin điện thoại chuyển tin…"});
    return syncing = api.syncMessages({from: Date.now() - days * 864e5, confirmTimeout: 180000, onProgress: p => status({sync:
        p.type === "device_status" ? DEV[p.status] || "đang chuyển…" : p.type === "messages" ? `đang nhận: ${p.conversations}/${p.totalConversations} cuộc trò chuyện, ${p.messages} tin` : `${p.total} cuộc trò chuyện`})})
      .then(r => status({sync: `xong: thêm ${saveSynced(r.conversations)} tin cũ (${days} ngày)`, synced: Date.now() / 1000}))
      .catch(e => status({sync: "chưa được: " + (e.message || e)}))
      .finally(() => { syncing = null; });
  }
  api.listener.on("cipher_key", () => { ready = true; if (fs.existsSync(F("sync.req"))) sync(readJSON("sync.req", {}).days); });
  api.listener.on("connected", () => status({state: "on", err: ""}));
  api.listener.on("closed", (code, reason) => {
    status({state: "off", err: code === 3000 || code === 3003 ? "tài khoản đang mở Zalo Web/công cụ khác nên phiên này bị ngắt" : `mất kết nối (${code} ${reason || ""})`});
    process.exit(code === 3000 || code === 3003 ? 4 : 1);
  });
  api.listener.on("error", e => console.error("listener:", e?.message || e));

  process.stdin.on("end", () => process.exit(0)).resume();
  setInterval(() => fs.existsSync(F("creds.json")) || process.exit(0), 3000);  // đã đăng xuất  // gateway tắt/nạp lại (ống stdin đóng) thì thoát theo, không để 2 phiên đá nhau
  const token = crypto.randomBytes(24).toString("hex");
  const srv = http.createServer((req, res) => {
    const out = (code, o) => { res.writeHead(code, {"Content-Type": "application/json"}); res.end(JSON.stringify(o)); };
    if (req.headers["x-token"] !== token) return out(403, {error: "sai token"});
    let body = "";
    req.on("data", x => { body += x; });
    req.on("end", async () => {
      try {
        if (req.url === "/threads") return out(200, await loadThreads());
        if (req.url === "/sync") { if (!ready) return out(409, {error: "Zalo chưa kết nối xong, thử lại sau vài giây"}); sync(+JSON.parse(body).days || 30); return out(200, {ok: true}); }
        if (req.url === "/owner") { const d = JSON.parse(body); if (!owner) return out(409, {error: "chưa ghép đầu mối"}); return out(200, {ok: true, r: await send(owner, `${BOT} ${d.text || ""}`, d.files || [])}); }
        if (req.url === "/send") {
          const d = JSON.parse(body);
          if (!d.thread || (!d.text && !d.files?.length)) return out(400, {error: "thiếu người nhận hoặc nội dung"});
          return out(200, {ok: true, r: await send(String(d.thread), d.text || "", d.files || [], d.group)});
        }
        out(404, {error: "không có"});
      } catch (e) { out(500, {error: String(e.message || e)}); }
    });
  });
  srv.listen(0, "127.0.0.1", () => {
    writeSecret("port.json", JSON.stringify({port: srv.address().port, token}));
    status({state: "starting", me, name: myName, owner, pair, err: ""});
    api.listener.start({retryOnClose: true});
  });
} else {
  console.error("dùng: node zalo.mjs login|serve|selftest"); process.exit(2);
}
