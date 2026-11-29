# Thống kê ghép cặp

## Bảng ghép cặp

Mỗi hàng trace ghép theo `task_id` trên cùng val và điều kiện đo. Điều này giữ độ khó tác vụ cố định giữa v0 và v1.

| v0 / v1 | v1 đạt | v1 trượt |
|---|---:|---:|
| v0 đạt | n11 | c |
| v0 trượt | b | n00 |

Tổng `n = n11 + b + c + n00`. Hiệu tỷ lệ đạt là `100 × (b − c) / n` điểm phần trăm. `c_protected` đếm tác vụ protected trong ô c. Hãy nêu cả mức tăng ròng và số hồi quy khi đọc bảng.

## McNemar exact

Deck T3 Day 23 không trình bày McNemar; mục này là tài liệu đủ để cài đặt. Slide 28 minh họa bằng khoảng tin cậy 95 %, lab cố định mức 90 %. Ngưỡng trên slide 29 là ví dụ, ngưỡng của lab nằm trong `PREREG.json`.

Dưới giả thuyết hai phiên bản có cùng xác suất thắng trên các cặp bất đồng, số ca một chiều có phân phối nhị thức với `m = b + c` và xác suất 0,5.

```text
p = min(1, 2 × sum(comb(m, i) / 2^m, i = 0 ... min(b, c)))
```

Nếu `m = 0`, p = 1. Ví dụ trong deck, n = 60, n11 = 34, n00 = 12, b = 10 và c = 4. v0 đạt 38/60, v1 đạt 44/60, tăng 10 pp. p ≈ 0,1796, vì vậy cấu hình bật significance với alpha 0,10 sẽ REJECT dù mức tăng dương. Một fixture khác có b = 12, c = 3 cho p ≈ 0,0352.

## Bootstrap ghép cặp

Hàm được cấp sẵn trong `harness/stats.py` để mọi bài dùng cùng cách lấy mẫu. Mỗi cặp có chênh lệch đạt v1 − v0 thuộc −1, 0, +1. Sắp theo `task_id` để seed tái tạo cùng dãy mẫu. Với mỗi lần lặp, lấy n cặp có hoàn lại từ n cặp quan sát và tính Δpass bằng pp. Dùng 2.000 lượt, seed 0, nội suy phân vị 5 % và 95 % cho khoảng 90 %. Nếu tất cả cặp giữ nguyên kết quả, khoảng là [0, 0] pp.

CI mô tả mức bất định của chênh lệch. Khi chọn ứng viên dựa trên điểm val của nhiều lần thử, cần một tập riêng để kiểm lại mức tăng. [Chương 3, slide 25-29][slide-25] · [Thiên lệch chọn ứng viên, slide 30][slide-30]

## Token và quyết định

Tính token/tác vụ từ tổng input và output cho từng nhánh. Tính Δtoken bằng `100 × (token_v1 − token_v0) / token_v0`. Nếu replay cả hai nhánh có 0 token, báo 0 % tăng. Baseline bằng 0 còn ứng viên dương gây ERROR do thiếu mẫu số so sánh. Gate báo mọi ngưỡng vi phạm và chỉ dùng alpha khi PREREG bật significance. [Thực hành, slide 96][slide-96]

[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-30]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#30
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
