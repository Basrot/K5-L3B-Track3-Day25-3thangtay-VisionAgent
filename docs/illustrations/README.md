# POD ký minh hoạ bằng AI

`pod_signature_preview.png` được tạo bằng công cụ image_gen theo yêu cầu người dùng, dùng `submission/images/main/pod_01.png` làm ảnh tham chiếu. Bản cuối có chữ ký cursive Nam màu xanh, không có hai nhãn trên ảnh theo yêu cầu chỉnh sửa của người dùng. Nguồn AI được ghi ở tài liệu này thay vì in lên ảnh.

Prompt lần đầu: giữ nội dung phiếu/DEMO-025/bảng và dòng xác nhận; thay tên gõ Nam bằng chữ ký cursive màu xanh minh hoạ; không thêm dữ liệu nhận dạng hoặc con dấu. Prompt chỉnh sửa cuối: xoá hai khung nhãn, lấp nền giấy trắng, giữ nguyên chữ ký và phần còn lại của phiếu. Đã xem cả hai output để kiểm chữ ký/nhãn.

Đây là preview AI, không phải bằng chứng ký nhận thật, không phải chữ viết tay do người dùng viết. Không thay ảnh main, không gán has_handwriting=true, không dùng làm ca handwriting/CER để nộp. Ảnh main và SHA-256 gold B vẫn giữ nguyên. File này nằm ngoài submission để không lẫn với dữ liệu nộp.
