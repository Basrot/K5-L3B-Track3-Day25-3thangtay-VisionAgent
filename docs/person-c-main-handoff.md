# Phần C đã tích hợp và việc còn lại

## Đã hoàn tất trên main

Pipeline consistency, overlay và các hàm crop/CER/SoM đã có từ gói A tích hợp trước. Lần tích hợp này thêm `src/review_main.py`, test C/review trace, cập nhật đóng góp/thông tin C, mẫu Word có nét ký và ảnh/nhãn POD gốc để bàn giao. Test toàn repo: 117 pass.

Ảnh POD mới **chưa thay bộ submission trên main trong lần tích hợp riêng này**, vì chưa có prediction/trace mới. Ảnh/gold đã khóa nằm trên `feature/vision-evidence-pipeline` tại `3c00695`; nhánh đó lưu riêng kết quả cũ và chờ API. PR #1 vẫn là nhánh thực nghiệm chưa chốt. Đưa code đã xong về main không có nghĩa bài nộp đã hoàn tất.

- Ảnh: `docs/experiments/pod-ai-acknowledgment-20261211/pod_user_signature_original.png`.
- Nhãn: `docs/experiments/user-signed-pod-annotation-20261211/annotation.jsonl`.
- Preview chỉ có gold: `docs/experiments/user-signed-pod-annotation-20261211/pod_gold_review.png`.
- Ảnh 616×558, SHA `f8999faad8c37ad6df52c5f1cedc4beb7ea9861222cd951503da7534c37f59f3`, APPROVE, has_handwriting=true; pixel [78,430,260,526], norm1000 [127,771,422,943]. Nét ký do người dùng tự vẽ bằng chuột; assistant gán gold theo yêu cầu, chưa có human review độc lập. Không tự chép chữ ký thành tên hoặc câu xác nhận.

## A cần làm

1. Bật lại Colab GPU, model/server và ngrok. Endpoint cũ `https://ivy-protract-bulb.ngrok-free.dev/v1` trả 404 `ERR_NGROK_3200`. Kiểm tra `/v1/models` và `run_lab.py ping`.
2. Gửi URL có `/v1` nếu đổi; key gửi riêng/cấu hình `.env`, không đưa vào Git.
3. Báo C khi API hoạt động; chỉ một runner ghi trace tại một thời điểm. C có thể tự chạy main/BE và tổng hợp; A không cần viết lại code C.

## B cần làm

1. **Không cần gán POD từ đầu.** Kiểm chéo ảnh chữ ký gốc/gold assistant, gửi commit nếu cần chỉnh; không lấy bản có chữ AI.
2. Chốt nguồn 13 ảnh với A: sáu probe/abstention ghi AI-generated, damage PxHere CC0 ngoài nhóm, bốn ảnh A cần xác nhận nguồn. Thay ảnh không phù hợp bằng ảnh nhóm tự tạo/chụp hoặc xin coach xác nhận; prepare/gán lại gold/hash nếu đổi. CC0 không tự chứng minh BYOD.
3. Nếu làm B3/BB: bổ sung dòng tiếng Việt **tự viết** trên ảnh cuối và bản chép chính xác. POD hiện chỉ có chữ ký không đọc thành văn bản, vùng xác nhận trống; câu AI không dùng đo CER handwriting thật. C sẽ chạy zoom/no-zoom/CER khi khóa ảnh/gold/text.
4. Sau prediction cuối, một thành viên **tự xem trực tiếp** ảnh + decision + box + rationale, gán BD CORRECT/INCORRECT cho đúng 3 main. Không suy từ gold hoặc nhờ agent giả thành người duyệt. BD tùy chọn; không làm thì không khai điểm mục này.

## C sẽ làm tiếp

Nhận dữ liệu cuối → kiểm source/hash/gold → chạy main đủ 3 qua PROVIDED client trên chuỗi hiện hành → overlay, review IoU/Decision/Wilson, phân tích chữ ký mục 7 → chạy lại BE/bonus phụ thuộc POD (B3/BB khi có dòng tự viết) → cập nhật report/QA và chốt PR #1. Không ghép hai chuỗi trace độc lập, không dùng metric cũ cho ảnh mới.

## Giới hạn gói kết quả main cũ

Submission/bonus main hiện là snapshot A `0070578`, không phải kết quả POD mới. Cờ handwriting của POD cũ chưa đúng nguồn: câu xanh là font Word của mẫu. Zoom/CER cũ đo chữ gõ; labels.csv/judge chưa có người độc lập duyệt theo xác nhận người dùng. Chưa chứng minh handwriting/BD hợp lệ hoặc đạt đủ 10 điểm. Nhánh feature có bản sửa phân loại/lưu artifact lịch sử, sẽ tích hợp cùng gói dữ liệu/kết quả chốt.
