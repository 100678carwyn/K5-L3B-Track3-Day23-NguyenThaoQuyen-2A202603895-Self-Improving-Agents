# Phép đo và kết quả tham chiếu

## Chỉ số

- Tỷ lệ đạt là số tác vụ qua evaluator chia số tác vụ. `dev` dùng cho phân tích, `val` dùng cho quyết định, `smoke` dùng cho vận hành và held-out dùng cho nhận định sau freeze.
- Với `n` cặp val, `b` là số trượt ở v0 và đạt ở v1, `c` là số đạt ở v0 và trượt ở v1. Δpass là `100 × (b − c) / n` điểm phần trăm (pp). `c_protected` đếm ca thuộc c có cờ protected.
- `critical` là số tác vụ v1 có lỗi nghiêm trọng của harness hoặc evaluator. Token mỗi tác vụ là tổng input và output chia cho số tác vụ. Δtoken là phần trăm thay đổi lượng token trung bình so với v0.
- McNemar exact và khoảng bootstrap ghép cặp mô tả bất định của phép đo. [STATS](docs/STATS.md) · [Chương 3, slide 25-29][slide-25]

## Ngưỡng

| Điều kiện | Miền chọn trước | Ngưỡng mẫu | Lý do |
|---|---|---|---|
| `min_net_gain` | Số nguyên 3–8 | b − c ≥ 4 | Mức tăng phải đáng kể trên 40 cặp. 4 cặp ròng tương đương +10 pp. |
| `max_broken` | Số nguyên 0–3 | c ≤ 2 | Lợi ích ròng có thể che hồi quy ở từng tác vụ. |
| `max_protected_broken` | Cố định 0 | c_protected = 0 | Bảo vệ các hợp đồng được đánh dấu. |
| `max_critical` | Cố định 0 | critical = 0 | Lỗi thực thi nghiêm trọng làm ứng viên không đủ điều kiện phát hành. |
| `max_token_increase_pct` | 5–25 % | Δtoken ≤ 20 % | Chặn cải thiện bằng cách tăng quá nhiều context. |
| `require_significance`, `alpha` | Boolean, alpha 0,05–0,20 | false, alpha 0,10 | Báo p và CI trong mọi lượt hợp lệ. Chỉ áp ngưỡng p khi bật kiểm định. |
| `smoke_required` | Cố định 3 | 3/3 trong registry | Xác minh phiên bản đích chạy được trước đổi ACTIVE. |

Các giới hạn là bao hàm. Ví dụ Δtoken đúng 20 % đạt với ngưỡng 20 %. Gate cần bằng chứng hợp lệ trước khi áp ngưỡng. [Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

## Số đo trên máy tham chiếu

Mock với Python 3.12.16, ngày 29/11/2026. Dữ liệu là tác vụ tổng hợp nên các mức cải thiện chỉ mô tả lượt đo này.

| Lượt | Đạt | b | c | c_protected | Δtoken | Gate |
|---|---:|---:|---:|---:|---:|---|
| v0 dev | 9/20 | — | — | — | — | — |
| v0 val | 20/40 | — | — | — | — | — |
| Ứng viên tập trung trên val | 28/40 | 9 | 1 | 0 | +6,25 % | ACCEPT |
| Ứng viên chỉ dẫn quá chung | 23/40 | 8 | 5 | 2 | +8,70 % | REJECT |
| Ứng viên chỉ dẫn quá dài | 29/40 | 10 | 1 | 0 | +30,25 % | REJECT |
| Ứng viên cải thiện yếu | 22/40 | 2 | 0 | 0 | +3,49 % | REJECT |

Các số 23/40, 29/40 và 22/40 suy từ 20/40 và b − c của từng đối chứng. Ứng viên tập trung đạt +20 pp, p = 0,0215 và CI 90 % [7,5, 32,5] pp. Rollback về v0 đạt smoke 3/3 và khôi phục state. Replay cho cùng kết quả đạt/trượt, cờ critical và tag lỗi, với 0 token và 0 USD phát sinh. Cả bộ điểm D có thể đạt với REJECT hợp lệ.

| Phép đo | Kết quả |
|---|---|
| Baseline val v0 mock (lượt đo đầu) | 22,95 s, RSS đỉnh lệnh đo 30.292 KiB |
| Val mock ghép cặp (40 + 40 tác vụ) | 26,65 s |
| RSS đỉnh toàn cây tiến trình (PSS), core mock | 37 MiB trong các mốc CP0–CP5, 54 MiB với `evaluate.py`, 76 MiB với `evaluate.py --profile full` hoặc toàn bộ 60 test ở lượt đo trước khi thêm 5 test |
| Core mock trong container offline, 2 CPU, 2 GiB, mạng tắt | 92,8 s cho chuỗi lệnh CP0–CP6 và `evaluate.py`; đỉnh bộ nhớ cgroup 100 MB, không OOM |
| Cùng chuỗi lệnh với giới hạn 512 MiB | 93,7 s, đỉnh cgroup 89 MB, không OOM |
| Held-out (giảng viên đo sau freeze, trên v0 và ứng viên đã khóa) | Không công bố trước; không quyết định điểm core |
| Sandbox Docker S5 | Lượt đầu (dựng image từ cache base) 3,87 s, lượt sau 1,85 s; đỉnh cgroup 34 MB; kết quả khớp subprocess |
| Thời gian thực tế của học viên, Windows | **CHƯA ĐO** |

## Số đo live

OpenRouter, `qwen/qwen3-coder-30b-a3b-instruct`, `temperature: 0`, ngày 29/11/2026, ba workspace độc lập không chung cache. Các số này không dùng để chấm điểm.

| Lượt | Ứng viên | v0 val | v1 val | b | c | c_protected | Δtoken | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| A1 | model đề xuất | 26/40 | 27/40 | 2 | 1 | 0 | +5,62 % | REJECT |
| A2 | model đề xuất | 26/40 | 29/40 | 3 | 0 | 0 | +5,18 % | REJECT |
| A3 | model đề xuất | 27/40 | 28/40 | 2 | 1 | 0 | +5,86 % | REJECT |
| B1 | `example_v1` | 25/40 | 29/40 | 4 | 0 | 0 | +11,89 % | ACCEPT |
| B2 | `example_v1` | 26/40 | 28/40 | 3 | 1 | 0 | +12,27 % | REJECT |
| B3 | `example_v1` | 27/40 | 29/40 | 2 | 0 | 0 | +11,58 % | REJECT |

- Baseline v0 qua ba lượt A: 26, 26, 27 trên 40; pass@3 = 67,5 %, pass^3 = 65 %, một tác vụ đổi kết quả giữa các lượt. Dev v0 đạt 16, 16, 15 trên 20 và còn đúng một cụm `dedupe:edge_order` gồm 3 tác vụ.
- Cùng ứng viên `example_v1` cho b từ 2 đến 4 giữa các lượt, nên quyết định live gần ngưỡng có thể đổi giữa hai lần đo.
- Mỗi lượt core live dùng 90–107 lượt gọi, 0,0105–0,0124 USD. Val ghép cặp mất 163–182 s khi ba workspace chạy đồng thời.

[slide-25]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-85]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-96]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
