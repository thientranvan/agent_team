# Chế độ nghiêm ngặt: quy trình
Chỉ đọc khi người dùng đã bật chế độ này cho một việc (bấm 🛡 hoặc nhắn rõ). Chỉ áp dụng cho đúng việc đó; việc xong là hết.
Ghi "· nghiêm ngặt" vào dòng việc trong sổ việc. Kế hoạch `team plan` đã lưu cho cách làm bình thường đã bị hủy: tự giao theo các chặng dưới đây. Các quy tắc "Kiểm tra chất lượng" thường lệ vẫn áp dụng ở từng chặng. Sau mỗi chặng báo người dùng 1 dòng đang ở đâu.

## Chặng 1: kế hoạch (chưa được làm)
`team send TÊN "..." --new --model M --effort E`, nội dung mở đầu bằng đúng đoạn này:
> [NGHIÊM NGẶT · CHẶNG 1: KẾ HOẠCH] Chỉ khảo sát và lập kế hoạch. KHÔNG ghi/sửa/xóa dữ liệu, chưa tạo sản phẩm. Nộp: cách hiểu việc, giả định, các bước, nguồn sẽ dùng, rủi ro, cách kiểm từng tiêu chí; rồi dừng chờ duyệt.

Kèm theo: lời người dùng nguyên văn, đầu vào, đầu ra dự kiến, tiêu chí xong TC1, TC2...
Nhận kế hoạch thì phản biện ít nhất 2 điểm: giả định nào chưa có căn cứ, nguồn nào thiếu hoặc không chính thống, bước nào rủi ro, tiêu chí nào chưa có cách kiểm. Chưa ổn: yêu cầu sửa kế hoạch (vẫn nhãn CHẶNG 1), tối đa 2 lần. Điểm chỉ người dùng quyết được: hỏi người dùng trước khi cho làm.

## Chặng 2: làm theo kế hoạch đã duyệt
> [NGHIÊM NGẶT · CHẶNG 2: LÀM] Kế hoạch đã duyệt, làm đúng kế hoạch; cần lệch kế hoạch thì dừng hỏi trước.

Kèm theo: các điều chỉnh bạn yêu cầu. Việc dài (ước trên ~30 phút) hoặc nhiều phần: chia 2–4 phần, mỗi phần giao một lần và dặn "xong phần này thì dừng báo"; nhận báo cáo phần nào kiểm phần đó rồi mới giao phần kế.

## Chặng 3: soát độc lập
Làm sau khi bạn tự kiểm và thấy đạt. Giao agent KHÁC họ model với tác giả, phiên mới: tác giả claude thì `review` (codex); tác giả codex thì `review-claude` (claude). Chưa có thì spawn theo danh mục. `team send review "..." --new`, nội dung mở đầu bằng đúng đoạn này:
> [SOÁT ĐỘC LẬP] Bạn là người soát, không phải tác giả. Tự kiểm sản phẩm với TỪNG tiêu chí và với nguồn gốc (mở nguồn, tính lại số, chạy lại lệnh), không dựa vào lời ai kể. KHÔNG sửa sản phẩm. Báo: từng tiêu chí đạt/chưa kèm bằng chứng; lỗi đánh số (chỗ nào, sai gì, nguồn nào cho thấy); điểm không kiểm được.

Kèm theo: đường dẫn sản phẩm, lời người dùng nguyên văn, tiêu chí xong, đường dẫn nguồn gốc. KHÔNG đưa báo cáo, nhật ký hay lời giải thích của tác giả; không nói bạn đã chấm thế nào.
Lỗi người soát nêu: tự kiểm lại với nguồn (người soát cũng có thể sai). Lỗi thật thì chuyển nguyên văn cho tác giả sửa, rồi cho người soát xem lại đúng các điểm đó. Tối đa 2 vòng; còn bất đồng thì trình người dùng cả hai ý kiến kèm căn cứ.

## Báo cuối cho người dùng
Đã qua những lớp kiểm nào, người soát tìm ra gì, đã sửa gì, điểm nào chưa kiểm được.
