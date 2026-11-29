# Phần mở rộng

Hoàn thành core trước khi chạy các phép đo mở rộng. Dùng workspace riêng khi thử nhiều ứng viên, đo drift hoặc đổi mode để giữ nguyên bằng chứng core đã khóa. Điểm cộng tối đa 10, điểm cuối tối đa 100.

| ID | Việc cần làm và lý do | Bằng chứng | Điểm cộng | Deck |
|---|---|---|---:|---|
| S1 | Ghi memory kiểu Reflexion với `family`, `created_at`, `ttl`. Truy hồi theo họ. Dùng `tasks/drift/` đo trước và sau khi memory cũ hết hạn hoặc bị vô hiệu hóa, để kiểm khi bài học cũ gây hồi quy. | `results/s1_memory.json` có điều kiện đo, điểm với memory cũ, điểm sau TTL và ví dụ ca đổi kết quả | 3 | [Chương 4, slide 34-35][slide-34] · [Chương 6, slide 62-63][slide-62] |
| S2 | Sinh K = 5 ứng viên, chọn tốt nhất trên val rồi kiểm lại trên `val_b`. Chạy `python tools/winners_curse.py` để so với mô phỏng 5 ứng viên có tỷ lệ thật 60 % trên 40 tác vụ. Điểm cao nhất kỳ vọng khoảng 68,9 % trong mô hình mô phỏng. | `results/s2_search.json` có 5 điểm val, quy tắc chọn, điểm val_b của bản được chọn và kết quả mô phỏng | 3 | [Chương 3, slide 25-29][slide-25] · [slide 30][slide-30] |
| S3 | Dùng DSPy và GEPA với `max_metric_calls ≤ 60`, LM OpenRouter, metric evaluator kèm phản hồi văn bản. Cho ứng viên qua cùng guard, lock, gate để kiểm tra nó theo hợp đồng core. | `results/s3_gepa.json` có số lượt metric, diff, quyết định. `results/s3_usage.jsonl` ghi usage của DSPy | 3 | [Chương 6, slide 62-63][slide-62] |
| S4 | Dựng cấu hình Claude Code theo slide 73–82 (tệp mẫu của deck không nằm trong repo này) và dùng `claude -p` để đề xuất một diff từ trace dev. Đưa diff qua cùng cổng để so hai cách tạo ứng viên. Cần quyền sử dụng Claude Code riêng. | `results/s4_claude_code.md` cùng diff ứng viên, phần tóm tắt input, quyết định và lý do | 2 | [Chương 7, slide 82][slide-82] |
| S5 | Chạy sandbox Docker với fixture cung cấp. So kết quả test với subprocess để phân biệt kết quả phép đo và cách cô lập. | `results/s5_sandbox.json`, ghi trạng thái pass/fail của cả hai đường và kết quả đối chiếu | 2 | [Chương 5, slide 45-48][slide-45] · [Chương 8, slide 85-88][slide-85] |
| S6 | Chạy val ba lượt, tính pass@3 (qua ít nhất một lượt) và pass^3 (qua cả ba lượt). Chạy `python tools/drift_series.py` để xem cảnh báo khi chuỗi tuần 94 → 91 → 84 → 79 % xuống dưới 85 %. | `results/s6_reliability.json` có điều kiện mỗi lượt, hai tỷ lệ và các tuần cảnh báo | 2 | [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] |

## Lưu ý khi đo

- CLI chỉ chạy split `dev` và `val`. Với `drift` (S1) và `val_b` (S2), chạy trong bản sao workspace: `python tools/eval_split.py --split val_b --config candidates/<tên> --out results/s2_<tên>.jsonl` (đổi `--split` thành `val` hoặc `drift` khi cần, `--config versions/v0` cho baseline). Lệnh dùng `LLM_MODE` hiện hành và ghi vào ledger của workspace.
- Không thêm dòng của lượt stretch vào `results/llm_usage.jsonl` của bài core. Bộ chấm đòi mỗi dòng trong ledger có cache tương ứng trong `results/llm_cache/`. DSPy gọi API qua client riêng, nên usage của S3 lấy từ lịch sử của LM và ghi ra tệp riêng.
- Mock tất định, nên ba lượt S6 cho cùng kết quả và pass@3 bằng pass^3. Chênh lệch giữa hai tỷ lệ chỉ xuất hiện ở mode live. Mỗi lượt live cần một workspace mới, vì `.cache/llm/` trong cùng workspace trả lại phản hồi cũ.
- Ở mock, memory cũ chỉ làm đổi kết quả khi nội dung đủ để mô hình mock phản ứng, xem `harness/llm_mock.py`. Một bài học cũ dạng quá chung kết hợp với chỉ dẫn đúng họ là ca dễ quan sát.

## Cài extra cho S3

Cài `uv sync --locked --extra stretch` hoặc dùng `python -m pip install --require-hashes -r requirements-stretch.lock` trong venv riêng. Cần OpenRouter và kiểm budget trước khi chạy. Xem [ENVIRONMENT](../ENVIRONMENT.md).

## Chạy fixture S5

```sh
python run.py sandbox-docker --input tests/fixtures/sandbox_input.json
python run.py down
```

Lệnh chạy cả hai đường trên cùng input và ghi `results/s5_sandbox.json` gồm kết quả Docker, khối `subprocess` và cờ `match`. Lệnh dùng project `t3d23` và profile `sandbox`. Container nhận fixture qua stdin, mạng tắt, không mount checkout hoặc key, giới hạn 256 MiB và không publish cổng. `match` so `passed`, `timed_out` và `error` giữa hai đường.

[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-30]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#30
[slide-34]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#34
[slide-45]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-62]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#62
[slide-82]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#82
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
