# Lượt tham chiếu riêng của A — origin/codex/day25-tai-infra tại 28796d0

Các file JSONL/JSON/CSV trong thư mục này được chép nguyên byte từ nhánh A bằng git show, trước khi giải quyết merge. Raw trace có 28 dòng, chuỗi hash hợp lệ và backend openai. Lượt A và lượt C đều bắt đầu từ genesis nhưng **không có bản ghi đầu chung**, nên không nối hay merge từng dòng.

Lượt canonical tiếp tục dùng trong submission/ là chuỗi 28 dòng C đã chạy theo yêu cầu người dùng, cùng predictions/convention/sweep/overlay của chính lượt đó. Lượt A được giữ riêng ở đây làm tham chiếu, không mất bằng chứng và không đổi trace_id để giả làm cùng lượt.

Nhánh main/B đã đổi has_handwriting của pod_01 thành true nhưng SHA-256 ảnh giữ nguyên a14220baf9e6b7c5c33517c39e8c8c3b8647d20ba8824dcbc42995ab7478a506. Đây vẫn là screenshot có dòng chữ gõ do C tạo trong mẫu Word trước đó. Khi tích hợp đã giữ false theo nguồn biết trước; không dùng cờ true để tuyên bố có handwriting. A có box POD khác vì evidence_hint của nhánh đó đổi thành handwritten; không trộn box/trace/metric hai lượt.

Tích hợp lịch sử A/main không có nghĩa xác nhận dữ liệu đủ điều kiện nộp. Cả hai lượt vẫn cần nguồn BYOD và ca chữ viết tay thực tế để đáp ứng protocol cuối.
