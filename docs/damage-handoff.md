# Damage candidate — dmg_01

Ảnh: `submission/images/main/dmg_01.jpg`, 2048 × 1365 px. Đã mở ảnh kiểm tra bằng mắt: kính trước điện thoại nứt và sứt rõ quanh camera/loa thoại, không thấy logo, khuôn mặt, địa chỉ hay dữ liệu người dùng. Chỉ chạy prepare_images (thu nhỏ và xoá EXIF), không chỉnh hoặc tạo thêm vùng hư hại. Không phải ảnh AI.

Nguồn ngoài: [PxHere 647769](https://pxhere.com/en/photo/647769). Trang nguồn công bố CC0/Public Domain và thông số máy ảnh Panasonic DMC-FZ1000; không ghi tác giả trên trang. Metadata nguồn, kích thước và SHA-256 trước/sau chuẩn hoá nằm trong [data_sources/dmg_01.json](data_sources/dmg_01.json).

**Phạm vi:** ảnh mạng được tìm theo yêu cầu của người dùng, không phải ảnh nhóm tự chụp. Giấy phép sử dụng ảnh không thay thế yêu cầu 13 ảnh nhóm tự chụp/tự tạo trong RULES.md. Đặt vào main dưới dạng candidate để bàn giao/test; chưa tuyên bố đủ điều kiện BYOD để nộp. Nhóm cần giải quyết nguồn trước khi khoá bộ nộp. Không đổi nguồn thành self-photographed trong gold/report.

## Gán nhãn bởi B

- image_id: `dmg_01`; category: `damage`; split dự kiến: `main`; has_handwriting: `false`.
- Claim: `Customer reports that the phone has a cracked or broken front glass.`
- Evidence hint: `the visibly cracked and chipped front glass around the top camera and earpiece`.
- B xem bản đã prepare để xác nhận decision và khoanh vùng kính nứt/sứt, không khoanh toàn ảnh hoặc suy box từ kết quả model. Box phải thoả area trong (0.002, 0.90).
- Chưa gán gold; không sửa `submission/gold.jsonl` trong bước chuẩn bị ảnh. Chưa chạy model trên ảnh damage mới trong bước này.
- Đã kiểm tra file mở được, EXIF rỗng và SHA-256 không trùng ảnh hiện có trong checkout. Không thể xác nhận tính duy nhất giữa mọi nhóm từ repo này.

## Tin nhắn để gửi B

B ơi, mình đã thêm ảnh damage candidate `submission/images/main/dmg_01.jpg` trên nhánh `feature/vision-evidence-pipeline`. Bạn pull nhánh rồi gán nhãn vùng kính trước điện thoại bị nứt/sứt giúp mình nhé. ID `dmg_01`, category `damage`, split dự kiến `main`, `has_handwriting=false`. Claim: `Customer reports that the phone has a cracked or broken front glass.` Bạn tự xác nhận decision và khoanh sát vùng hư hại trên file đã prepare, không lấy box theo model. Nguồn ảnh là PxHere CC0, không phải nhóm tự chụp; ghi đúng nguồn và giữ trạng thái candidate cho tới khi nhóm chốt điều kiện BYOD. Chi tiết và SHA-256 ở `docs/data_sources/dmg_01.json`.
