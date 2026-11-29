# Quy định thực hành

## Phạm vi chỉnh sửa

Sửa năm tệp Python được liệt kê trong [hợp đồng](docs/CONTRACTS.md#tệp-học-viên-sửa). Tạo và nộp PREREG, ứng viên, bằng chứng và báo cáo theo các đường dẫn công bố. Giữ nguyên tệp trong `FROZEN.sha256`, gồm harness, evaluator, dữ liệu, test, công cụ, cấu hình v0, template và trình chấm. CLI quản lý ACTIVE trong lúc phát hành và rollback trả nó về v0 trước khi nộp.

Proposer nhận trace dev đã rút gọn và cấu hình v0. Giữ val, evaluator, budget và ngưỡng tách khỏi proposer để phép đo độc lập. Phê duyệt release là thao tác của người chạy. [Chương 8, slide 85-88][slide-85]

## Nguồn để viết ứng viên

Nội dung ứng viên (`submission/idea.json`, `candidates/`) chỉ dựa trên trace dev, `tasks/dev/` và cấu hình v0. Không dùng `harness/llm_mock.py`, `patches.json`, `evaluator/`, `tasks/val*` hoặc `tests/fixtures/` làm nguồn câu chữ. Chép câu của `candidates/example_v1/` vào `idea.json` được tính như dùng ứng viên mẫu. Báo cáo dẫn mỗi câu thêm vào tới bằng chứng dev.

## Trợ lý AI

Mức hỗ trợ cho phép gồm giải thích khái niệm, gợi ý hướng kiểm thử, rà soát và gợi ý mã trong phạm vi tệp học viên sửa. Người nộp chịu trách nhiệm cho từng dòng, giải thích được thiết kế và chạy lại các kiểm tra. Khai báo công cụ, mục đích, phần tiếp nhận và phần tự kiểm trong câu 4 của `submission/REFLECTION.md`. Nếu không dùng, ghi rõ.

## Bằng chứng và điểm

Giữ nguyên trace, usage và gate report do chương trình tạo. Bảng báo cáo sinh lại từ JSON. Lượt chạy mock đáp ứng core khi không có key hoặc API lỗi. REJECT đúng vẫn đạt tối đa nếu các tiêu chí đều đạt. Sandbox subprocess giảm phạm vi thực thi và có timeout. S5 cung cấp thêm cách cô lập bằng container. [RUBRIC](RUBRIC.md) · [Chương 5, slide 45-48][slide-45]

## Điều kiện trượt

- Sửa tệp frozen.
- Bịa trace, usage hoặc quyết định. Bịa kết quả được chuyển xử lý liêm chính.
- Đưa API key hoặc thông tin xác thực vào repo.
- Hard-code fixture hoặc task_id để vượt bộ chấm.

[slide-45]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-85]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
