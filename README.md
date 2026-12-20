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
   - Chống ngủ, tự bật lại sau mất điện (nhập mật khẩu máy).
   - macOS: cấp **Full Disk Access** cho Terminal và Python (script mở sẵn đúng trang Cài đặt, chọn sẵn file trong Finder). Xong thì thoát hẳn Terminal, mở lại, chạy lại lệnh.
   - Chạy thử LibreOffice, claude, codex để mọi hộp thoại (Keychain...) hiện ra lúc còn người bấm.
   - Gateway tự chạy nền, tự bật lại khi khởi động máy.
   - FileVault đang bật thì máy khởi động lại sẽ dừng ở màn hình mật khẩu. Script sẽ nhắc.

   Không cần tự khởi động: bỏ `--autostart`, chạy `tmux new -d -s team './team serve 2>&1 | tee -a logs/gateway.log'`.

Codex dùng model khác thì sửa `CODEX_MODELS` trong `.env` và bảng model trong `assistant/CLAUDE.md`.

## Dùng
- Nhắn việc bình thường. Việc mới: trợ lý đề xuất phạm vi, mức chuyên sâu, ai làm, model; bấm ✅ hoặc nhắn sửa.
- Gửi kèm file, ảnh. Reply vào tin của agent để hỏi/sửa đúng việc đó.
- Menu: 📊 Trạng thái (bấm tên agent: tiến độ, dừng, đổi model/mức suy nghĩ, xóa), 📜 Tiến độ, ⏹ Dừng việc.
- Việc chạy lâu: cứ 5 phút tự báo tiến độ (model rẻ tóm tắt, chỉ gọi trợ lý khi có dấu hiệu bất thường).

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| `team` | toàn bộ hệ thống (gateway, lệnh, runner) |
| `assistant/CLAUDE.md` | quy tắc của trợ lý; `catalog.md` danh mục agent mẫu; `NOTES.md` sổ tay trợ lý tự ghi |
| `agents/TÊN/` | agent: `out/` sản phẩm, `NOTES.md` sổ tay |
| `kb/` | kho chung: tài liệu tra cứu, mẫu (`templates/`), script dùng lại |
| `uploads/` | file người dùng gửi qua chat |
| `state/`, `logs/` | trạng thái và nhật ký (không sửa tay) |

**Tự cập nhật:** mỗi giờ gateway kiểm tra git. Có bản mới thì cập nhật (chỉ fast-forward), chạy `test_team.py`, hỏng thì giữ bản cũ, rồi báo trong chat. Gateway tự nạp code mới, không cần khởi động lại. Tắt: `UPDATE_HOURS=0` trong `.env`. Đừng sửa file lõi tại máy, sửa riêng sẽ chặn bản cập nhật.

**Tự cải tiến:** trợ lý ghi kinh nghiệm vào `assistant/NOTES.md`, sổ tay từng agent và `kb/` (các file này không nằm trong git). Cải tiến lõi thì trợ lý đề xuất để bạn đưa lên git.

Kiểm tra: `python3 test_team.py`.
