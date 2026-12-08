# Phần mở rộng

Làm xong core rồi mới làm phần này. Khi thử nhiều ứng viên, đo drift hay đổi mode, dùng **workspace riêng** để không đụng bằng chứng core đã khóa. Điểm cộng tối đa 10, điểm cuối tối đa 100.

| ID | Tên | Điểm cộng | Deck |
|---|---|---:|---|
| S1 | Memory có hạn dùng | 3 | [Chương 4, slide 34-35][slide-34] · [Chương 6, slide 62-63][slide-62] |
| S2 | Bẫy chọn ứng viên tốt nhất | 3 | [Chương 3, slide 25-29][slide-25] · [slide 30][slide-30] |
| S3 | Tối ưu bằng DSPy và GEPA | 3 | [Chương 6, slide 62-63][slide-62] |
| S4 | Dùng Claude Code đề xuất | 2 | [Chương 7, slide 82][slide-82] |
| S5 | Sandbox Docker | 2 | [Chương 5, slide 45-48][slide-45] · [Chương 8, slide 85-88][slide-85] |
| S6 | Độ ổn định và cảnh báo drift | 2 | [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] |

## S1 · Memory có hạn dùng

- **Làm:** ghi memory kiểu Reflexion có `family`, `created_at`, `ttl`. Lấy memory theo `family`. Dùng `tasks/drift/` đo trước và sau khi memory cũ hết hạn hoặc bị tắt.
- **Để thấy:** khi nào bài học cũ làm hỏng kết quả.
- **Nộp:** `results/s1_memory.json` gồm điều kiện đo, điểm khi còn memory cũ, điểm sau TTL, ví dụ bài đổi kết quả.

## S2 · Bẫy chọn ứng viên tốt nhất

- **Làm:** sinh K = 5 ứng viên, chọn bản tốt nhất trên val, kiểm lại trên `val_b`.
- **So với mô phỏng:** chạy `python tools/winners_curse.py`. Mô phỏng 5 ứng viên cùng tỷ lệ thật 60 % trên 40 tác vụ, điểm cao nhất kỳ vọng khoảng 68,9 %.
- **Nộp:** `results/s2_search.json` gồm 5 điểm val, quy tắc chọn, điểm val_b của bản được chọn, kết quả mô phỏng.

## S3 · DSPy và GEPA

- **Làm:** dùng DSPy và GEPA với `max_metric_calls ≤ 60`, model qua OpenRouter, metric là evaluator kèm phản hồi bằng chữ. Cho ứng viên qua đúng guard, lock, gate như core.
- **Nộp:** `results/s3_gepa.json` (số lượt metric, diff, quyết định) và `results/s3_usage.jsonl` (usage của DSPy).

Cài thêm bằng một trong hai lệnh (lệnh pip chạy trong venv riêng):

```sh
uv sync --locked --extra stretch
```

```sh
python -m pip install --require-hashes -r requirements-stretch.lock
```

Cần OpenRouter. Kiểm budget trước khi chạy. Xem [ENVIRONMENT](../ENVIRONMENT.md).

## S4 · Claude Code

- **Làm:** cấu hình Claude Code theo slide 73–82 (tệp mẫu của deck không có trong repo này). Dùng `claude -p` đề xuất một diff từ trace dev, rồi cho qua cùng cổng để so hai cách tạo ứng viên.
- **Cần:** quyền dùng Claude Code của riêng bạn.
- **Nộp:** `results/s4_claude_code.md` gồm diff, tóm tắt input, quyết định, lý do.

## S5 · Sandbox Docker

- **Làm:** chạy sandbox Docker với fixture có sẵn, so với chạy subprocess.
- **Nộp:** `results/s5_sandbox.json` gồm trạng thái pass/fail của cả hai cách và kết quả so.

```sh
python run.py sandbox-docker --input tests/fixtures/sandbox_input.json
python run.py down
```

- Lệnh chạy cả hai cách trên cùng input, ghi kết quả Docker, khối `subprocess` và cờ `match`.
- `match` so `passed`, `timed_out`, `error`.
- Dùng project `t3d23`, profile `sandbox`.
- Container nhận fixture qua stdin: tắt mạng, không mount checkout hay key, giới hạn 256 MiB, không mở cổng.

## S6 · Độ ổn định

- **Làm:** chạy val ba lượt. Tính pass@3 (đạt ít nhất một lượt) và pass^3 (đạt cả ba lượt).
- **Xem cảnh báo:** `python tools/drift_series.py` cảnh báo khi chuỗi theo tuần 94 → 91 → 84 → 79 % xuống dưới 85 %.
- **Nộp:** `results/s6_reliability.json` gồm điều kiện mỗi lượt, hai tỷ lệ, các tuần bị cảnh báo.

## Lưu ý khi đo

**Chạy tập `val_b`, `drift`.** CLI chính chỉ chạy `dev` và `val`. Trong bản sao workspace, dùng:

```sh
python tools/eval_split.py --split val_b --config candidates/<tên> --out results/s2_<tên>.jsonl
```

Đổi `--split` thành `val` hoặc `drift` khi cần. Dùng `--config versions/v0` cho baseline. Lệnh theo `LLM_MODE` hiện tại và ghi vào ledger của workspace.

**Giữ ledger core sạch.** Không thêm dòng của stretch vào `results/llm_usage.jsonl` của bài core, vì bộ chấm đòi mỗi dòng có cache tương ứng trong `results/llm_cache/`. DSPy gọi API bằng client riêng, nên usage S3 lấy từ lịch sử của LM và ghi ra tệp riêng.

**S6 ở mock.** Mock luôn ra cùng kết quả, nên pass@3 = pass^3. Muốn thấy chênh lệch phải chạy live, mỗi lượt một workspace mới (vì `.cache/llm/` trả lại câu trả lời cũ).

**S1 ở mock.** Memory cũ chỉ làm đổi kết quả khi nội dung đủ để model mock phản ứng, xem `harness/llm_mock.py`. Dễ thấy nhất: một bài học cũ quá chung đi cùng chỉ dẫn đúng nhóm lỗi.

[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-30]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#30
[slide-34]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#34
[slide-45]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-62]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#62
[slide-82]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#82
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
