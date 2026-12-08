# Nộp bài t3d23

## Nộp gì lên LMS

1. Tạo repo Git **private** `ai20k-gd2-t3d23-<mssv>` (`<mssv>` là mã sinh viên).
2. Mời giảng viên quyền đọc.
3. Nộp URL repo và SHA đủ 40 ký tự.

Giảng viên chấm commit cuối trước hạn, đúng SHA đã nộp. Giữ lịch sử CP2, CP3, CP4 và không force-push sau hạn: lịch sử này chứng minh bạn đã khóa trước khi chạy val. [Thực hành, slide 97][slide-97]

## Hạn nộp

- **Hạn nộp bài** `<HẠN NỘP do giảng viên công bố>`. Điều phối viên điền ngày và giờ theo ICT (UTC+7).
- **Quy định nộp muộn** `<QUY ĐỊNH NỘP MUỘN do giảng viên công bố>`. Điều phối viên điền điều kiện chấp nhận và mức trừ nếu có.

## Tệp nộp

| Nhóm | Đường dẫn |
|---|---|
| Mã của bạn | `starter/analyze.py`, `starter/guard.py`, `starter/propose.py`, `starter/gate.py`, `starter/registry.py` |
| Ngưỡng | `PREREG.json`, `PREREG.lock` |
| Ý tưởng (mock) | `submission/idea.json` |
| Ứng viên | `candidates/v1.diff`, `results/candidate.json`, `results/lock.json`, thêm `candidates/v1/` nếu tự tạo (ứng viên mẫu dùng thư mục có sẵn) |
| Số đo | `results/preflight.json`, `results/failure_clusters.json`, `results/runs/v0-dev.jsonl`, `results/runs/v0-val.jsonl`, `results/runs/v1-val.jsonl`, `results/gate_report.json` |
| Tái lập | `results/llm_usage.jsonl`, `results/llm_cache/` |
| Registry | `results/rollback.json`, `results/FREEZE.json` |
| Nếu đã release | `results/release.json`, `versions/v1/`, `versions/v1.sha256.json` |
| Báo cáo | `submission/REPORT.md`, `submission/REFLECTION.md` |
| Tự chấm | `results/score_public.json` |
| Stretch (nếu làm) | Bằng chứng tương ứng, xem [STRETCH](docs/STRETCH.md) |

- `versions/ACTIVE` phải là `v0` sau khi diễn tập rollback.
- **Không commit:** `.env`, `.cache/`, `.work/`, `.venv/`, thư mục tạm `runs/` ở gốc. (`results/runs/` thì **có** commit.)

## Tự kiểm trước khi nộp

1. Chạy `python run.py export-cache` và `python run.py report-tables`.
2. Điền hết các ô `_(điền)_` trong báo cáo và phản tư.
3. Chạy `python run.py submit-check`, phải thấy `SẴN SÀNG NỘP (không phải điểm chính thức)`.
4. Chạy `python evaluate.py`. Đọc `results/score_public.json` để biết tiêu chí nào chưa đạt, kiểm `rule_violations`.
5. Commit, rồi chạy `git status --short`, `git log --oneline`, `git rev-parse HEAD`.
6. Kiểm: worktree sạch, CP2 trước CP3, CP3 trước commit có trace v1-val.
7. Push lên repo private, rồi gửi SHA và URL.

[slide-97]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#97
