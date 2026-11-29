# Xử lý sự cố

| Dấu hiệu | Cách xử lý và lý do |
|---|---|
| Preflight đỏ ở `python_ok` hoặc `pytest_ok` | Chạy `python --version` và `python -m pip show pytest` trong môi trường đang dùng. Cài lại qua uv lock hoặc pip có hash để chạy đúng phiên bản. |
| Không có uv hoặc `uv sync --locked` thất bại | Dùng venv Python 3.12 và `python -m pip install --require-hashes -r requirements.lock`. Giữ lockfile để tránh trôi phiên bản. |
| Windows chặn activate | Gọi trực tiếp `.venv\Scripts\python.exe`. Khi dùng Docker S5, ưu tiên WSL2 và lưu repo trong filesystem Linux. |
| Thiếu module `resource` trên Windows | Subprocess vẫn áp timeout. Giới hạn CPU và bộ nhớ qua `resource` chỉ dùng ở POSIX khi hệ điều hành hỗ trợ. |
| Checksum khác sau checkout | Đối chiếu tệp báo lỗi với bản phát hành và kiểm xuống dòng bằng `git ls-files --eol`. `.gitattributes` quy định LF. Dùng lại bản gốc của tệp frozen. Guard coi CRLF và LF tương đương khi xét diff ứng viên. |
| `submission/idea.json …` | Điền đủ các trường theo GUIDE § CP3. `evidence_task_ids` lấy từ `task_ids` của cụm đã chọn trong `results/failure_clusters.json`. |
| `Cần một thay đổi mới và thư mục ứng viên chưa tồn tại` | Trước khi khóa, xóa `candidates/v1/`, `candidates/v1.diff`, `results/candidate.json` rồi chạy lại `propose`. |
| `TODO Tn` | Hạ tầng đã nạp được hàm nhưng checkpoint còn stub. Chạy test của riêng CP để thấy ca lỗi. |
| TLS hoặc không kết nối được | Kiểm đồng hồ hệ thống, chuỗi CA và proxy HTTPS. Dùng chứng chỉ tổ chức nếu mạng yêu cầu. Giữ xác minh TLS. |
| HTTP 401 | Kiểm key còn hiệu lực và đúng endpoint. Nếu đặt cả hai biến key, `LLM_API_KEY` được dùng trước. |
| HTTP 402 | Kiểm hạn mức tài khoản hay credit. Chuyển mock để hoàn thành core với chi phí 0 USD. |
| HTTP 429 | Chờ rate limit phục hồi. Client đã thử lại có backoff. Nếu lỗi tiếp diễn, hoàn thành bằng mock. |
| HTTP 404 hoặc 410 | Kiểm model còn khả dụng. Client có model dự phòng. Lượt cặp cần cùng model thực dùng. |
| Replay thiếu cache | Dùng bản sao workspace, khôi phục `results/llm_cache/` vào `.cache/llm/` rồi chạy lại cùng model, cấu hình và tham số. |
| `Số cụm dev 0` ở mode live | Model live có thể đạt đủ nhiều tác vụ dev để không họ nào còn 3 lỗi cùng loại. Dòng R1 cần ít nhất một cụm, nên giữ đường core ở mock và thử live trên bản sao riêng. |
| Smoke chưa đạt 3/3 ở mode live | Smoke chạy model trên ba tác vụ cố định và phụ thuộc câu trả lời của model. Kiểm trace usage, thử lại trong bản sao sạch hoặc hoàn thành CP5 bằng mock. |
| `propose` báo lỗi JSON ở mode live | Model trả thêm văn bản ngoài đối tượng JSON. Phản hồi đã nằm trong `.cache/llm/`, chạy lại sẽ nhận cùng nội dung. Chỉnh messages trong `build_reflection_prompt` rồi chạy lại. |
| Gate ERROR | Đọc `results/gate_report.json`. Kiểm lock, đủ cặp, hash và mode. Sau khi khóa hợp lệ, `python run.py val --version v1` sinh lại hai nhánh cùng lượt. |
| Hết budget hoặc val dừng giữa chừng | Giữ lượt lỗi làm bằng chứng chẩn đoán riêng. Bắt đầu lượt mock trên bản sao sạch từ commit CP3 để có ledger và hai trace val nhất quán. Sinh lại trace dev trong mock để replay được cả pipeline. Giữ nguyên PREREG, ứng viên, metadata đã khóa và ghi mode thực tế. |

Một lượt `val --version v0` ghi đè v0-val. Khi cần đổi mode hoặc làm phép đo phụ, dùng bản sao để bảo toàn bằng chứng đã chọn nộp. Lỗi API không làm mất điểm do dùng mock. [Cài đặt, slide 93][slide-93] · [Kiểm tra gate, slide 96][slide-96]

[slide-93]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
