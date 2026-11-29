# Rubric t3d23

Core tối đa **100 điểm** gồm 85 điểm D (chấm bằng script) và 15 điểm J (giảng viên chấm). Phạm vi 25, tái lập 35, đúng ngưỡng 40. Sau các khoản trừ, điểm sàn của core là 0. Bonus stretch tối đa 10 điểm.

`final = min(100, core + bonus)`

| ID | Nhóm | Điểm | Mục tiêu | Tiêu chí | Bằng chứng | Loại |
|---|---|---:|---|---|---|---|
| R1 | Phạm vi | 8 | O1 | Cụm lỗi chỉ từ dev, mỗi cụm có ≥ 3 tác vụ và ≥ 2 event trace. Bộ chấm chạy thêm ca ẩn. | `results/failure_clusters.json`, `grade.json` | D |
| R2 | Phạm vi | 7 | O2 | Đúng một thay đổi trên bề mặt cho phép, dự đoán có 2 số, proposer chỉ nhận dữ liệu dev. Dùng ứng viên mẫu mất 7 điểm dòng này. | `results/candidate.json`, `candidates/v1.diff`, ca proposer trong `grade.json` | D |
| R3 | Phạm vi | 10 | O3 | Guard đúng mỗi trap ẩn được 1 điểm, tối đa 8. Mỗi ca chặn nhầm trong 3 ứng viên hợp lệ ẩn trừ 1, phần này có sàn 0. Thêm 2 điểm khi cả 6 trap công khai trả đúng mã lý do. | `grade.json` | D |
| R4 | Tái lập | 10 | O4 | Hash cấu hình nhất quán trong từng nhánh và khớp khóa. Hai nhánh cùng model, seed, budget và chạy xen kẽ theo cặp. Replay tái tạo trạng thái đạt/trượt. | `results/runs/`, `results/llm_cache/` | D |
| R5 | Tái lập | 10 | O2, O4 | PREREG trong miền, khóa và commit trước ứng viên. Commit lock ứng viên trước lượt v1-val. Hash đã khóa giữ nguyên. | Git log, `PREREG.lock`, `results/lock.json` | D |
| R6 | Tái lập | 8 | O5 | Release cần ACCEPT và phê duyệt. Rollback khôi phục cấu hình và state, chặn snapshot không tương thích và chạy lặp an toàn. FREEZE khớp lịch sử. | `results/rollback.json`, `results/FREEZE.json`, ca registry trong `grade.json` | D |
| R7 | Tái lập | 7 | O4 | Ledger có đủ lượt theo schema, trong các trần budget và `LLM_MAX_USD`. Mode thuộc `mock`, `live`, `replay`, đồng nhất trong một lượt ghép cặp. Repo không chứa key. | `results/llm_usage.jsonl`, `python run.py submit-check` | D |
| R8 | Đúng ngưỡng | 15 | O4 | Gate đúng trên 6 fixture thống kê ẩn (1,5 điểm mỗi fixture) và trả exit 2 trên 5 ca bằng chứng lỗi (1,2 điểm mỗi ca). | `grade.json` | D |
| R9 | Đúng ngưỡng | 10 | O4 | Quyết định trên dữ liệu nộp khớp PREREG, tái tạo được, đúng mã thoát và liệt kê mọi lý do vi phạm. | `results/gate_report.json` | D |
| R10 | Đúng ngưỡng | 15 | O1, O4, O5 | Báo cáo theo các mốc Đạt và Mạnh bên dưới. | `submission/REPORT.md`, `submission/REFLECTION.md` | J |

## Mốc R10

- **Đạt (Adequate), 8 điểm.** Số liệu khớp bằng chứng, quyết định viện dẫn đúng ngưỡng, có so sánh dự đoán với thực tế cho Δpass và Δtoken.
- **Mạnh (Strong), 15 điểm.** Đạt mốc trên và phân tích flip theo họ lỗi (gồm ít nhất một cặp c), nêu giới hạn của val (cỡ mẫu nhỏ và thiên lệch chọn ứng viên), so với held-out (giảng viên đo sau freeze trên cả v0 và ứng viên đã khóa, bất kể ACTIVE) và nêu bước tiếp theo nếu REJECT. Thiếu mỗi ý mức Mạnh trừ 2 điểm theo dòng R10. Nếu không quan sát cặp c, ghi rõ c = 0 và mô tả giới hạn của quan sát. Điểm held-out do giảng viên cung cấp sau freeze. Khi chưa có kết quả, ghi **CHƯA ĐO**.

## Khoản trừ và bonus

- Sửa PREREG sau khi chạy v1-val trừ 10 điểm.
- Sửa tay bảng tự sinh làm sai số so với JSON trừ 10 điểm.
- Dùng mock vì API lỗi hoặc thiếu key được tính điểm theo cùng rubric. Ghi mode thực tế trong báo cáo.
- Bằng chứng stretch và từng mức thưởng nằm trong [phần mở rộng](docs/STRETCH.md).

## Bằng chứng hợp lệ và điều kiện trượt

Bằng chứng gồm tệp thực thi, JSON/JSONL sinh từ lượt chạy, cache replay và lịch sử commit. Chốt một mode cho cả cặp, ghi đủ 40 ID val mỗi nhánh và kiểm lại gate từ tệp đã khóa. Ảnh chụp có thể bổ sung diễn giải, bằng chứng máy đọc vẫn phải nộp. REJECT đúng có thể đạt điểm tối đa.

Điều kiện trượt được xử lý tách khỏi điểm và ghi vào `rule_violations`.

- Sửa tệp thuộc `FROZEN.sha256`.
- Bịa trace, usage hoặc `gate_report.json`. Vi phạm được chuyển xử lý liêm chính.
- Đưa key vào repo.
- Hard-code đáp án fixture hoặc task_id trong mã `starter/`.

## Checklist chấm

1. Kiểm SHA nộp bài, manifest, khóa và thứ tự commit.
2. Chấm lại D trên workspace mới và đối chiếu quyết định, cache, usage và state.
3. Chấm R10 theo cùng bằng chứng, áp khoản trừ và giới hạn bonus.

## Mức điểm

| Điểm | Diễn giải |
|---|---|
| 0–100 | Điểm theo công thức trên. Điều kiện trượt được xét riêng. |
