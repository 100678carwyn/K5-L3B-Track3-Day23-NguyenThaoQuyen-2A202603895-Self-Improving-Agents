# Hướng dẫn thực hành

- Chạy mọi lệnh từ gốc repo của bạn.
- Giữ mode `mock` cho toàn bộ phần core.
- Thiếu kết quả của mốc trước? Dùng dữ liệu mẫu trong `tests/fixtures/` để làm tiếp.
- Liên kết slide chỉ mở được trong cây tài liệu khóa học. Repo riêng thì tra số slide trên LMS. [Trình tự, slide 93–97][slide-93]

## CP0 · Chạy được offline

1. Cài theo [SETUP](SETUP.md).
2. Chạy `python run.py preflight`, `python run.py init-report`, `python run.py check CP0`.
3. Xem `MUTABLE.json` (được sửa gì), `PREREG.template.json` (ngưỡng chấm) và [CONTRACTS](docs/CONTRACTS.md).

**Kẹt:** chạy `python run.py preflight --json` rồi sửa mục có giá trị `false`.

[Chương 1, slide 4-8][slide-4] · [Thực hành, slide 93][slide-93]

## CP1 · Chọn lỗi lặp của v0

1. Nếu chưa có `results/runs/v0-dev.jsonl`, chạy `python run.py dev --version v0`. Đọc vài dòng: có bài qua test công khai nhưng evaluator vẫn chấm trượt.
2. Viết `starter/analyze.py`, rồi chạy `python run.py analyze`.
3. Mở `results/failure_clusters.json`. Với cụm bạn định chọn, điền `hypothesis` (giả thuyết nguyên nhân) và dẫn bằng chứng dev.

**Kẹt:** dùng dữ liệu mẫu trong `tests/fixtures/traces/`. Một dòng trace có nhiều event. Đối chiếu `task_id` trong evidence với trace gốc.

[Chương 2, slide 14-20][slide-14] · [Thực hành, slide 94][slide-94]

## CP2 · Chốt ngưỡng và viết guard

Chốt ngưỡng **trước** khi có ứng viên, để quyết định không bị kết quả val chi phối.

1. Chép `PREREG.template.json` thành `PREREG.json`. Chọn ngưỡng trong khoảng cho phép ở [BENCHMARK](BENCHMARK.md).
2. Ghi lý do vào dòng “Lý do chọn ngưỡng trước val” trong `submission/REPORT.md`. Không thêm trường mới vào `PREREG.json`.
3. Chạy `python run.py prereg lock`, rồi `python run.py prereg verify`.
4. Viết `starter/guard.py`, chạy `python run.py check CP2`. Đọc trường `mutable` và các giới hạn trong `MUTABLE.json`.
5. Commit `CP2: prereg` gồm guard và hai tệp PREREG. Commit này phải có **trước** ứng viên hoặc diff v1.

**Kẹt:** so một ứng viên hợp lệ với một trap công khai trong `tests/fixtures/`. Xem tệp nào đổi và nội dung nào khiến guard phải trả mã lý do.

[Chương 1, slide 4-8][slide-4] · [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

## CP3 · Đề xuất và khóa một ứng viên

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

**Đường tắt:** chạy `python run.py lock --candidate example_v1` khi workspace chưa có ứng viên v1, diff, metadata hay lock. Lệnh sinh diff và metadata có `used_example: true`. Bạn không cần viết proposer, làm tiếp CP4–CP6. Guard vẫn phải chạy đúng.

[Chương 2, slide 14-20][slide-14] · [Chương 4, slide 34-35][slide-34] · [Chương 5, slide 45-48][slide-45] · [Thực hành, slide 95][slide-95]

## CP4 · So theo cặp và quyết định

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

**Kẹt:** bắt đầu từ bảng 2×2 trong [STATS](docs/STATS.md). Val dừng giữa chừng thì xem [TROUBLESHOOTING](docs/TROUBLESHOOTING.md).

[Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

## CP5 · Release có duyệt và rollback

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

[Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

### Bài thêm (không tính điểm): xem một REJECT

Trên bản sao workspace sau commit CP2, khi đã viết xong proposer và gate nhưng chưa tạo ứng viên:

1. Chạy `python run.py propose --direction weak` (hoặc `--direction overgeneral`).
2. Chạy tiếp `lock`, `val --version v1`, `gate`.

Hai đề xuất soạn sẵn này chỉ để đối chứng ở mode mock, không dùng để nộp.

## CP6 · Nộp dữ liệu và lập luận

1. Chạy `python run.py export-cache` (cache để chấm lại).
2. Chạy `python run.py report-tables` (sinh bảng từ JSON, khỏi chép tay).
3. Điền hai tệp trong `submission/`:
   - So dự đoán với số đo.
   - Xem bài nào đổi kết quả đạt/trượt, thuộc nhóm lỗi nào.
   - Chưa có kết quả held-out thì ghi **CHƯA ĐO**.
4. Chạy `python run.py check CP6`, `python run.py submit-check`, `python evaluate.py`.
5. Commit `CP6: decision report` cùng bằng chứng, rồi nộp theo [SUBMISSION](SUBMISSION.md).

**Kẹt:** thiếu tệp nào thì quay lại checkpoint tạo ra tệp đó.

[Thực hành, slide 97][slide-97]

[slide-4]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#4
[slide-14]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-25]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-34]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#34
[slide-45]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-85]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-93]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
[slide-94]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#94
[slide-95]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#95
[slide-96]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
[slide-97]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#97
