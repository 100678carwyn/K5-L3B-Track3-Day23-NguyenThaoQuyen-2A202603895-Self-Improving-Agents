# Cách đo và kết quả tham chiếu

## Chỉ số

| Chỉ số | Cách tính |
|---|---|
| Tỷ lệ đạt | Số tác vụ qua evaluator / tổng số tác vụ |
| `b` | Số bài v0 trượt, v1 đạt (cải thiện) |
| `c` | Số bài v0 đạt, v1 trượt (bị làm hỏng) |
| Δpass | `100 × (b − c) / n` điểm phần trăm (pp), `n` là số cặp val |
| `c_protected` | Số bài trong c có cờ protected |
| `critical` | Số bài v1 gặp lỗi nghiêm trọng của harness hoặc evaluator |
| Δtoken | % thay đổi token trung bình mỗi tác vụ (input + output) so với v0 |

Công dụng từng tập: `dev` để phân tích, `val` để quyết định, `smoke` để kiểm vận hành, held-out để nhận định sau freeze.

McNemar exact và khoảng bootstrap cho biết kết quả chắc chắn đến đâu. [STATS](STATS.md)

## Ngưỡng

| Điều kiện | Khoảng được chọn | Ngưỡng mẫu | Lý do |
|---|---|---|---|
| `min_net_gain` | Số nguyên 3–8 | b − c ≥ 4 | Mức tăng phải đủ rõ trên 40 cặp (4 cặp = +10 pp). |
| `max_broken` | Số nguyên 0–3 | c ≤ 2 | Tăng ròng có thể che việc một số bài bị làm hỏng. |
| `max_protected_broken` | Cố định 0 | c_protected = 0 | Không được làm hỏng bài quan trọng. |
| `max_critical` | Cố định 0 | critical = 0 | Có lỗi chạy nghiêm trọng thì không được release. |
| `max_token_increase_pct` | 5–25 % | Δtoken ≤ 20 % | Tránh "cải thiện" bằng cách nhồi thêm context. |
| `require_significance`, `alpha` | Boolean, alpha 0,05–0,20 | false, alpha 0,10 | Luôn báo p và CI. Chỉ xét ngưỡng p khi bật. |
| `smoke_required` | Cố định 3 | 3/3 trong registry | Bản đích (khi release hoặc rollback) phải chạy được trước khi đổi `ACTIVE`. |

- Mọi ngưỡng **tính cả dấu bằng**: Δtoken đúng 20 % vẫn đạt ngưỡng 20 %.
- Gate kiểm bằng chứng hợp lệ trước, rồi mới xét ngưỡng.

## Kết quả mock

Python 3.12.16, ngày 29/11/2026. Tác vụ là dữ liệu tự sinh, nên mức cải thiện chỉ đúng cho lượt đo này.

| Lượt | Đạt | b | c | c_protected | Δtoken | Gate |
|---|---:|---:|---:|---:|---:|---|
| v0 dev | 9/20 | — | — | — | — | — |
| v0 val | 20/40 | — | — | — | — | — |
| Ứng viên sửa đúng trọng tâm (val) | 28/40 | 9 | 1 | 0 | +6,25 % | ACCEPT |
| Ứng viên chỉ dẫn quá chung | 23/40 | 8 | 5 | 2 | +8,70 % | REJECT |
| Ứng viên chỉ dẫn quá dài | 29/40 | 10 | 1 | 0 | +30,25 % | REJECT |
| Ứng viên cải thiện yếu | 22/40 | 2 | 0 | 0 | +3,49 % | REJECT |

- Ba số 23/40, 29/40, 22/40 được suy ra từ 20/40 cộng b − c.
- Ứng viên đúng trọng tâm: +20 pp, p = 0,0215, CI 90 % [7,5, 32,5] pp.
- Rollback về v0: smoke 3/3, khôi phục được state.
- Replay ra cùng đạt/trượt, cờ critical và tag lỗi, tốn 0 token, 0 USD.
- `REJECT` hợp lệ vẫn có thể đạt trọn điểm D.

## Thời gian và bộ nhớ

| Phép đo | Kết quả |
|---|---|
| Baseline val v0 mock (lượt đầu) | 22,95 s, RSS đỉnh của lệnh đo 30.292 KiB |
| Val mock theo cặp (40 + 40 tác vụ) | 26,65 s |
| Bộ nhớ đỉnh cả cây tiến trình (PSS), core mock | CP0–CP5: 37 MiB. `evaluate.py`: 54 MiB. `evaluate.py --profile full` hoặc 60 test (đo trước khi thêm 5 test): 76 MiB |
| Core mock trong container offline, 2 CPU, 2 GiB | CP0–CP6 và `evaluate.py`: 92,8 s, đỉnh cgroup 100 MB, không OOM |
| Như trên, giới hạn 512 MiB | 93,7 s, đỉnh cgroup 89 MB, không OOM |
| Sandbox Docker S5 | Lượt đầu (dựng image từ cache base) 3,87 s, lượt sau 1,85 s, đỉnh cgroup 34 MB, kết quả khớp subprocess |
| Held-out | Giảng viên đo sau freeze trên v0 và ứng viên đã khóa. Không công bố trước, không quyết định điểm core |
| Thời gian thật của học viên, Windows | **CHƯA ĐO** |

## Kết quả live

OpenRouter, `qwen/qwen3-coder-30b-a3b-instruct`, `temperature: 0`, ngày 29/11/2026. Ba workspace độc lập, không chung cache. **Không dùng để chấm điểm.**

| Lượt | Ứng viên | v0 val | v1 val | b | c | c_protected | Δtoken | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| A1 | model đề xuất | 26/40 | 27/40 | 2 | 1 | 0 | +5,62 % | REJECT |
| A2 | model đề xuất | 26/40 | 29/40 | 3 | 0 | 0 | +5,18 % | REJECT |
| A3 | model đề xuất | 27/40 | 28/40 | 2 | 1 | 0 | +5,86 % | REJECT |
| B1 | `example_v1` | 25/40 | 29/40 | 4 | 0 | 0 | +11,89 % | ACCEPT |
| B2 | `example_v1` | 26/40 | 28/40 | 3 | 1 | 0 | +12,27 % | REJECT |
| B3 | `example_v1` | 27/40 | 29/40 | 2 | 0 | 0 | +11,58 % | REJECT |

- v0 qua ba lượt A: 26, 26, 27 trên 40. pass@3 = 67,5 %, pass^3 = 65 %, một tác vụ đổi kết quả giữa các lượt.
- Dev v0 đạt 16, 16, 15 trên 20, chỉ còn một cụm `dedupe:edge_order` gồm 3 tác vụ.
- Cùng `example_v1` mà b dao động 2–4, nên quyết định live gần ngưỡng có thể đổi giữa hai lần đo.
- Mỗi lượt core live: 90–107 lượt gọi, 0,0105–0,0124 USD. Val theo cặp mất 163–182 s khi ba workspace chạy cùng lúc.

## Số đo model live

Giá lấy từ OpenRouter lúc `checked_at` = **2026-11-29T09:37:35Z**, đơn vị USD cho 1 triệu token. Giá hỗn hợp tính theo tỷ lệ input/output 3:1.

| Model | Input | Output | Hỗn hợp | v0 đạt trên val |
|---|---:|---:|---:|---:|
| Qwen3 Coder 30B A3B Instruct | 0,07 | 0,28 | 0,1225 | 26/40, 26/40, 27/40 (ba lượt) |
| Gemma 3 27B IT | 0,08 | 0,16 | 0,1000 | 14/40 (một lượt) |

- Cả hai nằm dưới giá trần chọn model là 0,30 USD/M token.
- Qwen đạt 65–67,5 %, cao hơn mức mục tiêu 40–60 %. Ba lượt chênh nhau 2,5 điểm phần trăm (pp).
- Gemma đạt 35 %, thấp hơn mục tiêu. Qwen được chọn làm mặc định.
- Một lượt core live (dev v0, một lượt propose, val theo cặp, smoke) tốn 104–107 lượt gọi, khoảng 0,012 USD.

**Lưu ý:** ở mode live, trace dev có thể chỉ còn một cụm đủ 3 tác vụ, hoặc không còn cụm nào. Phần core được chấm nên giữ ở mock.
