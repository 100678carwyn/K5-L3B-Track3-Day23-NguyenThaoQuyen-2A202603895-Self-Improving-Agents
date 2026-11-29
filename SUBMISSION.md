# Nộp bài t3d23

## Repo và commit chấm

Dùng repo Git private `ai20k-gd2-t3d23-<mssv>`, với mã sinh viên thay phần trong dấu ngoặc nhọn. Mời giảng viên quyền đọc. Nộp URL repo và SHA đủ 40 ký tự trên LMS. Commit được chấm là commit cuối trước hạn tương ứng với SHA đã nộp. Giữ lịch sử CP2, CP3, CP4 và tránh force-push sau hạn. Lịch sử kiểm chứng rằng khóa có trước trace val. [Thực hành, slide 97][slide-97]

## Hạn nộp

- **Hạn nộp bài** `<HẠN NỘP do giảng viên công bố>`. Điều phối viên điền ngày và giờ theo ICT (UTC+7).
- **Quy định nộp muộn** `<QUY ĐỊNH NỘP MUỘN do giảng viên công bố>`. Điều phối viên điền điều kiện chấp nhận và mức trừ nếu có.

## Tệp nộp

| Nhóm | Đường dẫn |
|---|---|
| Mã học viên | `starter/analyze.py`, `starter/guard.py`, `starter/propose.py`, `starter/gate.py`, `starter/registry.py` |
| Ngưỡng | `PREREG.json`, `PREREG.lock` |
| Ý tưởng mock | `submission/idea.json` |
| Ứng viên | `candidates/v1/` khi tự tạo, `candidates/v1.diff`, `results/candidate.json`, `results/lock.json`. Đường mẫu dùng thư mục được cấp sẵn. |
| Đo | `results/preflight.json`, `results/failure_clusters.json`, `results/runs/v0-dev.jsonl`, `results/runs/v0-val.jsonl`, `results/runs/v1-val.jsonl`, `results/gate_report.json` |
| Tái lập | `results/llm_usage.jsonl`, `results/llm_cache/` |
| Registry | `results/rollback.json`, `results/FREEZE.json`, `results/release.json` nếu đã release. Release cũng tạo `versions/v1/` và `versions/v1.sha256.json`, commit hai mục này; `versions/ACTIVE` phải là `v0` sau diễn tập |
| Báo cáo | `submission/REPORT.md`, `submission/REFLECTION.md` |
| Tự chấm | `results/score_public.json` |
| Stretch | Bằng chứng tương ứng nếu thực hiện. [STRETCH](docs/STRETCH.md) |

Không commit `.env`, `.cache/`, `.work/`, `.venv/` hoặc thư mục tạm cấp gốc `runs/`. Bằng chứng `results/runs/` được theo dõi trong Git.

## Tự kiểm trước khi gửi LMS

1. Chạy `python run.py export-cache` và `python run.py report-tables`. Mở báo cáo và phản tư, điền các ô `_(điền)_`.
2. Chạy `python run.py submit-check` và kiểm dòng `SẴN SÀNG NỘP (không phải điểm chính thức)`.
3. Chạy `python evaluate.py` và đọc `results/score_public.json` để khoanh vùng tiêu chí. Kiểm danh sách `rule_violations`.
4. Commit sản phẩm, chạy `git status --short`, `git log --oneline` và `git rev-parse HEAD`. Kiểm worktree sạch, CP2 trước CP3, CP3 trước commit trace v1-val. Gửi SHA và URL sau khi đẩy commit đó lên repo private.

[slide-97]: ../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#97
