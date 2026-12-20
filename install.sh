#!/bin/sh
# Cài đặt: ./install.sh             kiểm tra + tự cài phụ thuộc, tạo .env, xin mọi quyền cần thiết một lần
#          ./install.sh --autostart  thêm: gateway chạy nền, tự bật lại khi khởi động máy (launchd / systemd)
# Máy để không người trông: chạy với --autostart và ngồi cạnh đến hết (nhập mật khẩu máy, bấm cho phép vài lần).
set -e
cd "$(dirname "$0")"
DIR=$(pwd)
miss=
need() { command -v "$1" >/dev/null 2>&1 || { echo "THIẾU $1: $2"; miss=1; }; }
need python3 "cài Python 3.9 trở lên"
need claude "npm i -g @anthropic-ai/claude-code, rồi chạy claude một lần để đăng nhập"
command -v codex >/dev/null 2>&1 || echo "(tùy chọn) chưa có codex: npm i -g @openai/codex"
[ -z "$miss" ] || exit 1
python3 -c 'import sys; assert sys.version_info >= (3, 9)' || { echo "cần Python 3.9 trở lên"; exit 1; }

# inst LỆNH gói-brew "gói-apt" [--cask]: thiếu thì tự cài
inst() {
  command -v "$1" >/dev/null 2>&1 && return
  echo "Cài $2..."
  if command -v brew >/dev/null 2>&1; then brew install $4 "$2" || echo "LỖI cài $2, hãy cài tay"
  elif command -v apt-get >/dev/null 2>&1; then sudo apt-get install -y --no-install-recommends $3 || echo "LỖI cài $3, hãy cài tay"
  else echo "Không tự cài được $1 (không có brew/apt), hãy cài tay"; fi
}
inst tmux tmux "tmux"                                     # chạy gateway nền
inst soffice libreoffice "libreoffice-writer libreoffice-impress libreoffice-calc" --cask  # dàn trang docx/pptx/xlsx → PDF, chạy ngầm
inst pdftoppm poppler "poppler-utils"                     # PDF → ảnh từng trang để trợ lý nhìn bố cục
python3 -m pip install --user -q python-docx python-pptx openpyxl 2>/dev/null \
  || echo "(chưa cài được python-docx/python-pptx/openpyxl; agent sẽ tự cài khi cần)"
chmod +x team
mkdir -p logs
python3 test_team.py >/dev/null && echo "tự kiểm tra: ok"
if [ ! -f .env ]; then
  cp .env.example .env && chmod 600 .env
  echo "Đã tạo .env: điền TELEGRAM_TOKEN, chạy ./team serve, nhắn thử bot để lấy CHAT_ID/ALLOWED_USERS, rồi chạy lại."
  exit 0
fi
PY=$(python3 -c 'import os, sys; print(os.path.realpath(sys.executable))')

echo "== Quyền và cấu hình cho máy chạy không người trông =="
if [ "$(uname)" = Darwin ]; then
  echo "Chống ngủ, tự bật lại sau mất điện (nhập mật khẩu máy):"
  sudo pmset -a sleep 0 disksleep 0 autorestart 1 || echo "(bỏ qua; gateway vẫn tự giữ máy thức khi cắm điện)"
  # Full Disk Access: đọc Drive, Desktop, Documents, Downloads... không bao giờ hỏi lại.
  # Cấp cho Terminal (khi chạy bằng tmux) và Python (khi tự khởi động); mọi tiến trình con (claude, codex, soffice) dùng chung quyền.
  APP=$(python3 -c 'import os, sys; a = os.path.join(sys.base_prefix, "Resources", "Python.app"); print(a if os.path.isdir(a) else os.path.realpath(sys.executable))')
  TERMAPP=$(mdfind "kMDItemCFBundleIdentifier == '${__CFBundleIdentifier:-com.apple.Terminal}'" | head -1)
  if ! ls "$HOME/Library/Application Support/com.apple.TCC" >/dev/null 2>&1; then
    open "x-apple.systempreferences:com.apple.preference.security?Privacy_AllFiles"
    open -R "$APP"
    if [ -n "$TERMAPP" ]; then open -R "$TERMAPP"; fi
    echo "Cần cấp Full Disk Access: kéo các mục đang chọn sẵn trong Finder vào danh sách vừa mở, bật công tắc:"
    echo "  $TERMAPP"
    echo "  $APP"
    printf "Xong thì thoát hẳn Terminal (Cmd+Q), mở lại và chạy lại lệnh cài này. Enter để thoát... "
    read _ || true
    exit 0
  fi
  echo "Full Disk Access: ok"
  python3 -c 'import os, sys
for p in sys.argv[1:]:
    p = os.path.expanduser(p)
    if os.path.isdir(p): os.listdir(p)' ~/Desktop ~/Documents ~/Downloads "$(sed -n 's/^DRIVE=//p' .env)" && echo "đọc thư mục, Drive: ok"
  if [ "$(fdesetup isactive 2>/dev/null)" = true ]; then
    echo "LƯU Ý: FileVault đang bật. Mất điện/cập nhật xong máy khởi động lại sẽ dừng ở màn hình mật khẩu, bot chỉ chạy lại khi có người mở khóa."
    echo "       Muốn tự chạy lại hoàn toàn: tắt FileVault và bật Tự động đăng nhập (đổi lại: mất máy là lộ dữ liệu)."
  elif ! defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser >/dev/null 2>&1; then
    echo "LƯU Ý: bật Cài đặt > Người dùng & Nhóm > Tự động đăng nhập, để khởi động lại xong bot tự chạy."
  fi
elif command -v systemctl >/dev/null 2>&1; then
  sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target || echo "(bỏ qua chống ngủ)"
fi
# Chạy thử mọi thứ agent sẽ dùng, để hộp thoại hỏi quyền (nếu có) hiện ra lúc còn người bấm
echo "Chạy thử (macOS hỏi Keychain thì chọn Luôn cho phép)..."
printf 'ok' > /tmp/team-warmup.txt
soffice --headless --convert-to pdf --outdir /tmp /tmp/team-warmup.txt >/dev/null 2>&1 && echo "LibreOffice: ok" || echo "LibreOffice: LỖI"
echo "Trả lời đúng: ok" | claude -p --model haiku >/dev/null 2>&1 && echo "claude: ok" || echo "claude: LỖI, chạy claude rồi /login"
if command -v codex >/dev/null 2>&1; then
  codex exec --skip-git-repo-check "Trả lời đúng: ok" >/dev/null 2>&1 && echo "codex: ok" || echo "codex: LỖI, chạy codex login"
fi

if [ "$1" != "--autostart" ]; then
  echo "Chạy: tmux new -d -s team './team serve 2>&1 | tee -a logs/gateway.log'"
  echo "Máy để không người trông: nên chạy ./install.sh --autostart (tự bật lại sau khi khởi động lại máy)."
  exit 0
fi
tmux kill-session -t team 2>/dev/null || true  # tránh 2 gateway cùng nhận tin
if [ "$(uname)" = Darwin ]; then
  plist=~/Library/LaunchAgents/com.agent-team.plist
  mkdir -p ~/Library/LaunchAgents
  cat > "$plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
 <key>Label</key><string>com.agent-team</string>
 <key>ProgramArguments</key><array><string>$PY</string><string>$DIR/team</string><string>serve</string></array>
 <key>EnvironmentVariables</key><dict><key>PATH</key><string>$PATH</string></dict>
 <key>WorkingDirectory</key><string>$DIR</string>
 <key>RunAtLoad</key><true/>
 <key>KeepAlive</key><true/>
 <key>StandardOutPath</key><string>$DIR/logs/gateway.log</string>
 <key>StandardErrorPath</key><string>$DIR/logs/gateway.log</string>
</dict></plist>
EOF
  launchctl bootout "gui/$(id -u)/com.agent-team" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$plist"
  echo "Đã bật tự chạy (launchd). Tắt: launchctl bootout gui/$(id -u)/com.agent-team"
else
  unit=~/.config/systemd/user/agent-team.service
  mkdir -p ~/.config/systemd/user
  cat > "$unit" <<EOF
[Unit]
Description=Agent team gateway (Telegram)
[Service]
WorkingDirectory=$DIR
Environment=PATH=$PATH
ExecStart=$PY $DIR/team serve
Restart=always
RestartSec=5
# chỉ dừng gateway, không giết agent đang làm dở
KillMode=process
[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable --now agent-team
  sudo loginctl enable-linger "$USER" || echo "(chưa bật linger: bot chỉ chạy khi đã đăng nhập)"
  echo "Đã bật tự chạy (systemd). Xem log: journalctl --user -u agent-team -f"
fi
