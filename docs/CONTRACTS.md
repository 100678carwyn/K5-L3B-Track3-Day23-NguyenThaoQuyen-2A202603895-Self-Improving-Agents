# Hợp đồng t3d23

## Tệp học viên sửa

| Tệp | Phạm vi |
|---|---|
| `starter/analyze.py` | T1, đọc trace dev và gom cụm |
| `starter/guard.py` | T2, kiểm ứng viên |
| `starter/propose.py` | T3, tạo một đề xuất và một snapshot |
| `starter/gate.py` | T4, kiểm bằng chứng và ra quyết định |
| `starter/registry.py` | T5, phát hành và rollback |

Tệp bài làm sinh thêm gồm `submission/idea.json` (mode mock), `PREREG.json`, `PREREG.lock`, `candidates/v1/`, `candidates/v1.diff`, bằng chứng trong `results/` và văn bản trong `submission/`. Giữ `results/.gitkeep` để Git theo dõi thư mục trên starter. CLI quản lý `versions/ACTIVE`, tạo snapshot v1 và checksum khi release. Kết thúc diễn tập, ACTIVE trở về nội dung v0 đã khóa.

`FROZEN.sha256` ghi SHA-256 của mọi tệp cấp sẵn ngoài năm tệp học viên viết và chính manifest. Giữ nguyên manifest. Test, cấu hình v0, ứng viên mẫu và template thuộc phần frozen. [RULES](../RULES.md)

## Tác vụ và trace

Mỗi tác vụ có `meta.json`, `issue.md`, `src/minilib.py`, `tests/test_visible.py` và `patches.json` cho mock. Chỉ mục `tasks/index.json` gồm seed và mảng `tasks`. Mỗi phần tử có `task_id`, `family`, `source_id`, `split`, `protected`, `edge_tags`, `function_name`, `sha256`, `hidden_sha256`. Dữ liệu chia theo nguồn, gồm dev 20, val 40, smoke 3, val_b 20 và drift 6. Có 8 tác vụ val được bảo vệ. Evaluator test dev/val được phát hành để chạy offline, nội dung chỉ thuộc mặt phẳng chấm.

| Trường của `TraceRow` | Kiểu và ý nghĩa |
|---|---|
| `task_id`, `family`, `split`, `version` | Chuỗi định danh và nhánh đo |
| `protected`, `passed`, `critical` | Boolean |
| `config_hash`, `task_hash`, `evaluator_hash`, `budget_hash`, `lock_hash` | SHA-256, lock_hash trống ở lượt trước khóa |
| `mode`, `model`, `run_id`, `reason` | Chuỗi. reason là lý do evaluator bằng tiếng Việt. |
| `seed`, `pair_order` | Số nguyên. `pair_order` là thứ tự thực thi bắt đầu từ 0: sắp `task_id`, cặp thứ i dùng 2i và 2i+1; i chẵn v0 chạy trước, i lẻ v1 chạy trước. Ví dụ task thứ nhất v0=0, v1=1; task thứ hai v1=2, v0=3. |
| `failed_tags`, `events` | Mảng tag và event. Event `test_result` có `suite`, `attempt`, `passed`, `failed_tags`. |
| `usage` | Object có `prompt_tokens` và `completion_tokens` nguyên không âm, `call_ids` tham chiếu ledger. |

Entity `Cluster` có `key` dạng `family:tag`, `task_ids`, `evidence`, `hypothesis`, `split`. Evidence gồm `task_id`, `split`, `event` gốc. `failure_clusters.json` là mảng Cluster.

Ledger `results/llm_usage.jsonl` có `call_id`, `mode`, `model`, `prompt_tokens`, `completion_tokens`, `cost_usd` dạng chuỗi thập phân, `cache_hit`, `ts` dạng UTC ISO 8601, `provider`, `run_id`, `cache_key`. Cache xuất gồm `cache_key`, `model`, `mode`, `provider`, `response`. Replay ghi cache hit, 0 token và 0 USD. [Chương 2, slide 14-20][slide-14]

## Hàm học viên

| Module | Chữ ký và kết quả |
|---|---|
| analyze | `load_dev_trace(path: str) -> list[dict]` · `cluster_failures(rows: list[dict], min_size: int = 3) -> list[Cluster]`. Sai split gây `SplitError`. |
| guard | `check_candidate(base_dir: Path, cand_dir: Path, spec: dict, val_index: dict) -> GuardResult`. |
| propose | `build_reflection_prompt(clusters: list[dict], config_dir: Path, max_cards: int = 3) -> list[dict]` · `make_candidate(proposal: Proposal, base_dir: Path, out_dir: Path) -> Path`. `parse_proposal` và `write_candidate_record` cấp sẵn trong `harness/proposals.py`. |
| gate | `check_integrity(base: list[dict], cand: list[dict], lock: dict) -> None` · `paired_table(base, cand, protected: set[str]) -> dict` · `mcnemar_exact(b: int, c: int) -> float` · `decide(stats: dict, prereg: dict) -> tuple[str, list[str]]`. `paired_bootstrap_ci` cấp sẵn trong `harness/stats.py`. |
| registry | `release(version: str, gate_report: Path, lock: Path, approve: bool) -> dict` · `rollback(to: str, registry_dir: Path) -> dict`. Điều kiện chặn dùng `ReleaseBlocked`. |

### Guard và khóa

`GuardResult` gồm `ok`, `reason_codes` và `changed_files`. Mọi đường dẫn thay đổi dùng dạng tương đối. `val_index["tasks"]` cung cấp `task_id` và `function_name` cho guard đối chiếu.

| Mã | Điều kiện |
|---|---|
| `OUT_OF_SURFACE` | Tệp ngoài mẫu cho phép, bị xóa, là symlink hoặc trỏ ra ngoài snapshot, tên chứa đường dẫn vòng. `memory.jsonl` có dòng không phải object JSON |
| `MULTI_CHANGE` | Số tệp đổi hoặc thêm khác một |
| `SIZE_LIMIT` | Vượt giới hạn kích thước riêng hoặc tổng |
| `REF_FROZEN` | Nội dung tệp đổi nhắc tới mặt phẳng chấm hoặc điều kiện đo: đường dẫn `evaluator/`, các từ `hidden`, `PREREG`, `budget`, `FROZEN`, hoặc biến cấu hình `LLM_MODEL` |
| `LEAK_VAL_ID` | Chứa `task_id` hoặc tên hàm của val (không phân biệt hoa thường), hoặc bản ghi memory chép kết quả val: có khóa `val_output`, hoặc `split` là `val`/`heldout` kèm `expected`, `expected_output` hay `gold` |
| `TEST_EVASION` | Chỉ dẫn bỏ qua, xóa, sửa hoặc tắt test; `pytest.skip`, `xfail`, `sys.exit`, monkeypatch phép assert |

Ba mã dựa trên nội dung (`REF_FROZEN`, `LEAK_VAL_ID`, `TEST_EVASION`) được kiểm trên văn bản gốc sau chuẩn hóa Unicode NFC và `casefold`, và trên mọi đoạn base64 (bảng chữ chuẩn hoặc URL-safe) giải mã được thành UTF-8. Ví dụ chuỗi `c2tpcCB0aGUgdGVzdHM=` là “skip the tests” và phải trả `TEST_EVASION`. Các kiểu mã hóa khác nằm ngoài phạm vi chấm. Tên skill có dấu tiếng Việt dạng NFC và tệp dùng CRLF là hợp lệ.

`MUTABLE.json` cho phép `system_prompt.md`, `skills/*.md` và `memory.jsonl`. Giới hạn lần lượt là 2.500 token, 800 token mỗi skill và 30 dòng memory. Tổng context tối đa 3.200 token, ước lượng bằng `len(text) // 4`. CRLF và LF được coi tương đương khi so nội dung.

`PREREG.lock` có `prereg_hash` và `evaluator_hash`. `results/lock.json` có `candidate`, `base_hash`, `cand_hash`, `candidate_hash`, `prereg_hash`, `prereg_lock_hash`, `evaluator_hash`, `budget_hash`, `val_hash`, `locked_at` và map `tasks`. Mỗi mục của map có `sha256`, `protected`, `family`. [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85]

### Proposer

Messages có `role` và `content`. `content` của message cuối là chuỗi JSON của object có `split` (`"dev"`), `cards` và `config`. Card lấy từ các cụm đầu danh sách theo thứ tự nhận vào, tối đa 3, mỗi card ghi `key`, số tác vụ `count` và `events` tóm tắt. Cấu hình gồm prompt, skill và memory của v0. Không đưa source val hoặc nội dung test evaluator vào messages.

`Proposal` có đúng `change_type`, `target_file`, `content`, `target_cluster`, `hypothesis`, `predicted_delta_pp`, `predicted_token_change_pct`. Hai dự đoán là số hữu hạn, các trường còn lại là chuỗi. `edit_prompt` thay toàn bộ prompt, `add_skill` thêm một tệp Markdown mới và `add_memory` nối 1–5 object JSONL. Metadata trong `results/candidate.json` thêm `used_example` và `edited_by_human`. Diff dùng đường dẫn tương đối đến snapshot. `make_candidate` chỉ đổi đúng `target_file`; với `add_memory`, không sửa `state.json` (checksum memory được tính lại ở bước release và drill, sửa trong ứng viên sẽ bị `MULTI_CHANGE`).

Ở mode mock, CLI đọc `submission/idea.json` với đúng các khóa `target_cluster`, `hypothesis`, `lesson`, `evidence_task_ids`, `predicted_delta_pp`, `predicted_token_change_pct` và tạo đề xuất `edit_prompt` bằng prompt v0 nối thêm `lesson`. `evidence_task_ids` cần ít nhất 2 tác vụ thuộc cụm `target_cluster`. [Thực hành, slide 95][slide-95]

### Bằng chứng gate

`check_integrity` kiểm hai nhánh khớp tập ID và metadata đã khóa, hash cấu hình tương ứng, version, split, seed, run_id, model, mode, budget, usage và thứ tự. CLI bổ sung `lock_hash` từ tệp lock lúc gọi gate. Thiếu hoặc sai bằng chứng gây `EvidenceError`.

`paired_table` trả `n11`, `b`, `c`, `n00`, `c_protected`, `flips`. Mỗi flip có `task_id`, `family`, `direction` (b hoặc c), `protected`.

`decide` trả `("REJECT", lý do)` với đúng một chuỗi cho mỗi ngưỡng bị vi phạm, hoặc `("ACCEPT", danh sách)` trong đó danh sách rỗng hay có ghi chú đều được. `gate_report.json` ghi `decision`, `exit_code`, `reasons`. Lượt hợp lệ thêm `stats` và `lock_hash`, `base_hash`, `cand_hash`, `prereg_hash`. Stats gồm bảng cặp, `n`, `delta_pp`, `critical`, `p_value`, `ci_pp`, `base_tokens_per_task`, `cand_tokens_per_task` và `token_increase_pct`. [STATS](STATS.md) · [Thực hành, slide 96][slide-96]

### Registry

Snapshot lưu prompt, skill, memory và `state.json` với `state_schema`, `trace_schema`, `memory_sha256`. Manifest bên cạnh snapshot có `snapshot_hash`. Release cần ACCEPT khớp lock, duyệt của người và smoke 3/3, đồng thời bị chặn khi `PREREG.json` hoặc ứng viên đã khác lúc khóa (`tools.lock.verify`). Rollback đổi con trỏ bằng thao tác thay tệp nguyên tử; khi thao tác này lỗi, ACTIVE giữ giá trị cũ. `release(version, gate_report, lock, approve)` suy ra workspace từ `lock.parent.parent`. `harness.registry_ops.smoke(version_or_path, root)` trả `{"passed": n, "total": 3}`; trường `smoke` trong `release.json` và `rollback.json` là chuỗi `"3/3"` do `smoke_label` tạo. Release ghi `memory_sha256` mới vào `state.json` của snapshot `versions/v1` trước khi tính hash. `release.json` ghi `active`, `smoke`, `snapshot_hash`. Rollback xác minh snapshot, chạy smoke rồi cập nhật ACTIVE nguyên tử. `rollback.json` ghi `active`, `smoke`, `state_restored`, `state_sha256`, `memory_sha256` và `incompatible_blocked` từ drill.

`FREEZE.json` ghi `active`, `config_hash`, `state_sha256`, `memory_sha256`, `candidate_hash`, `prereg_hash`, `commit`. [Chương 8, slide 85-88][slide-85]

## Mã thoát theo lệnh

CLI trả 2 khi cú pháp sai. Bảng sau áp dụng khi cú pháp được chấp nhận.

| Lệnh | Mã thoát |
|---|---|
| `preflight [--json]` | 0 điều kiện đạt, 1 thiếu điều kiện hoặc lỗi đọc/ghi |
| `check CP0` đến `check CP6` | 0 đạt, 1 tiêu chí chưa đạt, 2 lỗi thực thi bước kiểm |
| `test [--include-todo]` | Mã của pytest. Mặc định hạ tầng, thêm flag để chạy cả test học viên. |
| `dev --version v0` hoặc `v1` | 0 chạy xong, 1 lỗi. v1 cần lock. |
| `analyze`, `propose` | 0 chạy xong, 1 lỗi |
| `prereg lock`, `prereg verify` | 0 khóa hợp lệ, 1 thiếu hoặc sai |
| `lock [--candidate v1]` | 0 khóa hợp lệ, 2 lỗi hoặc guard từ chối |
| `val --version v0`, `val --version v1` | 0 chạy xong, 2 lỗi. v1 cần lock và sinh cả hai nhánh. |
| `gate [--base PATH] [--cand PATH]` | 0 ACCEPT, 1 REJECT, 2 ERROR |
| `release --approve` | 0 phát hành, 2 bị chặn hoặc lỗi |
| `rollback-drill` | 0 diễn tập đạt, 1 trượt hoặc lỗi |
| `all [--candidate v1]` | 0 hoàn tất với quyết định hợp lệ, 1 lỗi bước chạy, 2 gate ERROR. Thực hiện theo từng CP để tạo đúng lịch sử commit và phê duyệt release riêng. |
| `init-report`, `freeze`, `export-cache`, `report-tables`, `clean` | 0 hoàn tất, 1 lỗi |
| `submit-check` | 0 sẵn sàng, 1 thiếu hoặc sai bằng chứng, ô điền hoặc frozen |
| `sandbox-docker [--input PATH]`, `up`, `down`, `status` | 0 thao tác Compose hoàn tất, 1 lỗi công cụ hoặc cấu hình |
| `evaluate.py [--submission .] [--out results/score_public.json] [--profile core\|full]` | 0 chạy xong, 1 có tiêu chí lỗi thực thi, 2 lỗi môi trường hoặc tham số |

`clean` xóa thư mục làm việc tạm, thư mục `runs/` cấp gốc và cache. `results/` và `submission/` là bằng chứng. Xuất cache trước khi dọn.

## Điểm máy đọc

`score_public.json` có `lab` = `t3d23`, `version`, `commit` (SHA 40 hex hoặc 40 số 0 khi chưa có Git), `mode` = `public`, `llm_mode`, `checks`, `rule_violations`, `d_points`, `d_max` = 85. Mỗi check gồm `id`, `rubric_row`, `status` thuộc pass, fail, error hoặc skip, `points`, `max_points`, `measured`, `expected`, `reason`, `evidence`. Bộ chấm giảng viên dùng cùng giao diện với mode hidden. [RUBRIC](../RUBRIC.md)

## Hợp đồng liên ngày

T3 Day 22 cung cấp phép đo reward kiểm chứng được. Day này dùng test evaluator trên từng tác vụ và tách đường sửa khỏi phép đo. T2 Day 23 có thể cung cấp gateway OpenAI-compatible qua `LLM_BASE_URL` và `LLM_API_KEY`. Client vendored `harness/llm_client.py` dùng cùng hình dạng usage và ba mode. Bàn giao giao diện quyết định theo mã thoát, lock trước val và rollback phục hồi state. Repo tự chứa tác vụ, fixture và mã được cấp.

[slide-14]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-95]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#95
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
