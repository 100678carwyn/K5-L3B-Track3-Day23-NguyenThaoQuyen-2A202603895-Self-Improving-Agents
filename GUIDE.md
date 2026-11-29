# Hướng dẫn thực hành

Chạy lệnh từ gốc repo học viên. Liên kết slide chỉ mở được trong cây tài liệu khóa học, ở repo riêng tra số slide trên LMS. Giữ mode mock xuyên suốt đường core. Các fixture dưới `tests/fixtures/` giúp phát triển từng mốc khi bằng chứng từ mốc trước còn thiếu. [Trình tự, slide 93–97][slide-93]

## CP0 · Dựng đường chạy offline

Cài theo SETUP, chạy `python run.py preflight`, `python run.py init-report` và `python run.py check CP0`. Xem `MUTABLE.json`, `PREREG.template.json` và hợp đồng để phân biệt cấu hình agent với điều kiện chấm. Preflight giúp phát hiện lệch phiên bản hoặc checksum trước khi tạo bằng chứng. Nếu kẹt, chạy preflight với `--json` và xử lý trường có giá trị `false`. [Chương 1, slide 4-8][slide-4] · [Thực hành, slide 93][slide-93]

## CP1 · Chọn lỗi lặp của v0

1. Chạy `python run.py dev --version v0` nếu thiếu trace `results/runs/v0-dev.jsonl`. Đọc vài dòng để thấy evaluator có thể trượt dù test công khai đạt.
2. Hoàn thiện `starter/analyze.py`. Chạy `python run.py analyze`. Trong `results/failure_clusters.json`, điền `hypothesis` cho cụm định chọn và dẫn bằng chứng dev. Một giả thuyết gắn với hợp đồng của họ lỗi giúp kiểm tra tác động của một thay đổi.
3. Khi kẹt, dùng fixture dev và val trong `tests/fixtures/traces/`. Xem một dòng có nhiều event và đối chiếu `task_id` của evidence với trace gốc.

[Chương 2, slide 14-20][slide-14] · [Thực hành, slide 94][slide-94]

## CP2 · Chốt ngưỡng và bảo vệ bề mặt

1. Chép `PREREG.template.json` thành `PREREG.json`, chọn ngưỡng trong miền ở [BENCHMARK](BENCHMARK.md). Ghi lý do chọn vào dòng “Lý do chọn ngưỡng trước val” của `submission/REPORT.md`; `PREREG.json` không nhận thêm khóa. Chạy `python run.py prereg lock` và `python run.py prereg verify`. Khóa trước khi có ứng viên để quyết định tránh phụ thuộc vào kết quả val.
2. Hoàn thiện `starter/guard.py`, chạy `python run.py check CP2`. Đọc trường `mutable` cùng các giới hạn trong `MUTABLE.json`. Nếu kẹt, đối chiếu một ứng viên hợp lệ và một trap công khai trong `tests/fixtures/` để xác định đường dẫn thay đổi và nội dung làm guard trả mã lý do.
3. Commit `CP2: prereg` với guard và hai tệp PREREG, trước khi tạo ứng viên hoặc diff v1. Git cung cấp dấu mốc để người chấm tái kiểm.

[Chương 1, slide 4-8][slide-4] · [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

## CP3 · Đề xuất và khóa một ứng viên

1. Đọc `harness/proposals.py` (schema, bộ đọc JSON và hàm ghi diff được cấp sẵn), rồi hoàn thiện hai hàm trong `starter/propose.py`. Proposer nhận tối đa 3 card dev đã rút gọn cùng cấu hình v0. Mỗi ứng viên đổi một bề mặt, nhờ đó có thể gắn kết quả với thay đổi cụ thể.
2. Mode mock không có model đề xuất, nên ý tưởng là của người học. `init-report` đã tạo `submission/idea.json`. Điền các trường sau từ trace dev.
   - `target_cluster`: khóa cụm trong `results/failure_clusters.json`.
   - `hypothesis`: giả thuyết về nguyên nhân.
   - `lesson`: một đến ba câu tiếng Anh sẽ được nối vào cuối prompt v0. Mỗi câu phải dẫn được về một hợp đồng đọc thấy trong `tasks/dev/<task_id>/issue.md` hoặc source dev.
   - `evidence_task_ids`: ít nhất 2 `task_id` trượt thuộc cụm đã chọn.
   - `predicted_delta_pp`, `predicted_token_change_pct`: hai số dự đoán trước khi đo.

   Mock chỉ bọc các trường này thành đề xuất JSON. Mô hình mock chấm bằng cách so từ khóa theo họ tác vụ, nên cách diễn đạt có ảnh hưởng và kết quả REJECT là bình thường. Không đọc `harness/llm_mock.py`, `patches.json` hoặc `evaluator/` để viết `lesson` ([RULES](RULES.md)). Ở mode live, model viết đề xuất và `idea.json` không được dùng.
3. Chạy `python run.py propose`, đọc `candidates/v1.diff` và hai dự đoán trong `results/candidate.json`. Muốn sửa trước khi khóa, xóa `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, sửa `idea.json` rồi chạy lại. Nếu sửa tay ứng viên, đồng bộ diff cùng metadata, đặt `edited_by_human: true` và giải thích trong báo cáo.
4. Chạy `python run.py lock`, kiểm tra `python run.py check CP3` và commit `CP3: candidate locked` với `submission/idea.json`, ứng viên, diff, metadata và lock. Hai dự đoán được khóa cùng snapshot trước phép đo. Sau khi đã xem kết quả val, không viết lại ứng viên trên workspace này.
5. Khi kẹt, kiểm hợp đồng messages và schema Proposal bằng fixture CP3. Đường rút gọn là `python run.py lock --candidate example_v1` trong workspace chưa có ứng viên v1, diff, candidate metadata hoặc lock. Lệnh sinh diff và metadata có `used_example: true`. Bỏ qua việc triển khai proposer khi dùng đường này và tiếp tục CP4–CP6. Guard vẫn phải hoạt động.

[Chương 2, slide 14-20][slide-14] · [Chương 4, slide 34-35][slide-34] · [Chương 5, slide 45-48][slide-45] · [Thực hành, slide 95][slide-95]

## CP4 · Đo theo cặp và quyết định

1. Hoàn thiện `starter/gate.py` (bootstrap CI đã cấp sẵn) và chạy `python -m pytest -q tests/test_cp4_gate.py`. Khi kẹt, bắt đầu từ bảng 2×2 trong [STATS](docs/STATS.md). Phân biệt bằng chứng hỏng, có mã 2, với bằng chứng hợp lệ dưới ngưỡng, có mã 1.
2. Sau commit CP3, chạy `python run.py val --version v1`. Lệnh tự sinh cả hai trace val. Xen kẽ trên từng task để giữ điều kiện đo chung và giảm ảnh hưởng thứ tự. Nếu chỉ xem baseline riêng, `python run.py val --version v0` sẽ ghi đè trace v0-val và vô hiệu hóa báo cáo gate. Khi đã có cặp hoàn chỉnh, chạy lại `gate` từ cùng hai tệp để tái kiểm.
3. Chạy `python run.py gate` và ghi lại mã thoát. Mở `results/gate_report.json` và kiểm đủ 40 cặp, b, c, hồi quy protected, p, CI, Δtoken và mọi lý do. Chạy lại gate cần sinh cùng quyết định, số liệu và mã thoát. Sau đó `python run.py check CP4` mới in `ĐẠT`.
4. Commit `CP4: paired evaluation` cùng trace val và gate report. Nếu val dừng giữa chừng, dùng [hướng dẫn xử lý sự cố](docs/TROUBLESHOOTING.md) để khôi phục một lượt đo hợp lệ.

[Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

## CP5 · Release có duyệt và rollback

1. Hoàn thiện hai hàm trong `starter/registry.py`, dùng hợp đồng của `harness/registry_ops.py` và chạy `python run.py check CP5`. Khi kẹt, xác định điều kiện nào phải hoàn tất trước khi đổi ACTIVE.
2. Nếu gate ACCEPT, chạy `python run.py release --approve`. Với REJECT, giữ ACTIVE ở v0 và chuyển sang diễn tập. Với ERROR, xử lý bằng chứng tại CP4.
3. Chạy `python run.py rollback-drill` với cả ACCEPT và REJECT hợp lệ. Kiểm smoke 3/3, checksum state khôi phục và kết quả chặn snapshot không tương thích. Diễn tập chứng minh khả năng phục hồi ngay cả khi không phát hành ứng viên.
4. Chạy `python run.py freeze` sau commit CP4, rồi commit `CP5: rollback and freeze`. Freeze ghi snapshot thực sự đang active và SHA để giảng viên chạy held-out.

[Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

### Bài tập thêm, không tính điểm: nhìn một REJECT

Trong một bản sao workspace sau commit CP2 (chưa có ứng viên), chạy `python run.py propose --direction weak` hoặc `--direction overgeneral`, rồi `lock`, `val --version v1`, `gate`. Hai đề xuất soạn sẵn này chỉ dùng làm đối chứng ở mode mock, không dùng để nộp.

## CP6 · Nộp dữ liệu và lập luận

1. Chạy `python run.py export-cache` để có cache tái kiểm. Chạy `python run.py report-tables` để tạo bảng từ JSON và tránh lỗi chép số.
2. Điền hai tệp trong `submission/`. So dự đoán với số đo và truy nguyên flip theo họ. Đánh dấu held-out **CHƯA ĐO** khi chưa nhận kết quả.
3. Chạy `python run.py check CP6`, `python run.py submit-check` và `python evaluate.py`. Commit `CP6: decision report` cùng bằng chứng, rồi theo [SUBMISSION](SUBMISSION.md). Khi kẹt, đối chiếu danh sách tệp thiếu với checkpoint tạo ra tệp.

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
