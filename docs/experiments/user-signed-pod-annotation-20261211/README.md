# Gold POD chữ ký người dùng — 11/12/2026

Nguồn: `../pod-ai-acknowledgment-20261211/pod_user_signature_original.png`, ảnh gốc người dùng gửi sau khi tự ký bằng Word Draw và chuột. Không dùng bản imagegen có câu xác nhận AI. Sao chép nguyên byte vào `submission/images/main/pod_01.png`; PROVIDED prepare báo unchanged (không resize/xoay/EXIF cần sửa).

Nhãn do assistant xem ảnh và gán theo yêu cầu người dùng, không khai B hoặc người độc lập đã duyệt. Vùng chữ ký mực xanh, bao cả nét dài chạm đường dưới, được khoanh pixel xyxy **[78,430,260,526]** trên ảnh **616×558**, quy đổi PROVIDED annotate_boxes.py thành **[127,771,422,943]** norm1000. Gold decision APPROVE: phiếu thực hành báo ĐÃ GIAO và có chữ ký người nhận. Đây là đánh giá chứng từ minh hoạ, không xác minh giao hàng ngoài đời.

- `has_handwriting=true`: nét ký do người dùng trực tiếp vẽ, không phải font hoặc chữ ký AI.
- SHA-256: `f8999faad8c37ad6df52c5f1cedc4beb7ea9861222cd951503da7534c37f59f3`.
- Claim: `Courier reports the package was delivered and signed.`
- Evidence hint chỉ yêu cầu vùng chữ ký, không đưa tọa độ gold vào prompt model.
- Vùng xác nhận trống; không gán bản chép “Đã nhận đủ hàng.” hoặc suy chữ ký là tên Nam. Không có handwriting_text để chạy CER B3/BB.
- `annotation.jsonl` là snapshot nhãn; `pod_gold_review.png` chỉ có gold xanh, **không phải overlay prediction model**.

Artifact main cũ lưu ở `../before-user-signed-pod-20261211/`. `submission/predictions_main.jsonl` và overlay POD cũ đã được rút khỏi đường dẫn hiện hành; chưa có đầu ra mới vì API offline. Raw trace chính 28 record/bonus 74 record giữ nguyên. Khi A bật API, chạy lại main đủ 3 ảnh bằng PROVIDED client, nối tiếp trace chính đang nguyên vẹn, xuất overlay/report; chạy lại BE và bonus phụ thuộc POD trên chuỗi bonus hiện hành. Không chạy hai runner ghi cùng trace. Các số main/bonus trước thay POD là lịch sử, không phải metric bộ mới.

Nguồn toàn bộ dataset vẫn cần chốt. BD vẫn cần người độc lập xem decision/box/rationale của prediction cuối; gold do assistant không thay nhãn BD.
