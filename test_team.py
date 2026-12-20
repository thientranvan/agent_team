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
team.TOKEN = team.CHAT_ID = ""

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
# tóm tắt rẻ gửi thẳng người dùng; chỉ đánh thức trợ lý khi có dòng CẦN XEM
real_run, real_say, real_enq, real_prog = team.subprocess.run, team.say, team.enqueue, team.progress
said, sent = [], []
team.say = lambda text, buttons=None, edit=None: said.append(text)
team.enqueue = lambda to, text, frm, kind, hops, start=True: sent.append((to, kind)) or True
team.progress = lambda n, k=10: "tiến độ"
team.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout="• Đã xong: a\n• Đang làm: b\n• Còn lại: c")
team.report_progress("slide")
assert "Đang làm: b" in said[-1] and sent == [], (said, sent)
team.subprocess.run = lambda *a, **k: types.SimpleNamespace(stdout="• Đang làm: ngủ\nCẦN XEM: chờ lâu")
team.report_progress("slide")
assert "CẦN XEM" not in said[-1] and sent == [("main", "watch")], (said, sent)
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
print("ok waitfor")

# token/chi phí: claude ở dòng result, codex ở turn.completed
acc = {"tok": 0, "usd": 0.0}
team.usage('{"type":"result","total_cost_usd":0.5,"usage":{"input_tokens":10,"cache_read_input_tokens":1000,"output_tokens":5}}', acc)
team.usage('{"type":"turn.completed","usage":{"input_tokens":100,"output_tokens":20}}', acc)
team.usage("rác", acc)
assert acc == {"tok": 1135, "usd": 0.5}, acc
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
team.say("tin bot", [[team.btn("✅", "ok")]])
new = call(f"/api/state?since={st['offset']}&gen={st['gen']}", cookie=ck)[1]["chat"]
assert new[0]["kind"] == "bot" and new[0]["mid"] == 7 and new[0]["buttons"][0][0]["callback_data"] == "ok", new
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
print("ok service")
