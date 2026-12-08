# Chuẩn bị môi trường

Làm xong trước giờ học để trên lớp chỉ tập trung đọc trace và thử ứng viên.

Core chạy được trên laptop 8–16 GB RAM. Không cần GPU, Docker, API key hay dịch vụ nền. Chỉ cần mạng khi tải công cụ và thư viện lần đầu.

## 1. Python và Git

Cần Python 3.12 và Git. Kiểm tra:

```sh
python3.12 --version
git --version
```

- Windows dùng `py -3.12 --version`.
- Chưa có Python 3.12: [cài uv](https://docs.astral.sh/uv/getting-started/installation/), uv sẽ tự tải đúng phiên bản (mục 3).
- Windows chạy trực tiếp bằng PowerShell được. Riêng bài mở rộng S5 (sandbox Docker) nên dùng WSL2 và để repo trên filesystem Linux.

## 2. Fork repo bài làm

1. Bấm **Fork** trên trang GitHub của lab.
2. Đặt tên fork là `<MSHV>-Self-Improving-Agent-Lab` (`<MSHV>` là mã số học viên).
3. Clone fork về máy:

```sh
git clone https://github.com/<tài-khoản>/<MSHV>-Self-Improving-Agent-Lab.git
```

Bạn làm bài cá nhân trên fork này. **Thứ tự commit CP2–CP5 được dùng để chấm điểm.**

Fork của repo public cũng **public**: không bao giờ commit `.env` hay API key.

## 3. Cài thư viện

Chạy từ gốc repo của bạn. Chọn **một** trong hai cách. Cả hai dùng lockfile nên mọi máy có cùng phiên bản.

**Cách A: uv 0.13.10**

```sh
uv python install 3.12
uv sync --locked
```

**Cách B: pip**

```sh
python3.12 -m venv .venv
```

PowerShell dùng `py -3.12 -m venv .venv`.

**Kích hoạt môi trường (cả hai cách).** Mọi lệnh `python run.py …` phải chạy trong `.venv`.

```sh
source .venv/bin/activate
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

**Riêng cách B**, sau khi kích hoạt thì cài thư viện:

```sh
python -m pip install --require-hashes -r requirements.lock
```

Nếu PowerShell chặn kích hoạt, gọi thẳng `.venv\Scripts\python.exe` thay cho `python` (macOS/Linux: `.venv/bin/python`). Xem thêm [xử lý lỗi cài đặt](TROUBLESHOOTING.md).

## 4. Kiểm tra trước buổi

```sh
python run.py preflight
```

Kết quả đúng: in `ĐẠT preflight`, và `results/preflight.json` có mode `mock`, `network_calls: 0`.

Sau đó chạy:

- `python run.py init-report`: tạo hai tệp báo cáo và `submission/idea.json`.
- `python run.py check CP0`: kiểm tra 20 trace dev.

## Dung lượng tải

| Thành phần | Dung lượng |
|---|---|
| Core | Tải khoảng 1,8 MB (wheel), venv thêm khoảng 17 MB, repo khoảng 6 MB. Chưa tính Python. |
| Model | 0 MB ở core. Mode live gọi qua HTTPS, không tải model. |
| S3 | Tải khoảng 9,5 MB, venv thêm khoảng 53 MB. |
| S5 | Image Docker khoảng 220 MB trên đĩa (khoảng 53 MB khi nén). Chỉ cần khi làm S5. |

## Windows: UTF-8

`run.py` và `evaluate.py` tự chạy ở chế độ UTF-8. Nếu gọi trực tiếp `pytest` hoặc script khác trong PowerShell, đặt biến này trước:

```powershell
$env:PYTHONUTF8 = "1"
```

## Cấu hình

Thứ tự ưu tiên: biến môi trường của shell, rồi `.env`, rồi `.env.example`.

Mock chạy được ngay, không cần cấu hình. Muốn đổi giá trị thì tạo `.env` từ `.env.example`. Không đưa API key vào repo.

| Biến | Mặc định và ý nghĩa |
|---|---|
| `LLM_MODE` | `mock`. Giá trị khác: `live`, `replay`. |
| `OPENROUTER_API_KEY` | Trống. Key cá nhân khi gọi live trực tiếp. |
| `LLM_BASE_URL` | `https://openrouter.ai/api/v1`. Dùng gateway OpenAI-compatible riêng thì đặt URL của gateway. |
| `LLM_API_KEY` | Trống thì dùng key OpenRouter. Với gateway: đặt key của gateway. |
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

## Phiên bản

| Thành phần | Phiên bản |
|---|---|
| Python | Bản chuẩn 3.12.16, đã thử cả 3.11.18. Dự án khai báo `>=3.11,<3.14`. Python 3.13 **CHƯA ĐO**. |
| uv | 0.13.10, dùng `pyproject.toml` và `uv.lock` |
| pytest | `pytest==8.4.2`, thư viện trực tiếp duy nhất của core |
| pip | 26.2.2 (đã thử cài từ `requirements.lock` có hash) |
| S3 | `dspy==3.5.0`, `gepa==0.1.4`, cài qua extra `stretch` |
| S5 | `python:3.12.16-slim-bookworm`, digest `sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64` trong `compose.yaml` |

Phiên bản và hash được kiểm ngày 29/11/2026.
