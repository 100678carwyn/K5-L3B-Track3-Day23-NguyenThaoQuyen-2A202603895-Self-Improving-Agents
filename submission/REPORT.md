# Báo cáo quyết định

## Điều kiện đo

| Mục | Ghi nhận |
|---|---|
| Mode và model thực dùng | Mode mock, model ghi trong trace là qwen/qwen3-coder-30b-a3b-instruct (mock, 0 USD, 0 lượt gọi mạng). |
| Lý do chọn ngưỡng trước val | Val chỉ có 40 cặp, nên tôi chọn min_net_gain = 4 (b − c ≥ 4, tức ≥ +10 pp): ít hơn thì chênh lệch nằm trong nhiễu của một vài bài. max_broken = 2 để tăng ròng không che việc làm hỏng nhiều bài đang đạt. max_protected_broken = 0 và max_critical = 0 vì bài quan trọng và lỗi chạy nghiêm trọng không được đánh đổi. max_token_increase_pct = 20 để cải thiện không đến từ việc nhồi thêm context. require_significance = false vì với 40 cặp McNemar có ít sức mạnh, nên p và CI chỉ được báo, không làm điều kiện cứng (alpha = 0,10). Các giá trị này tôi chốt và khóa trước khi có ứng viên. |
| Có dùng ứng viên mẫu hoặc sửa tay không | Không. Tôi tự viết proposer và `submission/idea.json` từ trace dev, `used_example: false`, `edited_by_human: false`. |

## Bảng từ bằng chứng

Chạy `python run.py report-tables` để sinh bảng sau. Không sửa tay.

<!-- tables:auto -->
| Chỉ số | Kết quả |
|---|---|
| Ứng viên | v1 |
| Tệp thay đổi | system_prompt.md |
| SHA-256 cấu hình v0 | 964ede15b100d6215f1234a16d2165c93deacaf6119de153417ed8f2e63e973c |
| SHA-256 cấu hình ứng viên | cae285837935f61499d284320c0d5b66b4b3a8a26e3e07285dc5873bb66cd321 |
| Cụm dev | chunk:edge_empty (3), dedupe:edge_order (3), moving_average:edge_window (3) |
| Dự đoán Δpass | 10 pp |
| Dự đoán Δtoken | 6 % |
| Cùng đạt / cải thiện b / hồi quy c / cùng trượt | 18 / 8 / 2 / 12 |
| Hồi quy protected | 0 |
| Δpass | 15,00 pp |
| McNemar exact p | 0,1094 |
| Khoảng tin cậy 90 % | 2,50 đến 27,50 pp |
| Δtoken | 14,37 % |
| Quyết định | ACCEPT |
| Rollback | v0, smoke 3/3 |
<!-- /tables:auto -->

## Lập luận

| Mục | Phân tích |
|---|---|
| Mỗi câu thêm vào dựa trên bằng chứng dev nào (task_id, bạn thấy gì) | Cả ba bài dev-dedupe-0ca8583033, dev-dedupe-8b4a15e2ea, dev-dedupe-d3da4beb4a đều dùng `sorted(set(items))`. Câu 1 (giữ lần xuất hiện đầu theo thứ tự gặp, không sort) dựa trên dòng issue "Keep the first occurrence of each item in encounter order". Câu 2 (item có thể là list nên so sánh bằng equality, không dựa vào set/hash) dựa trên "Accept lists as items", vì list không hash được. Câu 3 (reverse áp lên kết quả cuối, bỏ sentinel) dựa trên "support reversing the output" và "Drop the configured sentinel". |
| Quyết định là gì, mỗi lý do ứng với ngưỡng nào | ACCEPT (mã thoát 0). b − c = 6 ≥ min_net_gain 4; c = 2 ≤ max_broken 2 (đúng bằng ngưỡng, được chấp nhận); c_protected = 0 ≤ 0; critical = 0 ≤ 0; Δtoken = +14,37 % ≤ 20 %; significance tắt nên p = 0,1094 chỉ được báo. Smoke 3/3 trước khi release. |
| Δpass và Δtoken: dự đoán so với đo thật | Δpass dự đoán +10 pp, đo được +15 pp (v0 20/40, v1 26/40): tốt hơn dự đoán 5 pp vì 5 bài dedupe đều được sửa, trong khi tôi dự đoán thấp hơn. Δtoken dự đoán +6 %, đo được +14,37 % (466,55 lên 533,58 token mỗi tác vụ): tôi đã đánh giá thấp chi phí vì lesson nằm trong prompt của mọi tác vụ, không riêng dedupe. |
| Bài nào đổi đạt/trượt, thuộc nhóm lỗi nào. Nêu ít nhất một bài bị làm hỏng (c), nếu không có ghi c = 0 | Cải thiện (b = 8): dedupe ×5 (val-dedupe-3c9820757d, -461eceb584 là bài protected, -74750e9483, -830cba7bf4, -fb3e7980ec), paginate ×1 (val-paginate-2f5a39369a), parse_ts ×1 (val-parse-ts-8ddd7cdd5c), round_money ×1 (val-round-money-a9c0827bec). Bị làm hỏng (c = 2): val-merge-config-70676c0963 (merge_config, tag edge_none) và val-paginate-cc75e65985 (paginate, tag edge_bounds), cả hai không protected. Hai bài này nằm ngoài nhóm dedupe nên lesson thêm vào prompt chung có thể đã làm lệch cách model sửa ở các nhóm khác. |
| Val còn hạn chế gì (ít mẫu, thiên lệch khi chọn ứng viên) | Chỉ 40 cặp, trong đó dedupe 5 bài, nên một bài đổi là 2,5 pp. p = 0,1094 và CI 90 % [2,5; 27,5] pp cho thấy khoảng bất định rộng. Tôi chỉ thử một ứng viên và không chọn theo điểm val, nên không có thiên lệch do chọn lọc, nhưng quyết định ACCEPT vẫn dựa trên một lượt mock duy nhất trên dữ liệu tự sinh. |
| Held-out so với val, chưa có thì ghi CHƯA ĐO | Held-out do giảng viên đo sau freeze trên v0 và ứng viên đã khóa (`results/FREEZE.json`). Số liệu của tôi là val: 20/40 lên 26/40. |
| Bước tiếp theo và cách kiểm chứng | Thu hẹp lesson cho đúng nhóm dedupe hoặc chuyển thành skill riêng để giảm token và tránh hai hồi quy merge_config và paginate. Kiểm chứng bằng cặp val mới (val_b, 20 bài) cho v0 và ứng viên đã sửa, với ngưỡng khóa trước, rồi so lại c và Δtoken. |
