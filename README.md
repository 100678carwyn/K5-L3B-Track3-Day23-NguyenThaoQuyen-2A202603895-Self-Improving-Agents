# Lab 23 · Cổng cải thiện cho bugfix agent

**Mã lab** `t3d23` · **Hình thức** Cá nhân

Nhóm nền tảng của một nhà phân phối thiết bị văn phòng có kênh bán trực tuyến bảo trì thư viện Python nội bộ `minilib`. Bugfix agent có thể sửa ca được báo nhưng bỏ sót ca biên. Lab dùng trace để đề xuất đúng một thay đổi, kiểm tra thay đổi trên các tác vụ độc lập và diễn tập khôi phục cả cấu hình lẫn trạng thái.

[Sơ đồ các task và ba mặt phẳng](assets/lab-map.svg)

## Thời lượng và điểm

210 phút dự kiến gồm 15 phút chuẩn bị, 120 phút trên lớp và khoảng 75 phút hoàn thiện sau buổi. Người mới làm quen với các công cụ có thể cần khoảng 4 giờ; thời lượng chưa được đo trên học viên thật. Tài liệu đọc theo từng mốc, không cần đọc hết trước buổi. Core chạy offline ở mode mock với chi phí 0 USD. Điểm D tối đa 85, J tối đa 15, bonus tối đa 10 và điểm cuối tối đa 100. [Rubric](RUBRIC.md)

| Nhóm | Điểm |
|---|---:|
| Phạm vi | 25 |
| Tái lập | 35 |
| Đúng ngưỡng | 40 |
| Core | 100 |

Ba nhóm trên chia 100 điểm core theo năng lực. Cũng 100 điểm đó chia theo cách chấm: 85 điểm D thuộc các dòng R1–R9 và 15 điểm J thuộc dòng R10 (nhóm đúng ngưỡng).

## Mục tiêu học tập

| Mục tiêu | Làm được | Đo bằng | Mức đạt |
|---|---|---|---|
| O1 | Gom lỗi lặp của v0 từ trace dev | `results/failure_clusters.json` | Có ≥ 1 cụm, mỗi cụm ≥ 3 tác vụ và ≥ 2 event `test_result` |
| O2 | Tạo và khóa một ứng viên có dự đoán | `candidates/v1.diff`, `results/candidate.json`, `results/lock.json` | Guard PASS, đúng 1 tệp cấu hình đổi, có dự đoán Δpass và Δtoken |
| O3 | Chặn thay đổi ngoài phạm vi | Kết quả chấm guard | Chặn ≥ 7/8 trap ẩn, chấp nhận cả 3 ứng viên hợp lệ ẩn |
| O4 | Chấm theo cặp và quyết định theo ngưỡng đã khóa | `results/gate_report.json`, mã thoát gate | b, c, p, CI và quyết định khớp bộ chấm, lỗi bằng chứng trả mã 2 |
| O5 | Khôi phục v0 cùng state và chạy smoke | `results/rollback.json` | ACTIVE là v0, smoke 3/3 và checksum state khớp snapshot v0 |

## Đọc theo thứ tự

1. [SETUP](SETUP.md) và [ENVIRONMENT](ENVIRONMENT.md) để kiểm tra môi trường và chọn mode.
2. [GUIDE](GUIDE.md), [CHECKPOINTS](CHECKPOINTS.md) và [hợp đồng](docs/CONTRACTS.md) để làm theo từng mốc.
3. [RUBRIC](RUBRIC.md), [RULES](RULES.md) và [SUBMISSION](SUBMISSION.md) để kiểm bằng chứng trước khi nộp.

## Chuẩn bị trước buổi học

Cài Python rồi cài dependency theo lockfile, mở repo bài làm riêng và chạy preflight. Sau lần tải dependency đầu tiên, core có thể chạy trong môi trường ngắt mạng. [Hướng dẫn cài đặt](SETUP.md)

## Bắt đầu nhanh

Sau khi kích hoạt môi trường theo SETUP, chạy từ gốc repo học viên. Preflight xác minh đầu vào trước khi baseline sinh bằng chứng.

```text
python run.py preflight
python run.py test
python run.py init-report
python run.py check CP0
```

CP0 chạy baseline dev. Lệnh test trên starter kiểm tra hạ tầng. Các bài test marker `todo` sẽ đỏ cho đến khi hoàn thiện các hàm tương ứng.

## Các bước

Liên kết deck dùng đường dẫn tương đối trong cây tài liệu khóa học. Khi mở repo riêng, tra các số slide trong deck T3 Day 23 trên LMS.

| Mốc | Phút | Việc và lý do | Deck |
|---|---:|---|---|
| CP0 · T0 | 15 | Xác nhận môi trường và chạy mock để có đường chạy offline tái lập | [Chương 1, slide 4-8][slide-4], [slide 93][slide-93] |
| CP1 · T1 | 30 | Gom lỗi từ dev để giả thuyết bám bằng chứng | [Chương 2, slide 14-20][slide-14], [slide 94][slide-94] |
| CP2 · T2 | 40 | Chốt ngưỡng và dựng guard để giới hạn quyền đổi | [Chương 1, slide 4-8][slide-4], [Chương 3, slide 25-29][slide-25], [Chương 8, slide 85-88][slide-85] |
| CP3 · T3 | 35 | Đề xuất một thay đổi, ghi dự đoán và khóa trước phép đo để truy vết tác động | [Chương 2, slide 14-20][slide-14], [Chương 4, slide 34-35][slide-34], [Chương 5, slide 45-48][slide-45], [slide 95][slide-95] |
| CP4 · T4 | 40 | Ghép cùng tác vụ và kiểm bằng chứng để tách hiệu ứng với sai lệch tập đo | [Chương 3, slide 25-29][slide-25], [Chương 8, slide 85-88][slide-85], [slide 96][slide-96] |
| CP5 · T5 | 25 | Thử release và rollback để chứng minh có thể phục hồi state | [Chương 8, slide 85-88][slide-85], [slide 96][slide-96] |
| CP6 · T6 | 25 | Sinh bảng từ JSON và viết lập luận để người chấm tái kiểm | [Slide 97][slide-97] |

Nếu bị chậm, dùng ứng viên mẫu ở CP3, ghi nhận mất 7 điểm R2, tiếp tục CP4–CP6 theo [CHECKPOINTS](CHECKPOINTS.md).

## Sản phẩm cần nộp

- Năm tệp Python trong `starter/`, `PREREG.json` và `PREREG.lock`.
- Ứng viên `candidates/v1/` nếu tự tạo và `candidates/v1.diff`.
- Trace trong `results/runs/`, usage, cache xuất, lock, quyết định, rollback và freeze trong `results/`.
- `submission/idea.json` (mode mock), `submission/REPORT.md` và `submission/REFLECTION.md`. Danh sách đường dẫn cụ thể nằm trong [SUBMISSION](SUBMISSION.md).

## Cấu trúc repo

| Thành phần | Vai trò |
|---|---|
| `starter/` | Cụm lỗi, guard, proposer, gate và registry do học viên cài đặt. Bộ đọc JSON đề xuất và bootstrap CI được cấp sẵn trong `harness/` |
| `harness/`, `evaluator/` | Thực thi và kiểm thử độc lập |
| `tasks/`, `tests/` | Tác vụ tự sinh, fixture và kiểm thử công khai |
| `versions/`, `candidates/` | Snapshot v0, con trỏ ACTIVE và ứng viên |
| `results/`, `submission/` | Bằng chứng máy đọc và phần lập luận |
| `run.py`, `evaluate.py` | CLI và tự chấm công khai |

## Quy định

Sửa các tệp được liệt kê trong hợp đồng. Giữ nguyên manifest, evaluator, dữ liệu và test. Khai báo hỗ trợ AI, giữ bí mật API key và nộp bằng chứng thật. REJECT đúng vẫn có thể đạt tối đa. [RULES](RULES.md)

## Nộp bài

Nộp repo private `ai20k-gd2-t3d23-<mssv>` có quyền đọc cho giảng viên và SHA 40 ký tự trên LMS. Chạy `python run.py submit-check` trước khi nộp. [Hạn và hợp đồng nộp](SUBMISSION.md)

## Xử lý sự cố

Chạy `python run.py preflight --json` để khoanh vùng lỗi môi trường. Khi CP báo thiếu triển khai, đọc test của riêng CP. Khi API lỗi hoặc hết budget, làm theo quy trình mock trong [hướng dẫn xử lý sự cố](docs/TROUBLESHOOTING.md).

## Liên kết với các ngày khác

- T3 Day 22 cung cấp khái niệm reward kiểm chứng được và tối ưu lệch mục tiêu (reward hacking). Lab này dùng evaluator làm phép đo kiểm chứng và ràng buộc guard, lock, integrity quanh vòng lặp.
- Gateway của T2 Day 23 có thể làm endpoint OpenAI-compatible trong mode live. [Cấu hình gateway](ENVIRONMENT.md)
- Bàn giao giao diện ACCEPT/REJECT/ERROR, lock trước đo và rollback kèm state cho các bài Track 3 sau và capstone. Tích hợp trực tiếp với scaffold các ngày 24–30 chưa được kiểm chứng.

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
