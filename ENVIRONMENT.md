# Môi trường và phiên bản

| Thành phần | Phiên bản |
|---|---|
| Python | Bản chuẩn 3.12.16, đã thử cả 3.11.18. Dự án khai báo `>=3.11,<3.14`. Python 3.13 **CHƯA ĐO**. |
| uv | 0.13.10, dùng `pyproject.toml` và `uv.lock` |
| pytest | `pytest==8.4.2`, thư viện trực tiếp duy nhất của core |
| pip | 26.2.2 (đã thử cài từ `requirements.lock` có hash) |
| S3 | `dspy==3.5.0`, `gepa==0.1.4`, cài qua extra `stretch` |
| S5 | `python:3.12.16-slim-bookworm`, digest `sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64` trong `compose.yaml` |

Phiên bản và hash được kiểm ngày 29/11/2026. Cài theo [SETUP](SETUP.md).

## Cấu hình

Thứ tự ưu tiên: biến môi trường của shell, rồi `.env`, rồi `.env.example`.

Mock chạy được ngay, không cần cấu hình. Muốn đổi giá trị thì tạo `.env` từ `.env.example`. Không đưa API key vào repo.

| Biến | Mặc định và ý nghĩa |
|---|---|
| `LLM_MODE` | `mock`. Giá trị khác: `live`, `replay`. |
| `OPENROUTER_API_KEY` | Trống. Key cá nhân khi gọi live trực tiếp. |
| `LLM_BASE_URL` | `https://openrouter.ai/api/v1`. Dùng gateway T2 Day 23 thì đặt `http://127.0.0.1:29230/v1`. |
| `LLM_API_KEY` | Trống thì dùng key OpenRouter. Với gateway: đặt virtual key và chọn alias được cấp, ví dụ `research-primary`. |
| `LLM_MODEL` | `qwen/qwen3-coder-30b-a3b-instruct`, mặc định tạm để sinh mã Python |
| `LLM_MODEL_BACKUP` | `google/gemma-3-27b-it`. Có thể được dùng khi model chính không truy cập được hoặc lỗi kéo dài. |
| `LLM_MAX_USD` | `0.45`, trần chi phí tính theo sổ ghi chi phí (ledger) của workspace |
| `LAB_PORT_BASE` | `29730`, dành riêng cổng 29730–29739. Core và S5 không dùng cổng nào. |
| `COMPOSE_PROJECT_NAME` | `t3d23`. Compose chỉ dùng cho sandbox S5. |

## Ba mode

| Mode | Dùng khi | Đặc điểm |
|---|---|---|
| `mock` | Làm core và tự chấm | Cùng đầu vào luôn ra cùng kết quả. 0 USD. Không cần mạng sau khi cài. |
| `live` | Thử chất lượng sinh mã thật | Gọi model qua HTTPS, tốn phí. |
| `replay` | Kiểm lại kết quả cũ | Đọc phản hồi từ cache, 0 token, 0 USD. Thiếu trong cache thì dừng. |

- **Live:** xem ước tính chi phí trước bằng `python run.py val --version v1 --dry-run`. Budget của workspace nằm trong `budget.json`. Khi chạy val, v0 và v1 phải dùng cùng mode và cùng model.
- **Replay:** model, messages và tham số phải đúng như lúc ghi. Chạy trên bản sao để không ghi đè trace và ledger gốc.

## Số đo model live

Giá lấy từ OpenRouter lúc `checked_at` = **2026-11-29T09:37:35Z**, đơn vị USD cho 1 triệu token. Giá hỗn hợp tính theo tỷ lệ input/output 3:1.

| Model | Input | Output | Hỗn hợp | v0 đạt trên val |
|---|---:|---:|---:|---:|
| Qwen3 Coder 30B A3B Instruct | 0,07 | 0,28 | 0,1225 | 26/40, 26/40, 27/40 (ba lượt) |
| Gemma 3 27B IT | 0,08 | 0,16 | 0,1000 | 14/40 (một lượt) |

- Cả hai nằm dưới giá trần chọn model là 0,30 USD/M token.
- Qwen đạt 65–67,5 %, cao hơn mức mục tiêu 40–60 %. Ba lượt chênh nhau 2,5 điểm phần trăm (pp).
- Gemma đạt 35 %, thấp hơn mục tiêu. Qwen được chọn làm mặc định.
- Một lượt core live (dev v0, một lượt propose, val theo cặp, smoke) tốn 104–107 lượt gọi, khoảng 0,012 USD.

Chi tiết ở [BENCHMARK](BENCHMARK.md).

**Lưu ý:** ở mode live, trace dev có thể chỉ còn một cụm đủ 3 tác vụ, hoặc không còn cụm nào. Phần core được chấm nên giữ ở mock.

Slide liên quan: [Chương 2, slide 14-20][slide-14] (vị trí client trong vòng cải thiện), [Chương 5, slide 45-48][slide-45] (cấu hình agent khác harness).

[slide-14]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-45]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
