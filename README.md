# Nhóm agent qua Telegram

Một trợ lý chính (Claude Code) nhận việc qua bot Telegram, tự tạo và điều phối các agent (Claude Code / Codex CLI) theo mảng: soạn slide, văn bản, số liệu, pháp lý, code... Agent làm trên máy bạn, đọc được file và Google Drive. Trợ lý kiểm tra chất lượng, yêu cầu sửa, đạt mới báo. Mọi trao đổi hiện trong chat.

Mỗi người tự cài trên máy mình, dùng bot và tài khoản Claude/Codex của mình.

> **Cảnh báo:** agent chạy ở chế độ toàn quyền (`--dangerously-skip-permissions` / `--dangerously-bypass-approvals-and-sandbox`). Chúng đọc, ghi file và chạy lệnh không cần hỏi. Chỉ cài trên máy bạn chấp nhận điều đó. Không chia sẻ token bot.

## Cần có
- macOS hoặc Linux, Python 3.9+ (chỉ dùng thư viện chuẩn).
- [Claude Code](https://claude.com/claude-code) đã đăng nhập. Codex CLI (tùy chọn).
- `install.sh` tự cài thêm (qua Homebrew hoặc apt): `tmux`, LibreOffice (chạy ngầm, dàn trang Word/slide ra PDF), `poppler` (PDF → ảnh để trợ lý nhìn bố cục từng trang), thư viện python-docx, python-pptx, openpyxl.

## Cài đặt
0. `git clone https://github.com/thientranvan/agent_team.git && cd agent_team` (cài bằng git để tự cập nhật).
1. Nhắn [@BotFather](https://t.me/BotFather) → `/newbot` → lấy token.
2. `./install.sh` → tạo `.env`. Điền `TELEGRAM_TOKEN`, `DRIVE`.
3. `./team serve`, nhắn thử cho bot. Log in ra `bỏ qua: chat_id=… user_id=…`. Điền 2 số vào `CHAT_ID`, `ALLOWED_USERS`. Ctrl+C.
4. `./install.sh --autostart` và **ngồi cạnh đến hết**: cài xong là bỏ máy đó, nên mọi quyền phải xin ngay lúc này.
   - Bộ cài không đổi thiết lập nguồn của máy: gateway đang chạy thì tự giữ máy thức, thoát thì máy ngủ lại bình thường. Máy cài bằng bản cũ (đã bị tắt ngủ): trả lại bằng `sudo pmset -a sleep 10 disksleep 10` (macOS) hoặc `sudo systemctl unmask sleep.target suspend.target hibernate.target hybrid-sleep.target` (Linux).
   - macOS: cấp **Full Disk Access** cho Terminal và Python (script mở sẵn đúng trang Cài đặt, chọn sẵn file trong Finder). Xong thì thoát hẳn Terminal, mở lại, chạy lại lệnh.
   - Chạy thử LibreOffice, claude, codex để mọi hộp thoại (Keychain...) hiện ra lúc còn người bấm.
   - Gateway tự chạy nền, tự bật lại khi khởi động máy.
   - FileVault đang bật thì máy khởi động lại sẽ dừng ở màn hình mật khẩu. Script sẽ nhắc.

   Không cần tự khởi động: bỏ `--autostart`. Bật/tắt sau cũng được: `./team autostart on|off`, hoặc công tắc trong trang quản trị → Tổng quan.

Bộ cài tạo biểu tượng **Agent Team** (macOS: Launchpad, Spotlight, Desktop; Linux: menu ứng dụng). Bấm vào: hệ thống chưa chạy thì tự bật nền, rồi mở trang quản trị đã đăng nhập sẵn; đang chạy thì mở luôn trang quản trị. Lệnh tương đương: `./team start`. Chỉ một gateway được chạy tại một thời điểm.

Codex dùng model khác thì sửa `CODEX_MODELS` trong `.env` và bảng model trong `assistant/CLAUDE.md`.

## Dùng
- Nhắn việc bình thường. Việc mới: trợ lý đề xuất phạm vi, mức chuyên sâu, ai làm, model; bấm ✅ hoặc nhắn sửa.
- Gửi kèm file, ảnh. Reply vào tin của agent để hỏi/sửa đúng việc đó.
- Menu: 📊 Trạng thái (bấm tên agent: tiến độ, dừng, đổi model/mức suy nghĩ, xóa), 📜 Tiến độ, ⏹ Dừng việc.
- Việc chạy lâu: cứ 5 phút tự báo tiến độ (model rẻ tóm tắt, chỉ gọi trợ lý khi có dấu hiệu bất thường; các lần sau chỉ nêu điều mới, không có gì mới thì 1 dòng).
- Giám sát quá trình: trợ lý giao việc kèm lời bạn nguyên văn và tiêu chí xong; agent ghi cách hiểu, giả định, nguồn, quyết định vào `agents/TÊN/NHATKY.md`, được dặn phản biện và hỏi lại khi lời giao có vấn đề; báo cáo gửi trợ lý tự kèm khối `[QUÁ TRÌNH]` do hệ thống ghi (công cụ đã gọi, file đọc/ghi, web đã mở, lệnh lỗi). Xem từng bước: `./team log TÊN`.
- 🛡 Chế độ nghiêm ngặt (mặc định tắt): với việc pháp lý, tiền bạc, hệ trọng, trợ lý hỏi kèm nút 🛡. Bấm thì việc đó được duyệt kế hoạch trước khi làm, soát sau từng chặng và có agent khác họ model soát độc lập. Tốn rất nhiều thời gian và token; bấm ✅ là làm bình thường.
- Chốt chặn: CLI im lặng quá `IDLE_TIMEOUT` (mặc định 15 phút) thì coi là treo và dừng lượt; `TASK_TIMEOUT` là mốc tối đa cho một lượt. Bị dừng vẫn giữ trí nhớ phiên, trợ lý được báo lý do để cho làm tiếp.
- Tiết kiệm token: bộ nhớ phiên của agent claude vượt `COMPACT_AT` (mặc định 100 nghìn token) thì tự nén sau lượt, vẫn giữ mạch việc; mỗi lần chờ việc bên ngoài (`team waitfor`, `team tmux --wait`) tối đa 4 phút để không phải nạp lại bộ nhớ phiên.

## Giao diện web
Mở `http://127.0.0.1:8765` trên máy chạy tool, hoặc nhắn `/web` cho bot để nhận link có sẵn đăng nhập. Mật khẩu: `WEB_PASSWORD` trong `.env`, bỏ trống thì tự sinh ở `state/web_password`.
- Đội agent: trạng thái từng agent, đổi model / mức suy nghĩ / tên / icon, giao việc trực tiếp, tiến độ, file sản phẩm, sổ tay, dừng, xóa trí nhớ, xóa agent, tạo agent mới.
- Trò chuyện: giống hệt chat Telegram và đồng bộ hai chiều (tin nhắn, nút bấm, file; kéo thả file để gửi).
- Tổng quan: phiên bản, kết nối Telegram, mức dùng token và chi phí, kế hoạch chờ xác nhận, kiểm tra cập nhật, khởi động lại, dừng mọi việc.
- Nhật ký gateway và từng agent. Thiết lập: sửa `.env` ngay trên web. Nút Thoát: tắt hẳn hệ thống.

Mặc định chỉ mở được trên chính máy đó. Muốn mở từ điện thoại/máy khác cùng mạng: đặt `WEB_HOST=0.0.0.0`. Web chạy HTTP thường, mật khẩu đi không mã hóa, nên chỉ làm vậy trong mạng tin cậy. Mở từ xa qua Internet thì dùng Tailscale, đừng mở cổng ra Internet.

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| `team` | toàn bộ hệ thống (gateway, lệnh, runner, máy chủ web) |
| `web.html` | giao diện web quản lý |
| `assistant/CLAUDE.md` | quy tắc của trợ lý; `catalog.md` danh mục agent mẫu; `NGHIEM-NGAT.md` quy trình chế độ nghiêm ngặt (bật mới đọc); `NOTES.md` sổ tay trợ lý tự ghi |
| `agents/TÊN/` | agent: `out/` sản phẩm, `NOTES.md` sổ tay, `NHATKY.md` nhật ký việc |
| `kb/` | kho chung: tài liệu tra cứu, mẫu (`templates/`), script dùng lại |
| `uploads/` | file người dùng gửi qua chat |
| `state/`, `logs/` | trạng thái và nhật ký (không sửa tay) |

**Trợ lý chủ động:** như một thư ký riêng, trợ lý tự:
- ☀️ **Điểm tin sáng** (`BRIEF_AT`, mặc định 7:30): việc đến hạn, việc treo, việc chờ bạn quyết, tin tức liên quan trực tiếp đến bạn (theo "Mối quan tâm" nó tự học trong `assistant/NOTES.md`), kèm đề xuất có nút ✅ duyệt từng cái. Nhắn `/tin` để điểm tin ngay.
- 🌙 **Tổng kết** (`RECAP_AT`, mặc định 21:00; Chủ nhật tổng kết tuần kèm chi phí và đề xuất cải tiến).
- ⏰ **Nhắc việc đúng hẹn** theo sổ việc `assistant/VIEC.md` (trợ lý tự ghi; xem trên web, thẻ 📋 Việc). Giờ im lặng `QUIET` (mặc định 22-8) thì hoãn nhắc.
- Tự tra cứu, kiểm tra; việc ghi/sửa/xóa dữ liệu thật thì chỉ đề xuất, chờ bạn bấm.

**Tự cập nhật:** mỗi giờ gateway kiểm tra git. Có bản mới thì cập nhật (chỉ fast-forward), chạy `test_team.py`, hỏng thì giữ bản cũ, rồi báo trong chat. Gateway tự nạp code mới, không cần khởi động lại. Tắt: `UPDATE_HOURS=0` trong `.env`. Đừng sửa file lõi tại máy, sửa riêng sẽ chặn bản cập nhật.

**Tự cải tiến:** trợ lý ghi kinh nghiệm vào `assistant/NOTES.md`, sổ tay từng agent và `kb/` (các file này không nằm trong git). Cải tiến lõi thì trợ lý đề xuất để bạn đưa lên git.

Kiểm tra: `python3 test_team.py`.
