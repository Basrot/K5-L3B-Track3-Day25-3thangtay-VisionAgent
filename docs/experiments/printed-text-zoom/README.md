# Zoom trên chữ in — thử nghiệm giữ để audit

Đây là JSON/crop nguyên từ lượt A 0070578. Ảnh đầu vào pod_01 là screenshot Word với câu gõ “Đã nhận đủ hàng.”, không phải chữ viết tay đã được xác nhận. bonus_gold_used_in_A_run.jsonl giữ chú thích gốc tại thời điểm gọi model; chỉ mục bonus hiện tại dùng printed_text thay cho handwriting_text để không chạy tiếp như ca chữ viết tay.

No-zoom trả đúng câu, CER=0; zoom thực hiện 2 crop nhưng hết vòng vẫn answer=null, CER=1 và CER bỏ dấu=1. Không bịa câu trả lời để cải thiện số liệu. Tổng latency từng nhánh được tính bằng tổng latency_ms của mọi trace_ids của nhánh, không chỉ lấy lượt cuối; raw trace vẫn nằm nguyên trong bonus/bonus_traces.jsonl. Cần gọi lại trên ca handwriting thực tế trước khi dùng làm B3/BB theo rubric.

Latency đo được: no-zoom 1767.39 ms, zoom 9872.02 ms, tăng 8104.63 ms; nhánh zoom không cải thiện câu trả lời trong lần thử chữ in này.

Việc chuyển thư mục không sửa ảnh/crop/raw response hoặc xoá record khỏi trace. Nếu cần tái hiện artifact cũ, crop theo tên file ở crops/; vị trí cũ của runner là outputs/bonus/zoom/.
