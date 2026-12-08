# Chuẩn bị môi trường

Làm xong trước giờ học để trên lớp chỉ tập trung đọc trace và thử ứng viên. [Thực hành, slide 93][slide-93]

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

## 2. Tạo repo bài làm

1. Tạo repo private `ai20k-gd2-t3d23-<mssv>`.
2. Chép toàn bộ lab vào, gồm cả tệp ẩn `.gitignore`, `.gitattributes`, `.env.example`.
3. Tạo commit đầu. Nếu đã clone repo rỗng thì bỏ qua `git init`.

```sh
git init
git config user.name "Họ Tên"
git config user.email "email@example.com"
git add .
git commit -m "Initial lab template"
```

Preflight không cần Git, nhưng **thứ tự commit CP2–CP5 được dùng để chấm điểm**.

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

Nếu PowerShell chặn kích hoạt, gọi thẳng `.venv\Scripts\python.exe` thay cho `python` (macOS/Linux: `.venv/bin/python`). Xem thêm [xử lý lỗi cài đặt](docs/TROUBLESHOOTING.md).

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

[slide-93]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
