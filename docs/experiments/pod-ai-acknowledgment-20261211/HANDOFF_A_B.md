# Bàn giao A/B — POD chữ ký gốc

**Đã xử lý theo uỷ quyền mới:** assistant đã gán POD chữ ký gốc và thay ảnh/gold main. B không cần gán từ đầu; có thể kiểm chéo nhãn tại `docs/experiments/user-signed-pod-annotation-20261211/`. Các chỉ dẫn chờ B bên dưới là bàn giao trước lần cập nhật này. A cần lấy nhánh mới nhất trước khi chạy model; main prediction cũ được lưu riêng để tránh dùng nhầm.

Nhánh: `feature/vision-evidence-pipeline`.

## A — bật API

Endpoint hiện cấu hình trả HTTP 404, `ERR_NGROK_3200`: tunnel ngrok offline. Bật lại Colab GPU, model/server và tunnel, kiểm tra `/v1/models` hoặc `run_lab.py ping`. Gửi URL có `/v1` nếu đổi; API key gửi qua kênh riêng. C sẽ cập nhật `.env` tại máy và chạy lại sau khi B khóa gold. Không dán key vào Git hoặc trace.

## B — gán nhãn POD gốc

Ảnh cần lấy: `docs/experiments/pod-ai-acknowledgment-20261211/pod_user_signature_original.png`.

Đây là screenshot người dùng tự ký bằng Draw/chuột, vùng xác nhận còn trống. Xem trực tiếp ảnh, prepare ảnh trước khi đo box. Đổi ảnh `submission/images/main/pod_01.png` sang bản gốc này sau khi duyệt; gán lại box chữ ký, decision, hash, width/height và xác nhận `has_handwriting` theo ảnh. Claim vẫn là giao hàng và đã ký. Không chép box/hash của POD cũ hoặc nhãn tạm của bản AI. Khi đã xác nhận nét ký người dùng, khai nguồn chính xác là chữ ký số tự vẽ trong Word, không khai ảnh chụp giấy.

**Không lấy** `candidate/images/main/pod_01.png` để gán nhãn nộp: bản đó đã qua image_gen và có câu xác nhận AI. Nhãn trong `candidate/gold.jsonl` chỉ dùng smoke test, không phải gold B.

Sau khi B cập nhật ảnh/gold, báo commit SHA cho C để tích hợp và chạy main/overlay/report. Không sửa trace/prediction cũ để làm khớp ảnh mới; C sẽ tạo lượt gọi mới. Chữ ký gốc có nét tay thật nhưng chưa có dòng tiếng Việt tự viết để đo CER B3/BB. Nguồn các ảnh còn lại và nhãn người độc lập cho BD vẫn cần chốt riêng.
