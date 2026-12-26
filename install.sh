#!/bin/sh
# Cài đặt: ./install.sh             kiểm tra + tự cài phụ thuộc, tạo .env, xin mọi quyền cần thiết một lần
#          ./install.sh --autostart  thêm: gateway chạy nền, tự bật lại khi khởi động máy (launchd / systemd)
#          ./install.sh --desk       bật 🖥 Màn hình trên web: điều khiển máy từ xa, cả màn hình đăng nhập (Linux: x11vnc; macOS: hướng dẫn)
# Máy để không người trông: chạy với --autostart và ngồi cạnh đến hết (nhập mật khẩu máy, bấm cho phép vài lần).
set -e
cd "$(dirname "$0")"
DIR=$(pwd)
if [ "$1" = "--desk" ]; then  # VNC không mở cổng mạng nào: cửa vào duy nhất là trang quản trị đã đăng nhập
  if [ "$(uname)" = Darwin ]; then
    echo "macOS: bật Cài đặt hệ thống → Cài đặt chung → Chia sẻ → Chia sẻ màn hình. Trên web nhập tài khoản máy khi được hỏi."
    echo "Lưu ý: Chia sẻ màn hình của macOS mở cho cả mạng LAN (cổng 5900), chỉ bật ở mạng tin cậy."
    exit 0
  fi
  GW=${SUDO_USER:-$(id -un)}  # user chạy Agent Team: chỉ user này nối được vào màn hình
  for p in x11vnc xclip; do  # xclip: bộ nhớ tạm UTF-8 cho 🖥 Màn hình (dán Ctrl+V, chữ máy kia sao chép)
    command -v $p >/dev/null 2>&1 || sudo apt-get install -y --no-install-recommends $p
  done
  { printf '#!/bin/sh\nGW=%s\n' "$GW"; cat <<'DESK'; } | sudo tee /usr/local/bin/agent-team-desk >/dev/null
# Agent Team · 🖥 Màn hình: x11vnc cho màn hình đang hiện trên máy (cả màn hình đăng nhập).
# Chỉ nghe unix socket /run/agent-team-desk/vnc.sock (thư mục chỉ $GW vào được), không mở cổng TCP: cổng 5900 có thể
# là VNC của máy ảo (QEMU/libvirt) hay phần mềm khác, nối nhầm là ra màn hình máy khác.
# Đổi màn hình (đăng nhập xong, đăng xuất, đổi người dùng) thì dừng x11vnc rồi bắt màn hình mới.
# ponytail: chỉ màn hình Xorg; phiên Wayland x11vnc không bắt được (lúc đăng nhập chọn "Ubuntu on Xorg").
D=/run/agent-team-desk
while :; do
  vt=$(cat /sys/class/tty/tty0/active 2>/dev/null)
  pid=$(pgrep -a Xorg | awk -v v=" vt${vt#tty}( |\$)" '$0 ~ v {print $1; exit}')
  disp=$([ -n "$pid" ] && ss -xlpn | grep "pid=$pid," | grep -o 'X11-unix/X[0-9]*' | head -1 | sed 's#X11-unix/X#:#')
  if [ -z "$disp" ]; then sleep 3; continue; fi
  auth=$(tr '\0' '\n' < /proc/$pid/cmdline | sed -n '/^-auth$/{n;p;q;}')
  u=$(ps -o uid= -p "$pid" | tr -d " ")  # chạy bằng user của Xorg (tvt, gdm): root thì Xorg không chia bộ nhớ hình (MIT-SHM BadAccess)
  rm -rf "$D"; install -d -m 700 -o "$u" "$D"  # x11vnc (user $u) tạo socket ở đây
  # -rfbport 0 -rfbportv6 -1: không cổng TCP nào (IPv6 libvncserver tự mở 5900 nếu không tắt); KHÔNG -localhost: nó chặn cả client qua unix socket
  env HOME=/tmp setpriv --reuid="$u" --regid="$(id -g "$u")" --init-groups x11vnc -display "$disp" -auth "${auth:-guess}" \
    -unixsock "$D/vnc.sock" -rfbport 0 -rfbportv6 -1 -noipv6 -shared -forever -nopw -noxdamage -repeat -quiet &
  x=$!
  i=0; while [ ! -S "$D/vnc.sock" ] && [ $i -lt 40 ] && kill -0 $x 2>/dev/null; do sleep 0.25; i=$((i + 1)); done
  chown -R "$GW" "$D"  # x11vnc đã nghe xong: giao thư mục + socket cho $GW (màn hình đăng nhập do gdm giữ vẫn nối được)
  while kill -0 $x 2>/dev/null && kill -0 $pid 2>/dev/null && [ "$(cat /sys/class/tty/tty0/active)" = "$vt" ]; do sleep 2; done
  kill $x 2>/dev/null; wait $x 2>/dev/null
  sleep 1
done
DESK
  sudo chmod 755 /usr/local/bin/agent-team-desk
  sudo tee /etc/systemd/system/agent-team-desk.service >/dev/null <<'DESK'
[Unit]
Description=Agent Team: man hinh tu xa (x11vnc, chi unix socket)
After=display-manager.service

[Service]
ExecStart=/usr/local/bin/agent-team-desk
Restart=always
RestartSec=3

[Install]
WantedBy=graphical.target
DESK
  sudo systemctl daemon-reload
  sudo systemctl enable agent-team-desk
  sudo systemctl restart agent-team-desk  # cài lại thì chạy bản script mới
  echo "Xong: trang quản trị → 🖥 Màn hình. Gỡ: sudo systemctl disable --now agent-team-desk"
  exit 0
fi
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
  echo "Đã tạo .env. Cuối bước cài, trang quản trị sẽ mở: vào Thiết lập nhập token bot Telegram."
fi

echo "== Quyền và cấu hình cho máy chạy không người trông =="
if [ "$(uname)" = Darwin ]; then
  # Không đổi thiết lập nguồn của máy: gateway tự giữ máy thức khi đang chạy (caffeinate), thoát thì máy ngủ lại bình thường.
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
fi
# Chạy thử mọi thứ agent sẽ dùng, để hộp thoại hỏi quyền (nếu có) hiện ra lúc còn người bấm
echo "Chạy thử (macOS hỏi Keychain thì chọn Luôn cho phép)..."
printf 'ok' > /tmp/team-warmup.txt
soffice --headless --convert-to pdf --outdir /tmp /tmp/team-warmup.txt >/dev/null 2>&1 && echo "LibreOffice: ok" || echo "LibreOffice: LỖI"
echo "Trả lời đúng: ok" | claude -p --model haiku >/dev/null 2>&1 && echo "claude: ok" || echo "claude: LỖI, chạy claude rồi /login"
if command -v codex >/dev/null 2>&1; then
  codex exec --skip-git-repo-check "Trả lời đúng: ok" >/dev/null 2>&1 && echo "codex: ok" || echo "codex: LỖI, chạy codex login"
fi

# Biểu tượng "Agent Team": bấm là bật hệ thống (nếu chưa chạy) và mở trang quản trị
./team shortcut || echo "(chưa tạo được biểu tượng)"
if [ "$1" = "--autostart" ]; then
  tmux kill-session -t team 2>/dev/null || true  # chuyển sang chạy nền bằng launchd/systemd, tránh 2 gateway
  ./team autostart on
  if [ "$(uname)" != Darwin ]; then
    sudo loginctl enable-linger "$USER" || echo "(chưa bật linger: hệ thống chỉ chạy khi đã đăng nhập)"
  fi
fi
./team start
echo "Xong. Lần sau bấm biểu tượng Agent Team để mở trang quản trị (chưa chạy thì nó tự bật)."
[ "$1" = "--autostart" ] || echo "Muốn tự chạy cùng máy: ./install.sh --autostart, hoặc bật trong trang quản trị → Tổng quan."
