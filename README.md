# Nhóm agent qua Telegram

Một trợ lý chính (Claude Code) nhận việc qua bot Telegram, tự tạo và điều phối các agent (Claude Code / Codex CLI) theo mảng: soạn slide, văn bản, số liệu, pháp lý, code... Agent làm trên máy bạn, đọc được file và Google Drive. Trợ lý kiểm tra chất lượng, yêu cầu sửa, đạt mới báo. Mọi trao đổi hiện trong chat.

Mỗi người tự cài trên máy mình, dùng bot và tài khoản Claude/Codex của mình.

> **Cảnh báo:** agent chạy ở chế độ toàn quyền (`--dangerously-skip-permissions` / `--dangerously-bypass-approvals-and-sandbox`). Chúng đọc, ghi file và chạy lệnh không cần hỏi. Chỉ cài trên máy bạn chấp nhận điều đó. Không chia sẻ token bot.

## Cần có
- macOS hoặc Linux, Python 3.9+ (chỉ dùng thư viện chuẩn).
- [Claude Code](https://claude.com/claude-code) đã đăng nhập. Codex CLI (tùy chọn). Claude/Codex chạy qua router riêng (cấu hình `ANTHROPIC_BASE_URL` trong `~/.claude/settings.json`, `model_provider` trong `~/.codex/config.toml`) vẫn dùng được: tool chỉ gọi lệnh `claude`, `codex`.
- `install.sh` tự cài thêm (qua Homebrew hoặc apt): `tmux`, LibreOffice (chạy ngầm, dàn trang Word/slide ra PDF), `poppler` (PDF → ảnh để trợ lý nhìn bố cục từng trang), thư viện python-docx, python-pptx, openpyxl.

## Cài đặt
0. `git clone https://github.com/thientranvan/agent_team.git && cd agent_team` (cài bằng git để tự cập nhật).
1. Nhắn [@BotFather](https://t.me/BotFather) → `/newbot` → lấy token. Bot là tùy chọn: chưa có thì hệ thống chạy bằng trang quản trị web, thêm bot sau trong Thiết lập.
2. `./install.sh` → tạo `.env`. Điền `TELEGRAM_TOKEN`, `DRIVE`.
3. `./team serve`, nhắn thử cho bot. Log in ra `bỏ qua: chat_id=… user_id=…`. Điền 2 số vào `CHAT_ID`, `ALLOWED_USERS`. Ctrl+C.
4. `./install.sh --autostart` và **ngồi cạnh đến hết**: cài xong là bỏ máy đó, nên mọi quyền phải xin ngay lúc này.
   - Bộ cài không đổi thiết lập nguồn của máy: gateway đang chạy thì tự giữ máy thức, thoát thì máy ngủ lại bình thường. Máy cài bằng bản cũ (đã bị tắt ngủ): trả lại bằng `sudo pmset -a sleep 10 disksleep 10` (macOS) hoặc `sudo systemctl unmask sleep.target suspend.target hibernate.target hybrid-sleep.target` (Linux).
   - macOS: cấp **Full Disk Access** cho Terminal và Python (script mở sẵn đúng trang Cài đặt, chọn sẵn file trong Finder). Xong thì thoát hẳn Terminal, mở lại, chạy lại lệnh.
   - Chạy thử LibreOffice, claude, codex để mọi hộp thoại (Keychain...) hiện ra lúc còn người bấm.
   - Gateway tự chạy nền, tự bật lại khi khởi động máy.
   - FileVault đang bật thì máy khởi động lại sẽ dừng ở màn hình mật khẩu. Script sẽ nhắc.

   Không cần tự khởi động: bỏ `--autostart`. Bật/tắt sau cũng được: `./team autostart on|off`, hoặc công tắc trong trang quản trị → Tổng quan.

Mỗi máy chỉ cài một hệ thống. Cần nhiều hệ thống (vd cho người khác dùng riêng) thì mỗi hệ thống một máy ảo: các agent chạy toàn quyền, chung máy là đọc được dữ liệu của nhau.

Bộ cài tạo biểu tượng **Agent Team** (macOS: Launchpad, Spotlight, Desktop; Linux: menu ứng dụng). Bấm vào: hệ thống chưa chạy thì tự bật nền, rồi mở trang quản trị đã đăng nhập sẵn; đang chạy thì mở luôn trang quản trị. Lệnh tương đương: `./team start`. Chỉ một gateway được chạy tại một thời điểm.

Codex dùng model khác thì sửa `CODEX_MODELS` trong `.env` và bảng model trong `assistant/CLAUDE.md`.

## Dùng
Hướng dẫn đầy đủ cho người dùng (bản chất hệ thống, chia mảng và tạo agent, làm được gì, soát chéo, trí nhớ, thư ký, mẹo): [HUONG-DAN.md](HUONG-DAN.md). Bot hiện bằng `/help`, mỗi mục một nút.

- Nhắn việc bình thường. Việc mới: trợ lý đề xuất phạm vi, mức chuyên sâu, ai làm, model; bấm ✅ hoặc nhắn sửa.
- Gửi kèm file, ảnh. Reply vào tin của agent để hỏi/sửa đúng việc đó.
- Lệnh (nút / cạnh khung soạn tin; `/status` bấm tên agent: tiến độ, dừng, đổi model/mức suy nghĩ, xóa): `/status`, `/log`, `/stop`, `/reset [tên]` (xóa trí nhớ phiên, sổ tay vẫn giữ), `/web`, `/tin`, `/help`.
- Trợ lý điều phối và soát, không tự làm: chỉ tự trả lời khi tra nhanh; việc cần tìm web, tải file, soạn/sửa file, ghi dữ liệu, nhắn ra ngoài thì giao agent đúng mảng. Lời giao là yêu cầu của bạn do trợ lý hiểu rồi viết lại cho rõ, không dán nguyên tin nhắn.
- Việc quen (agent đã làm loại việc đó): lời giao ngắn như nói với đồng nghiệp, agent báo lại 2–5 dòng, trợ lý soát nhanh bằng cách tự lấy mẫu vài mục. Điều bạn dặn thêm cho các lần sau được ghi một lần vào sổ tay của nơi làm việc, không chép vào mọi lời giao.
- Việc mới: trợ lý giao kèm tiêu chí xong (TC1, TC2...); agent ghi cách hiểu, giả định, nguồn, quyết định vào `agents/TÊN/NHATKY.md`, được dặn phản biện và hỏi lại khi lời giao có vấn đề, tự kiểm theo từng tiêu chí.
- Mọi báo cáo gửi trợ lý tự kèm khối `[QUÁ TRÌNH]` do hệ thống ghi (công cụ đã gọi, file đọc/ghi, web đã mở, lệnh lỗi), không qua lời agent. Xem từng bước: `./team log TÊN`.
- Thẻ 📋 Việc trên web: bấm vào một dòng để thao tác theo mục: Đã xong, Bỏ qua, Xóa (gỡ dòng ngay, trợ lý biết ở lượt sau, không tốn lượt); Nhắc/Trả lời (gõ lời nhắn, trợ lý nhận kèm dòng đó rồi giao agent), Hủy việc, Chạy ngay việc định kỳ, Làm đề xuất để sau.
- Một đầu mối: bạn chỉ làm việc với trợ lý; việc nhẹ hay nặng đều qua trợ lý soát rồi mới báo. Agent được hỏi thẳng nhau khi cần dữ liệu, file, ý kiến của mảng khác cho việc đã giao (đỡ 2 lượt trung chuyển), tin đó không hiện trong chat; nội dung được đưa vào `[QUÁ TRÌNH]` của báo cáo để trợ lý soát. Mọi tin giữa bạn, trợ lý, agent, phiên tmux ghi vào `state/talk.jsonl`; bấm vào agent trên web, mục 💬 Trao đổi hiện nó đã nhận gì, gửi gì cho ai.
- Trợ lý mở phiên mới (sau `MAIN_RESET_HOURS` giờ nghỉ) thì được kèm ~24 tin gần nhất để nối mạch, không quên vừa nói gì. Bị chê, bắt lỗi thì trợ lý ghi bài học vào đúng sổ tay: của trợ lý, của agent, hay của phiên tmux/codex làm việc đó.
- Việc chạy lâu: cứ 5 phút cập nhật tiến độ (model rẻ tóm tắt) vào một tin duy nhất của việc đó, sửa tại chỗ chứ không thêm tin mới. Agent đứng im 15 phút thì trợ lý được gọi vào xem.
- Mức soát theo rủi ro: việc quen, tra cứu, nháp thì soát nhanh; sản phẩm mới, việc lớn thì soát cả "đúng mục đích" (đóng vai người nhận cuối, phần phải đổi theo, điều đã chốt); gửi ra ngoài, tiền, sửa dữ liệu hàng loạt, đổi cách tính thì agent chạy thử, báo bảng thay đổi, bạn duyệt rồi mới ghi thật. Câu hỏi, nghi ngờ của bạn ("hình như…", "sao lại…") được tra và trả lời trước, không tự sửa. Quyết định bạn chốt cho một mảng nằm ở mục `## Đã chốt` trong sổ tay agent đó.
- 🛡 Chế độ nghiêm ngặt (mặc định tắt): với việc pháp lý, tiền bạc, hệ trọng, trợ lý hỏi kèm nút 🛡. Bấm thì việc đó được duyệt kế hoạch trước khi làm, soát sau từng chặng và có agent khác họ model soát độc lập. Tốn rất nhiều thời gian và token; bấm ✅ là làm bình thường.
- Chốt chặn: CLI im lặng quá `IDLE_TIMEOUT` (mặc định 15 phút) thì coi là treo và dừng lượt; `TASK_TIMEOUT` là mốc tối đa cho một lượt. Bị dừng vẫn giữ trí nhớ phiên, trợ lý được báo lý do để cho làm tiếp.
- Tiết kiệm token: agent claude chạy với bộ đệm 1 giờ (`CLAUDE_CODE_PROMPT_CACHE_TTL=1h`, đặt khác trong `.env` thì theo `.env`), lượt cách nhau 5–60 phút không phải nạp lại cả phiên. Bộ nhớ phiên của agent claude vượt `COMPACT_AT` (mặc định 100 nghìn token) thì tự nén sau lượt, vẫn giữ mạch việc; mỗi lần chờ việc bên ngoài (`team waitfor`, `team tmux --wait`) tối đa 4 phút để không phải nạp lại bộ nhớ phiên.

### Giao việc cho agent đang bận
Trợ lý phải chọn: việc mới thì `--wait` (giữ lại, agent báo xong thì trợ lý soát, đạt mới giao bằng `team send TÊN --go`, không hỏi lại người dùng); bổ sung cho chính việc đang làm thì `--add`; gấp hoặc agent đang làm sai hướng thì `--restart` (dừng lượt đang chạy, giao lại ngay, agent nhớ phần đã làm). Người dùng giao thẳng trên web, agent hỏi nhau: vẫn xếp hàng như cũ.

## Giao diện web
Mở `http://127.0.0.1:8765` trên máy chạy tool, hoặc nhắn `/web` cho bot để nhận link có sẵn đăng nhập. Mật khẩu: `WEB_PASSWORD` trong `.env`, bỏ trống thì tự sinh ở `state/web_password`.
- Đội agent: trạng thái từng agent, đổi model / mức suy nghĩ / tên / icon, giao việc trực tiếp, tiến độ, file sản phẩm, sổ tay, dừng, xóa trí nhớ, xóa agent, tạo agent mới.
- Phòng điều hành: mỗi agent một bàn; đang làm thì sáng và động đậy, rảnh thì ngủ. Agent trao đổi với nhau hay nhắn vào chat thì có chấm sáng bay và tia điện, kèm âm thanh ngắn (nút 🔊/🔇 trên thanh trên cùng để tắt). Máy yếu hoặc chạy pin: nút ✨/⏸ tắt mọi hiệu ứng chuyển động (nhớ theo trình duyệt).
- Trò chuyện: giống hệt chat Telegram và đồng bộ hai chiều (tin nhắn, nút bấm, file; kéo thả file để gửi). File agent gửi từ ngoài thư mục tool (Drive, Desktop...) được chép một bản vào `uploads/sent/` để xem trên web, giữ 30 ngày.
- Khung dưới phòng điều hành: sổ việc của trợ lý.
- Nút trên cùng (mở popup toàn màn hình): ◎ Hệ thống (phiên bản, kết nối Telegram, Zalo, mức dùng token và chi phí, kế hoạch chờ xác nhận, kiểm tra cập nhật, khởi động lại, dừng mọi việc), ≡ Nhật ký (gateway và từng agent), ⚙ Thiết lập (sửa `.env` ngay trên web), ⏻ Thoát (tắt hẳn hệ thống).
- 🖥 Màn hình (mở tab mới): điều khiển máy chạy hệ thống ngay trên trình duyệt, cả màn hình đăng nhập (máy khởi động lại chưa ai đăng nhập vẫn vào gõ mật khẩu được, keyring mở, Drive tự gắn lại), để đăng nhập tài khoản, bấm hộp thoại, lấy file. Bật một lần: `./install.sh --desk`. Linux: cài x11vnc, xclip và service `agent-team-desk` (chạy root để thấy cả màn hình đăng nhập; x11vnc không mở cổng TCP nào, chỉ nghe unix socket `/run/agent-team-desk/vnc.sock` mà chỉ user chạy Agent Team vào được, nên VNC khác trên máy như máy ảo QEMU/libvirt ở cổng 5900 không bao giờ bị nối nhầm; tự bắt màn hình mới khi đăng nhập/đăng xuất; chỉ phiên Xorg). Gateway chỉ nối socket đó, socket không thuộc đúng user thì báo lỗi. macOS: bật Chia sẻ màn hình, trên web nhập tài khoản máy (chưa thử). Dán chữ: bấm Ctrl+V (terminal: Ctrl+Shift+V, macOS: ⌘V) ngay trên màn hình là chữ trong bộ nhớ tạm máy bạn dán sang máy kia, kể cả tiếng Việt; máy kia sao chép gì thì tự về bộ nhớ tạm máy bạn (trình duyệt cho phép). Bộ nhớ tạm đi thẳng qua gateway (`xclip`, UTF-8), không qua VNC: x11vnc 0.9.16 trả TARGETS sai kiểu nên terminal không dán được, chỉ nhận chữ sau khi nối 8 giây, và RFB chỉ có Latin-1. Kéo thả file (cả ảnh) vào màn hình, hoặc Ctrl+V khi bộ nhớ tạm có ảnh (chụp màn hình): lưu vào `~/Downloads` của máy đó. Máy kia chép ảnh thì ảnh về bộ nhớ tạm máy bạn (Chrome), chép file trong Nautilus thì hiện nút 📥 tải về. Chrome trên Linux không cho trang lấy file chép trong Nautilus của máy bạn: dùng kéo thả. Điện thoại: chạm là bấm chuột, ⌨ hiện bàn phím, 📋 gõ/dán chữ rồi bấm Dán hoặc Dán vào terminal. Ai có mật khẩu web là điều khiển được máy: đặt mật khẩu mạnh. Trình xem là noVNC (`desk.html`, cài theo `package-lock.json` lần đầu mở, cần Node.js 18+ như Zalo).

Mặc định chỉ mở được trên chính máy đó. Muốn mở từ điện thoại/máy khác cùng mạng: đặt `WEB_HOST=0.0.0.0`. Web chạy HTTP thường, mật khẩu đi không mã hóa, nên chỉ làm vậy trong mạng tin cậy.

### Mở qua Internet (cổng agent.3ftool.com)
Trong Thiết lập → Giao diện web điền `WEB_USER` (tên đăng nhập, cũng là tên của máy trên cổng: chữ thường không dấu, số, dấu -), `PORTAL=agent.3ftool.com`, `PORTAL_CODE` (mã đăng ký, hỏi chủ cổng), và `WEB_PASSWORD` từ 10 ký tự trở lên. Lưu xong, trang quản trị mở được ở `https://agent.3ftool.com/TÊN/`; trang `https://agent.3ftool.com` cho nhập tên và mật khẩu. Nhiều máy dùng chung cổng, mở cùng lúc trên một trình duyệt không lẫn nhau.
- Máy tự nối ra cổng bằng đường hầm SSH (khóa riêng tự sinh trong `state/`, chỉ được mở đúng một cổng trên server, không vào được shell). Không cần mở cổng modem, IP đổi không sao; mất mạng hay máy ngủ dậy thì tự nối lại sau vài giây. Tổng quan có dòng **Qua Internet** báo đang mở hay lý do chưa nối.
- Server không giữ mật khẩu: mật khẩu do chính máy kiểm. Sai 20 lần trong 15 phút thì IP đó bị khóa 15 phút.
- Nhắn `/web` cho bot: link qua cổng, có sẵn đăng nhập.
- Mã đăng ký chỉ dùng cho máy của bạn hoặc người bạn tin: mọi hệ thống chung một tên miền, nên trang của một hệ thống mở trong trình duyệt đang đăng nhập hệ thống khác có thể gọi lệnh sang hệ thống đó. Cổng không cho đăng ký đè tên đã có của máy khác.
- 🖥 Màn hình qua cổng cần WebSocket: nginx có `location ~ ^/[a-z0-9-]+/api/desk$` (`proxy_http_version 1.1`, `Upgrade`, `Connection "upgrade"`, `X-Real-IP`, timeout 1 ngày), `portal.py` nối thẳng hai chiều khi có `Upgrade: websocket`.
- Chủ cổng xem/xóa tên: `sudo -u agentweb python3 /var/www/agents/portal.py list|remove TÊN` (trên server). Đổi `WEB_USER` thì máy tự tạo khóa mới và đăng ký tên mới; tên cũ xóa bằng lệnh trên.

## Zalo (tùy chọn)
Dùng Zalo cá nhân như bot Telegram, không cần API bên thứ ba. Cần Node.js 18+. Web → Hệ thống → Zalo → **Đăng nhập bằng QR** (lần đầu tự cài thư viện zca-js đúng phiên bản trong `package-lock.json`), quét bằng app Zalo.
- Ra lệnh qua Zalo: thẻ Zalo hiện mã ghép 6 số; từ Zalo của bạn nhắn mã đó tới tài khoản đã đăng nhập (đăng nhập chính Zalo của bạn thì nhắn vào «Cloud của tôi»). Từ đó nhắn ở cuộc chat này là nhắn trợ lý (kèm ảnh/file, trả lời trích tin); trả lời của trợ lý và file `team file` cũng tới đây (mở đầu bằng 🤖). Đề xuất chờ xác nhận: nhắn «ok» / «hủy».
- Agent: `team zalo threads [tên]`, `team zalo read [nhóm/người] -n 50 [--since 2026-12-24]`, `team zalo send ID "nội dung" [--file F]`. Mặc định mọi agent dùng được (trợ lý chỉ đọc); Thiết lập → `ZALO_AGENT` để giao riêng cho 1 agent.
- Máy/IP lạ: quét mã 1 xong Zalo bắt quét thêm mã thứ 2 trong vài giây; mã mới hiện ngay trên thẻ Zalo.
- Tin cũ: Zalo không giữ tin chat 1-1 trên máy chủ. Đăng nhập xong hệ thống tự xin điện thoại chuyển tin 30 ngày qua: bấm **đồng ý** trên app Zalo (như đồng bộ tin nhắn của Zalo Web). Làm lại: nút **Đồng bộ tin cũ** hoặc `team zalo sync --days 90`.
- Tin lưu ở `state/zalo/msgs.jsonl` (chỉ máy này). Đăng xuất trên web gỡ luôn phiên khỏi danh sách thiết bị của Zalo. Phiên đăng nhập ở `state/zalo/creds.json`: ai có file này là vào được Zalo, giữ kín như mật khẩu.
- Rủi ro: zca-js là thư viện không chính thức, Zalo có thể khóa tài khoản dùng công cụ tự động; mỗi tài khoản chỉ một phiên kiểu Zalo Web, mở Zalo Web hay công cụ khác (vd API 3ftool) cùng tài khoản thì phiên này bị ngắt và chờ bạn bấm **Kết nối lại** (không tự giành lại).

## Chuyển sang máy khác, sao lưu
1. Máy cũ: `./team export` (hoặc trang quản trị → Thiết lập → ⬇ Xuất dữ liệu). Ra 1 file `agent-team-NGÀY-GIỜ.tgz` gồm mọi agent, sổ tay, nhật ký việc, sổ việc của trợ lý, lịch sử chat, file, kho chung, `.env`, và bộ nhớ phiên đang dùng của từng agent (agent nhớ việc đang dở). File có token bot, mật khẩu: giữ kín, đừng gửi qua chat.
2. Máy mới: cài tool như trên, cài và đăng nhập `claude`/`codex`, bấm Thoát nếu hệ thống đã tự bật, rồi `./team import agent-team-....tgz`. Đường dẫn thư mục tool cũ trong dữ liệu tự đổi sang chỗ mới; dữ liệu đang có trên máy mới được xuất dự phòng trước khi thay.
3. Tắt hệ thống ở máy cũ (một bot Telegram không chạy được ở 2 máy), rồi `./team start` ở máy mới. Drive ở máy mới nằm chỗ khác thì sửa `DRIVE` trong Thiết lập. Dùng cổng Internet: máy mới tự đăng ký lại cùng tên, link cũ trỏ sang máy mới.

## Cấu trúc
| Đường dẫn | Nội dung |
|---|---|
| `team` | toàn bộ hệ thống (gateway, lệnh, runner, máy chủ web) |
| `web.html` | giao diện web quản lý |
| `assistant/CLAUDE.md` | quy tắc của trợ lý; `catalog.md` danh mục agent mẫu; `NGHIEM-NGAT.md` quy trình chế độ nghiêm ngặt (bật mới đọc); `NOTES.md` sổ tay trợ lý tự ghi |
| `agents/TÊN/` | agent: `out/` sản phẩm, `NOTES.md` sổ tay, `NHATKY.md` nhật ký việc |
| `kb/` | kho chung: tài liệu tra cứu, mẫu (`templates/`), script dùng lại |
| `uploads/` | file người dùng gửi qua chat; `sent/` bản chép để xem trên web file agent gửi (tự xóa sau 30 ngày) |
| `state/`, `logs/` | trạng thái và nhật ký (không sửa tay) |

**Trợ lý chủ động:** như một thư ký riêng, trợ lý tự:
- ☀️ **Điểm tin sáng** (`BRIEF_AT`, mặc định 7:30): việc đến hạn, việc treo, việc chờ bạn quyết, tin tức liên quan trực tiếp đến bạn (theo "Mối quan tâm" nó tự học trong `assistant/NOTES.md`), kèm đề xuất có nút ✅ duyệt từng cái. Nhắn `/tin` để điểm tin ngay.
- 🌙 **Tổng kết** (`RECAP_AT`, mặc định 21:00; Chủ nhật tổng kết tuần kèm chi phí và đề xuất cải tiến).
- ⏰ **Nhắc việc đúng hẹn** theo sổ việc `assistant/VIEC.md` (trợ lý tự ghi; xem trên web, thẻ 📋 Việc). Giờ im lặng `QUIET` (mặc định 22-8) thì hoãn nhắc.
- Tự tra cứu, kiểm tra; việc ghi/sửa/xóa dữ liệu thật thì chỉ đề xuất, chờ bạn bấm.

**Tự cập nhật:** mỗi giờ gateway kiểm tra git. Có bản mới thì cập nhật (chỉ fast-forward), chạy `test_team.py`, hỏng thì giữ bản cũ, rồi báo trong chat. Gateway tự nạp code mới, không cần khởi động lại. Tắt: `UPDATE_HOURS=0` trong `.env`. Đừng sửa file lõi tại máy, sửa riêng sẽ chặn bản cập nhật.

**Tự cải tiến:** trợ lý ghi kinh nghiệm vào `assistant/NOTES.md`, sổ tay từng agent và `kb/` (các file này không nằm trong git). Cải tiến lõi thì trợ lý đề xuất để bạn đưa lên git.

Kiểm tra: `python3 test_team.py`.
