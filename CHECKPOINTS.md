# Checkpoint và commit

Thời gian theo tổng 210 phút dự kiến. CP0 làm trước buổi, lớp đi qua CP1–CP3 và bắt đầu CP4 (phút 15–135), phần còn lại hoàn thiện sau buổi. Các commit ghi thứ tự bằng chứng. [Hướng dẫn thao tác](GUIDE.md)

## CP0 · T0 · 15 phút (0–15)

- **Cần làm.** Cài môi trường, tạo hai tệp báo cáo và chạy baseline dev mock.
- **Sản phẩm.** `results/preflight.json`, `results/runs/v0-dev.jsonl`.
- **Cần hiểu.** Hash bảo vệ đầu vào và mock cho phép tái kiểm offline.
- **Tự kiểm tra.** `python run.py check CP0` in `ĐẠT`, preflight ghi `frozen_ok: true` và trace có 20 dòng đúng schema.
- **Commit** `CP0: mock setup`. [Chương 1, slide 4-8][slide-4] · [slide 93][slide-93]

## CP1 · T1 · 30 phút (15–45)

- **Cần làm.** Viết hai hàm analyze, chạy `python run.py analyze` và điền giả thuyết cho cụm đã chọn.
- **Sản phẩm.** `starter/analyze.py`, `results/failure_clusters.json`, trace dev từ CP0.
- **Cần hiểu.** Nhiều tác vụ trượt cùng kiểu tạo bằng chứng cho một thay đổi bám nguyên nhân.
- **Tự kiểm tra.** `python run.py check CP1` in `ĐẠT`, mốc này cũng đòi `failure_clusters.json` có ít nhất một `hypothesis` đã điền. Trace cùng hash v0 và có ít nhất một cụm dev với ≥ 3 tác vụ, ≥ 2 event thật.
- **Commit** `CP1: dev failure clusters`. [Chương 2, slide 14-20][slide-14] · [slide 94][slide-94]

## CP2 · T2 · 40 phút (45–85)

- **Cần làm.** Chốt ngưỡng, chạy `python run.py prereg lock`, cài guard.
- **Sản phẩm.** `PREREG.json`, `PREREG.lock`, `starter/guard.py`.
- **Cần hiểu.** Ngưỡng đã đăng ký trước (preregistration) ngăn đổi chuẩn theo kết quả. Guard bảo vệ bề mặt thay đổi.
- **Tự kiểm tra.** `python run.py prereg verify` trả 0 và `python run.py check CP2` in `ĐẠT`. Sáu trap công khai bị chặn đúng mã, hai ứng viên hợp lệ qua.
- **Commit** `CP2: prereg` trước khi tạo v1. [Chương 1, slide 4-8][slide-4] · [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

## CP3 · T3 · 35 phút (85–120)

- **Cần làm.** Viết hai hàm proposer, điền `submission/idea.json`, chạy `python run.py propose` rồi `python run.py lock`.
- **Sản phẩm.** `starter/propose.py`, `submission/idea.json`, `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, `results/lock.json`.
- **Cần hiểu.** Một thay đổi có dự đoán kiểm chứng được. Lock giữ ứng viên và dự đoán cố định trước val.
- **Tự kiểm tra.** `python run.py check CP3` in `ĐẠT` ở đường đầy đủ. Lệnh lock trả 0, diff chạm một tệp, metadata có hai dự đoán hữu hạn. Tiêu chí lock và metadata vẫn áp dụng ở đường mẫu.
- **Commit** `CP3: candidate locked` trước khi chạy val v1. [Chương 2, slide 14-20][slide-14] · [Chương 4, slide 34-35][slide-34] · [Chương 5, slide 45-48][slide-45] · [slide 95][slide-95]

## CP4 · T4 · 40 phút (120–160)

- **Cần làm.** Viết gate và chạy `python run.py val --version v1` để sinh hai nhánh cùng lượt.
- **Sản phẩm.** `starter/gate.py`, `results/runs/v0-val.jsonl`, `results/runs/v1-val.jsonl`, `results/gate_report.json`.
- **Cần hiểu.** Cặp cố định hỗ trợ quy tác động về ứng viên. Integrity quyết định bằng chứng có thể dùng hay không.
- **Tự kiểm tra.** `python run.py check CP4` in `ĐẠT` sau khi đã có `gate_report.json` trên 40 cặp. Chạy `python run.py gate` hai lần cho cùng JSON, đủ 40 cặp, exit 0 ACCEPT hoặc 1 REJECT. Ca bằng chứng lỗi trong fixture cho exit 2.
- **Commit** `CP4: paired evaluation`. [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [slide 96][slide-96]

## CP5 · T5 · 25 phút (160–185)

- **Cần làm.** Cài registry, release nếu ACCEPT, luôn diễn tập rollback. Chạy `python run.py freeze` sau commit CP4.
- **Sản phẩm.** `starter/registry.py`, `results/rollback.json`, `results/FREEZE.json`. Thêm `results/release.json` nếu phát hành.
- **Cần hiểu.** Quay lại đúng phiên bản cần cả state tương thích và smoke test.
- **Tự kiểm tra.** `python run.py check CP5` in `ĐẠT`, `python run.py rollback-drill` trả 0. Biên bản ghi v0, smoke 3/3, state khôi phục và snapshot sai bị chặn. `FREEZE.commit` là SHA tổ tiên của HEAD sau commit CP5.
- **Commit** `CP5: rollback and freeze`. [Chương 8, slide 85-88][slide-85] · [slide 96][slide-96]

## CP6 · T6 · 25 phút (185–210)

- **Cần làm.** Xuất cache, sinh bảng bằng `python run.py report-tables`, điền báo cáo và phản tư.
- **Sản phẩm.** `submission/REPORT.md`, `submission/REFLECTION.md`, `results/llm_usage.jsonl` và `results/llm_cache/`.
- **Cần hiểu.** Bảng có thể sinh lại giúp đối chiếu số và lý do quyết định.
- **Tự kiểm tra.** `python run.py check CP6` và `python run.py submit-check` in `SẴN SÀNG NỘP (không phải điểm chính thức)`. Bảng khớp JSON, không còn ô trống theo mẫu và không có key.
- **Commit** `CP6: decision report`. [Slide 97][slide-97]

## Nếu bị chậm

Sau CP2, dùng `python run.py lock --candidate example_v1` khi workspace chưa có sản phẩm của đề xuất v1. Giữ `used_example: true` do lệnh ghi, commit CP3 và tiếp tục CP4–CP6. Dòng R2 mất 7 điểm. Các fixture theo từng mốc dùng được khi chưa có trace hoặc ứng viên của mốc trước. [Đường mẫu trong GUIDE](GUIDE.md#cp3--đề-xuất-và-khóa-một-ứng-viên)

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
