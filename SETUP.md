# Chuẩn bị môi trường

Hoàn tất trước giờ học để thời gian trên lớp dành cho đọc trace và thử ứng viên. Core phù hợp laptop 8–16 GB RAM, không phụ thuộc GPU, Docker, API key hoặc dịch vụ nền. Cần mạng trong lần tải công cụ và dependency đầu tiên. [Thực hành, slide 93][slide-93]

## 1. Chuẩn bị Python và Git

Dùng Python 3.12 và Git. Kiểm tra `python3.12 --version` (Windows: `py -3.12 --version`) và `git --version` trong terminal. Nếu máy chưa có Python 3.12, dùng đường uv bên dưới: uv tự tải đúng phiên bản. Cài uv theo [hướng dẫn chính thức](https://docs.astral.sh/uv/getting-started/installation/). Git lưu thứ tự chốt ngưỡng, khóa ứng viên và sinh trace val. Trên Windows có thể chạy native bằng PowerShell. Với S5, ưu tiên WSL2 và giữ repo trên filesystem Linux.

## 2. Tạo repo bài làm

Tạo repo private `ai20k-gd2-t3d23-<mssv>`, chép toàn bộ nội dung lab (gồm các tệp ẩn `.gitignore`, `.gitattributes`, `.env.example`) vào đó rồi tạo commit đầu. Bỏ qua `git init` nếu đã clone repo rỗng. Preflight chạy được khi chưa có Git, nhưng thứ tự commit CP2–CP5 là bằng chứng chấm điểm.

```sh
git init
git config user.name "Họ Tên"
git config user.email "email@example.com"
git add .
git commit -m "Initial lab template"
```

## 3. Cài một môi trường theo lockfile

Từ gốc repo học viên, chọn một đường cài. Lockfile giữ nhất quán phiên bản giữa các máy.

**uv 0.13.10**

```sh
uv python install 3.12
uv sync --locked
```

**pip với Python 3.12**

```sh
python3.12 -m venv .venv
```

PowerShell dùng `py -3.12 -m venv .venv`.

Kích hoạt môi trường trong shell hiện tại. Bước này áp dụng cho cả đường uv và đường pip, vì mọi lệnh `python run.py …` phải chạy trong `.venv`.

```sh
source .venv/bin/activate
```

PowerShell dùng lệnh sau.

```powershell
.\.venv\Scripts\Activate.ps1
```

Chỉ với đường pip, cài dependency sau khi kích hoạt.

```sh
python -m pip install --require-hashes -r requirements.lock
```

Nếu chính sách PowerShell chặn kích hoạt, có thể gọi `.venv\Scripts\python.exe` trực tiếp thay cho `python` trong các lệnh. Trên macOS/Linux có thể gọi `.venv/bin/python`. Xem [xử lý lỗi cài đặt](docs/TROUBLESHOOTING.md).

## 4. Kiểm tra trước buổi

```sh
python run.py preflight
```

Kỳ vọng `ĐẠT preflight`, mode `mock` và `network_calls: 0` trong `results/preflight.json`. Sau đó chạy `python run.py init-report` để tạo hai tệp báo cáo cùng `submission/idea.json` và `python run.py check CP0` để kiểm tra 20 trace dev.

## Dung lượng tải trước

| Thành phần | Phạm vi |
|---|---|
| Core | Python và dependency đã khóa. Wheel tải về khoảng 1,8 MB, venv thêm khoảng 17 MB sau khi cài, repo khoảng 6 MB, chưa tính Python runtime. |
| Model | 0 MB ở core. Live gửi yêu cầu qua HTTPS, không tải trọng số. |
| S3 | Wheel tải về khoảng 9,5 MB, venv thêm khoảng 53 MB. |
| S5 | Image sau khi dựng chiếm khoảng 220 MB trên đĩa (khoảng 53 MB nội dung nén), chỉ tải và dựng khi làm sandbox Docker. |

[slide-93]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93

## Windows: UTF-8

`run.py` và `evaluate.py` tự chạy lại ở chế độ UTF-8. Khi gọi trực tiếp `pytest` hoặc script khác trong PowerShell, đặt biến sau trước:

```powershell
$env:PYTHONUTF8 = "1"
```
