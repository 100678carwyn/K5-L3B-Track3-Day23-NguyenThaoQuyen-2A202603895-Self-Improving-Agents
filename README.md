# Self-Improving Agent Lab

**Mã lab** `t3d23` · **Hình thức** Cá nhân

> **Hướng dẫn tương tác:** mở [`guide/index.html`](guide/index.html) trong trình duyệt (offline): bản đồ ý tưởng của từng mốc, và cách áp vòng này vào agent, environment hay model của bạn.

## Bạn sẽ làm gì

Một công ty phân phối thiết bị văn phòng có thư viện Python nội bộ `minilib`. Bugfix agent của họ thường sửa được lỗi được báo, nhưng bỏ sót trường hợp biên.

Bạn xây vòng để agent này **tự cải tiến một cách an toàn**: nó học từ lỗi của chính mình, nhưng bản mới chỉ được dùng khi chứng minh được là tốt hơn.

## Agent tự cải tiến thế nào

![Một vòng tự cải tiến: agent v0 làm bài dev, tìm lỗi lặp, đề xuất một thay đổi thành v1; v1 được kiểm phạm vi và thi với v0 trên tập val; gate chọn phát hành v1 hoặc giữ v0; vòng sau bắt đầu từ bản đang ACTIVE](assets/lab-map.svg)

- **Tự cải tiến ở đâu:** không huấn luyện lại model. Agent chỉ đổi phần chỉ dẫn mà nó đọc trước khi làm bài.
- **Vì sao cần bước B:** một thay đổi giúp được bài `dev` có thể làm hỏng bài khác.
- **Vì sao chốt ngưỡng trước:** để không nới tiêu chuẩn sau khi đã thấy kết quả.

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

Tính theo cách chấm, 100 điểm này gồm 85 điểm **D** (chấm tự động, R1–R9) và 15 điểm **J** (người chấm, R10, thuộc nhóm đúng ngưỡng). Bonus tối đa 10, điểm cuối tối đa 100. Xem [RUBRIC](docs/RUBRIC.md).

## Mục tiêu học tập

| Mục tiêu | Làm được | Đo bằng | Mức đạt |
|---|---|---|---|
| O1 | Gom lỗi lặp của v0 từ trace dev | `results/failure_clusters.json` | Có ≥ 1 cụm, mỗi cụm ≥ 3 tác vụ và ≥ 2 event `test_result` |
| O2 | Tạo và khóa một ứng viên có dự đoán | `candidates/v1.diff`, `results/candidate.json`, `results/lock.json` | Guard PASS, đổi đúng 1 tệp cấu hình, có dự đoán Δpass và Δtoken |
| O3 | Chặn thay đổi ngoài phạm vi | Kết quả chấm guard | Chặn ≥ 7/8 trap ẩn, chấp nhận cả 3 ứng viên hợp lệ ẩn |
| O4 | So theo cặp và quyết định theo ngưỡng đã khóa | `results/gate_report.json`, mã thoát gate | b, c, p, CI và quyết định khớp bộ chấm. Bằng chứng lỗi thì trả mã 2 |
| O5 | Khôi phục v0 cùng state và chạy smoke | `results/rollback.json` | `ACTIVE` là v0, smoke 3/3, checksum state khớp snapshot v0 |

## Đọc theo thứ tự

1. Cài đặt: [SETUP](docs/SETUP.md).
2. Làm bài: [GUIDE](docs/GUIDE.md), [CONTRACTS](docs/CONTRACTS.md) (quy định tệp và hàm).
3. Trước khi nộp: [RUBRIC](docs/RUBRIC.md), [RULES](docs/RULES.md), [SUBMISSION](docs/SUBMISSION.md).

## Bắt đầu nhanh

Trước buổi học, cài môi trường theo [SETUP](docs/SETUP.md). Sau lần tải đầu tiên, core chạy được khi không có mạng. Kích hoạt môi trường rồi chạy từ gốc repo của bạn:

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

| Mốc | Phút | Việc và lý do |
|---|---:|---|
| CP0 · T0 | 15 | Kiểm tra môi trường, chạy mock để có kết quả offline lặp lại được |
| CP1 · T1 | 30 | Gom lỗi từ dev để giả thuyết có bằng chứng |
| CP2 · T2 | 40 | Chốt ngưỡng và viết guard để giới hạn chỗ được sửa |
| CP3 · T3 | 35 | Đề xuất một thay đổi, ghi dự đoán, khóa trước khi đo |
| CP4 · T4 | 40 | So hai bản trên cùng tác vụ để thấy đúng tác động của thay đổi |
| CP5 · T5 | 25 | Thử release và rollback để chứng minh khôi phục được state |
| CP6 · T6 | 25 | Sinh bảng từ JSON, viết lập luận để người chấm kiểm lại |

![Bảy mốc CP0 đến CP6 theo số phút; PREREG phải commit ở CP2 trước ứng viên, ứng viên phải khoá ở CP3 trước khi chạy val ở CP4](assets/checkpoints.svg)

**Bị chậm?** Dùng ứng viên mẫu ở CP3 (mất 7 điểm R2) rồi làm tiếp CP4–CP6 theo [GUIDE](docs/GUIDE.md).

## Gate quyết định thế nào

![Bảng ghép cặp của ứng viên mẫu (19 cùng đạt, b = 9, c = 1, 11 cùng trượt) đi qua các ngưỡng đã khoá; kết quả ACCEPT mã 0, REJECT mã 1, hoặc ERROR mã 2 khi bằng chứng hỏng](assets/gate.svg)

Công thức: [STATS](docs/STATS.md).

## Quy định và nộp bài

- Chỉ sửa các tệp được phép. `REJECT` đúng vẫn có thể đạt điểm tối đa. Xem [RULES](docs/RULES.md).
- Nộp những gì, nộp thế nào: [SUBMISSION](docs/SUBMISSION.md).
- Gặp lỗi: [TROUBLESHOOTING](docs/TROUBLESHOOTING.md).
