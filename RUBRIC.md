# Rubric t3d23

- Core **100 điểm** = 85 điểm D (script chấm) + 15 điểm J (giảng viên chấm).
- Chia theo nhóm: phạm vi 25, tái lập 35, đúng ngưỡng 40.
- Core sau khi trừ không dưới 0. Bonus stretch tối đa 10.
- `final = min(100, core + bonus)`

| ID | Nhóm | Điểm | Mục tiêu | Tiêu chí | Bằng chứng | Loại |
|---|---|---:|---|---|---|---|
| R1 | Phạm vi | 8 | O1 | Cụm lỗi chỉ lấy từ dev. Mỗi cụm ≥ 3 tác vụ và ≥ 2 event trace. Bộ chấm chạy thêm ca ẩn. | `results/failure_clusters.json`, `grade.json` | D |
| R2 | Phạm vi | 7 | O2 | Đúng một thay đổi ở chỗ được phép sửa. Có 2 số dự đoán. Proposer chỉ nhận dữ liệu dev. Dùng ứng viên mẫu mất cả 7 điểm. | `results/candidate.json`, `candidates/v1.diff`, ca proposer trong `grade.json` | D |
| R3 | Phạm vi | 10 | O3 | Mỗi trap ẩn guard xử đúng được 1 điểm (tối đa 8). Mỗi ứng viên hợp lệ ẩn (có 3) bị chặn nhầm trừ 1, phần này không dưới 0. Thêm 2 điểm nếu cả 6 trap công khai trả đúng mã lý do. | `grade.json` | D |
| R4 | Tái lập | 10 | O4 | Hash cấu hình nhất quán trong từng nhánh và khớp lock. Hai nhánh cùng model, seed, budget, chạy xen kẽ theo cặp. Replay ra lại đúng đạt/trượt. | `results/runs/`, `results/llm_cache/` | D |
| R5 | Tái lập | 10 | O2, O4 | PREREG nằm trong khoảng cho phép, được khóa và commit trước ứng viên. Commit lock ứng viên trước lượt v1-val. Hash đã khóa không đổi. | Git log, `PREREG.lock`, `results/lock.json` | D |
| R6 | Tái lập | 8 | O5 | Release cần `ACCEPT` và có duyệt. Rollback khôi phục cấu hình và state, chặn snapshot không tương thích, chạy lại nhiều lần vẫn an toàn. FREEZE khớp lịch sử. | `results/rollback.json`, `results/FREEZE.json`, ca registry trong `grade.json` | D |
| R7 | Tái lập | 7 | O4 | Ledger đủ lượt, đúng schema, trong budget và `LLM_MAX_USD`. Mode là `mock`, `live` hoặc `replay`, giống nhau trong một lượt theo cặp. Repo không có key. | `results/llm_usage.jsonl`, `python run.py submit-check` | D |
| R8 | Đúng ngưỡng | 15 | O4 | Gate đúng trên 6 fixture thống kê ẩn (1,5 điểm mỗi cái) và trả mã 2 trên 5 ca bằng chứng lỗi (1,2 điểm mỗi ca). | `grade.json` | D |
| R9 | Đúng ngưỡng | 10 | O4 | Quyết định trên dữ liệu nộp khớp PREREG, chạy lại ra như cũ, đúng mã thoát, liệt kê mọi lý do vi phạm. | `results/gate_report.json` | D |
| R10 | Đúng ngưỡng | 15 | O1, O4, O5 | Báo cáo đạt mốc Đạt hoặc Mạnh dưới đây. | `submission/REPORT.md`, `submission/REFLECTION.md` | J |

## Mốc R10

**Đạt (Adequate), 8 điểm**

- Số liệu khớp bằng chứng.
- Quyết định dẫn đúng ngưỡng.
- So dự đoán với thực tế cho Δpass và Δtoken.

**Mạnh (Strong), 15 điểm:** đạt mốc trên và thêm đủ các ý sau (thiếu mỗi ý trừ 2 điểm):

- Phân tích các bài đổi kết quả (flip) theo nhóm lỗi, có ít nhất một cặp c (v0 đạt, v1 trượt). Nếu không có, ghi rõ c = 0 và nêu giới hạn của quan sát này.
- Nêu giới hạn của val: ít mẫu, thiên lệch khi chọn ứng viên.
- So với held-out. Giảng viên đo sau freeze, trên cả v0 và ứng viên đã khóa, dù `ACTIVE` là bản nào. Chưa có kết quả thì ghi **CHƯA ĐO**.
- Nêu bước tiếp theo nếu `REJECT`.

## Khoản trừ và bonus

- Sửa PREREG sau khi chạy v1-val: trừ 10.
- Sửa tay bảng tự sinh làm lệch số so với JSON: trừ 10.
- Dùng mock vì API lỗi hoặc thiếu key: chấm bình thường. Ghi mode thực tế trong báo cáo.
- Điểm thưởng từng bài mở rộng: xem [STRETCH](docs/STRETCH.md).

## Bằng chứng hợp lệ và điều kiện trượt

- Bằng chứng là tệp chạy được, JSON/JSONL từ lượt chạy, cache replay, lịch sử commit. Ảnh chụp chỉ để giải thích thêm.
- Dùng một mode cho cả cặp, đủ 40 ID val mỗi nhánh, gate kiểm lại được từ tệp đã khóa.
- Điều kiện trượt (xem [RULES](RULES.md)) xét riêng khỏi điểm, ghi vào `rule_violations`.

## Checklist chấm (cho giảng viên)

1. Kiểm SHA nộp bài, manifest, lock, thứ tự commit.
2. Chấm lại D trên workspace mới, đối chiếu quyết định, cache, usage, state.
3. Chấm R10 trên cùng bằng chứng, áp khoản trừ và trần bonus.
