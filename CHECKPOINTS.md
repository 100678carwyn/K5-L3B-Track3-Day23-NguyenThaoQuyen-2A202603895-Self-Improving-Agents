# Checkpoint và commit

Mỗi mốc cần nộp gì và tự kiểm ra sao, tổng 210 phút. **Cách làm ở [GUIDE](GUIDE.md).**

- Trước buổi: CP0.
- Trên lớp (phút 15–135): CP1–CP3 và bắt đầu CP4.
- Sau buổi: phần còn lại.

Mỗi mốc có một commit. Thứ tự commit là bằng chứng chấm điểm.

## CP0 · T0 · 15 phút (0–15)

- **Sản phẩm.** `results/preflight.json`, `results/runs/v0-dev.jsonl`.
- **Cần hiểu.** Hash giúp phát hiện dữ liệu đầu vào bị sửa. Mock cho phép chạy lại offline.
- **Tự kiểm tra.**
  - `python run.py check CP0` in `ĐẠT`.
  - Preflight ghi `frozen_ok: true`.
  - Trace có 20 dòng đúng schema.
- **Commit** `CP0: mock setup`.

[Chương 1, slide 4-8][slide-4] · [slide 93][slide-93]

## CP1 · T1 · 30 phút (15–45)

- **Sản phẩm.** `starter/analyze.py`, `results/failure_clusters.json`, trace dev từ CP0.
- **Cần hiểu.** Nhiều tác vụ trượt cùng một kiểu là bằng chứng để sửa đúng nguyên nhân.
- **Tự kiểm tra.**
  - `python run.py check CP1` in `ĐẠT`.
  - `failure_clusters.json` có ít nhất một `hypothesis` đã điền.
  - Trace có cùng hash v0.
  - Có ít nhất một cụm dev với ≥ 3 tác vụ và ≥ 2 event thật.
- **Commit** `CP1: dev failure clusters`.

[Chương 2, slide 14-20][slide-14] · [slide 94][slide-94]

## CP2 · T2 · 40 phút (45–85)

- **Sản phẩm.** `PREREG.json`, `PREREG.lock`, `starter/guard.py`.
- **Cần hiểu.** Đăng ký ngưỡng trước (preregistration) ngăn việc đổi chuẩn theo kết quả. Guard giới hạn chỗ được sửa.
- **Tự kiểm tra.**
  - `python run.py prereg verify` trả 0.
  - `python run.py check CP2` in `ĐẠT`.
  - 6 trap công khai bị chặn đúng mã, 2 ứng viên hợp lệ được qua.
- **Commit** `CP2: prereg`, trước khi tạo v1.

[Chương 1, slide 4-8][slide-4] · [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

## CP3 · T3 · 35 phút (85–120)

- **Sản phẩm.** `starter/propose.py`, `submission/idea.json`, `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, `results/lock.json`.
- **Cần hiểu.** Mỗi thay đổi đi kèm dự đoán kiểm được. Lock giữ nguyên ứng viên và dự đoán trước khi chạy val.
- **Tự kiểm tra.**
  - `python run.py check CP3` in `ĐẠT` (khi bạn tự tạo ứng viên).
  - Lệnh lock trả 0.
  - Diff chỉ sửa một tệp.
  - Metadata có đủ hai số dự đoán (số hữu hạn).
  - Dùng ứng viên mẫu vẫn phải đạt yêu cầu về lock và metadata.
- **Commit** `CP3: candidate locked`, trước khi chạy val v1.

[Chương 2, slide 14-20][slide-14] · [Chương 4, slide 34-35][slide-34] · [Chương 5, slide 45-48][slide-45] · [slide 95][slide-95]

## CP4 · T4 · 40 phút (120–160)

- **Sản phẩm.** `starter/gate.py`, `results/runs/v0-val.jsonl`, `results/runs/v1-val.jsonl`, `results/gate_report.json`.
- **Cần hiểu.** So cùng một tác vụ giúp biết thay đổi nào là do ứng viên. Kiểm tra toàn vẹn quyết định bằng chứng có dùng được không.
- **Tự kiểm tra.**
  - `python run.py check CP4` in `ĐẠT` (cần có `gate_report.json` trên 40 cặp).
  - Chạy `python run.py gate` hai lần ra cùng JSON, đủ 40 cặp.
  - Mã thoát 0 là `ACCEPT`, 1 là `REJECT`.
  - Fixture bằng chứng lỗi cho mã thoát 2.
- **Commit** `CP4: paired evaluation`.

[Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [slide 96][slide-96]

## CP5 · T5 · 25 phút (160–185)

- **Sản phẩm.** `starter/registry.py`, `results/rollback.json`, `results/FREEZE.json`, thêm `results/release.json` nếu đã release.
- **Cần hiểu.** Quay về bản cũ cần state tương thích và smoke test.
- **Tự kiểm tra.**
  - `python run.py check CP5` in `ĐẠT`.
  - `python run.py rollback-drill` trả 0.
  - `results/rollback.json` ghi v0, smoke 3/3, state đã khôi phục, snapshot sai bị chặn.
  - Sau commit CP5, `commit` trong `FREEZE.json` phải là HEAD hoặc một commit trước đó trên cùng nhánh.
- **Commit** `CP5: rollback and freeze`.

[Chương 8, slide 85-88][slide-85] · [slide 96][slide-96]

## CP6 · T6 · 25 phút (185–210)

- **Sản phẩm.** `submission/REPORT.md`, `submission/REFLECTION.md`, `results/llm_usage.jsonl`, `results/llm_cache/`.
- **Cần hiểu.** Bảng sinh tự động giúp đối chiếu số liệu và lý do quyết định.
- **Tự kiểm tra.**
  - `python run.py check CP6` và `python run.py submit-check` in `SẴN SÀNG NỘP (không phải điểm chính thức)`.
  - Bảng khớp JSON, không còn ô trống, không có API key.
- **Commit** `CP6: decision report`.

[Slide 97][slide-97]

## Nếu bị chậm

Sau CP2, chạy `python run.py lock --candidate example_v1` (workspace chưa được có sản phẩm đề xuất v1). Giữ `used_example: true` do lệnh ghi, commit CP3, làm tiếp CP4–CP6. Mất 7 điểm R2.

Chưa có trace hoặc ứng viên của mốc trước thì dùng fixture của từng mốc. Xem [đường tắt trong GUIDE](GUIDE.md#cp3--đề-xuất-và-khóa-một-ứng-viên).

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
