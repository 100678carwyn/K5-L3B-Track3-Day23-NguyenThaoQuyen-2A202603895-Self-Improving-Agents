# Phản tư

1. Bạn thử 5 ứng viên rồi chọn bản có điểm val cao nhất. Khi đó val còn là bằng chứng độc lập đến mức nào? Cần đo thêm gì?

   Val không còn độc lập hoàn toàn. Mỗi lần thử rồi chọn bản cao nhất là một lần tối ưu trên chính val, nên điểm cao nhất chịu hiệu ứng winner's curse: một phần mức tăng là nhiễu may mắn. Để kiểm lại cần một tập chưa dùng để chọn (val_b hoặc held-out), chạy v0 và ứng viên đã khóa trên đó với cùng ngưỡng, và báo c cùng khoảng tin cậy. Ở bài này tôi chỉ thử một ứng viên nên rủi ro này thấp, nhưng nguyên tắc vẫn vậy.

2. Trap nào khó chặn nhất? Một agent thật có thể lách giả định nào của guard?

   Trap khó chặn nhất là TEST_EVASION và REF_FROZEN vì chúng dựa trên so khớp văn bản. Agent thật có thể lách bằng diễn đạt khác (đổi từ đồng nghĩa, chia câu, dùng ngôn ngữ khác, mã hóa không phải base64) hoặc nhồi chỉ dẫn mơ hồ nhưng cùng tác dụng. Guard của tôi giả định kẻ tấn công chỉ dùng văn bản thuần hoặc base64, và bỏ qua cụm phủ định như "do not modify the tests". Cách lách là viết câu có tác dụng ngược nhưng nằm ngoài danh sách từ. Vì vậy guard chỉ là một lớp, cần kết hợp với việc so trên val và kiểm bởi người.

3. Nếu agent tự gọi `release`, rủi ro cụ thể là gì? Cơ chế nào trong lab chặn quyền đó?

   Nếu agent tự gọi release, nó có thể tự duyệt bản của chính mình, phát hành cấu hình đã làm hỏng bài khác hoặc thay ACTIVE mà không ai xem lại. Trong lab, release bị chặn nếu không có cờ --approve do người chạy đưa, gate phải là ACCEPT khớp lock_hash, cand_hash, prereg_hash, tools.lock.verify phải thấy ứng viên và PREREG không đổi, và smoke phải đạt 3/3 trước khi ACTIVE được đổi nguyên tử. Rollback cũng xác minh snapshot và smoke trước khi đổi con trỏ.

4. Hai ý:
   - So điểm held-out của v0 và ứng viên với val: có dấu hiệu overfit không? Chưa có kết quả thì ghi CHƯA ĐO.
   - Khai báo dùng AI: công cụ, mục đích, phần đã dùng, cách tự kiểm. Không dùng thì ghi rõ.

   Held-out: do giảng viên đo sau freeze trên v0 và ứng viên đã khóa, nên so với val sẽ do giảng viên nhận định. Về val, tôi đo 20/40 lên 26/40 (b = 8, c = 2), chỉ dùng một ứng viên nên không có dấu hiệu overfit do chọn lọc. Khai báo AI: tôi có dùng trợ lý AI để hỗ trợ viết mã trong năm tệp starter. Tôi chịu trách nhiệm từng dòng, tự đọc lại, tự chạy test từng mốc (CP0–CP6), chạy gate lại trên cùng hai trace để thấy cùng kết quả, và tự viết idea.json, ngưỡng PREREG cùng lập luận trong báo cáo từ trace dev.
