# Chuẩn bị hai ảnh main damage và invoice

Trạng thái: đã chuẩn bị invoice để in; **chưa có hai ảnh main chụp thật để gán nhãn/nộp**. Không dùng hai ảnh mạng của smoke test hoặc ảnh AI thay cho ảnh BYOD.

Cập nhật: đã nhận screenshot Word POD/invoice, lưu vào main dưới dạng candidate và chạy thử Qwen thật. Xem [kết quả và artifact kiểm chứng](experiments/main-candidates-20261211/README.md). Invoice đọc rõ; POD vẫn chưa có chữ viết tay thật. Chưa có damage/gold, nên bộ main chưa hoàn chỉnh.

Cập nhật tiếp: đã thêm `dmg_01.jpg` là ảnh điện thoại vỡ kính từ nguồn PxHere CC0 theo yêu cầu tự tìm ảnh; xem [bàn giao damage](damage-handoff.md). Hiện main có đủ 3 file candidate, nhưng nguồn damage chưa đáp ứng xác nhận ảnh do nhóm tạo, chưa có handwriting thật hoặc gold độc lập; không coi bộ main đã chốt.

README mục 2 cho phép tự chụp/tự tạo chứng từ, nhưng README dòng 99 và 237 cảnh báo grader không chấp nhận ảnh synthetic. Phương án hiện tại: tạo chứng từ mẫu, in ra và tự chụp; damage dùng vật thể thật. Không xoá metadata để biến ảnh synthetic thành ảnh thật.

## Invoice — inv_01

- Mẫu một trang: [PDF để in](templates/Day25_Invoice_VI_print.pdf), [Word để sửa](templates/Day25_Invoice_VI_print.docx).
- Ngôn ngữ tiếng Việt, số liệu hư cấu cho thực hành; không có logo, SĐT, địa chỉ hoặc mã số thuế.
- Bản chép: `Băng keo: 45.000 VND; Thùng carton: 120.000 VND; Màng xốp: 85.000 VND; TỔNG CỘNG (TOTAL): 250.000 VND`.
- Kiểm toán mẫu: 45.000 + 120.000 + 85.000 = 250.000 VND.
- Claim gửi model: `Customer requests reimbursement of the invoice total of 250000 VND.`
- In và chụp cả tờ bằng điện thoại, đủ sáng, rõ dòng TOTAL. Invoice không cần viết tay vì POD sẽ đảm nhiệm handwriting.
- Chỉ gán gold box sau khi nhận ảnh chụp và chạy prepare_images; box khoanh sát trường TOTAL và số tiền. Không đo box trên bản PDF rồi áp sang ảnh chụp.

## Damage — dmg_01

- Cần một ảnh nhóm tự chụp hộp carton có móp/rách rõ, một vùng hư hại chính; có thể dùng hộp cũ sẵn có.
- Chụp cả hộp, để hộp chiếm khoảng 60–80% khung hình, thấy rõ góc móp/rách và có chút ngữ cảnh. Tránh tem địa chỉ, người, logo hoặc thông tin riêng.
- Claim gửi model: `Customer reports the package arrived damaged.`
- Chưa gán gold decision hoặc box khi chưa có ảnh; B xem ảnh đã prepare để xác nhận.

## Nhận và bàn giao

Người dùng gửi ảnh damage, ảnh invoice chụp bản in và ảnh POD có chữ viết tay. C chuẩn bị ảnh/xoá metadata và kiểm nguồn; B là người ghi gold. Ảnh main phải khác ảnh probe/sweep/stress; không thêm file preview, PDF hoặc hướng dẫn vào submission. Trace chính vẫn do A quản lý. Sau khi đủ ảnh mới chốt main 3 dòng và đánh giá chính thức.
