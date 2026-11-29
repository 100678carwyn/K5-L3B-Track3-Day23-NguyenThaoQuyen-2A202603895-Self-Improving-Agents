# Kiến trúc vòng cải thiện

Ba mặt phẳng giới hạn dữ liệu, quyền ghi và quyền quyết định trong từng bước. Xem [vòng cải thiện ở chương 2, slide 14-20][slide-14] và [phát hành ở chương 8, slide 85-88][slide-85].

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

1. **Thực thi.** Agent đọc issue, source và test công khai của tác vụ. Policy AST kiểm patch thay hàm trước khi sandbox chạy test. Client ghi từng lượt vào `results/llm_usage.jsonl`, harness ghi trace theo tác vụ. Bước T0 kiểm đầu vào để các lượt thực thi có cùng điểm xuất phát. [Chương 5, slide 45-48][slide-45] · [Thực hành, slide 93][slide-93]
2. **Tối ưu.** T1 biến trace dev thành cụm. T3 gửi card dev đã rút gọn cùng cấu hình v0 và tạo một diff trong `candidates/`. Mô hình reflection trả JSON, thao tác ghi do CLI điều phối. Thiết kế này giữ dữ liệu val ngoài đề xuất và cho phép đo tác động của một thay đổi. [Chương 2, slide 14-20][slide-14] · [Thực hành, slide 95][slide-95]
3. **Phát hành.** Guard kiểm diff và mặt phẳng này xác minh PREREG trước khi khóa ứng viên. Runner dùng lock để đánh giá v0 và v1 trên cùng val. Evaluator trả trạng thái và tag ca biên, gate dùng bằng chứng độc lập để áp ngưỡng. Registry chỉ đổi ACTIVE sau phê duyệt và smoke, rồi kiểm khôi phục state. [Chương 3, slide 25-29][slide-25] · [Chương 8, slide 85-88][slide-85] · [Thực hành, slide 96][slide-96]

Báo cáo ghép biên bản gate, dự đoán và rollback từ `results/`. Cache xuất ra phục vụ replay. Freeze xác định snapshot để đo held-out sau khi đã chốt phiên bản. [Thực hành, slide 97][slide-97]

[slide-14]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#14
[slide-25]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#25
[slide-45]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#45
[slide-85]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#85
[slide-93]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#93
[slide-95]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#95
[slide-96]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#96
[slide-97]: ../../../../../../../Slides/MainAICohort/decks-html/L3L4/Phase2/Track3/day23-self-improving-agents/index.html#97
