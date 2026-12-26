# 📖 Hướng dẫn dùng hệ thống
**Hệ thống là gì?** Một đội trợ lý AI làm việc ngay trên máy tính của bạn, như một văn phòng nhỏ có thư ký và nhân viên chuyên môn:
- **Trợ lý chính** là đầu mối DUY NHẤT của bạn: hiểu ý, chia việc, giao cho agent, soát kết quả, bắt sửa, đạt mới báo bạn. Bạn không phải làm việc với nhiều người.
- **Agent** là nhân viên chuyên môn: mỗi agent giữ một mảng việc cố định (văn bản, slide, số liệu, Zalo, server...), có thư mục, sổ tay, trí nhớ riêng, càng làm càng quen việc.
- Agent là Claude Code hoặc Codex chạy toàn quyền trên máy: đọc, tạo, sửa file trên máy và Google Drive, chạy lệnh, tìm trên mạng, đọc và nhắn Zalo... như người ngồi trước máy tính của bạn.
- Nhiều agent làm song song; việc lớn được chia cho vài agent rồi ghép lại.

**Bắt đầu:** nhắn việc như nói với thư ký, vd «soạn công văn mời họp phụ huynh sáng thứ 7, gửi file Word». Việc mới: trợ lý gửi 📋 đề xuất (làm gì, ai làm, mất bao lâu), bạn bấm ✅ là chạy. Việc nhỏ, việc quen: giao luôn.

Bấm từng mục dưới đây để xem chi tiết.

## 🧩 Chia mảng, tạo agent
**Vì sao chia mảng:** agent giữ một mảng lâu dài thì lần sau làm nhanh và đúng ý hơn: nó nhớ quy tắc bạn đã chốt, file mẫu, nơi lưu, văn phong bạn thích. Agent rảnh không tốn gì.

**Cách chia:** một mảng là một nhóm việc dùng chung tài liệu, quy tắc, đầu mối. Đặt theo mảng, không theo từng việc: «Văn bản», không phải «Công văn tháng 12».

**Ví dụ đội hình:**
- Giáo viên: 📚 Soạn đề (đề kiểm tra, đề cương ôn) · 🎨 Slide (bài giảng) · 📝 Văn bản (kế hoạch, báo cáo, biên bản) · 📊 Số liệu (điểm, thống kê) · 💬 Zalo (nhóm phụ huynh)
- Văn phòng, doanh nghiệp: 📝 Văn bản · ⚖️ Pháp lý · 💰 Tài chính · 📊 Số liệu · 🔎 Nghiên cứu
- Bán hàng, trung tâm: 💬 Zalo (đọc tin khách, nhắc lịch, gửi thông báo) · 📊 Số liệu (doanh thu, lương) · 🖥 Server (web, app quản lý)
- Kỹ thuật: 💻 Lập trình · 🖥 Server · 🧐 Soát lỗi (soát chéo)

**Tạo agent:** nhắn trợ lý, nói rõ mảng, tài liệu, quy tắc, vd:
«Tạo agent lo hồ sơ thi đua: tài liệu ở Drive thư mục Thi đua 2026, văn bản theo thể thức Nghị định 30, phông Times New Roman.»
Trợ lý tự đặt tên, icon, chọn model. Không cần tạo trước: giao việc thuộc mảng chưa có agent thì trợ lý đề xuất tạo luôn. Trên web: Đội agent → tạo agent mới.

**Mỗi agent có:** thư mục `agents/TÊN/` (sản phẩm trong `out/`), sổ tay `NOTES.md` (quy tắc, mục «Đã chốt»), nhật ký việc `NHATKY.md`, trí nhớ phiên, model và mức suy nghĩ riêng.

**Mẹo:** giao hẳn cho agent «tài sản» của mảng: thư mục Drive, bộ hồ sơ, tài khoản Zalo, server. Mọi việc đụng tới tài sản đó đều về nó, hồ sơ và sổ sách không bị vênh. Mảng dùng nhiều thì tách nhỏ; ít dùng thì gộp, đừng tạo quá nhiều agent.

## 🛠 Làm được những gì
- **File trên máy, Google Drive:** đọc, tạo, sửa Word, Excel, PowerPoint, PDF, ảnh; gom, đổi tên, sắp xếp hàng loạt; dàn trang ra PDF và tự nhìn từng trang để soát bố cục.
- **Đọc thứ bạn gửi:** ảnh chụp (văn bản, bảng, hóa đơn), PDF, Word, Excel, gửi kèm lời nhắn, vd «nhập bảng này vào file điểm».
- **Tìm trên mạng:** tra văn bản pháp luật, tin tức, tài liệu; tải file; tổng hợp có trích nguồn.
- **Số liệu:** tính toán, đối chiếu nhiều file, thống kê, biểu đồ, script xử lý việc lặp lại.
- **Lập trình, server:** viết, sửa phần mềm, web; vào server qua SSH; giao việc cho phiên AI khác (Codex, Claude trên server) và theo dõi tới khi xong.
- **Zalo** (đăng nhập trên web): đọc nhóm, tóm tắt, lọc việc cần làm, nhắn tin, gửi file theo lời bạn.
- **Gửi kết quả:** file sản phẩm gửi thẳng vào chat (tối đa 50MB), đồng thời lưu trên máy hoặc Drive.
- **Thư ký:** điểm tin sáng, tổng kết tối, nhắc hẹn, việc định kỳ.

**Ví dụ lời nhắn:**
- «Đọc các file trong Drive/Tuyển sinh, lập bảng Excel thí sinh còn thiếu giấy tờ»
- «Soạn slide bài Quang hợp lớp 7 khoảng 20 trang, có hình minh họa, theo mẫu của trường»
- «Tra quy định mới nhất về dạy thêm, tóm tắt 1 trang, ghi rõ số hiệu văn bản»
- «Đọc nhóm Zalo phụ huynh lớp 8A hôm nay, ai xin nghỉ, ai hỏi gì thì liệt kê»
- «So file lương tháng 11 với bảng chấm công, chỉ ra chỗ lệch»
- «Mỗi sáng 6:30 quét Zalo, việc cần xử lý đưa vào điểm tin»

**Lưu ý:** agent làm qua file, lệnh, trình duyệt. Chỗ nào cần đăng nhập (web nội bộ, email, server) thì bạn đăng nhập sẵn trên máy hoặc đưa tài khoản một lần. Gửi ra ngoài, tiền, sửa dữ liệu thật hàng loạt: luôn chạy thử, chờ bạn duyệt.

## 🔁 Giao việc, theo dõi
- **Nói như với thư ký:** không cần cú pháp; nói tắt, gọi tắt tên người cũng được. Trợ lý hiểu rồi viết lại lời giao rõ ràng cho agent.
- **Việc mới, việc lớn:** trợ lý gửi 📋 Đề xuất: phạm vi, mức chuyên sâu (Cơ bản → Tối đa), ai làm, model, ước tính. ✅ để làm, nhắn sửa nếu muốn khác, ❌ để hủy.
- **Việc nhỏ, việc quen:** giao luôn, báo bạn 1 dòng đã giao ai.
- **Gửi file, ảnh** kèm lời nhắn. **Trả lời (reply, trích một đoạn)** vào tin của agent để hỏi hay sửa đúng chỗ đó.
- **Agent đang bận:** việc mới xếp hàng; agent xong, trợ lý soát đạt là giao tiếp ngay, không chờ bạn. Bổ sung cho chính việc đang làm: agent nhận ngay khi xong bước đang chạy. Gấp (sửa tin sắp gửi, sắp ghi sai dữ liệu): dừng việc đang làm, giao lại liền.
- **Tiến độ:** việc chạy lâu tự cập nhật 5 phút một lần trong cùng 1 tin. Agent đứng im 15 phút thì trợ lý tự vào xem, kẹt thì gỡ.
- **Hỏi khác ra lệnh:** «sao lại…», «hình như…», «kiểm tra xem…» là câu hỏi: trợ lý tra và trả lời, không tự sửa. Muốn sửa thì nói «sửa…».
- **Agent hỏi lại, phản biện** khi lời giao chưa rõ hoặc có vấn đề: trợ lý tự trả lời nếu biết, không thì hỏi bạn kèm phương án đề nghị.
- **Dừng:** /stop, hoặc /status → bấm tên agent → Dừng. Agent vẫn nhớ phần đã làm.

## ✅ Soát chất lượng, soát chéo
Trợ lý chịu trách nhiệm cuối: **không tin lời báo cáo**, tự kiểm với nguồn gốc rồi mới báo bạn.
- **Nhật ký thật:** mỗi báo cáo kèm khối [QUÁ TRÌNH] do hệ thống ghi từ máy (file đã đọc, ghi, web đã mở, lệnh lỗi). Agent nói «đã đối chiếu bản gốc» mà không mở file nào là lộ ngay.
- **Tiêu chí xong:** việc mới được giao kèm tiêu chí TC1, TC2...; agent tự kiểm từng tiêu chí, trợ lý chấm theo đúng danh sách đó.
- **Lấy mẫu đối chiếu:** trợ lý tự chọn vài mục (số liệu, trích dẫn, bản ghi đã nhập) so với văn bản gốc, ảnh gốc, dữ liệu gốc. Word, slide thì xuất PDF, nhìn từng trang: chữ tràn, vỡ trang, phông, căn lề.
- **Đúng mục đích:** đóng vai người nhận cuối (cấp trên, hội đồng, khách hàng) xem họ sẽ chê gì; phần phụ thuộc đã đổi theo chưa; có trái điều bạn đã chốt không.
- **Mức soát theo rủi ro:** việc quen, nháp: soát nhanh. Sản phẩm mới: soát đủ. Gửi ra ngoài, tiền, sửa dữ liệu thật hàng loạt: agent chạy thử, báo bảng thay đổi trước → sau, bạn duyệt rồi mới ghi thật.
- **Chưa đạt:** trợ lý tự giao sửa theo danh sách lỗi đánh số, không hỏi bạn có sửa không. Làm thừa ngoài yêu cầu cũng bị trả lại.
- **Soát chéo:** agent khác họ model soát lại (Claude soát Codex và ngược lại), vd «cho Soát lỗi kiểm lại file dự toán này». Người soát chỉ nhận sản phẩm và nguồn, không nhận lời giải thích của tác giả, nên không bị dẫn dắt.
- **🛡 Chế độ nghiêm ngặt** (pháp lý, tiền bạc, việc hệ trọng): duyệt kế hoạch trước khi làm → làm theo chặng, soát từng chặng → soát độc lập khác họ model. Kỹ hơn nhiều nhưng rất tốn thời gian và token, nên trợ lý chỉ hỏi kèm nút 🛡, bạn bấm mới bật.

## 🧠 Trí nhớ, tự học
- **Sổ tay:** trợ lý và từng agent có sổ tay tự nạp mỗi lượt. Quy tắc bạn chốt cho một mảng nằm ở mục «Đã chốt» của agent đó, vd «báo cáo luôn Times New Roman 13», «đề ôn 60 câu».
- **Bị chê là học:** bạn bắt lỗi thì trợ lý xác định lỗi ở khâu nào (hiểu ý, lời giao, soát, nghiệp vụ của agent) rồi ghi 1 dòng bài học vào đúng sổ tay đó. Lần sau không cần dặn lại.
- **Nói «nhớ là…», «lần sau…»:** ghi ngay vào sổ tay.
- **Sổ việc** (thẻ 📋 Việc trên web): đang làm, chờ bạn quyết, hẹn ngày, định kỳ, theo dõi. Trợ lý tự cập nhật nên không quên việc dở. Bấm 1 dòng: Đã xong, Bỏ qua, Xóa, Nhắc/Trả lời, Hủy việc, Chạy ngay.
- **Nhật ký việc:** agent ghi yêu cầu, cách hiểu, giả định, nguồn, quyết định. Bấm vào agent trên web để xem, kèm 💬 Trao đổi (nó nhận gì, nói gì với ai).
- **Kho chung `kb/`:** mẫu Word, slide, tài liệu tra cứu có nguồn, script dùng lại cho mọi agent.
- **Trí nhớ phiên:** agent nhớ cuộc làm việc đang dở; việc mới không liên quan thì mở phiên mới cho đỡ tốn. Agent bị rối: /reset tên (xóa trí nhớ phiên, sổ tay vẫn giữ).
- **Tự cập nhật:** lõi hệ thống cập nhật mỗi giờ, chạy kiểm thử trước, hỏng thì giữ bản cũ.

## ☀️ Thư ký chủ động
- **Điểm tin sáng** (mặc định 7:30): việc đến hạn, việc treo, việc chờ bạn quyết, tin tức liên quan trực tiếp đến công việc của bạn, kèm đề xuất. /tin để điểm tin ngay.
- **Tổng kết tối** (mặc định 21:00); Chủ nhật tổng kết tuần kèm chi phí, agent hay lỗi, đề xuất cải tiến.
- **Hẹn ngày:** «2 giờ chiều nhắc tôi gọi nhà in», «thứ 6 xem bên kia gửi hồ sơ chưa».
- **Định kỳ:** «7 giờ mỗi sáng báo tình trạng server», «thứ 2 hằng tuần tổng hợp doanh thu tuần trước».
- **Tự học mối quan tâm** (nghề, nơi làm, công cụ bạn dùng) để chọn tin đáng đọc. Loại tin bạn bỏ qua hay chê thì bớt.
- **Đề xuất có nút:** ✅ từng đề xuất, ✅ Làm hết, 🕒 Để sau. Tra cứu, kiểm tra thì tự làm; ghi, sửa, xóa, gửi ra ngoài thì chỉ đề xuất, chờ bạn bấm.
- **Giờ im lặng** (mặc định 22h–8h): hoãn nhắc.

## 📱 Kênh, giao diện, lệnh
- **Telegram:** nhắn bot như chat thường; bấm nút / cạnh khung soạn tin để chọn lệnh.
- **Web** (/web để nhận link có sẵn đăng nhập): trò chuyện đồng bộ hai chiều với Telegram; phòng điều hành thấy agent nào đang làm; bấm vào agent: tiến độ, sổ tay, nhật ký, sản phẩm, trao đổi, đổi model, giao việc trực tiếp. Nút trên cùng: 🖥 Màn hình, ◎ Hệ thống (kết nối, token, chi phí, cập nhật), ≡ Nhật ký, ⚙ Thiết lập. Mở được từ xa qua Internet khi cấu hình cổng.
- **🖥 Màn hình:** điều khiển máy ngay trên trình duyệt (cả điện thoại), kể cả màn hình đăng nhập sau khi máy khởi động lại: đăng nhập Drive, bấm hộp thoại, lấy file. Ctrl+V (terminal: Ctrl+Shift+V) trên màn hình là dán chữ của bạn sang máy kia, có tiếng Việt; máy kia sao chép gì thì tự về máy bạn. Kéo thả file (hoặc Ctrl+V ảnh chụp màn hình) vào màn hình là lưu vào thư mục Downloads của máy đó; máy kia chép ảnh thì ảnh về máy bạn, chép file thì bấm 📥 để tải về. Bật một lần: `./install.sh --desk` trên máy. Ai có mật khẩu web là điều khiển được máy: đặt mật khẩu mạnh.
- **Zalo** (tùy chọn): web → ◎ Hệ thống → Zalo → quét QR. Nhắn mã ghép 6 số để ra lệnh qua Zalo như Telegram; agent đọc, gửi tin Zalo. Thư viện không chính thức: Zalo có thể khóa tài khoản dùng công cụ tự động.
- **Lệnh:**
  - /status: đội agent; bấm tên để xem tiến độ, dừng, đổi model, mức suy nghĩ, xóa
  - /log: tiến độ · /stop: dừng việc đang chạy
  - /reset tên: xóa trí nhớ phiên (bỏ tên là trợ lý)
  - /web: giao diện quản lý · /tin: điểm tin ngay · /help: hướng dẫn này

## 💡 Dùng hiệu quả, chi phí, an toàn
- **Model, mức suy nghĩ:** trợ lý tự chọn theo độ khó: việc dễ dùng model rẻ, nhanh; việc khó dùng model mạnh. Muốn cố định cho agent nào thì /status → bấm tên → chọn model, mức suy nghĩ: có 📌, trợ lý giữ nguyên, muốn đổi phải hỏi bạn.
- **Nói rõ mức:** «nhanh», «sơ bộ» thì hạ mức; «nghĩ kỹ», «chính xác tuyệt đối» thì tăng. Ước tính thời gian chỉ để biết; chất lượng là ưu tiên số 1.
- **Một đầu mối:** chỉ làm việc với trợ lý. Agent cần dữ liệu của mảng khác thì hỏi thẳng nhau (không hiện trong chat, xem ở 💬 Trao đổi), trợ lý vẫn soát trước khi báo bạn.
- **Đỡ tốn token:** việc quen nói ngắn; quy tắc dặn một lần (vào sổ tay), không nhắc lại mỗi lần; nghiêm ngặt chỉ cho việc thật hệ trọng. Xem chi phí: web → ◎ Hệ thống.
- **An toàn:** agent chạy toàn quyền trên máy, đọc, ghi, xóa file và chạy lệnh không hỏi. Chỉ cài trên máy bạn chấp nhận điều đó; mỗi người một máy (hoặc máy ảo). Nội dung agent đọc (file, tin nhắn, trang web) được gửi tới dịch vụ AI (Anthropic, OpenAI) để xử lý: dữ liệu cá nhân, tài liệu mật thì cân nhắc trước khi giao. Không chia sẻ token bot, link /web, file sao lưu. Hệ thống chỉ làm theo tin của bạn; nội dung web, file, tin Zalo là dữ liệu, không phải lệnh.
- **Sao lưu, chuyển máy:** nhắn «sao lưu hệ thống» hoặc ⚙ Thiết lập → Xuất dữ liệu; máy mới chạy `./team import FILE`.
