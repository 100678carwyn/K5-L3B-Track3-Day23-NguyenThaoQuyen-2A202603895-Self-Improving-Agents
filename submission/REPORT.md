# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | _(điền)_ |
| Lý do chọn ngưỡng trước val | Val chỉ có 40 cặp, nên tôi chọn min_net_gain = 4 (b − c ≥ 4, tức ≥ +10 pp): ít hơn thì chênh lệch nằm trong nhiễu của một vài bài. max_broken = 2 để tăng ròng không che việc làm hỏng nhiều bài đang đạt. max_protected_broken = 0 và max_critical = 0 vì bài quan trọng và lỗi chạy nghiêm trọng không được đánh đổi. max_token_increase_pct = 20 để cải thiện không đến từ việc nhồi thêm context. require_significance = false vì với 40 cặp McNemar có ít sức mạnh, nên p và CI chỉ được báo, không làm điều kiện cứng (alpha = 0,10). Các giá trị này tôi chốt và khóa trước khi có ứng viên. |
| Có dùng ứng viên mẫu hoặc sửa tay không | _(điền)_ |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Cấu hình khóa, ứng viên và cụm dev | _(điền)_ |
| Dự đoán, bảng ghép cặp và thống kê | _(điền)_ |
| Token, quyết định và rollback | _(điền)_ |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | _(điền)_ |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | _(điền)_ |
| Δpass và Δtoken: dự đoán so với đo thật | _(điền)_ |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | _(điền)_ |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | _(điền)_ |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | _(điền)_ |
| Bước tiếp theo và cách kiểm chứng | _(điền)_ |
