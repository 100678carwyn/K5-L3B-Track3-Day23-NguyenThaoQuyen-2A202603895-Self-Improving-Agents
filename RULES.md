# Quy định thực hành

## Được sửa gì

- **Được sửa:** năm tệp Python liệt kê trong [CONTRACTS](docs/CONTRACTS.md#tệp-học-viên-sửa).
- **Được tạo và nộp:** PREREG, ứng viên, bằng chứng, báo cáo, đúng đường dẫn công bố.
- **Không sửa:** tệp `FROZEN.sha256` và mọi tệp liệt kê trong đó (harness, evaluator, dữ liệu, test, công cụ, cấu hình v0, template, trình chấm).
- `ACTIVE` do lệnh quản lý. Sau khi diễn tập rollback, nó phải trở về v0 trước khi nộp.

## Giữ phép đo độc lập

- Proposer chỉ được nhận trace dev đã rút gọn và cấu hình v0.
- Không đưa val, evaluator, budget hay ngưỡng vào proposer.
- Việc duyệt release do chính người chạy thực hiện.

[Chương 8, slide 85-88][slide-85]

## Nguồn để viết ứng viên

- **Được dựa vào:** trace dev, `tasks/dev/`, cấu hình v0.
- **Không được lấy câu chữ từ:** `harness/llm_mock.py`, `patches.json`, `evaluator/`, `tasks/val*`, `tests/fixtures/`.
- Chép câu của `candidates/example_v1/` vào `idea.json` được tính là dùng ứng viên mẫu.
- Trong báo cáo, mỗi câu thêm vào phải dẫn được về bằng chứng dev.

Quy định này áp dụng cho `submission/idea.json` và `candidates/`.

## Dùng trợ lý AI

- **Được phép:** giải thích khái niệm, gợi ý cách kiểm thử, rà soát, gợi ý mã trong các tệp bạn được sửa.
- **Trách nhiệm của bạn:** chịu trách nhiệm từng dòng, giải thích được thiết kế, tự chạy lại kiểm tra.
- **Khai báo** ở câu 4 của `submission/REFLECTION.md`: công cụ, mục đích, phần đã dùng, phần tự kiểm. Không dùng thì ghi rõ.

## Bằng chứng và điểm

- Không sửa trace, usage, gate report do chương trình tạo.
- Bảng báo cáo phải sinh từ JSON.
- Không có key hoặc API lỗi thì chạy mock, vẫn đủ cho core.
- `REJECT` đúng vẫn đạt điểm tối đa nếu đáp ứng mọi tiêu chí.
- Sandbox subprocess chỉ giới hạn một phần việc chạy mã và có timeout. S5 cô lập thêm bằng container.

[RUBRIC](RUBRIC.md) · [Chương 5, slide 45-48][slide-45]

## Điều kiện trượt

- Sửa tệp đóng băng (frozen).
- Bịa trace, usage hoặc quyết định. Bịa kết quả bị chuyển xử lý liêm chính.
- Đưa API key hoặc thông tin đăng nhập vào repo.
- Viết cứng (hard-code) fixture hoặc `task_id` để qua bộ chấm.

[slide-45]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-85]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
