"""Kiểm tra offline: python3 test_team.py"""
import importlib.machinery, importlib.util
from pathlib import Path

loader = importlib.machinery.SourceFileLoader("team", str(Path(__file__).with_name("team")))
team = importlib.util.module_from_spec(importlib.util.spec_from_loader("team", loader))
loader.exec_module(team)
import tempfile
TMP = Path(tempfile.mkdtemp())  # test không bao giờ đụng state/ thật, không nhắn Telegram thật
team.STATE, team.LOGS, team.AGENTS, team.KB, team.UPLOADS = (TMP / d for d in ("state", "logs", "agents", "kb", "uploads"))
team.QUEUE, team.REG, team.PLAN = team.STATE / "queue", team.STATE / "registry.json", team.STATE / "plan.json"
team.CHATLOG = team.STATE / "chat.jsonl"
team.TALK = team.STATE / "talk.jsonl"
team.ZALO = team.STATE / "zalo"  # không bao giờ gọi cầu nối Zalo thật
team.TOKEN = team.CHAT_ID = team.WEB_USER = team.PORTAL = team.PORTAL_CODE = ""  # bỏ cấu hình thật của máy
m1, m2 = team.tg("sendMessage", {})["message_id"], team.tg("sendMessage", {})["message_id"]
assert m1 < m2, (m1, m2)  # chưa có bot: không gọi Telegram, id tin tự đánh tăng dần

r, s = "", None
for line in ['{"type":"thread.started","thread_id":"T1"}', '{"type":"turn.started"}',
             '{"type":"item.completed","item":{"type":"agent_message","text":"xong"}}', 'rác', '42']:
    r, s = team.parse(line, r, s)
assert (r, s) == ("xong", "T1"), (r, s)
assert team.parse('{"type":"result","result":"OK","session_id":"S1"}', "", None) == ("OK", "S1")
print("ok")

# theo dõi: agent con chạy lâu thì báo tiến độ đúng 1 lần mỗi WATCH_MINUTES, bỏ qua main và agent rảnh
import os, types
W = team.WATCH_MINUTES * 60
REG = {"main": {"status": "busy", "pid": os.getpid(), "since": 0},
       "slide": {"status": "busy", "pid": os.getpid(), "since": 0, "task": "làm ppt", "brief": "làm ppt"},
       "excel": {"status": "idle", "pid": None}}
team.load = lambda: REG
seen = {}
assert team.due(seen, W - 1) == [] and team.due(seen, W + 1) == ["slide"] and team.due(seen, W + 2) == []
assert team.due(seen, 2 * W + 2) == ["slide"]
assert team.fmt({"from": "gateway", "kind": "watch", "text": "x"}).startswith("[THEO DÕI")
assert team.fmt({"from": "gateway", "kind": "note", "text": "x"}).startswith("[GHI CHÚ HỆ THỐNG")
# tóm tắt rẻ gửi thẳng người dùng; trợ lý chỉ bị đánh thức khi agent đứng im 3 lần báo liền, không theo nhận xét của model rẻ
real_run, real_say, real_enq, real_prog = team.subprocess.run, team.say, team.enqueue, team.progress
said, sent, edits = [], [], []
team.say = lambda text, buttons=None, edit=None: said.append(text) or edits.append(edit) or {"message_id": 7}
team.enqueue = lambda to, text, frm, kind, hops, start=True: sent.append((to, kind)) or True
logs, asked = ["việc 1"], []
team.progress = lambda n, k=10: logs[-1]
def fake_model(reply):
    team.subprocess.run = lambda *a, **k: asked.append(k["input"]) or types.SimpleNamespace(stdout=reply)
fake_model("• Đã xong: a\n• Đang làm: b\n• Còn lại: c")
team.report_progress("slide")
assert "Đang làm: b" in said[-1] and sent == [] and "Còn lại" in asked[-1] and "ngôi thứ ba" in asked[-1], (said, sent)
assert edits == [None], edits  # tin tiến độ đầu tiên của việc: tin mới
logs.append("việc 2")  # có hành động mới: viết lại tin, sửa ngay tại tin cũ (không thêm tin mới vào chat)
fake_model("• Đang làm: ngủ\nCẦN XEM: chờ lâu")
team.report_progress("slide")
assert sent == [] and "CẦN XEM" not in asked[-1], (said, sent)  # model rẻ có nói gì cũng không đánh thức trợ lý
assert "Đang làm: b" in asked[-1] and "thay chỗ" in asked[-1] and edits[-1] == 7, (asked[-1], edits)
team.report_progress("slide")  # không có hành động mới: không gọi model, giữ tóm tắt cũ trong tin
assert len(asked) == 2 and "chưa có gì mới" in said[-1] and "ngủ" in said[-1] and edits[-1] == 7 and sent == [], (asked, said)
team.ALERTED.clear()
team.report_progress("slide")  # im 2 lần liền: chưa báo
assert sent == [], sent
team.report_progress("slide")  # im 3 lần liền (15 phút): báo trợ lý xem
assert len(asked) == 2 and sent == [("main", "watch")], sent
team.report_progress("slide")  # cùng việc: 30 phút mới báo lại
assert len(sent) == 1, sent
team.subprocess.run, team.say, team.enqueue, team.progress = real_run, real_say, real_enq, real_prog
print("ok watch")

# hiển thị: markdown của agent → HTML Telegram, ký tự đặc biệt được escape
assert team.md("**a** `b` <x>\n- c") == "<b>a</b> <code>b</code> &lt;x&gt;\n• c", team.md("**a** `b` <x>\n- c")
assert team.setting({"cli": "codex", "model": "gpt-6.1-sol", "effort": "high"}) == "codex · gpt-6.1-sol · high"
print("ok md")

# mỗi agent đúng 1 icon theo mảng; thiếu icon thì dấu trung tính, không ngẫu nhiên
assert team.avatar("x", {"icon": "⚖️", "color": "🟦"}) == "⚖️" and team.avatar("y", {}) == "🔹"
assert team.avatar("main") == "🤖"
print("ok icon")

# đề xuất của trợ lý kết thúc bằng [CHỜ XÁC NHẬN] → hiện nút Đồng ý/Hủy, ẩn dòng đánh dấu
calls = []
team.say = lambda text, buttons=None, edit=None: calls.append((text, buttons))
team.say_md = lambda text, head="": calls.append((text, None))
team.route("main", ["user"], "📋 Đề xuất\n• Phạm vi: x\n[CHỜ XÁC NHẬN]", "xong", 0, 5)
assert calls and calls[0][1][0][0]["callback_data"] == "ok" and "CHỜ XÁC NHẬN" not in calls[0][0], calls
assert len(calls[0][1]) == 1 and "nghiêm ngặt" not in calls[0][0].lower(), calls  # mặc định không có nút nghiêm ngặt
calls.clear()
team.route("main", ["user"], "Xong.", "xong", 0, 5)
assert calls == [("Xong.", None)], calls
print("ok confirm")

# waitfor: dừng ngay khi khớp dấu hiệu, hoặc khi kết quả đứng yên; quá giờ thì báo chưa xong
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    team.waitfor("echo xong", until="xong", every=0)
    team.waitfor("echo a", every=0)
    try:
        team.waitfor("python3 -c 'import time; print(time.time())'", every=0, limit=0)
        assert False, "phải báo quá giờ"
    except SystemExit:
        pass
old_max, team.WAIT_MAX = team.WAIT_MAX, 0  # --max lớn hơn mức chuẩn bị ghìm lại
try:
    with contextlib.redirect_stdout(io.StringIO()):
        team.waitfor("python3 -c 'import time; print(time.time())'", every=0, limit=600)
    raise AssertionError("waitfor không ghìm --max")
except SystemExit:
    pass
team.WAIT_MAX = old_max
print("ok waitfor")

# token/chi phí: claude ở dòng result, codex ở turn.completed
acc = {"tok": 0, "usd": 0.0}
team.usage('{"type":"result","total_cost_usd":0.5,"usage":{"input_tokens":10,"cache_read_input_tokens":1000,"output_tokens":5}}', acc)
team.usage('{"type":"turn.completed","usage":{"input_tokens":100,"output_tokens":20}}', acc)
team.usage("rác", acc)
assert acc == {"tok": 1135, "usd": 0.5}, acc
team.usage('{"type":"result","total_cost_usd":0.6,"usage":{}}', acc)  # 2 dòng result trong 1 lượt: số cộng dồn, lấy số cuối chứ không cộng
assert acc["usd"] == 0.6, acc
# sự kiện permission_denied của claude có message là chuỗi: không được vấp (từng làm hủy oan cả lượt)
team.trace('{"type":"system","subtype":"permission_denied","tool_name":"Bash","message":"Dangerous rm"}', {"n": {}, "ids": {}, "read": {}, "write": {}, "web": {}, "fail": []})
team.usage('{"type":"assistant","message":"chuỗi"}', acc)
calls.clear()
team.enqueue = lambda to, text, frm, kind, hops, start=True: calls.append((to, kind)) or True
team.route("slide", ["main"], "xong", "xong", 0, 75, {"tok": 85000, "usd": 0.42})
assert "85k token · $0.42" in calls[0][0] and "1 phút" in calls[0][0] and calls[1] == ("main", "report"), calls
team.enqueue = real_enq
print("ok usage")

# kế hoạch: trợ lý lưu sẵn bước giao việc, bấm ✅ thì hệ thống tự chạy
import json
with contextlib.redirect_stdout(io.StringIO()):
    team.plan(["send", "slide", "làm ppt", "--new", "--effort", "high"])
    team.plan(["set", "slide", "--model", "opus"])
    try:
        team.plan(["kill", "slide"])
        assert False, "kế hoạch chỉ gồm spawn/send/set"
    except SystemExit:
        pass
assert json.loads(team.PLAN.read_text())[0] == ["send", "slide", "làm ppt", "--new", "--effort", "high"]
ran, notes = [], []
team.subprocess.run = lambda argv, **k: ran.append(argv[2:]) or types.SimpleNamespace(stdout="đã gửi", stderr="")
team.enqueue = lambda to, text, frm, kind, hops, start=True: notes.append((to, kind, start)) or True
assert team.run_plan() and len(ran) == 2 and notes == [("main", "note", False)] and not team.PLAN.exists()
assert team.run_plan() is False
team.subprocess.run, team.enqueue = real_run, real_enq
print("ok plan")

# tự cập nhật từ git: chỉ fast-forward; bản mới không qua test thì quay về bản cũ và không thử lại
import subprocess as sp
def g(d, *a):
    sp.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, check=True)
src, dst = TMP / "src", TMP / "dst"
src.mkdir()
g(src, "init", "-q", "-b", "main")
(src / "test_team.py").write_text("")
g(src, "add", ".")
g(src, "commit", "-qm", "v1")
sp.run(["git", "clone", "-q", str(src), str(dst)], check=True)
msgs, real_root = [], team.ROOT
team.sysmsg, team.ROOT = msgs.append, dst
team.update()
assert msgs == [], msgs
(src / "test_team.py").write_text("raise SystemExit(1)")
g(src, "commit", "-qam", "v2 hỏng")
team.update()
team.update()
assert len(msgs) == 1 and "giữ bản cũ" in msgs[0] and (dst / "test_team.py").read_text() == "", msgs
(src / "test_team.py").write_text("print('ok')")
g(src, "commit", "-qam", "v3")
team.update()
assert "v3" in msgs[-1] and "ok" in (dst / "test_team.py").read_text(), msgs
team.ROOT = real_root
print("ok update")
# xuất / nhập: chuyển nguyên hệ thống sang thư mục (máy) khác: dữ liệu, phiên làm việc, đường dẫn đổi theo chỗ mới
import tarfile, re
saved = {k: getattr(team, k) for k in ("ROOT", "STATE", "AGENTS", "KB", "UPLOADS", "LOGS", "QUEUE", "REG", "CLAUDE_HOME", "CODEX_HOME", "load")}
def use(r):
    team.ROOT, team.STATE, team.AGENTS, team.KB, team.UPLOADS, team.LOGS = r, r / "state", r / "agents", r / "kb", r / "uploads", r / "logs"
    team.QUEUE, team.REG = r / "state" / "queue", r / "state" / "registry.json"
    team.load = lambda: json.loads(team.REG.read_text()) if team.REG.exists() else {}  # test trước đã thay load bằng bản giả
    for d in ("assistant", "state"):
        (r / d).mkdir(parents=True, exist_ok=True)
A, B = (TMP / "mayA").resolve(), (TMP / "mayB").resolve()
team.CLAUDE_HOME, team.CODEX_HOME = TMP / "claude-home", TMP / "codex-home"
use(A)
(A / ".env").write_text("TELEGRAM_TOKEN=x\n")
for rel, text in (("assistant/NOTES.md", "sổ tay"), ("assistant/CLAUDE.md", "quy tắc cũ"), ("state/path", "/bin"), ("agents/van/NOTES.md", f"file ở {A}/agents/van/out/a.docx"),
                  ("uploads/sent/1/a.pdf", f"%PDF {A}"), ("state/chat.jsonl", json.dumps({"kind": "file", "path": f"{A}/uploads/sent/1/a.pdf"}) + "\n")):
    (A / rel).parent.mkdir(parents=True, exist_ok=True)
    (A / rel).write_text(text)
team.REG.write_text(json.dumps({"main": {"cli": "claude", "session": "S0", "status": "idle", "pid": None},
                                "van": {"cli": "claude", "session": "S1", "status": "busy", "pid": os.getpid(), "brief": "soạn công văn"},
                                "cx": {"cli": "codex", "session": "T1", "status": "idle", "pid": None}}))
sess = team.CLAUDE_HOME / "projects" / team.proj(A / "agents" / "van")
(sess / "S1" / "subagents").mkdir(parents=True)
(sess / "S1.jsonl").write_text(json.dumps({"cwd": str(A / "agents" / "van")}) + "\n")
(sess / "S1" / "subagents" / "x.jsonl").write_text("{}\n")
(team.CODEX_HOME / "sessions" / "2026" / "12").mkdir(parents=True)
(team.CODEX_HOME / "sessions" / "2026" / "12" / "rollout-1-T1.jsonl").write_text(json.dumps({"cwd": str(A / "agents" / "cx")}))
out, n, skipped = team.export_data(TMP / "xuat.tgz")
names = tarfile.open(out).getnames()
assert oct(out.stat().st_mode & 0o777) == "0o600" and "data/.env" in names and "data/assistant/NOTES.md" in names, names
assert "data/assistant/CLAUDE.md" not in names and "data/state/path" not in names  # mã nguồn, file gắn với máy: không mang đi
assert {"sessions/claude/van/S1.jsonl", "sessions/claude/van/S1/subagents/x.jsonl", "sessions/codex/2026/12/rollout-1-T1.jsonl"} <= set(names), names
use(B)
team.CODEX_HOME = TMP / "codex-home-B"
(B / "agents" / "cu").mkdir(parents=True)
(B / "agents" / "cu" / "NOTES.md").write_text("dữ liệu cũ của máy B")
team.REG.write_text(json.dumps({"main": {"cli": "claude", "status": "idle", "pid": None}}))
with contextlib.redirect_stdout(io.StringIO()) as o:
    team.import_data(out)
bk = re.search(r"dự phòng: (\S+)", o.getvalue())
assert bk and "data/agents/cu/NOTES.md" in tarfile.open(bk.group(1)).getnames(), o.getvalue()  # dữ liệu cũ của máy B được lưu trước khi thay
Path(bk.group(1)).unlink()
assert not (B / "agents" / "cu" / "NOTES.md").exists() and (B / "assistant" / "NOTES.md").read_text() == "sổ tay"
assert str(B) in (B / "agents" / "van" / "NOTES.md").read_text() and str(A) not in (B / "state" / "chat.jsonl").read_text()
assert (B / "uploads" / "sent" / "1" / "a.pdf").read_text() == f"%PDF {A}"  # file của người dùng giữ nguyên từng byte
assert (B / ".env").read_text() == "TELEGRAM_TOKEN=x\n" and not (B / "state" / "path").exists()
nb = team.CLAUDE_HOME / "projects" / team.proj(B / "agents" / "van")
assert json.loads((nb / "S1.jsonl").read_text())["cwd"] == str(B / "agents" / "van") and (nb / "S1" / "subagents" / "x.jsonl").exists()
assert str(B) in (team.CODEX_HOME / "sessions" / "2026" / "12" / "rollout-1-T1.jsonl").read_text()
r = team.load()
assert r["van"]["status"] == "idle" and r["van"]["pid"] is None and r["van"]["session"] == "S1", r  # tiến trình máy cũ không còn
note = json.loads(next((team.QUEUE / "main").glob("*.json")).read_text())
assert note["kind"] == "note" and "van: soạn công văn" in note["text"], note  # việc đang dở lúc xuất: trợ lý được báo
bad = TMP / "la.tgz"
with tarfile.open(bad, "w:gz") as t:
    for nm, data in (("manifest.json", b'{"format": 1, "root": "/x", "created": 0}'), ("data/../../thoat.txt", b"x")):
        ti = tarfile.TarInfo(nm)
        ti.size = len(data)
        t.addfile(ti, io.BytesIO(data))
try:
    team.import_data(bad)
    raise AssertionError("nhập file có đường dẫn thoát ra ngoài")
except SystemExit as e:
    assert "mục lạ" in str(e), e
for k, v in saved.items():
    setattr(team, k, v)
print("ok export")

# giao diện web: phải đăng nhập; tin gửi từ web vào hàng đợi trợ lý và hiện trong chat; không tải được file ngoài phạm vi
import threading, urllib.request, urllib.error
team.tg = lambda *a, **k: {"message_id": 7}
team.say, team.sysmsg = real_say, lambda t: None  # các test trên đã thay say/sysmsg
team.load = lambda: {"main": {"cli": "claude", "role": "trợ lý", "status": "idle"}}
sent = []
team.enqueue = lambda to, text, frm, kind, hops, start=True: sent.append((to, text)) or True
srv = team.ThreadingHTTPServer(("127.0.0.1", 0), team.Web)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"
def call(path, body=None, cookie="", xteam="1"):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data, {"X-Team": xteam, "Cookie": cookie})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"{}"), r.headers
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}"), e.headers
assert b"Agent Team" in urllib.request.urlopen(base + "/").read()
assert call("/api/state")[0] == 401
code, _, h = call("/login", {"password": team.web_password()})
ck = h["Set-Cookie"].split(";")[0]
assert code == 200 and ck.startswith("tt="), (code, h)
assert call("/api/send", {"text": "soạn báo cáo"}, ck, xteam="")[0] == 401  # thiếu X-Team: chặn trang lạ gửi thay
assert call("/api/send", {"text": "soạn báo cáo"}, ck)[0] == 200 and sent[-1] == ("main", "soạn báo cáo"), sent
code, st, _ = call("/api/state?since=-1", cookie=ck)
assert code == 200 and [e["kind"] for e in st["chat"]] == ["user"] and st["agents"][0]["name"] == "main", st
assert call(f"/api/state?since={st['offset']}&gen={st['gen']}", cookie=ck)[1]["chat"] == []
assert call("/api/file?path=/etc/passwd", cookie=ck)[0] == 403
if os.geteuid():  # file được phép xem nhưng hệ điều hành chặn đọc: báo cách sửa, không phải lỗi 500
    team.UPLOADS.mkdir(parents=True, exist_ok=True)
    locked = team.UPLOADS / "khoa.txt"; locked.write_text("x"); locked.chmod(0)
    code, body, _ = call(f"/api/file?path={locked}", cookie=ck)
    assert code == 403 and "gửi lại" in body["error"], (code, body)
# 🖥 Màn hình: WebSocket ↔ VNC qua unix socket của máy này (VNC giả trả lại đúng byte nhận được); không cookie hoặc trang lạ thì không mở được
desk_dir = Path(tempfile.mkdtemp()); team.DESK_SOCK = desk_dir / "vnc.sock"
assert call("/api/desk", cookie=ck)[1] == {"on": False}  # chưa bật
vnc = team.socket.socket(team.socket.AF_UNIX); vnc.bind(str(team.DESK_SOCK)); vnc.listen(4)
def echo():
    c, _ = vnc.accept(); c.sendall(b"RFB 003.008\n")
    while d := c.recv(65536):
        c.sendall(d)
threading.Thread(target=echo, daemon=True).start()
def ws(cookie, origin=None):
    c = team.socket.create_connection(("127.0.0.1", srv.server_address[1]), timeout=5)
    c.sendall(("GET /api/desk HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==\r\nSec-WebSocket-Version: 13\r\n"
               + (f"Cookie: {cookie}\r\n" if cookie else "") + (f"Origin: {origin}\r\n" if origin else "") + "\r\n").encode())
    return c, c.makefile("rb")
def frame(f):
    h = f.read(2); n = h[1] & 127
    n = int.from_bytes(f.read(2 if n == 126 else 8), "big") if n >= 126 else n
    return h[0] & 15, f.read(n)
assert ws("")[1].readline().split()[1] == b"401"
assert ws(ck, "http://evil.example")[1].readline().split()[1] == b"403"
c, f = ws(ck, "http://127.0.0.1")
head, hdr = f.readline(), b"".join(iter(f.readline, b"\r\n"))
assert b" 101 " in head and b"s3pPLMBiTxaQ9kYGzzhZRbK+xOo=" in hdr, (head, hdr)  # khóa mẫu của RFC 6455
assert frame(f) == (2, b"RFB 003.008\n")
big, mask = os.urandom(70000), b"\x01\x02\x03\x04"
c.sendall(bytes([0x82, 0xFF]) + len(big).to_bytes(8, "big") + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(big)))
got = b""
while len(got) < len(big):
    got += frame(f)[1]
assert got == big
c.sendall(bytes([0x88, 0x80]) + mask); c.close()
assert call("/api/desk", cookie=ck)[1] == {"on": True}
assert call("/novnc/../../../.env", cookie=ck)[0] == call("/novnc/x.css", cookie=ck)[0] == 404
vnc.close(); team.DESK_SOCK.unlink()
assert call("/api/desk", cookie=ck)[1] == {"on": False}
team.DESK_SOCK.write_text("x")  # không phải socket (vd file ai đó đặt sẵn): báo lỗi, không nối
assert call("/api/desk", cookie=ck)[1]["err"].startswith(str(team.DESK_SOCK))
assert ws(ck, "http://127.0.0.1")[1].readline().split()[1] == b"503"
# kéo thả file vào màn hình: lưu ~/Downloads, giữ tên (cả tiếng Việt), không ghi đè, không thoát ra ngoài thư mục
real_home = team.Path.home
team.Path.home = staticmethod(lambda: TMP / "home")
code, r1, _ = (lambda r: (r.status, json.loads(r.read()), None))(urllib.request.urlopen(urllib.request.Request(
    base + "/api/desk/file", b"abc", {"Cookie": ck, "X-Team": "1", "X-Filename": urllib.parse.quote("Báo cáo.pdf")})))
r2 = team.desk_file(b"xyz", {"X-Filename": urllib.parse.quote("../../Báo cáo.pdf")})
r3 = team.desk_file(b"", {"X-Filename": urllib.parse.quote(".bashrc")})
dl = TMP / "home" / "Downloads"
assert code == 200 and r1["saved"] == str(dl / "Báo cáo.pdf") and r2["saved"] == str(dl / "Báo cáo (2).pdf"), (r1, r2)
assert (dl / "Báo cáo.pdf").read_bytes() == b"abc" and (dl / "Báo cáo (2).pdf").read_bytes() == b"xyz" and r3["saved"] == str(dl / "bashrc"), r3
team.Path.home = real_home
# bộ nhớ tạm: đặt chữ (UTF-8) vào CLIPBOARD + PRIMARY của đúng phiên X đang hiện; màn hình không phải của mình thì báo lỗi
runs, real_run, real_x, real_which = [], team.subprocess.run, team.desk_x, team.shutil.which
team.shutil.which = lambda c: "/usr/bin/" + c
team.desk_x = lambda: (":7", "/run/user/1/gdm/Xauthority")
held = {}
def fake_run(c, input=None, **k):  # xclip giả: -o -t TARGETS / UTF8_STRING / image/png / text/uri-list
    runs.append((c, input, k.get("env", {}).get("DISPLAY")))
    if "-o" in c:
        t = c[c.index("-t") + 1]
        v = held.get("TARGETS", b"UTF8_STRING") if t == "TARGETS" else held.get(t, held.get("clipboard", b"") if t in ("UTF8_STRING", "STRING") else None)
        return types.SimpleNamespace(returncode=0 if v is not None else 1, stdout=v or b"")
    held[c[2]] = input
    return types.SimpleNamespace(returncode=0, stdout=b"")
team.subprocess.run = fake_run
assert team.desk_clip_set({"text": "Tiếng Việt"}) == {"ok": True}
assert [r[0][:3] for r in runs[:2]] == [["xclip", "-selection", "clipboard"], ["xclip", "-selection", "primary"]], runs
assert runs[0][1] == "Tiếng Việt".encode() and runs[0][2] == ":7" and team.desk_clip()["text"] == "Tiếng Việt", runs
# máy kia chép ảnh: báo loại + dấu nhận biết, lấy ảnh ở /api/desk/clip/image; chép file trong Nautilus: danh sách file, chỉ tải được đúng file đó
held.update({"TARGETS": b"TARGETS\nimage/png\n", "image/png": b"\x89PNGanh"})
c = team.desk_clip()
assert c["kind"] == "image" and c["type"] == "image/png" and c["size"] == 7 and c["sig"].startswith("i:"), c
with urllib.request.urlopen(urllib.request.Request(base + "/api/desk/clip/image", headers={"Cookie": ck})) as r:
    assert r.read() == b"\x89PNGanh" and r.headers["Content-Type"] == "image/png"
f1 = TMP / "bao cao thử.pdf"; f1.write_bytes(b"%PDF")
held.update({"TARGETS": b"x-special/gnome-copied-files\ntext/uri-list\n", "text/uri-list": f"file://{urllib.parse.quote(str(f1))}\r\nfile:///khong/co\r\n".encode()})
c = team.desk_clip()
assert c["kind"] == "files" and c["files"] == [{"name": f1.name, "size": 4, "path": str(f1)}], c
with urllib.request.urlopen(urllib.request.Request(base + "/api/desk/download?path=" + urllib.parse.quote(str(f1)), headers={"Cookie": ck})) as r:
    assert r.read() == b"%PDF" and "attachment" in r.headers["Content-Disposition"]
try:
    urllib.request.urlopen(urllib.request.Request(base + "/api/desk/download?path=/etc/passwd", headers={"Cookie": ck})); raise AssertionError("tải file ngoài bộ nhớ tạm")
except urllib.error.HTTPError as e:
    assert e.code == 403
team.desk_x = lambda: None
try:
    team.desk_clip_set({"text": "x"}); raise AssertionError("màn hình đăng nhập: phải báo lỗi")
except ValueError as e:
    assert "gõ tay" in str(e)
team.subprocess.run, team.desk_x, team.shutil.which = real_run, real_x, real_which
print("ok desk")
team.say("tin bot", [[team.btn("✅", "ok")]])
new = call(f"/api/state?since={st['offset']}&gen={st['gen']}", cookie=ck)[1]["chat"]
assert new[0]["kind"] == "bot" and new[0]["mid"] == 7 and new[0]["buttons"][0][0]["callback_data"] == "ok", new
# file gửi từ ngoài thư mục tool: chép một bản vào uploads/sent, web xem bản chép (gateway chạy nền không đọc được Drive)
(TMP / "ngoai").mkdir(); (TMP / "ngoai" / "bc.txt").write_text("nội dung"); (team.UPLOADS / "trong.txt").write_text("y")
with contextlib.redirect_stdout(io.StringIO()):
    team.send_file(str(TMP / "ngoai" / "bc.txt")); team.send_file(str(team.UPLOADS / "trong.txt"))
f1, f2 = [e for e in call("/api/state?since=-1", cookie=ck)[1]["chat"] if e["kind"] == "file"]
assert Path(f1["copy"]).resolve().parent.parent == (team.UPLOADS / "sent").resolve() and Path(f1["copy"]).name == "bc.txt", f1
assert f1["path"].endswith("ngoai/bc.txt") and f2["copy"] is None, (f1, f2)
req = urllib.request.Request(base + "/api/file?path=" + urllib.parse.quote(f1["copy"]), headers={"Cookie": ck})
assert urllib.request.urlopen(req).read().decode() == "nội dung"
old = team.UPLOADS / "sent" / "cu"; old.mkdir(); os.utime(old, (0, 0))
assert team.web_copy(TMP / "ngoai" / "bc.txt") and not old.exists()  # bản chép quá 30 ngày tự dọn
assert team.web_copy(TMP / "ngoai" / "bc.txt") == f1["copy"]  # gửi lại đúng file đó: không nhân thêm bản chép
(TMP / "ngoai" / "bc.txt").write_text("bản sửa")
assert team.web_copy(TMP / "ngoai" / "bc.txt") != f1["copy"] and Path(f1["copy"]).read_text() == "nội dung"  # bản sửa: bản mới, tin cũ giữ bản cũ
# nút Xuất dữ liệu trên web: phải đăng nhập; tải về đúng gói xuất
team.ROOT, team.CLAUDE_HOME, team.CODEX_HOME = TMP, TMP / "claude-home", TMP / "codex-home"
assert call("/api/export")[0] == 401
with urllib.request.urlopen(urllib.request.Request(base + "/api/export", headers={"Cookie": ck})) as r:
    t = tarfile.open(fileobj=io.BytesIO(r.read()))
    man = json.loads(t.extractfile("manifest.json").read())
    assert r.headers["Content-Type"] == "application/gzip" and "data/state/chat.jsonl" in t.getnames(), t.getnames()
    assert os.geteuid() == 0 or any(x.endswith("khoa.txt") for x in man["skipped"]), man  # file không đọc được: ghi lại, không làm hỏng bản xuất
team.ROOT, team.CLAUDE_HOME, team.CODEX_HOME = saved["ROOT"], saved["CLAUDE_HOME"], saved["CODEX_HOME"]
# đăng nhập bằng tên + mật khẩu; sai nhiều lần thì khóa IP đó (qua cổng: IP thật cổng ghi), IP khác vẫn vào được
team.WEB_USER = "lan"
assert call("/login", {"username": "khac", "password": team.web_password()})[0] == 401
assert call("/login", {"username": " LAN", "password": team.web_password()})[0] == 200
team.FAILS["127.0.0.1"] = [team.time.time()] * 20
assert call("/login", {"username": "lan", "password": team.web_password()})[0] == 429
req = urllib.request.Request(base + "/login", json.dumps({"username": "lan", "password": team.web_password()}).encode(), {"X-Forwarded-For": "1.2.3.4"})
assert urllib.request.urlopen(req).status == 200
team.FAILS.clear()
team.WEB_USER = ""
assert '"/api/' not in (team.ROOT / "web.html").read_text()  # đường dẫn tương đối: chạy được dưới agent.3ftool.com/<tên>/
# dán 2 ảnh liền (cùng giây, cùng tên anh-dan.png): 2 file riêng, không ghi đè
before = set(team.UPLOADS.glob("*anh-dan*"))
for b in (b"\x89PNG1", b"\x89PNG2"):
    team.web_upload(b, {"X-Filename": "anh-dan.png", "X-Text": ""})
new = sorted(set(team.UPLOADS.glob("*anh-dan*")) - before)
assert len(new) == 2 and {p.read_bytes() for p in new} == {b"\x89PNG1", b"\x89PNG2"} and all(p.suffix == ".png" for p in new), new
# ảnh dán ở ô nhập rồi Enter: 2 ảnh + lời nhắn + trích dẫn = MỘT tin (1 dòng chat, 1 album Telegram, 1 tin trợ lý)
tgs, real_tg = [], team.tg
team.tg = lambda m, d, files=None, timeout=30: tgs.append((m, d, files)) or {"message_id": 8}
bd = "BOUNDARY42"
mp = lambda name, val, fn="": (f'--{bd}\r\nContent-Disposition: form-data; name="{name}"' + (f'; filename="{fn}"\r\nContent-Type: image/png' if fn else "")
                               + "\r\n\r\n").encode() + val + b"\r\n"
body = mp("text", "xem 2 lỗi".encode()) + mp("reply", "Báo cáo xong\nmục 3".encode()) + mp("quote", b"") \
       + mp("file", b"\x89PNGa", "anh-dan.png") + mp("file", b"\x89PNGb", "anh-dan.png") + f"--{bd}--\r\n".encode()
req = urllib.request.Request(base + "/api/upload", body, {"Cookie": ck, "X-Team": "1", "Content-Type": f"multipart/form-data; boundary={bd}"})
assert urllib.request.urlopen(req).status == 200
e = json.loads(team.CHATLOG.read_text().splitlines()[-1])
assert e["kind"] == "file" and len(e["paths"]) == 2 and e["path"] == e["paths"][0] and e["html"] == "<blockquote>Báo cáo xong\nmục 3</blockquote>xem 2 lỗi", e
assert [Path(x).read_bytes() for x in e["paths"]] == [b"\x89PNGa", b"\x89PNGb"] and e["paths"][0] != e["paths"][1], e
assert len(tgs) == 1 and tgs[0][0] == "sendMediaGroup" and len(tgs[0][2]) == 2, tgs
media = json.loads(tgs[0][1]["media"])
assert [m["type"] for m in media] == ["photo", "photo"] and media[0]["caption"] == "👤 Bạn (từ web): xem 2 lỗi" and "caption" not in media[1], media
assert sent[-1] == ("main", "(Người dùng trả lời tin: «Báo cáo xong»)\nxem 2 lỗi\n" + "\n".join(f"(Người dùng gửi file: {x})" for x in e["paths"])), sent[-1]
def tg_no_photo(m, d, files=None, timeout=30):  # Telegram từ chối kiểu ảnh (ảnh quá dài): gửi lại dạng file
    if m == "sendMediaGroup" and '"photo"' in d["media"]:
        raise urllib.error.HTTPError("u", 400, "PHOTO_INVALID_DIMENSIONS", {}, None)
    return tgs.append((m, d, files)) or {}
tgs.clear(); team.tg = tg_no_photo
team.post_files([("a.png", b"1"), ("b.png", b"2")], "")
assert len(tgs) == 1 and [m["type"] for m in json.loads(tgs[0][1]["media"])] == ["document", "document"], tgs
assert sent[-1][1] == "\n".join(f"(Người dùng gửi file: {x})" for x in json.loads(team.CHATLOG.read_text().splitlines()[-1])["paths"]), sent[-1]  # không chữ: chỉ ảnh
team.tg = real_tg
srv.shutdown()
print("ok web")

# không cho chạy 2 gateway; launchd/systemd: lỗi thì tự bật lại, bấm Thoát (mã 0) thì tắt hẳn
import fcntl, plistlib
team.STATE.mkdir(parents=True, exist_ok=True)
with open(team.STATE / "gateway.lock", "a") as lk:
    assert team.gateway_running() is False
    fcntl.flock(lk, fcntl.LOCK_EX)
    assert team.gateway_running() is True
assert team.gateway_running() is False
f = team.service_file(TMP / "svc")
if team.MAC:
    pl = plistlib.loads(f.read_bytes())
    assert pl["ProgramArguments"][-1] == "serve" and pl["KeepAlive"] == {"SuccessfulExit": False} and pl["RunAtLoad"], pl
else:
    assert "Restart=on-failure" in f.read_text() and "KillMode=process" in f.read_text()
src = Path(__file__).with_name("install.sh").read_text()  # bộ cài không được đổi thiết lập ngủ của máy
assert "pmset" not in src and "systemctl mask" not in src
print("ok service")

# cổng Internet: máy tự đăng ký khóa SSH rồi mở đường hầm ngược (không cần mở cổng modem); khóa máy chủ lấy qua HTTPS
team.WEB_USER, team.PORTAL, team.PORTAL_CODE = "lan", "cong.example", "ma"
pw0 = os.environ.pop("WEB_PASSWORD", None)  # mật khẩu thật của máy (nếu có) không ảnh hưởng test
assert team.portal_ready() == "", team.portal_ready()
os.environ["WEB_PASSWORD"] = "ngan"
assert "10 ký tự" in team.portal_ready()
del os.environ["WEB_PASSWORD"]
if pw0:
    os.environ["WEB_PASSWORD"] = pw0
got, real_open, real_popen = {}, team.urllib.request.urlopen, team.subprocess.Popen
team.urllib.request.urlopen = lambda req, timeout: got.update(req=req) or io.BytesIO(
    json.dumps({"port": 19005, "ssh": "agentweb@cong.example", "hostkey": "ssh-ed25519 AAAA"}).encode())
team.subprocess.Popen = lambda cmd, **k: got.update(cmd=cmd) if cmd[0] == "ssh" else real_popen(cmd, **k)  # ssh-keygen chạy thật
try:
    team.portal_once()
finally:
    team.urllib.request.urlopen, team.subprocess.Popen = real_open, real_popen
body = json.loads(got["req"].data)
assert got["req"].full_url == "https://cong.example/portal/register" and body["name"] == "lan" and body["code"] == "ma", body
assert body["key"].startswith("ssh-ed25519 ") and (team.STATE / "portal_key").stat().st_mode & 0o077 == 0
assert f"127.0.0.1:19005:127.0.0.1:{team.WEB_PORT}" in got["cmd"] and got["cmd"][-1] == "agentweb@cong.example", got["cmd"]
assert "StrictHostKeyChecking=yes" in got["cmd"] and (team.STATE / "portal_known_hosts").read_text() == "cong.example ssh-ed25519 AAAA\n"
assert team.public_url(True) == f"https://cong.example/lan/?t={team.web_token()}"
k1 = body["key"]
team.urllib.request.urlopen = lambda req, timeout: got.update(req=req) or io.BytesIO(json.dumps({"port": 1, "ssh": "a@b", "hostkey": "k"}).encode())
team.subprocess.Popen = lambda cmd, **k: None if cmd[0] == "ssh" else real_popen(cmd, **k)
try:
    team.portal_once()  # cùng tên: giữ khóa
    same = json.loads(got["req"].data)["key"] == k1
    team.WEB_USER = "lan2"
    team.portal_once()  # đổi tên: khóa mới
finally:
    team.urllib.request.urlopen, team.subprocess.Popen = real_open, real_popen
assert same and json.loads(got["req"].data)["key"] != k1 and json.loads(got["req"].data)["key"].endswith(" agent-team-lan2")
team.WEB_USER = team.PORTAL = team.PORTAL_CODE = ""
print("ok portal")

# trợ lý chủ động: điểm tin, tổng kết, nhắc việc đúng hẹn, mỗi thứ đúng 1 lần; nút duyệt từng đề xuất
from datetime import datetime as dt
team.VIEC, team.PULSE = TMP / "VIEC.md", team.STATE / "pulse.json"
team.BRIEF_AT, team.RECAP_AT, team.QUIET = "07:30", "21:00", "22-8"
team.VIEC.write_text(team.VIEC_MD.replace("## Hẹn ngày\n", "## Hẹn ngày\n- [ ] 2026-12-21 14:00 · xem ChatGPT sửa xong chưa\n"
                                                         "- [ ] 2026-12-22 · nhắc nộp báo cáo\n- [x] 2026-12-20 10:00 · đã xong\n")
                     .replace("## Định kỳ\n", "## Định kỳ\n- 09:00 · rà server\n- CN 20:00 · dọn file tạm\n"))
got = []
team.enqueue = lambda to, text, frm, kind, hops, start=True: got.append((to, text, frm, kind)) or True
def at(s):
    got.clear(); team.pulse(dt.strptime(s, "%Y-%m-%d %H:%M")); return [g[1] for g in got]
assert at("2026-12-21 06:00") == []  # chưa tới giờ, giờ im lặng
b = at("2026-12-21 07:31")
assert len(b) == 1 and b[0].startswith("[ĐIỂM TIN SÁNG] Thứ Hai 21/12/2026") and got[0][2:] == ("user", "pulse"), got
assert at("2026-12-21 07:45") == []  # không lặp
assert at("2026-12-21 09:05") == ["[NHẮC VIỆC] Thứ Hai 21/12/2026 09:05\nĐến hạn trong sổ việc:\n- 09:00 · rà server"]
assert at("2026-12-21 14:00")[0].endswith("xem ChatGPT sửa xong chưa") and at("2026-12-21 15:00") == []
assert at("2026-12-21 21:00")[0].startswith("[TỔNG KẾT NGÀY]")
assert at("2026-12-21 23:30") == []
b = at("2026-12-22 07:30")  # hẹn không giờ: gộp vào điểm tin; định kỳ 09:00 hôm qua không bù
assert len(b) == 1 and "nhắc nộp báo cáo" in b[0] and "rà server" not in b[0], b
assert at("2026-12-22 13:00") == []  # định kỳ lỡ quá 3 giờ (máy tắt): không bù
at("2026-12-27 07:30"); assert at("2026-12-27 20:01")[0].endswith("dọn file tạm") and at("2026-12-27 21:00")[0].startswith("[TỔNG KẾT TUẦN]")
assert at("2026-12-23 22:30") == []  # lỡ tổng kết (máy vừa bật) trong giờ im lặng: không bù
assert at("2026-12-24 07:50") == [] and at("2026-12-24 08:01")[0].startswith("[ĐIỂM TIN SÁNG]")  # 7:30 máy ngủ: bù khi hết giờ im lặng
assert team.fmt({"kind": "pulse", "from": "user", "text": "[ĐIỂM TIN SÁNG] x"}) == "[ĐIỂM TIN SÁNG] x"
shown = []
team.say = lambda text, buttons=None, edit=None, log=True: shown.append((text, buttons))
team.route("main", ["user"], "☀️ Điểm tin\n1. Việc A\n2. Việc B\n[ĐỀ XUẤT 2]", "xong", 0, 5)
text, kb = shown[-1]
assert "[ĐỀ XUẤT" not in text and [b["callback_data"] for r in kb for b in r] == ["do:1", "do:2", "do:all", "do:later"], shown
team.chatlog(kind="bot", mid=42, html=text, buttons=kb)
team.tg, sent, real_to_main = (lambda *a, **k: {}), [], team.to_main
team.to_main = lambda t: sent.append(t)
team.on_button("do:2", 42)
assert "«✅ 2»" in sent[-1] and "Việc B" in sent[-1], sent
assert [b["callback_data"] for r in team.logged(42)[1] for b in r] == ["do:1", "do:all", "do:later"]  # bấm rồi thì mất nút đó
team.on_button("do:1", 42)
assert team.logged(42)[1] == []  # hết đề xuất lẻ: bỏ hết nút
team.to_main = real_to_main
print("ok pulse")

# chi phí: claude báo cộng dồn cả phiên → mỗi lượt chỉ tính phần tăng; cảnh báo cùng việc không đánh thức trợ lý liên tục
assert team.turn_cost({"session": "S", "sess_usd": 9.0}, "S", 9.25) == 0.25
assert team.turn_cost({"session": "S", "sess_usd": 9.0}, "T", 0.4) == 0.4 and team.turn_cost({}, "S", 1.5) == 1.5
a = {"since": 100}
assert team.alert_once("x", a, 1000) and not team.alert_once("x", a, 2000) and team.alert_once("x", a, 2900)
assert team.alert_once("x", {"since": 200}, 2901)  # việc mới: báo ngay
# bộ nhớ phiên: đo ở lần gọi model gần nhất; vượt ngưỡng thì nén ngay sau lượt, vẫn phiên đó, chi phí nén tính phần tăng
acc = {"tok": 0, "usd": 0.0}
team.usage('{"type":"assistant","message":{"usage":{"input_tokens":5,"cache_creation_input_tokens":10,"cache_read_input_tokens":100}}}', acc)
team.usage('{"type":"assistant","parent_tool_use_id":"t1","message":{"usage":{"input_tokens":9}}}', acc)  # agent phụ: không tính
assert acc["ctx"] == 115, acc
real_load, real_turn, real_route = team.load, team.turn, team.route
team.load = lambda: json.loads(team.REG.read_text())
team.STATE.mkdir(parents=True, exist_ok=True)
team.REG.write_text(json.dumps({"big": {"cli": "claude", "role": "r", "session": "S", "sess_usd": 1.0, "usd": 1.0,
                                        "status": "busy", "pid": os.getpid()}}))
(team.QUEUE / "big").mkdir(parents=True, exist_ok=True)
(team.QUEUE / "big" / "1.json").write_text(json.dumps({"from": "user", "text": "việc", "kind": "task", "hops": 0}))
calls = []
def fake_turn(name, a, prompt, hops, slash=False):
    calls.append((prompt[:8], slash, a.get("session")))
    return ("", "xong", "S", {"tok": 1, "usd": 1.5, "ctx": 0}) if slash else ("xong", "xong", "S", {"tok": 9, "usd": 1.2, "ctx": team.COMPACT_AT * 1000 + 1})
team.turn, team.route = fake_turn, lambda *a, **k: None
team.run_agent("big")
r = team.load()["big"]
assert [c[1:] for c in calls] == [(False, "S"), (True, "S")] and calls[1][0] == "/compact", calls
assert abs(r["usd"] - 1.5) < 1e-9 and r["sess_usd"] == 1.5 and r["status"] == "idle" and r["session"] == "S", r
# lượt không có dòng result (bị dừng, lỗi): không xóa tổng của phiên, kẻo lượt sau cộng lại cả phiên
team.REG.write_text(json.dumps({"big": {"cli": "claude", "role": "r", "session": "S", "sess_usd": 9.0, "usd": 9.0,
                                        "status": "busy", "pid": os.getpid()}}))
(team.QUEUE / "big" / "1.json").write_text(json.dumps({"from": "user", "text": "việc", "kind": "task", "hops": 0}))
team.turn = lambda name, a, prompt, hops, slash=False: ("", "lỗi", "S", {"tok": 0, "usd": 0.0, "ctx": 0})
team.run_agent("big")
r = team.load()["big"]
assert r["usd"] == 9.0 and r["sess_usd"] == 9.0, r
team.load, team.turn, team.route = real_load, real_turn, real_route
print("ok cost")

# mốc giờ: mỗi sự kiện trong nhật ký agent và mỗi dòng nhật ký gateway đều có giờ
team.LOGS.mkdir(parents=True, exist_ok=True)
(team.LOGS / "ts.log").write_text('{"_t":1797780000,"type":"item.completed","item":{"type":"command_execution","command":"ls"}}\n'
                                  '{"type":"item.completed","item":{"type":"agent_message","text":"cũ"}}\n')
assert team.progress("ts") == team.time.strftime("[%H:%M] ", team.time.localtime(1797780000)) + "🔧 ls\n💬 cũ", team.progress("ts")
import io
buf = io.StringIO()
w = team.Stamped(buf)
w.write("a\nb"); w.write("c\n")
assert team.re.fullmatch(r"(\[\d\d/\d\d \d\d:\d\d:\d\d\] (a|bc)\n){2}", buf.getvalue()), buf.getvalue()
print("ok time")

# quá trình làm việc: hệ thống tự ghi công cụ đã gọi, file, lệnh lỗi rồi đính kèm báo cáo gửi người giao (không hiện trong chat)
ev = ['{"type":"assistant","message":{"content":[{"type":"text","text":"xem thư mục"},{"type":"tool_use","id":"t1","name":"Bash",'
      '"input":{"command":"ls /x","description":"Liệt kê"}},{"type":"tool_use","id":"t2","name":"Read","input":{"file_path":"/a/goc.pdf"}}]}}',
      '{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"t1","is_error":true,"content":"Exit code 1\\nls: /x: No such file"}]}}',
      '{"type":"user","message":{"content":"chữ thường"}}',
      '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"t3","name":"Write","input":{"file_path":"/a/out/kq.docx"}},'
      '{"type":"tool_use","id":"t4","name":"WebFetch","input":{"url":"https://vd.vn/tt55"}}]}}',
      '{"type":"item.completed","item":{"type":"command_execution","command":"make","exit_code":2,"aggregated_output":"hỏng"}}',
      '{"type":"item.completed","item":{"type":"file_change","changes":[{"path":"/a/b.py","kind":"add"}]}}', 'rác', '42']
tr = {"n": {}, "ids": {}, "read": {}, "write": {}, "web": {}, "fail": []}
for line in ev:
    team.trace(line, tr)
assert tr["n"] == {"Bash": 1, "Read": 1, "Write": 1, "WebFetch": 1, "lệnh": 1} and len(tr["fail"]) == 2, tr
assert tr["fail"][0].startswith("Liệt kê → Exit code 1") and "exit 2 hỏng" in tr["fail"][1] and list(tr["write"]) == ["/a/out/kq.docx", "/a/b.py"], tr
out = team.AGENTS / "slide" / "out"
out.mkdir(parents=True, exist_ok=True)
(out / "kq.pptx").write_text("x")
d = team.digest("slide", tr, team.time.time() - 60)
assert all(x in d for x in ("[QUÁ TRÌNH", "Lệnh lỗi (2)", "Đọc file: /a/goc.pdf", "https://vd.vn/tt55", "out/kq.pptx", "agent KHÔNG ghi", "team log slide")), d
(team.AGENTS / "slide" / "NHATKY.md").write_text("### việc\n")
assert "slide/NHATKY.md" in team.digest("slide", tr, team.time.time() - 60)  # lượt này có ghi nhật ký: đưa đường dẫn
assert "kq.pptx" not in team.digest("slide", tr, team.time.time() + 60)  # file có từ trước lượt: không tính
chat, got = [], []
team.say = lambda text, buttons=None, edit=None, log=True: chat.append((text, buttons))
team.enqueue = lambda to, text, frm, kind, hops, start=True: got.append((to, text)) or True
team.route("slide", ["main"], "Đã xong", "xong", 0, 60, {"tok": 1, "usd": 0, "tr": tr})
assert got[-1][1].startswith("Đã xong") and "[QUÁ TRÌNH" in got[-1][1] and "[QUÁ TRÌNH" not in chat[-1][0], (got, chat)
team.route("main", ["slide"], "Trả lời", "xong", 0, 5, {"tok": 1, "usd": 0, "tr": tr})
assert got[-1] == ("slide", "Trả lời"), got  # trợ lý trả lời agent: không kèm
team.route("slide", ["main"], "(không có kết quả)", "quá giờ 3600s", 0, 3600, {"tok": 1, "usd": 0})
assert "quá giờ 3600s" in got[-1][1] and "vẫn giữ" in got[-1][1], got[-1]  # người giao biết vì sao lượt hỏng, không phải đoán
# mã phiên ghi ngay đầu lượt: lượt bị dừng/quá giờ (chưa có kết quả) thì lượt sau vẫn nối đúng phiên
assert team.parse('{"type":"system","subtype":"init","session_id":"S9"}', "", None) == ("", "S9")
fake = TMP / "bin"
fake.mkdir()
(fake / "claude").write_text("#!/bin/sh\ncat >/dev/null\necho '{\"type\":\"system\",\"subtype\":\"init\",\"session_id\":\"S9\"}'\nexit 3\n")
(fake / "claude").chmod(0o755)
os.environ["PATH"] = f"{fake}{os.pathsep}{os.environ['PATH']}"
(team.AGENTS / "cut").mkdir(parents=True, exist_ok=True)
team.REG.write_text(json.dumps({"cut": {"cli": "claude", "role": "r", "session": None, "sess_usd": 2.0, "status": "busy", "pid": os.getpid()}}))
fake_load, team.load = team.load, lambda: json.loads(team.REG.read_text())
with contextlib.redirect_stderr(io.StringIO()):
    res = team.turn("cut", team.load()["cut"], "việc", 0)
    # CLI chặn một lệnh (sự kiện permission_denied, message là chuỗi) rồi làm tiếp: lượt phải chạy tới kết quả, không bị hủy
    (fake / "claude").write_text("#!/bin/sh\ncat >/dev/null\necho '{\"type\":\"system\",\"subtype\":\"init\",\"session_id\":\"S9\"}'\n"
                                 "echo '{\"type\":\"system\",\"subtype\":\"permission_denied\",\"tool_name\":\"Bash\",\"message\":\"Dangerous rm\"}'\n"
                                 "echo '{\"type\":\"result\",\"result\":\"ổn\",\"session_id\":\"S9\",\"total_cost_usd\":0.1,\"usage\":{}}'\n")
    res2 = team.turn("cut", team.load()["cut"], "việc", 0)
assert res2[:3] == ("ổn", "xong", "S9") and res2[3]["usd"] == 0.1, res2
team.load = fake_load
os.environ["PATH"] = os.environ["PATH"].split(os.pathsep, 1)[1]
cut = json.loads(team.REG.read_text())["cut"]
assert res[:3] == ("", "lỗi exit 3", "S9") and cut["session"] == "S9" and cut["sess_usd"] == 0, (res, cut)
# CLI treo (không ra sự kiện nào): dừng sớm theo IDLE_TIMEOUT, không chờ hết mốc tuyệt đối; đang có hoạt động thì không dừng
(fake / "claude").write_text("#!/bin/sh\ncat >/dev/null\necho '{\"type\":\"system\",\"subtype\":\"init\",\"session_id\":\"S9\"}'\n"
                             "[ -f beat ] && for i in 1 2 3 4 5 6; do sleep 0.5; echo '{\"type\":\"tool_progress\"}'; done && exit 0\nsleep 30\n")
os.environ["PATH"] = f"{fake}{os.pathsep}{os.environ['PATH']}"
team.load, idle, team.IDLE_TIMEOUT = (lambda: json.loads(team.REG.read_text())), team.IDLE_TIMEOUT, 1
t0 = team.time.time()
with contextlib.redirect_stderr(io.StringIO()):
    hung = team.turn("cut", team.load()["cut"], "việc", 0)
    (team.AGENTS / "cut" / "beat").write_text("")
    alive = team.turn("cut", team.load()["cut"], "việc", 0)
team.load, team.IDLE_TIMEOUT = fake_load, idle
os.environ["PATH"] = os.environ["PATH"].split(os.pathsep, 1)[1]
assert hung[1].startswith("treo") and hung[2] == "S9" and alive[1] == "xong" and team.time.time() - t0 < 15, (hung, alive)
(team.LOGS / "p.log").write_text("\n".join(ev[:2] + ev[4:5] * 3) + "\n")  # team log: lời agent, lệnh, lỗi; bước lặp gộp ×N
assert team.progress("p", 40, 500).splitlines() == ["💬 xem thư mục", "🔧 Bash: Liệt kê", "🔧 Read: /a/goc.pdf",
                                                    "⚠️ Exit code 1 ls: /x: No such file", "🔧 make ⚠️ exit 2 ×3"], team.progress("p", 40, 500)
print("ok process")

# chế độ nghiêm ngặt (mặc định tắt): chỉ khi trợ lý đánh dấu mới có nút 🛡 kèm cảnh báo tốn kém; bấm thì bỏ kế hoạch giao 1 lần, báo trợ lý
team.route("main", ["user"], "📋 Đề xuất\n• Phạm vi: x\n• Nghiêm ngặt? hồ sơ thuế\n[NGHIÊM NGẶT?]\n[CHỜ XÁC NHẬN]", "xong", 0, 5)
text, kb = chat[-1]
assert [b["callback_data"] for r in kb for b in r] == ["ok", "no", "strict"] and "[NGHIÊM NGẶT?]" not in text, chat[-1]
assert "Tốn rất nhiều thời gian và token" in text and "hồ sơ thuế" in text, text
team.route("slide", ["user"], "x\n[NGHIÊM NGẶT?]\n[CHỜ XÁC NHẬN]", "xong", 0, 5)
assert [b["callback_data"] for r in chat[-1][1] for b in r] == ["ok", "no"]  # chỉ trợ lý được đề nghị bật
team.PLAN.write_text('[["send", "slide", "x"]]')
with contextlib.redirect_stdout(io.StringIO()):
    assert team.on_button("strict", 7) == "Đã ghi nhận"
assert not team.PLAN.exists() and got[-1][0] == "main" and "NGHIÊM NGẶT" in got[-1][1] and "NGHIEM-NGAT.md" in got[-1][1], got[-1]
team.say, team.enqueue = real_say, real_enq
assert all(x in team.WORKER for x in ("NHATKY.md", "Tiêu chí xong")) and "NGHIÊM NGẶT" not in team.WORKER  # tắt thì agent không tốn token cho nó
rules = Path(__file__).with_name("assistant")
if rules.exists():  # quy tắc của trợ lý phải dùng đúng dấu hiệu mà mã nhận; quy trình nghiêm ngặt nằm ở file riêng, bật mới đọc
    assert all(x in (rules / "CLAUDE.md").read_text() for x in (team.STRICT, team.CONFIRM, "team log", "NHATKY.md", "NGHIEM-NGAT.md"))
    assert all(x in (rules / "NGHIEM-NGAT.md").read_text() for x in ("CHẶNG 1: KẾ HOẠCH", "CHẶNG 2: LÀM", "[SOÁT ĐỘC LẬP]"))
print("ok strict")

# tmux: dán, Enter riêng, thấy chạy mới báo đã gửi; đang chạy thì không gửi chồng; --wait chờ xong rồi in màn hình
import contextlib, io, shutil, subprocess
if shutil.which("tmux"):
    os.environ["TMUX_TMPDIR"] = str(TMP)  # tmux riêng của test, không đụng phiên thật
    os.environ.pop("TMUX", None)
    app = "read x; echo '• Working (esc to interrupt)'; sleep 2; printf '\\033[2J\\033[H'; echo \"xong: $x\"; sleep 30"
    subprocess.run(["tmux", "new-session", "-d", "-s", "t", "-x", "100", "-y", "20", "sh", "-c", app], check=True)
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            team.tmux_send("t:0", "chào codex")
            try:
                team.tmux_send("t:0", "việc chồng")
                raise AssertionError("gửi chồng khi đang chạy")
            except SystemExit as e:
                assert "đang chạy dở" in str(e.code)
            team.tmux_send("t:0", wait=True, every=1)
        assert "đã gửi" in out.getvalue() and "xong: chào codex" in out.getvalue(), out.getvalue()
    finally:
        subprocess.run(["tmux", "kill-server"])
    print("ok tmux")

# chốt 📌: người dùng chọn model/effort bằng tay thì trợ lý giao việc kèm --model/--effort không ghi đè được; --auto bỏ chốt
team.load = lambda: json.loads(team.REG.read_text())
team.REG.write_text(json.dumps({"slide": {"cli": "claude", "role": "slide", "model": "sonnet", "effort": "low", "status": "idle"}}))
real_say, real_enq = team.say, team.enqueue
team.say, team.enqueue = (lambda *a, **k: None), (lambda *a, **k: True)
with contextlib.redirect_stdout(io.StringIO()) as out:
    team.set_agent("slide", effort="xhigh", pin=True)  # bấm nút effort trên web/Telegram
    team.send("slide", "làm slide", model="opus", effort="low")
a = team.load()["slide"]
assert (a["model"], a["effort"], a["pin"]) == ("opus", "xhigh", ["effort"]), a  # model chưa chốt: trợ lý vẫn đổi được
assert "Bỏ qua --effort" in out.getvalue() and "📌" in team.setting(a), out.getvalue()
team.set_agent("slide", pin=False)
with contextlib.redirect_stdout(io.StringIO()):
    team.send("slide", "làm tiếp", effort="medium")
assert team.load()["slide"]["effort"] == "medium" and "pin" not in team.load()["slide"]
team.say, team.enqueue = real_say, real_enq
print("ok pin")

# sổ việc dài (nạp vào mọi lượt trợ lý) thì lượt tổng kết sẵn có nhắc nén lại; ngắn thì im
team.VIEC = TMP / "VIEC.md"
team.VIEC.write_text("# Sổ việc\n- a · việc ngắn · đang làm\n")
assert team.viec_note() == ""
team.VIEC.write_text("# Sổ việc\n- " + "x" * 400 + "\n")
n = team.viec_note()
assert "1 dòng quá 300" in n and "ký tự, 1 dòng" in n and "Đã chốt" in n, n  # dấu phẩy trong câu giữ nguyên
print("ok viec")

# Drive gắn qua gvfs (Linux): hướng dẫn agent kèm mẹo mở theo tên; đường dẫn thường thì không thêm gì
team.AGENTS.mkdir(parents=True, exist_ok=True)
for drive, tip in (("/run/user/1000/gvfs", True), ("~/Library/CloudStorage", False)):
    os.environ["DRIVE"] = drive
    team.write_role("doc", "đọc tài liệu")
    assert ("gio list" in (team.AGENTS / "doc" / "CLAUDE.md").read_text()) == tip, drive
print("ok drive")

# trao đổi: mọi tin vào hàng đợi được ghi lại, panel agent hiện nó nghe/nói gì; báo cáo kèm «Đã nhắn» khi agent hỏi thẳng nhau
team.REG.write_text(json.dumps({n: {"cli": "claude", "role": n, "status": "idle"} for n in ("van-ban", "zalo")}))
t0 = team.time.time() - 1
assert team.enqueue("zalo", "gửi file BCTT cho chị Nhung", "van-ban", "task", 1, start=False)
team.talk("zalo", "user", "reply", "đã gửi")
got = team.talks("zalo")
assert [(e["from"], e["to"], e["kind"]) for e in got[-2:]] == [("van-ban", "zalo", "task"), ("zalo", "user", "reply")], got
assert team.talks("van-ban")[-1]["text"] == "gửi file BCTT cho chị Nhung" and not team.talks("slide-khac")
assert team.api_agent({"name": "zalo"})["talk"][-1]["text"] == "đã gửi"
tr = {"n": {}, "fail": [], "read": [], "write": [], "web": []}
team.talk("main", "van-ban", "task", "sửa BCTT rồi gửi chị Nhung")  # việc của người giao: không lặp trong [QUÁ TRÌNH]
team.talk("zalo", "van-ban", "report", "đã gửi file")
team.talk("van-ban", "tmux t:0", "tmux", "xuất pdf")
d = team.digest("van-ban", tr, t0, ["main"])
assert "Nhận từ zalo: đã gửi file" in d and "Đã giao phiên: t:0 (1 lần)" in d and "sửa BCTT" not in d, d
assert "Đã nhắn zalo" not in d  # tin gửi zalo có trước lúc main giao việc này: thuộc việc cũ
assert "Đã nhắn zalo: gửi file BCTT" in team.digest("van-ban", tr, t0) and "Nhận từ" not in team.digest("van-ban", tr, team.time.time() + 1)
# một đầu mối: agent nhắn nhau và báo cáo cho trợ lý không hiện cho người dùng; trợ lý trả lời thì hiện
said = []
team.say, team.enqueue = (lambda *a, **k: said.append(a[0])), (lambda *a, **k: True)
team.route("zalo", ["van-ban"], "đã gửi", "xong", 1, 5, {"tok": 10, "usd": 0.1, "tr": tr})
team.ME = "van-ban"
with contextlib.redirect_stdout(io.StringIO()):
    team.send("zalo", "gửi file")
assert said == [], said
team.ME = "main"
with contextlib.redirect_stdout(io.StringIO()):
    team.send("zalo", "gửi file")
team.route("zalo", ["main"], "đã gửi", "xong", 1, 5)
assert len(said) == 2 and said[0].startswith("📨") and said[1].startswith("✅"), said
team.ME, team.say, team.enqueue = "user", real_say, real_enq
# trợ lý mở phiên mới: kèm tin gần nhất (trước tin đang xử lý), không lặp chính tin đó
now = team.time.time()
team.talk("user", "main", "task", "gửi BCTT cho chị Nhung")
r = team.recall("main", now + 5)
assert "[TRAO ĐỔI GẦN ĐÂY" in r and "user → main: gửi BCTT" in r and team.recall("main", now) .count("gửi BCTT") == 0, r
print("ok talk")

# sổ việc trên web: xong/bỏ thì xóa đúng dòng + ghi chú cho trợ lý (không tốn lượt); nhắn/hủy thì gửi trợ lý như tin người dùng
team.VIEC = TMP / "VIEC.md"
team.VIEC.write_text("# Sổ việc\n## Đang làm\n- van-ban · BCTT · chờ báo cáo\n- zalo · gửi file\n## Hẹn ngày\n- [ ] 2026-12-27 · nhắc lịch thi\n")
got = []
team.enqueue, real_send = (lambda to, text, frm, kind, hops, start=True: got.append((to, kind, start, text)) or True), team.web_send
team.web_send = lambda d: got.append(("send", d["text"]))
assert team.web_viec({"line": "- [ ] 2026-12-27 · nhắc lịch thi", "section": "Hẹn ngày", "action": "done"})["toast"] == "Đã xong"
assert "nhắc lịch thi" not in team.VIEC.read_text() and "- zalo · gửi file\n" in team.VIEC.read_text()
assert got[-1][:3] == ("main", "note", False) and "XONG" in got[-1][3] and "«2026-12-27 · nhắc lịch thi»" in got[-1][3], got
try:
    team.web_viec({"line": "- dòng đã bị trợ lý sửa", "section": "Đang làm", "action": "drop"})
    assert False, "dòng không còn thì báo, không xóa nhầm"
except ValueError:
    pass
team.web_viec({"line": "- zalo · gửi file", "section": "Đang làm", "action": "ask", "text": "gửi cả bản PDF"})
assert got[-1] == ("send", "(Về mục «zalo · gửi file» trong sổ việc, phần Đang làm) gửi cả bản PDF"), got
team.web_viec({"line": "- zalo · gửi file", "section": "Đang làm", "action": "cancel"})
assert got[-1][0] == "send" and got[-1][1].startswith("Hủy việc «zalo · gửi file»") and "zalo" in team.VIEC.read_text()
team.enqueue, team.web_send = real_enq, real_send
print("ok viec web")

# trả lời/trích 1 tin: trợ lý biết tin nào (dòng đầu) + đúng đoạn được trích
assert team.replied(None) == "" and team.replied("**Slide**: đạt\nfile ở trên", "") == "(Người dùng trả lời tin: «**Slide**: đạt»)\n"
assert "trích đoạn: «file ở trên»" in team.replied("**Slide**: đạt\nfile ở trên", "file ở trên")
got, saids = [], []
real = team.to_main, team.say, team.chatlog, team.dispatch_cmd
team.to_main, team.say, team.chatlog, team.dispatch_cmd = got.append, (lambda t, **k: saids.append(t)), (lambda **e: saids.append(e["html"])), (lambda t: False)
team.web_send({"text": "sửa chỗ này", "reply": "Báo cáo xong\nmục 3 sai số", "quote": "mục 3 sai số"})
assert got[-1] == "(Người dùng trả lời tin: «Báo cáo xong»; trích đoạn: «mục 3 sai số»)\nsửa chỗ này", got
assert saids[0].startswith("<blockquote>mục 3 sai số</blockquote>") and "<blockquote>" in saids[1], saids
team.web_send({"text": "ok"})
assert got[-1] == "ok"
team.to_main, team.say, team.chatlog, team.dispatch_cmd = real
print("ok reply")

# ảnh gửi qua Telegram: tải về trước rồi mới ghi chat, có đường dẫn để web hiện ảnh; tải hỏng thì ghi chữ + báo lỗi
logs, got, img = [], [], TMP / "20261226-094318-file_3.jpg"
img.write_bytes(b"\xff\xd8x")
real = team.chatlog, team.to_main, team.save_upload, team.sysmsg, team.CHAT_ID, team.ALLOWED
team.chatlog, team.to_main, team.sysmsg = (lambda **e: logs.append(e)), got.append, (lambda t: got.append("⚙️ " + t))
team.CHAT_ID, team.ALLOWED, team.save_upload = "5", {9}, (lambda m: img)
tele = {"message": {"chat": {"id": 5}, "from": {"id": 9}, "photo": [{"file_id": "a"}], "caption": "xem lỗi này"}}
team.handle(tele)
assert logs[-1] == {"kind": "file", "path": str(img.resolve()), "html": "xem lỗi này", "via": "tele", "user": True}, logs
assert got[-1] == f"xem lỗi này\n(Người dùng gửi file: {img})", got
team.save_upload = lambda m: (_ for _ in ()).throw(OSError("quá 20MB"))
team.handle(tele)
assert logs[-1] == {"kind": "user", "html": "xem lỗi này\n📎 ảnh", "via": "tele"} and "quá 20MB" in got[-1], (logs, got)
team.chatlog, team.to_main, team.save_upload, team.sysmsg, team.CHAT_ID, team.ALLOWED = real
print("ok tele file")

# Zalo: đầu mối nhắn = như Telegram; trả lời trợ lý / file tới Zalo khi đã ghép; agent đọc/gửi theo quyền
import contextlib, io as _io
team.ZALO.mkdir(parents=True, exist_ok=True)
got, said, tells = [], [], []
real = team.to_main, team.say, team.chatlog, team.zalo_api, team.on_button, team.ME, team.ZALO_AGENT
team.to_main, team.say, team.chatlog = got.append, (lambda t, *a, **k: said.append(t)), (lambda **e: said.append(e))
team.zalo_api = lambda path, d=None, timeout=0: tells.append((path, d)) or {}
team.on_button = lambda data, mid: got.append(("btn", data))
team.zalo_tell("**Slide**: đạt", bg=False)
assert tells == [], "chưa ghép đầu mối thì không gửi Zalo"
(team.ZALO / "port.json").write_text("{}")
team.zst(owner="123", owner_name="Tôi")
team.zalo_tell("**Slide**: đạt, xem [link](https://x.y)", ["/tmp/a.pdf"], bg=False)
assert tells[-1] == ("/owner", {"text": "Slide: đạt, xem link (https://x.y)", "files": ["/tmp/a.pdf"]}), tells
team.zalo_in({"ev": "cmd", "text": "sửa mục 3", "quote": "Báo cáo xong\nmục 3"})
assert got[-1] == "(Người dùng trả lời tin: «Báo cáo xong»)\nsửa mục 3", got
team.PLAN.write_text("[]")
team.zalo_in({"text": "OK"}); team.zalo_in({"text": "hủy"})
assert got[-2:] == [("btn", "ok"), ("btn", "no")], got
team.PLAN.unlink()
team.zalo_in({"text": "ok"})
assert got[-1] == "ok"
f = TMP / "anh.jpg"; f.write_bytes(b"x")
team.zalo_in({"text": "xem ảnh", "url": f.as_uri(), "file": "", "type": "chat.photo"})
up = Path(got[-1].split("(Người dùng gửi file: ")[1].rstrip(")"))
assert got[-1].startswith("xem ảnh\n") and up.read_bytes() == b"x" and up.parent == team.UPLOADS, got[-1]
last = [e for e in said if isinstance(e, dict)][-1]  # web hiện ảnh như Telegram
assert last == {"kind": "file", "path": str(up.resolve()), "html": "xem ảnh", "via": "zalo", "user": True}, last
team.route("main", ["user"], "Đề xuất làm slide\n" + team.CONFIRM, "xong", 0, 1)
team.time.sleep(0.2)  # route gửi Zalo ở luồng nền
assert tells[-1][1]["text"].endswith("Nhắn «ok» để làm, «hủy» để bỏ.") and team.CONFIRM not in tells[-1][1]["text"], tells[-1]
n = len(tells)
team.route("zalo", ["user"], "agent trả lời thẳng", "xong", 0, 1)
team.time.sleep(0.2)
assert len(tells) == n, "chỉ trả lời của trợ lý tới Zalo"
with (team.ZALO / "msgs.jsonl").open("w") as fh:
    fh.write('{"t": 1798000000, "thread": "g1", "tname": "Team dò bài", "name": "Lan", "text": "lịch thi lớp 8", "url": "https://f/a.pdf"}\n')
    fh.write('{"t": 1798000100, "thread": "u2", "tname": "Chị Nhung", "name": "Nhung", "text": "ok em", "quote": "gửi chị bản mới"}\n')
def cli(*a, **k):
    out = _io.StringIO()
    with contextlib.redirect_stdout(out):
        team.zalo_cli(*a, **k)
    return out.getvalue()
o = cli("read", ["dò bài"])
assert "[Team dò bài · g1] Lan: lịch thi lớp 8 https://f/a.pdf" in o and "Nhung" not in o, o
assert "(trả lời «gửi chị bản mới»)" in cli("read", [], n=1)
with (team.ZALO / "msgs.jsonl").open("a") as fh:  # tin cũ đồng bộ từ điện thoại ghi sau nhưng đọc theo đúng thời gian
    fh.write('{"t": 1797000000, "thread": "u2", "tname": "Chị Nhung", "name": "Nhung", "text": "tin tháng trước", "old": true}\n')
o = cli("read", ["nhung"])
assert o.index("tin tháng trước") < o.index("ok em"), o
team.ME = "slide"
assert "đã gửi" in cli("send", ["u2", "dạ", "em", "gửi"]) and tells[-1] == ("/send", {"thread": "u2", "text": "dạ em gửi", "files": []})
team.ZALO_AGENT = "zalo"
for act in ("read", "send"):
    try:
        cli(act, ["u2", "x"]); assert False, "Zalo giao riêng: agent khác không dùng được"
    except SystemExit:
        pass
team.ME = "main"
assert "Lan" in cli("read", [])
try:
    cli("send", ["u2", "x"]); assert False, "trợ lý chỉ đọc khi Zalo đã giao riêng"
except SystemExit:
    pass
(team.ZALO / "creds.json").write_text("{}")
team.write_role("slide", "làm slide")
assert "## Zalo" not in (team.adir("slide") / "CLAUDE.md").read_text()
team.ZALO_AGENT = ""
team.write_role("slide", "làm slide")
assert "team zalo read" in (team.adir("slide") / "CLAUDE.md").read_text()
team.zst(state="qr")
assert team.api_zalo({})["state"] == "off", "tiến trình quét mã không còn thì không hiện mã cũ"
team.to_main, team.say, team.chatlog, team.zalo_api, team.on_button, team.ME, team.ZALO_AGENT = real
print("ok zalo")

# tin trong chat gọi agent bằng icon + tên hiển thị, không bằng tên nội bộ; lệnh, đường dẫn giữ nguyên
real_load = team.load
team.load = lambda: {"main": {}, "co-dien-tu": {"icon": "⚙️", "title": "CTĐT ngành"}, "zalo": {"icon": "💬", "title": "Zalo"}}
h = team.md("Lát nữa co-dien-tu sẽ nhờ gửi file (main giao). Chạy `team send co-dien-tu x`, file /agents/co-dien-tu/out/a.pdf, main.py, nhóm zalo.")
assert h.startswith("Lát nữa ⚙️ <b>CTĐT ngành</b> sẽ") and "(🤖 <b>Trợ lý</b> giao)" in h, h
assert "<code>team send co-dien-tu x</code>" in h and "/agents/co-dien-tu/out" in h and "main.py" in h and "nhóm zalo" in h, h
team.load = real_load
print("ok named")

# /help: HUONG-DAN.md chia mục, mỗi mục vừa 1 tin Telegram, nút đủ mục
n = team.ROOT.joinpath("HUONG-DAN.md").read_text(encoding="utf-8").count("\n## ")
for i in range(n + 1):
    h, rows = team.help_view(i)
    btns = [b for r in rows for b in r]
    assert len(h) < 3900 and h.strip() and len(btns) == n + (1 if i else 0), (i, len(h), len(btns))
assert team.help_view("x")[0] == team.help_view(99)[0] == team.help_view(0)[0]
print("ok help")

# bảng Markdown → gạch đầu dòng (Telegram không hiển thị bảng), code giữ nguyên
h = team.md("Đội:\n| Agent | Việc |\n|---|:--:|\n| ✍️ **Nội dung** | bài FB |\n| 📊 Số liệu | đơn, tồn kho |\n```\n| a | b |\n```")
assert h.startswith("Đội:\n<b>Agent · Việc</b>\n• ✍️ <b>Nội dung</b> · bài FB\n• 📊 Số liệu · đơn, tồn kho\n"), h
assert "<pre>| a | b |\n</pre>" in h and "---" not in h, h
print("ok table")

# agent đang bận: trợ lý phải chọn --wait (việc mới, chờ soát đạt) / --add (bổ sung việc đang làm) / --restart (gấp, sai hướng)
import json as _j
team.HOLD = team.STATE / "hold"
REGB = {"main": {"cli": "claude", "role": "trợ lý", "status": "busy", "pid": os.getpid()},
        "soan-de": {"cli": "claude", "role": "soạn đề", "status": "busy", "pid": os.getpid(), "since": 0, "task": "khối 6"}}
real = team.load, team.enqueue, team.say, team.set_agent, team.stop, team.ME, team.talk
got, shown, stops = [], [], []
team.load, team.ME = (lambda: REGB), "main"
team.enqueue = lambda to, text, frm, kind, hops, start=True: got.append((to, text)) or True
team.say, team.set_agent, team.talk = (lambda t, *a, **k: shown.append(t)), (lambda *a, **k: True), (lambda *a: None)
def stop_(name, remove=False, keep_queue=False):
    stops.append((name, keep_queue)); REGB[name]["status"] = "idle"
team.stop = stop_
try:
    team.send("soan-de", "làm khối 7"); assert False, "bận mà không chọn cách thì không gửi"
except SystemExit as e:
    assert "--wait" in str(e) and "--add" in str(e) and "--restart" in str(e) and "khối 6" in str(e), e
assert got == []
team.send("soan-de", "làm khối 7", mode="wait"); team.send("soan-de", "làm khối 8", mode="wait")
assert got == [] and [x["text"] for x in team.held("soan-de")] == ["làm khối 7", "làm khối 8"] and "chờ soát xong" in shown[-1]
n = team.hold_note("soan-de")
assert "[VIỆC CHỜ GIAO CHO soan-de: 2 việc]" in n and "team send soan-de --go" in n and "không hỏi người dùng" in n, n
team.send("soan-de", "thêm: dùng sách KNTT", mode="add")
assert got[-1] == ("soan-de", "thêm: dùng sách KNTT") and "bổ sung cho việc đang làm" in shown[-1]
try:
    team.send("soan-de", "x", new=True, mode="add"); assert False
except SystemExit:
    pass
team.send("soan-de", "sửa tin sắp gửi: bỏ câu cuối", mode="restart")
assert stops == [("soan-de", True)] and got[-1][1] == "sửa tin sắp gửi: bỏ câu cuối" and "đã dừng việc đang làm" in shown[-1]
team.send("soan-de", "", mode="go")  # soát đạt: giao luôn các việc chờ, một lần
assert got[-1] == ("soan-de", "làm khối 7\n\nlàm khối 8") and team.held("soan-de") == [] and team.hold_note("soan-de") == ""
team.send("soan-de", "việc mới khi đã rảnh", mode="wait")  # rảnh rồi thì --wait giao luôn
assert got[-1][1] == "việc mới khi đã rảnh"
team.ME = "user"; REGB["soan-de"]["status"] = "busy"
team.send("soan-de", "người dùng giao thẳng trên web")  # người dùng, agent khác: vẫn xếp hàng như cũ
assert got[-1][1] == "người dùng giao thẳng trên web"
team.load, team.enqueue, team.say, team.set_agent, team.stop, team.ME, team.talk = real
print("ok busy")
