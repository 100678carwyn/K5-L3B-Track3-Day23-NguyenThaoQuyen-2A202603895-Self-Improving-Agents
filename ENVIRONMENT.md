# Môi trường và phiên bản

| Thành phần | Phiên bản và phạm vi |
|---|---|
| Python | Tham chiếu 3.12.16, tương thích đã thử 3.11.18. Miền dự án `>=3.11,<3.14`, Python 3.13 **CHƯA ĐO**. |
| uv | 0.13.10, dùng `pyproject.toml` và `uv.lock` |
| pytest | `pytest==8.4.2`, phụ thuộc trực tiếp duy nhất của core |
| pip | 26.2.2 trong lượt kiểm cài từ `requirements.lock` có hash |
| S3 | `dspy==3.5.0`, `gepa==0.1.4`, cài qua extra `stretch` |
| S5 | `python:3.12.16-slim-bookworm`, digest `sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64` trong `compose.yaml` |

Pins và hash đã kiểm trên máy tham chiếu ngày 29/11/2026. Cài theo [SETUP](SETUP.md) để dùng cùng lockfile.

## Cấu hình

CLI ưu tiên biến môi trường của shell, sau đó `.env`, cuối cùng `.env.example`. Mock dùng được ngay với mặc định. Tạo `.env` riêng từ mẫu khi cần ghi đè. Key giữ trong môi trường riêng của người chạy.

| Biến | Mặc định và mục đích |
|---|---|
| `LLM_MODE` | `mock`. Các giá trị còn lại là `live`, `replay`. |
| `OPENROUTER_API_KEY` | Trống. Key cá nhân cho live trực tiếp. |
| `LLM_BASE_URL` | `https://openrouter.ai/api/v1`. Với gateway T2 Day 23, dùng endpoint `http://127.0.0.1:29230/v1` khi đã có gateway. |
| `LLM_API_KEY` | Trống dùng key OpenRouter. Với gateway, đặt virtual key và chọn alias đã cấp, ví dụ `research-primary`. |
| `LLM_MODEL` | `qwen/qwen3-coder-30b-a3b-instruct`, mặc định tạm cho sinh mã Python |
| `LLM_MODEL_BACKUP` | `google/gemma-3-27b-it`. Client có thể chuyển sang model dự phòng khi model chính không khả dụng hoặc lỗi tạm thời kéo dài. |
| `LLM_MAX_USD` | `0.45`, trần USD dựa trên ledger của workspace |
| `LAB_PORT_BASE` | `29730`, dải local dành riêng 29730–29739. Core và S5 dùng 0 cổng. |
| `COMPOSE_PROJECT_NAME` | `t3d23` trên máy học viên. Compose chỉ phục vụ profile sandbox S5. |

## Chọn mode theo mục đích

- **Mock.** Kết quả tất định với cùng đầu vào, chi phí 0 USD, dùng cho core và tự chấm. Không cần mạng sau khi cài môi trường.
- **Live.** Gọi HTTPS để thử nghiệm chất lượng sinh mã. Chạy `python run.py val --version v1 --dry-run` để xem ước tính trước khi gọi. Budget toàn workspace nằm trong `budget.json`. Lượt val cần giữ cùng mode và model thực dùng ở cả hai nhánh.
- **Replay.** Phát lại phản hồi từ cache, thiếu entry thì dừng. Cần đúng model, messages và tham số đã ghi. Dùng để tái kiểm, token và USD phát sinh đều bằng 0. Chạy ở bản sao bài làm để giữ nguyên trace và ledger gốc.

## Hiệu chỉnh model live

`checked_at` từ danh mục OpenRouter là **2026-11-29T09:37:35Z**. Giá dưới đây tính theo USD trên một triệu token. Giá hỗn hợp dùng tỷ lệ input/output 3:1.

| Model | Input | Output | Hỗn hợp | v0 val trên tập cuối |
|---|---:|---:|---:|---:|
| Qwen3 Coder 30B A3B Instruct | 0,07 | 0,28 | 0,1225 | 26/40, 26/40, 27/40 qua ba lượt |
| Gemma 3 27B IT | 0,08 | 0,16 | 0,1000 | 14/40 trong một lượt |

Hai model nằm trong trần giá hiệu chỉnh 0,30 USD/M token. Baseline của Qwen là 65–67,5 %, cao hơn miền mục tiêu 40–60 % của thiết kế, độ lệch giữa ba lượt 2,5 pp. Gemma ở 35 %, dưới miền mục tiêu. Qwen là mặc định. Một lượt core live (dev v0, một lượt propose, val ghép cặp, smoke) dùng 104–107 lượt gọi và khoảng 0,012 USD. Số liệu này thuộc lần kiểm tại `checked_at`, chi tiết ở [BENCHMARK](BENCHMARK.md).

Ở mode live, trace dev có thể chỉ còn một cụm đủ 3 tác vụ hoặc không còn cụm nào. Đường core chấm điểm nên giữ ở mock.

Xem [Chương 2, slide 14-20][slide-14] để đặt client trong vòng cải thiện và [Chương 5, slide 45-48][slide-45] để phân biệt cấu hình agent với harness.

[slide-14]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-45]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
