# Kiến trúc vòng cải thiện

Hệ thống chia ba tầng. Mỗi tầng có giới hạn riêng về dữ liệu, quyền ghi và quyền quyết định. [Chương 2, slide 14-20][slide-14] · [Chương 8, slide 85-88][slide-85]

```mermaid
flowchart LR
    subgraph EXEC["Thực thi"]
        V0["Snapshot v0"] --> DEV["Agent + tác vụ dev"]
        DEV --> TR["Trace dev đã rút gọn"]
        SB["Policy AST + sandbox"] --- DEV
        LL["Client mock / live / replay"] --- DEV
    end
    subgraph OPT["Tối ưu"]
        TR --> A["T1 · Gom cụm lỗi"]
        A --> P["T3 · Proposer tạo một thay đổi"]
        V0 --> P
    end
    subgraph REL["Phát hành"]
        PR["T2 · Chốt PREREG"] --> LK["Guard và khóa ứng viên"]
        P --> LK
        LK --> E["T4 · Đo val theo cặp bằng evaluator"]
        E --> G["Gate kiểm bằng chứng và ngưỡng"]
        G -->|ACCEPT + duyệt| R["T5 · Release"]
        G -->|REJECT hoặc ERROR| K["Giữ ACTIVE"]
        R --> D["Rollback + smoke + freeze"]
        K -->|REJECT hợp lệ| D
        D --> B["T6 · Báo cáo"]
    end
    V0 --> E
```

## 1. Tầng thực thi: chạy agent

- T0 kiểm đầu vào để mọi lượt chạy có cùng điểm xuất phát.
- Agent đọc issue, source và test công khai của tác vụ.
- Policy AST (kiểm cấu trúc mã) xét bản vá hàm trước khi sandbox chạy test.
- Client ghi mỗi lượt gọi vào `results/llm_usage.jsonl`. Harness ghi trace từng tác vụ.

[Chương 5, slide 45-48][slide-45] · [Thực hành, slide 93][slide-93]

## 2. Tầng tối ưu: đề xuất thay đổi

- T1 gom trace dev thành cụm lỗi.
- T3 gửi card dev đã rút gọn và cấu hình v0 cho model, nhận về JSON.
- Lệnh CLI (không phải model) ghi một diff vào `candidates/`.
- Nhờ vậy dữ liệu val không lọt vào đề xuất, và đo được tác động của đúng một thay đổi.

[Chương 2, slide 14-20][slide-14] · [Thực hành, slide 95][slide-95]

## 3. Tầng phát hành: quyết định

- Guard kiểm diff, PREREG được xác minh, rồi khóa ứng viên.
- Runner dựa vào lock, chạy v0 và v1 trên cùng tập val.
- Evaluator trả đạt/trượt và nhãn trường hợp biên.
- Gate xét bằng chứng đó theo ngưỡng.
- Registry chỉ đổi `ACTIVE` sau khi được duyệt và qua smoke, rồi kiểm việc khôi phục state.

[Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

## Sau quyết định

- Báo cáo lấy kết quả gate, dự đoán và rollback từ `results/`.
- Cache xuất ra để replay.
- Freeze chốt phiên bản trước khi đo held-out.

[Thực hành, slide 97][slide-97]

[slide-14]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-45]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-93]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
[slide-95]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#95
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
[slide-97]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#97
