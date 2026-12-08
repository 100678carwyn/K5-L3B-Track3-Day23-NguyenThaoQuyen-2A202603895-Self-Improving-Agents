# Xử lý sự cố

Tìm đúng dấu hiệu bạn đang gặp.

## Cài đặt

| Dấu hiệu | Cách xử lý |
|---|---|
| Preflight đỏ ở `python_ok` hoặc `pytest_ok` | Chạy `python --version` và `python -m pip show pytest` trong môi trường đang dùng. Cài lại bằng uv lock hoặc pip có hash. |
| Không có uv, hoặc `uv sync --locked` lỗi | Dùng venv Python 3.12 rồi `python -m pip install --require-hashes -r requirements.lock`. Không bỏ lockfile. |
| Windows chặn activate | Gọi thẳng `.venv\Scripts\python.exe`. Làm S5 thì dùng WSL2, để repo trên filesystem Linux. |
| Thiếu module `resource` trên Windows | Không sao: subprocess vẫn có timeout. Giới hạn CPU và bộ nhớ chỉ có trên POSIX hỗ trợ. |
| Checksum khác sau checkout | Xem tệp báo lỗi, kiểm xuống dòng bằng `git ls-files --eol` (`.gitattributes` quy định LF). Lấy lại bản gốc của tệp frozen. (Với diff ứng viên, guard coi CRLF và LF như nhau.) |

## Khi làm bài

| Dấu hiệu | Cách xử lý |
|---|---|
| Lỗi bắt đầu bằng `submission/idea.json …` | Điền đủ các trường theo [GUIDE](../GUIDE.md) mục CP3. `evidence_task_ids` lấy từ `task_ids` của cụm đã chọn trong `results/failure_clusters.json`. |
| `Cần một thay đổi mới và thư mục ứng viên chưa tồn tại` | Nếu chưa khóa: xóa `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json`, chạy lại `propose`. |
| `TODO Tn` | Hàm của mốc đó còn để trống. Chạy test của riêng CP để xem ca lỗi. |
| Gate `ERROR` | Đọc `results/gate_report.json`. Kiểm lock, đủ cặp, hash, mode. Lock hợp lệ rồi thì chạy `python run.py val --version v1` để sinh lại cả hai nhánh. |

## Replay

| Dấu hiệu | Cách xử lý |
|---|---|
| Replay thiếu cache | Trên bản sao workspace, chép `results/llm_cache/` vào `.cache/llm/`, chạy lại với đúng model, cấu hình, tham số. |

## Mode live

| Dấu hiệu | Cách xử lý |
|---|---|
| TLS hoặc không kết nối được | Kiểm đồng hồ máy, chứng chỉ CA, proxy HTTPS. Mạng công ty thì dùng chứng chỉ của họ. Không tắt xác minh TLS. |
| HTTP 401 | Kiểm key còn hạn và đúng endpoint. Nếu đặt cả hai biến key, `LLM_API_KEY` được dùng trước. |
| HTTP 402 | Hết hạn mức hoặc credit. Chuyển sang mock (0 USD). |
| HTTP 429 | Bị giới hạn tốc độ. Client đã tự thử lại. Vẫn lỗi thì chuyển mock. |
| HTTP 404 hoặc 410 | Kiểm tên model, endpoint và model còn dùng được không. Client có model dự phòng, nhưng v0 và v1 phải dùng cùng một model. |
| `Số cụm dev 0` | Model làm đúng nhiều quá nên không nhóm nào còn đủ 3 lỗi cùng loại. R1 cần ít nhất một cụm: làm core ở mock, thử live ở bản sao. |
| Smoke chưa đạt 3/3 | Smoke gọi model trên 3 tác vụ cố định. Xem trace usage, thử lại ở bản sao sạch, hoặc làm CP5 bằng mock. |
| `propose` báo lỗi JSON | Model trả thêm chữ ngoài JSON. Chạy lại vẫn ra như cũ do cache `.cache/llm/`. Sửa messages trong `build_reflection_prompt` rồi chạy lại. |

## Hết budget hoặc val dừng giữa chừng

1. Giữ lượt lỗi ở riêng để tra nguyên nhân.
2. Tạo bản sao sạch từ commit CP3, chạy ở mock để ledger và hai trace val khớp nhau.
3. Sinh lại cả trace dev bằng mock, để replay được toàn bộ.
4. Giữ nguyên PREREG, ứng viên, metadata đã khóa. Ghi mode thực tế vào báo cáo.

## Lưu ý chung

- Chạy `val --version v0` sẽ ghi đè v0-val. Muốn đổi mode hay đo thêm thì làm ở bản sao.
- Dùng mock vì API lỗi không bị trừ điểm.

[Cài đặt, slide 93][slide-93] · [Kiểm tra gate, slide 96][slide-96]

[slide-93]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
