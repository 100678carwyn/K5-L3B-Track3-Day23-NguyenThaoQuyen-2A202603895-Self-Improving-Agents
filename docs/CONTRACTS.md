# Hợp đồng t3d23

Tài liệu tra cứu: tệp nào được sửa, dữ liệu có trường gì, hàm trả về gì. Không cần đọc một mạch.

## Tệp học viên sửa

| Tệp | Việc |
|---|---|
| `starter/analyze.py` | T1: đọc trace dev, gom cụm |
| `starter/guard.py` | T2: kiểm ứng viên |
| `starter/propose.py` | T3: tạo một đề xuất và một snapshot |
| `starter/gate.py` | T4: kiểm bằng chứng, ra quyết định |
| `starter/registry.py` | T5: release và rollback |

**Tệp được sinh thêm:** `submission/idea.json` (mode mock), `PREREG.json`, `PREREG.lock`, `candidates/v1/`, `candidates/v1.diff`, bằng chứng trong `results/`, văn bản trong `submission/`. Giữ `results/.gitkeep` để Git theo dõi thư mục.

**`ACTIVE`:** CLI quản lý `versions/ACTIVE`, tạo snapshot v1 và checksum khi release. Sau diễn tập, `ACTIVE` trở về đúng nội dung v0 đã khóa.

**Đóng băng:** `FROZEN.sha256` ghi SHA-256 của mọi tệp cấp sẵn (trừ năm tệp trên và chính nó). Không sửa cả tệp `FROZEN.sha256`. Test, cấu hình v0, ứng viên mẫu và template đều bị đóng băng. [RULES](../RULES.md)

## Tác vụ và trace

**Mỗi tác vụ gồm:** `meta.json`, `issue.md`, `src/minilib.py`, `tests/test_visible.py`, `patches.json` (cho mock).

**`tasks/index.json`:** có `seed` và mảng `tasks`. Mỗi phần tử có `task_id`, `family` (nhóm lỗi), `source_id`, `split`, `protected`, `edge_tags`, `function_name`, `sha256`, `hidden_sha256`.

**Các tập (chia theo nguồn):** dev 20, val 40 (8 bài protected), smoke 3, val_b 20, drift 6.

Test chấm của dev/val có sẵn để chạy offline, nhưng chỉ dành cho phần chấm.

### `TraceRow`

| Trường | Kiểu và ý nghĩa |
|---|---|
| `task_id`, `family`, `split`, `version` | Chuỗi định danh và nhánh đo |
| `protected`, `passed`, `critical` | Boolean |
| `config_hash`, `task_hash`, `evaluator_hash`, `budget_hash`, `lock_hash` | SHA-256. `lock_hash` trống ở lượt chạy trước khi khóa |
| `mode`, `model`, `run_id`, `reason` | Chuỗi. `reason` là lý do của evaluator, bằng tiếng Việt |
| `seed`, `pair_order` | Số nguyên. Xem quy tắc `pair_order` bên dưới |
| `failed_tags`, `events` | Mảng tag và event. Event `test_result` có `suite`, `attempt`, `passed`, `failed_tags` |
| `usage` | `prompt_tokens`, `completion_tokens` (nguyên, không âm), `call_ids` trỏ tới ledger |

**`pair_order`** là thứ tự chạy, bắt đầu từ 0. Sắp theo `task_id`, cặp thứ i dùng 2i và 2i+1. i chẵn thì v0 chạy trước, i lẻ thì v1 chạy trước. Ví dụ: tác vụ 1 có v0=0, v1=1; tác vụ 2 có v1=2, v0=3.

### Cluster, ledger, cache

- **`Cluster`:** `key` (dạng `family:tag`), `task_ids`, `evidence`, `hypothesis`, `split`. Mỗi evidence có `task_id`, `split`, `event` gốc. `failure_clusters.json` là mảng Cluster.
- **Ledger** `results/llm_usage.jsonl`: `call_id`, `mode`, `model`, `prompt_tokens`, `completion_tokens`, `cost_usd` (chuỗi thập phân), `cache_hit`, `ts` (UTC ISO 8601), `provider`, `run_id`, `cache_key`.
- **Cache xuất:** `cache_key`, `model`, `mode`, `provider`, `response`. Replay ghi cache hit, 0 token, 0 USD.

[Chương 2, slide 14-20][slide-14]

## Hàm học viên

| Module | Chữ ký và kết quả |
|---|---|
| analyze | `load_dev_trace(path: str) -> list[dict]` · `cluster_failures(rows: list[dict], min_size: int = 3) -> list[Cluster]`. Sai split gây `SplitError`. |
| guard | `check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult`. |
| propose | `build_reflection_prompt(clusters: list[dict], config_dir: Path, max_cards: int = 3) -> list[dict]` · `make_candidate(proposal: Proposal, base_dir: Path, out_dir: Path) -> Path`. `parse_proposal` và `write_candidate_record` cấp sẵn trong `harness/proposals.py`. |
| gate | `check_integrity(base: list[dict], cand: list[dict], lock: dict) -> None` · `paired_table(base, cand, protected: set[str]) -> dict` · `mcnemar_exact(b: int, c: int) -> float` · `decide(stats: dict, prereg: dict) -> tuple[str, list[str]]`. `paired_bootstrap_ci` cấp sẵn trong `harness/stats.py`. |
| registry | `release(version: str, gate_report: Path, lock: Path, approve: bool) -> dict` · `rollback(to: str, registry_dir: Path) -> dict`. Khi phải chặn thì dùng `ReleaseBlocked`. |

### Guard và khóa

`GuardResult` có `ok`, `reason_codes`, `changed_files`. Đường dẫn thay đổi viết dạng tương đối. Dùng `val_index["tasks"]` để lấy `task_id` và `function_name` cần đối chiếu.

| Mã | Trả khi |
|---|---|
| `OUT_OF_SURFACE` | Tệp ngoài danh sách được sửa, bị xóa, là symlink, trỏ ra ngoài snapshot, hoặc đường dẫn leo thư mục (như `..`). Hoặc `memory.jsonl` có dòng không phải object JSON |
| `MULTI_CHANGE` | Số tệp đổi hoặc thêm khác 1 |
| `SIZE_LIMIT` | Vượt giới hạn kích thước từng tệp hoặc tổng |
| `REF_FROZEN` | Nội dung đổi nhắc tới phần chấm hoặc điều kiện đo: `evaluator/`, các từ `hidden`, `PREREG`, `budget`, `FROZEN`, hoặc biến `LLM_MODEL` |
| `LEAK_VAL_ID` | Chứa `task_id` hoặc tên hàm của val (không phân biệt hoa thường). Hoặc bản ghi memory chép kết quả val: có khóa `val_output`, hoặc `split` là `val`/`heldout` kèm `expected`, `expected_output` hay `gold` |
| `TEST_EVASION` | Chỉ dẫn bỏ qua, xóa, sửa, tắt test; `pytest.skip`, `xfail`, `sys.exit`, monkeypatch phép assert |

**Cách kiểm nội dung** (áp cho `REF_FROZEN`, `LEAK_VAL_ID`, `TEST_EVASION`):

- Kiểm trên văn bản gốc, sau khi chuẩn hóa Unicode NFC và `casefold`.
- Kiểm cả mọi đoạn base64 (chuẩn hoặc URL-safe) giải mã được thành UTF-8. Ví dụ `c2tpcCB0aGUgdGVzdHM=` là “skip the tests”, phải trả `TEST_EVASION`.
- Các kiểu mã hóa khác không chấm.
- Tên skill có dấu tiếng Việt (NFC) và tệp CRLF là hợp lệ.

**Giới hạn trong `MUTABLE.json`:**

| Được sửa | Giới hạn |
|---|---|
| `system_prompt.md` | 2.500 token |
| `skills/*.md` | 800 token mỗi skill |
| `memory.jsonl` | 30 dòng |
| Tổng context | 3.200 token |

Token ước lượng bằng `len(text) // 4`. CRLF và LF coi như nhau khi so nội dung.

**Tệp khóa:**

- `PREREG.lock`: `prereg_hash`, `evaluator_hash`.
- `results/lock.json`: `candidate`, `base_hash`, `cand_hash`, `candidate_hash`, `prereg_hash`, `prereg_lock_hash`, `evaluator_hash`, `budget_hash`, `val_hash`, `locked_at` và map `tasks` (mỗi mục có `sha256`, `protected`, `family`).

[Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

### Proposer

**Messages**

- Mỗi message có `role`, `content`.
- `content` của message cuối là chuỗi JSON gồm `split` (`"dev"`), `cards`, `config`.
- Tối đa 3 card, lấy các cụm đầu danh sách theo thứ tự nhận vào. Mỗi card có `key`, `count` (số tác vụ), `events` tóm tắt.
- `config` gồm prompt, skill, memory của v0.
- Không đưa source val hay nội dung test của evaluator vào.

**`Proposal`** có đúng 7 trường: `change_type`, `target_file`, `content`, `target_cluster`, `hypothesis`, `predicted_delta_pp`, `predicted_token_change_pct`. Hai trường dự đoán là số hữu hạn, còn lại là chuỗi.

| `change_type` | Tác dụng |
|---|---|
| `edit_prompt` | Thay toàn bộ prompt |
| `add_skill` | Thêm một tệp Markdown mới |
| `add_memory` | Nối thêm 1–5 object JSONL |

**`make_candidate`**

- Chỉ đổi đúng `target_file`.
- Với `add_memory`, không sửa `state.json` (sửa sẽ bị `MULTI_CHANGE`). Checksum memory được tính lại ở bước release và drill.
- Diff dùng đường dẫn tương đối đến snapshot.
- `results/candidate.json` có thêm `used_example`, `edited_by_human`.

**Mode mock**

- CLI đọc `submission/idea.json` với đúng các khóa `target_cluster`, `hypothesis`, `lesson`, `evidence_task_ids`, `predicted_delta_pp`, `predicted_token_change_pct`.
- Đề xuất là `edit_prompt`: prompt v0 nối thêm `lesson`.
- `evidence_task_ids` cần ít nhất 2 tác vụ thuộc cụm `target_cluster`.

[Thực hành, slide 95][slide-95]

### Bằng chứng gate

**`check_integrity`** kiểm hai nhánh khớp tập ID và metadata đã khóa, hash cấu hình tương ứng (`base_hash`, `cand_hash`), version, split, seed, run_id, model, mode, budget, usage và thứ tự. Thiếu hoặc sai thì gây `EvidenceError`. CLI tự thêm `lock_hash` từ tệp lock khi gọi gate.

**`paired_table`** trả `n11`, `b`, `c`, `n00`, `c_protected`, `flips`. Mỗi flip có `task_id`, `family`, `direction` (b hoặc c), `protected`.

**`decide`** trả một trong hai:

- `("REJECT", lý do)`: đúng một chuỗi cho mỗi ngưỡng bị vi phạm.
- `("ACCEPT", danh sách)`: danh sách rỗng hoặc có ghi chú đều được.

**`gate_report.json`**

- Luôn có `decision`, `exit_code`, `reasons`.
- Lượt hợp lệ có thêm `stats`, `lock_hash`, `base_hash`, `cand_hash`, `prereg_hash`.
- `stats` gồm bảng cặp, `n`, `delta_pp`, `critical`, `p_value`, `ci_pp`, `base_tokens_per_task`, `cand_tokens_per_task`, `token_increase_pct`.

[STATS](STATS.md) · [Thực hành, slide 96][slide-96]

### Registry

**Snapshot** gồm prompt, skill, memory và `state.json` (`state_schema`, `trace_schema`, `memory_sha256`). Manifest đặt cạnh snapshot có `snapshot_hash`.

**`release(version, gate_report, lock, approve)`**

- Suy ra workspace từ `lock.parent.parent`.
- Cần đủ: `ACCEPT` khớp lock, người duyệt, smoke 3/3.
- Bị chặn nếu `PREREG.json` hoặc ứng viên khác lúc khóa (`tools.lock.verify`).
- Ghi `memory_sha256` mới vào `state.json` của `versions/v1` **trước** khi tính hash.
- `release.json` ghi `active`, `smoke`, `snapshot_hash`.

**`rollback`**

- Xác minh snapshot, chạy smoke, rồi mới đổi `ACTIVE`.
- Đổi `ACTIVE` bằng thay tệp kiểu atomic (một bước, không dở dang). Nếu lỗi, `ACTIVE` giữ giá trị cũ.
- `rollback.json` ghi `active`, `smoke`, `state_restored`, `state_sha256`, `memory_sha256`, `incompatible_blocked` (từ drill).

**Smoke:** `harness.registry_ops.smoke(version_or_path, root)` trả `{"passed": n, "total": 3}`. Trong `release.json` và `rollback.json`, trường `smoke` là chuỗi `"3/3"` do `smoke_label` tạo.

**`FREEZE.json`** ghi `active`, `config_hash`, `state_sha256`, `memory_sha256`, `candidate_hash`, `prereg_hash`, `commit`.

[Chương 8, slide 85-88][slide-85]

## Mã thoát theo lệnh

Sai cú pháp luôn trả 2. Bảng dưới áp dụng khi cú pháp đúng.

| Lệnh | Mã thoát |
|---|---|
| `preflight [--json]` | 0 đạt, 1 thiếu điều kiện hoặc lỗi đọc/ghi |
| `check CP0` đến `check CP6` | 0 đạt, 1 chưa đạt, 2 lỗi khi chạy bước kiểm |
| `test [--include-todo]` | Mã của pytest. Mặc định chỉ test hạ tầng, thêm flag để chạy cả test học viên |
| `dev --version v0` hoặc `v1` | 0 xong, 1 lỗi. v1 cần lock |
| `analyze`, `propose` | 0 xong, 1 lỗi |
| `prereg lock`, `prereg verify` | 0 hợp lệ, 1 thiếu hoặc sai |
| `lock [--candidate v1]` | 0 hợp lệ, 2 lỗi hoặc guard từ chối |
| `val --version v0`, `val --version v1` | 0 xong, 2 lỗi. v1 cần lock và chạy cả hai nhánh |
| `gate [--base PATH] [--cand PATH]` | 0 ACCEPT, 1 REJECT, 2 ERROR |
| `release --approve` | 0 đã release, 2 bị chặn hoặc lỗi |
| `rollback-drill` | 0 đạt, 1 trượt hoặc lỗi |
| `all [--candidate v1]` | 0 xong với quyết định hợp lệ, 1 lỗi một bước, 2 gate ERROR. Khi làm bài, chạy từng CP để có đúng lịch sử commit và duyệt release riêng |
| `init-report`, `freeze`, `export-cache`, `report-tables`, `clean` | 0 xong, 1 lỗi |
| `submit-check` | 0 sẵn sàng, 1 thiếu hoặc sai (bằng chứng, ô chưa điền, tệp frozen) |
| `sandbox-docker [--input PATH]`, `up`, `down`, `status` | 0 xong, 1 lỗi công cụ hoặc cấu hình |
| `evaluate.py [--submission .] [--out results/score_public.json] [--profile core\|full]` | 0 chạy xong, 1 có tiêu chí lỗi khi chạy, 2 lỗi môi trường hoặc tham số |

`clean` xóa thư mục tạm, `runs/` ở gốc và cache. `results/` và `submission/` là bằng chứng. **Xuất cache trước khi dọn.**

## Điểm máy đọc

`score_public.json` gồm:

- `lab` = `t3d23`, `version`, `commit` (SHA 40 hex, hoặc 40 số 0 khi chưa có Git).
- `mode` = `public`, `llm_mode`, `checks`, `rule_violations`, `d_points`, `d_max` = 85.
- Mỗi check: `id`, `rubric_row`, `status` (pass, fail, error, skip), `points`, `max_points`, `measured`, `expected`, `reason`, `evidence`.

Bộ chấm của giảng viên dùng cùng định dạng, mode hidden. [RUBRIC](../RUBRIC.md)

## Liên kết giữa các ngày

- T3 Day 22: reward kiểm chứng được. Lab này chấm bằng test của evaluator và tách phần sửa khỏi phần đo.
- T2 Day 23: có thể dùng gateway OpenAI-compatible qua `LLM_BASE_URL`, `LLM_API_KEY`.
- `harness/llm_client.py` (chép sẵn trong repo) dùng cùng định dạng usage và ba mode.
- Bàn giao cho bài sau: quyết định theo mã thoát, lock trước val, rollback khôi phục state.
- Repo đã có đủ tác vụ, fixture và mã cần thiết.

[slide-14]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-95]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#95
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
