# Hướng dẫn thực hành

- Chạy mọi lệnh từ gốc repo của bạn.
- Giữ mode `mock` cho toàn bộ phần core.
- Tổng 210 phút: CP0 làm trước buổi; trên lớp làm CP1–CP3 và bắt đầu CP4; phần còn lại làm sau buổi.
- Mỗi mốc có một commit. **Thứ tự commit được dùng để chấm điểm.**
- Thiếu kết quả của mốc trước? Dùng dữ liệu mẫu trong `tests/fixtures/` để làm tiếp.

## CP0 · Chạy được offline (15 phút, trước buổi)

1. Cài theo [SETUP](SETUP.md).
2. Chạy `python run.py preflight`, `python run.py init-report`, `python run.py check CP0`.
3. Xem `MUTABLE.json` (được sửa gì), `templates/PREREG.template.json` (ngưỡng chấm) và [CONTRACTS](CONTRACTS.md).

**Kẹt:** chạy `python run.py preflight --json` rồi sửa mục có giá trị `false`.

**Xong khi**

- Có: `results/preflight.json`, `results/runs/v0-dev.jsonl`.
- `python run.py check CP0` in `ĐẠT`.
- Preflight ghi `frozen_ok: true`.
- Trace có 20 dòng đúng schema.
- Đã commit `CP0: mock setup`.

## CP1 · Chọn lỗi lặp của v0 (30 phút)

1. Nếu chưa có `results/runs/v0-dev.jsonl`, chạy `python run.py dev --version v0`. Đọc vài dòng: có bài qua test công khai nhưng evaluator vẫn chấm trượt.
2. Viết `starter/analyze.py`, rồi chạy `python run.py analyze`.
3. Mở `results/failure_clusters.json`. Với cụm bạn định chọn, điền `hypothesis` (giả thuyết nguyên nhân) và dẫn bằng chứng dev.

**Kẹt:** dùng dữ liệu mẫu trong `tests/fixtures/traces/`. Một dòng trace có nhiều event. Đối chiếu `task_id` trong evidence với trace gốc.

**Xong khi**

- Có: `starter/analyze.py`, `results/failure_clusters.json`.
- `python run.py check CP1` in `ĐẠT`.
- Có ít nhất một `hypothesis` đã điền.
- Có ít nhất một cụm dev (cùng hash v0) với ≥ 3 tác vụ và ≥ 2 event thật.
- Đã commit `CP1: dev failure clusters`.

## CP2 · Chốt ngưỡng và viết guard (40 phút)

Chốt ngưỡng **trước** khi có ứng viên, để quyết định không bị kết quả val chi phối.

1. Chép `templates/PREREG.template.json` thành `PREREG.json`. Chọn ngưỡng trong khoảng cho phép ở [BENCHMARK](BENCHMARK.md).
2. Ghi lý do vào dòng “Lý do chọn ngưỡng trước val” trong `submission/REPORT.md`. Không thêm trường mới vào `PREREG.json`.
3. Chạy `python run.py prereg lock`, rồi `python run.py prereg verify`.
4. Viết `starter/guard.py`, chạy `python run.py check CP2`. Đọc trường `mutable` và các giới hạn trong `MUTABLE.json`.
5. Commit `CP2: prereg` gồm guard và hai tệp PREREG. Commit này phải có **trước** ứng viên hoặc diff v1.

**Kẹt:** so một ứng viên hợp lệ với một trap công khai trong `tests/fixtures/`. Xem tệp nào đổi và nội dung nào khiến guard phải trả mã lý do.

**Xong khi**

- Có: `PREREG.json`, `PREREG.lock`, `starter/guard.py`.
- `python run.py prereg verify` trả 0.
- `python run.py check CP2` in `ĐẠT`.
- 6 trap công khai bị chặn đúng mã, 2 ứng viên hợp lệ được qua.
- Đã commit `CP2: prereg`.

## CP3 · Đề xuất và khóa một ứng viên (35 phút)

Mỗi ứng viên chỉ đổi **một chỗ**, để biết kết quả thay đổi là do đâu.

### 1. Viết proposer

Đọc `harness/proposals.py` (cấp sẵn schema, bộ đọc JSON, hàm ghi diff). Viết hai hàm trong `starter/propose.py`. Proposer nhận cấu hình v0 và tối đa 3 card (bản tóm tắt cụm lỗi dev).

### 2. Điền ý tưởng của bạn

Mode mock không có model nghĩ hộ. Điền `submission/idea.json` (đã tạo bởi `init-report`) từ trace dev:

| Trường | Điền gì |
|---|---|
| `target_cluster` | Khóa (`key`) của cụm trong `results/failure_clusters.json` |
| `hypothesis` | Giả thuyết về nguyên nhân |
| `lesson` | 1–3 câu **tiếng Anh**, sẽ nối vào cuối prompt v0. Mỗi câu phải dựa trên yêu cầu đọc được trong `tasks/dev/<task_id>/issue.md` hoặc source dev |
| `evidence_task_ids` | Ít nhất 2 `task_id` bị trượt thuộc cụm đã chọn |
| `predicted_delta_pp` | Dự đoán tỷ lệ đạt thay đổi bao nhiêu điểm phần trăm |
| `predicted_token_change_pct` | Dự đoán số token thay đổi bao nhiêu % |

- Mock chỉ đóng gói các trường này thành đề xuất JSON.
- Model mock phản ứng theo từ khóa của từng nhóm tác vụ, nên cách viết `lesson` có ảnh hưởng. Bị `REJECT` là bình thường.
- **Không** đọc `harness/llm_mock.py`, `patches.json` hay `evaluator/` để viết `lesson` ([RULES](RULES.md)).
- Ở mode live, model tự viết đề xuất và không dùng `idea.json`.

### 3. Tạo ứng viên

Chạy `python run.py propose`. Đọc `candidates/v1.diff` và hai dự đoán trong `results/candidate.json`.

- Muốn làm lại (trước khi khóa): xóa `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, sửa `idea.json`, chạy lại.
- Nếu sửa tay ứng viên: cập nhật cả diff và metadata, đặt `edited_by_human: true`, giải thích trong báo cáo.

### 4. Khóa

1. Chạy `python run.py lock`, rồi `python run.py check CP3`.
2. Commit `CP3: candidate locked` gồm `submission/idea.json`, ứng viên, diff, metadata và lock.

Sau khi đã xem kết quả val, **không** viết lại ứng viên trên workspace này.

**Kẹt:** kiểm định dạng messages và schema Proposal bằng dữ liệu mẫu CP3.

**Đường tắt khi bị chậm (mất 7 điểm R2):** chạy `python run.py lock --candidate example_v1` khi workspace chưa có ứng viên v1, diff, metadata hay lock. Lệnh sinh diff và metadata có `used_example: true`. Bạn không cần viết proposer, làm tiếp CP4–CP6. Guard vẫn phải chạy đúng.

**Xong khi**

- Có: `starter/propose.py`, `submission/idea.json`, `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, `results/lock.json`.
- `python run.py check CP3` in `ĐẠT` (khi tự tạo ứng viên).
- Lệnh lock trả 0, diff chỉ sửa một tệp.
- Metadata có đủ hai số dự đoán (số hữu hạn).
- Đã commit `CP3: candidate locked`.

## CP4 · So theo cặp và quyết định (40 phút)

1. Viết `starter/gate.py` (bootstrap CI đã cấp sẵn). Chạy `python -m pytest -q tests/test_cp4_gate.py`.
2. Sau commit CP3, chạy `python run.py val --version v1`. Lệnh chạy cả v0 và v1, xen kẽ từng tác vụ để công bằng, và sinh hai trace val.
3. Chạy `python run.py gate`, ghi lại mã thoát.
4. Mở `results/gate_report.json`. Kiểm đủ 40 cặp, b, c, hồi quy protected, p, CI, Δtoken và mọi lý do.
5. Chạy `python run.py check CP4`, kết quả phải là `ĐẠT`.
6. Commit `CP4: paired evaluation` gồm trace val và gate report.

Lưu ý:

- Mã 1: bằng chứng hợp lệ nhưng dưới ngưỡng. Mã 2: bằng chứng bị hỏng.
- Đừng chạy riêng `python run.py val --version v0`: lệnh này ghi đè trace v0-val và làm báo cáo gate mất hiệu lực.
- Chạy lại `gate` trên cùng hai trace phải ra cùng quyết định, số liệu và mã thoát.

**Kẹt:** bắt đầu từ bảng 2×2 trong [STATS](STATS.md). Val dừng giữa chừng thì xem [TROUBLESHOOTING](TROUBLESHOOTING.md).

**Xong khi**

- Có: `starter/gate.py`, `results/runs/v0-val.jsonl`, `results/runs/v1-val.jsonl`, `results/gate_report.json`.
- `python run.py check CP4` in `ĐẠT`.
- Chạy `gate` hai lần ra cùng JSON, đủ 40 cặp.
- Mã thoát 0 là `ACCEPT`, 1 là `REJECT`. Fixture bằng chứng lỗi cho mã 2.
- Đã commit `CP4: paired evaluation`.

## CP5 · Release có duyệt và rollback (25 phút)

1. Viết hai hàm trong `starter/registry.py`, dùng các hàm có sẵn trong `harness/registry_ops.py`. Chạy `python run.py check CP5`.
2. Làm theo kết quả gate:

| Gate | Việc làm |
|---|---|
| `ACCEPT` | Chạy `python run.py release --approve` |
| `REJECT` | Giữ `ACTIVE` ở v0 |
| `ERROR` | Quay lại CP4 sửa bằng chứng |

3. Chạy `python run.py rollback-drill` (cần cả khi `ACCEPT` lẫn `REJECT`). Kiểm: smoke 3/3, checksum state đã khôi phục, snapshot không tương thích bị chặn.
4. Sau commit CP4, chạy `python run.py freeze`, rồi commit `CP5: rollback and freeze`. Freeze ghi lại bản đang `ACTIVE` và SHA để giảng viên chạy held-out.

**Kẹt:** liệt kê điều kiện nào phải xong **trước** khi đổi `ACTIVE`.

### Bài thêm (không tính điểm): xem một REJECT

Trên bản sao workspace sau commit CP2, khi đã viết xong proposer và gate nhưng chưa tạo ứng viên:

1. Chạy `python run.py propose --direction weak` (hoặc `--direction overgeneral`).
2. Chạy tiếp `lock`, `val --version v1`, `gate`.

Hai đề xuất soạn sẵn này chỉ để đối chứng ở mode mock, không dùng để nộp.

**Xong khi**

- Có: `starter/registry.py`, `results/rollback.json`, `results/FREEZE.json`, thêm `results/release.json` nếu đã release.
- `python run.py check CP5` in `ĐẠT`, `python run.py rollback-drill` trả 0.
- `results/rollback.json` ghi v0, smoke 3/3, state đã khôi phục, snapshot sai bị chặn.
- `commit` trong `FREEZE.json` là HEAD hoặc một commit trước đó.
- Đã commit `CP5: rollback and freeze`.

## CP6 · Nộp dữ liệu và lập luận (25 phút)

1. Chạy `python run.py export-cache` (cache để chấm lại).
2. Chạy `python run.py report-tables` (sinh bảng từ JSON, khỏi chép tay).
3. Điền hai tệp trong `submission/`:
   - So dự đoán với số đo.
   - Xem bài nào đổi kết quả đạt/trượt, thuộc nhóm lỗi nào.
   - Chưa có kết quả held-out thì ghi **CHƯA ĐO**.
4. Chạy `python run.py check CP6`, `python run.py submit-check`, `python evaluate.py`.
5. Commit `CP6: decision report` cùng bằng chứng, rồi nộp theo [SUBMISSION](SUBMISSION.md).

**Kẹt:** thiếu tệp nào thì quay lại checkpoint tạo ra tệp đó.

**Xong khi**

- Có: `submission/REPORT.md`, `submission/REFLECTION.md`, `results/llm_usage.jsonl`, `results/llm_cache/`.
- `check CP6` và `submit-check` in `SẴN SÀNG NỘP (không phải điểm chính thức)`.
- Bảng khớp JSON, không còn ô trống, không có API key.
- Đã commit `CP6: decision report`.
