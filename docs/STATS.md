# Thống kê ghép cặp

## Bảng ghép cặp

Ghép kết quả v0 và v1 theo `task_id`, trên cùng tập val và cùng điều kiện đo. Như vậy độ khó của bài không làm lệch so sánh.

| v0 / v1 | v1 đạt | v1 trượt |
|---|---:|---:|
| v0 đạt | n11 | c |
| v0 trượt | b | n00 |

- `n = n11 + b + c + n00`
- Δpass = `100 × (b − c) / n` điểm phần trăm (pp)
- `c_protected`: số bài protected trong ô c

Khi đọc bảng, nêu cả **mức tăng ròng** lẫn **số bài bị làm hỏng** (c).

## McNemar exact

Mục này đủ để bạn cài đặt. Lab dùng khoảng tin cậy 90 %, ngưỡng nằm trong `PREREG.json`.

**Ý tưởng:** chỉ xét những bài hai bản cho kết quả khác nhau (`m = b + c`). Nếu hai bản ngang sức, mỗi bài như vậy nghiêng về bên nào với xác suất 0,5, tức là theo phân phối nhị thức.

```text
p = min(1, 2 × sum(comb(m, i) / 2^m, i = 0 ... min(b, c)))
```

Nếu `m = 0` thì p = 1.

**Ví dụ:** n = 60, n11 = 34, n00 = 12, b = 10, c = 4.

- v0 đạt 38/60, v1 đạt 44/60, tăng 10 pp.
- p ≈ 0,1796. Nếu bật significance với alpha 0,10 thì vẫn `REJECT`, dù điểm tăng.

Một fixture khác: b = 12, c = 3 cho p ≈ 0,0352.

## Bootstrap ghép cặp

Hàm có sẵn trong `harness/stats.py`, để mọi bài lấy mẫu giống nhau. Bạn không phải viết.

1. Mỗi cặp có chênh lệch v1 − v0 là −1, 0 hoặc +1.
2. Sắp theo `task_id` để cùng seed ra cùng dãy mẫu.
3. Mỗi lượt lấy n cặp có hoàn lại, tính Δpass (pp).
4. Chạy 2.000 lượt, seed 0. Lấy phân vị 5 % và 95 % (có nội suy), được khoảng 90 %.

Nếu không cặp nào đổi kết quả, khoảng là [0, 0] pp.

CI cho biết chênh lệch chắc chắn đến đâu. Nếu bạn chọn ứng viên theo điểm val sau nhiều lần thử, cần một tập riêng để kiểm lại.

## Token và quyết định

- Token mỗi tác vụ = tổng input và output / số tác vụ, tính riêng từng nhánh.
- Δtoken = `100 × (token_v1 − token_v0) / token_v0`
- Replay mà cả hai nhánh 0 token: báo tăng 0 %.
- v0 bằng 0 nhưng v1 lớn hơn 0: `ERROR`, vì không có gì để chia.
- Gate báo mọi ngưỡng bị vi phạm. Chỉ dùng alpha khi PREREG bật significance.
