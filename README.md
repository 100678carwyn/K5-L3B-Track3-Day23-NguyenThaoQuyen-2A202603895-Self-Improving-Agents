# Lab 23 · Cổng cải thiện cho bugfix agent

**Mã lab** `t3d23` · **Hình thức** Cá nhân

## Bạn sẽ làm gì

Một công ty phân phối thiết bị văn phòng có thư viện Python nội bộ `minilib`. Bugfix agent của họ thường sửa được lỗi được báo, nhưng bỏ sót trường hợp biên.

Bạn xây một "cổng" để cải thiện agent này một cách an toàn:

1. Đọc trace trên tập `dev`, đề xuất **đúng một** thay đổi.
2. Kiểm tra thay đổi đó trên tập `val` riêng, theo ngưỡng đã chốt trước.
3. Diễn tập khôi phục cả cấu hình lẫn trạng thái.

[Sơ đồ các task và ba tầng](assets/lab-map.svg)

## Từ cần biết

| Từ | Nghĩa |
|---|---|
| Agent `v0`, `v1` | `v0` là bản gốc, `v1` là bản bạn đề xuất (ứng viên) |
| Trace | Nhật ký agent chạy từng tác vụ |
| `dev`, `val`, held-out | Tập để tìm lỗi, tập để chấm quyết định, tập ẩn của giảng viên |
| Guard | Bộ chặn ứng viên sửa sai chỗ hoặc gian lận |
| Trap | Ứng viên "bẫy" dùng để thử guard |
| Gate | Bước so `v0` với `v1` rồi trả `ACCEPT`, `REJECT` hoặc `ERROR` |
| b, c | Số bài `v1` làm đạt thêm (b) và làm hỏng so với `v0` (c, còn gọi là hồi quy) |
| p, CI | Giá trị kiểm định và khoảng tin cậy, xem [STATS](docs/STATS.md) |
| Release, rollback | Đưa bản mới vào dùng, quay về bản cũ |
| `ACTIVE` | Con trỏ tới phiên bản đang dùng |
| Smoke | 3 bài kiểm tra nhanh |
| Mock | Chạy offline với model giả lập, kết quả lặp lại được |

## Thời lượng và điểm

- Dự kiến **210 phút**: 15 phút chuẩn bị, 120 phút trên lớp, khoảng 75 phút sau buổi.
- Người mới có thể cần khoảng 4 giờ. Thời lượng chưa được đo trên học viên thật.
- Đọc tài liệu theo từng mốc, không cần đọc hết trước buổi.
- Phần core chạy offline ở mode `mock`, tốn 0 USD.

| Nhóm năng lực | Điểm |
|---|---:|
| Phạm vi | 25 |
| Tái lập | 35 |
| Đúng ngưỡng | 40 |
| Core | 100 |

Tính theo cách chấm, 100 điểm này gồm 85 điểm **D** (chấm tự động, R1–R9) và 15 điểm **J** (người chấm, R10, thuộc nhóm đúng ngưỡng). Bonus tối đa 10, điểm cuối tối đa 100. Xem [RUBRIC](RUBRIC.md).

## Mục tiêu học tập

| Mục tiêu | Làm được | Đo bằng | Mức đạt |
|---|---|---|---|
| O1 | Gom lỗi lặp của v0 từ trace dev | `results/failure_clusters.json` | Có ≥ 1 cụm, mỗi cụm ≥ 3 tác vụ và ≥ 2 event `test_result` |
| O2 | Tạo và khóa một ứng viên có dự đoán | `candidates/v1.diff`, `results/candidate.json`, `results/lock.json` | Guard PASS, đổi đúng 1 tệp cấu hình, có dự đoán Δpass và Δtoken |
| O3 | Chặn thay đổi ngoài phạm vi | Kết quả chấm guard | Chặn ≥ 7/8 trap ẩn, chấp nhận cả 3 ứng viên hợp lệ ẩn |
| O4 | So theo cặp và quyết định theo ngưỡng đã khóa | `results/gate_report.json`, mã thoát gate | b, c, p, CI và quyết định khớp bộ chấm. Bằng chứng lỗi thì trả mã 2 |
| O5 | Khôi phục v0 cùng state và chạy smoke | `results/rollback.json` | `ACTIVE` là v0, smoke 3/3, checksum state khớp snapshot v0 |

## Đọc theo thứ tự

1. Cài đặt: [SETUP](SETUP.md), [ENVIRONMENT](ENVIRONMENT.md).
2. Làm bài: [GUIDE](GUIDE.md), [CHECKPOINTS](CHECKPOINTS.md), [CONTRACTS](docs/CONTRACTS.md) (quy định tệp và hàm).
3. Trước khi nộp: [RUBRIC](RUBRIC.md), [RULES](RULES.md), [SUBMISSION](SUBMISSION.md).

## Bắt đầu nhanh

Trước buổi học, cài môi trường theo [SETUP](SETUP.md). Sau lần tải đầu tiên, core chạy được khi không có mạng. Kích hoạt môi trường rồi chạy từ gốc repo của bạn:

```text
python run.py preflight
python run.py test
python run.py init-report
python run.py check CP0
```

- `preflight` kiểm tra môi trường và dữ liệu đầu vào.
- `test` kiểm tra hạ tầng. Test gắn nhãn `todo` **sẽ đỏ** cho đến khi bạn viết xong hàm tương ứng.
- `check CP0` chạy v0 trên tập dev để làm mốc so sánh (baseline).

## Các bước

Liên kết slide chỉ mở được trong cây tài liệu khóa học. Nếu dùng repo riêng, tra số slide trong deck T3 Day 23 trên LMS.

| Mốc | Phút | Việc và lý do | Deck |
|---|---:|---|---|
| CP0 · T0 | 15 | Kiểm tra môi trường, chạy mock để có kết quả offline lặp lại được | [Chương 1, slide 4-8][slide-4], [slide 93][slide-93] |
| CP1 · T1 | 30 | Gom lỗi từ dev để giả thuyết có bằng chứng | [Chương 2, slide 14-20][slide-14], [slide 94][slide-94] |
| CP2 · T2 | 40 | Chốt ngưỡng và viết guard để giới hạn chỗ được sửa | [Chương 1, slide 4-8][slide-4], [Chương 3, slide 25-29][slide-25], [Chương 8, slide 85-88][slide-85] |
| CP3 · T3 | 35 | Đề xuất một thay đổi, ghi dự đoán, khóa trước khi đo | [Chương 2, slide 14-20][slide-14], [Chương 4, slide 34-35][slide-34], [Chương 5, slide 45-48][slide-45], [slide 95][slide-95] |
| CP4 · T4 | 40 | So hai bản trên cùng tác vụ để thấy đúng tác động của thay đổi | [Chương 3, slide 25-29][slide-25], [Chương 8, slide 85-88][slide-85], [slide 96][slide-96] |
| CP5 · T5 | 25 | Thử release và rollback để chứng minh khôi phục được state | [Chương 8, slide 85-88][slide-85], [slide 96][slide-96] |
| CP6 · T6 | 25 | Sinh bảng từ JSON, viết lập luận để người chấm kiểm lại | [Slide 97][slide-97] |

**Bị chậm?** Dùng ứng viên mẫu ở CP3 (mất 7 điểm R2) rồi làm tiếp CP4–CP6 theo [CHECKPOINTS](CHECKPOINTS.md).

## Cấu trúc repo

| Thành phần | Vai trò |
|---|---|
| `starter/` | Phần bạn viết: gom lỗi, guard, proposer, gate, registry |
| `harness/`, `evaluator/` | Chạy agent và chấm độc lập. `harness/` cấp sẵn bộ đọc JSON đề xuất và bootstrap CI |
| `tasks/`, `tests/` | Tác vụ tự sinh, dữ liệu mẫu (fixture) và test công khai |
| `versions/`, `candidates/` | Snapshot v0, con trỏ `ACTIVE`, ứng viên |
| `results/`, `submission/` | Bằng chứng cho máy đọc và phần lập luận của bạn |
| `run.py`, `evaluate.py` | Lệnh chạy và tự chấm công khai |

## Quy định và nộp bài

- Chỉ sửa các tệp được phép. `REJECT` đúng vẫn có thể đạt điểm tối đa. Xem [RULES](RULES.md).
- Nộp những gì, nộp thế nào: [SUBMISSION](SUBMISSION.md).
- Gặp lỗi: [TROUBLESHOOTING](docs/TROUBLESHOOTING.md).

## Liên kết với các ngày khác

- T3 Day 22 giới thiệu reward kiểm chứng được và reward hacking (tối ưu lệch mục tiêu). Lab này dùng evaluator làm phép đo, thêm guard, lock và kiểm tra toàn vẹn quanh vòng lặp.
- Gateway của T2 Day 23 dùng được làm endpoint OpenAI-compatible ở mode live. Xem [cấu hình](ENVIRONMENT.md).
- Các bài Track 3 sau và capstone kế thừa: `ACCEPT/REJECT/ERROR`, khóa trước khi đo, rollback kèm state. Việc tích hợp với scaffold ngày 24–30 chưa được kiểm chứng.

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
