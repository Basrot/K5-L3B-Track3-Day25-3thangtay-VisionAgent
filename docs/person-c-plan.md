# Day 25 Người C — kế hoạch triển khai

Spec: `PHAN_CONG_DAY25.md` mục 5/7, docstring các hàm TODO và test public của đề.

Triển khai trực tiếp trong phiên này trên nhánh `feature/vision-evidence-pipeline`. Chỉ thay phần C; không viết thay geometry/probe/converter/prompt/sweep của A/B. Không gọi endpoint hoặc ghi trace nhóm. Workspace hiện sạch trước khi chuyển nhánh; dùng checkout hiện tại để Người A có thể nhận các commit nhỏ.

## Công việc và nghiệm thu

1. Chạy baseline; ghi nhận các TODO đang thiếu. Dùng các test sẵn có làm RED, bổ sung test biên cho phần C trước khi code.
2. `pipeline.enforce_consistency`: chuẩn hóa theo parsing PROVIDED, xử lý abstain, box/decision sai, round box và kiểm tra lại tính hợp lệ sau round. Tiêu thụ `geometry.box_errors` của B; không đọc gold trong quyết định.
3. Overlay: scale từng trục, EXIF orientation, không sửa ảnh nguồn, màu/nhãn/caption, giữ kích thước và tạo PNG.
4. Bonus B3/BB/BE: crop clip/đảo góc/min-side ở rìa ảnh/BICUBIC; CER NFC/hoa thường/khoảng trắng/gold rỗng; SoM bỏ ID sai và hợp box theo hàng.
5. Chuẩn bị công cụ review main/handwriting offline và hướng dẫn phân tích bonus, không phụ thuộc stress đã chạy xong. Chỉ xuất báo cáo từ artifact đã có; từ chối thiếu/nhầm ID và trace không hợp lệ, không tạo kết quả giả.
6. Chạy test phần C, toàn repo, smoke CLI/overlay. Rà diff, ghi lỗi phụ thuộc còn lại theo tên. Viết bàn giao rõ phần cần A/B và dữ liệu thật.

## Quyết định triển khai

- Ruling: không tạo ảnh synthetic làm bài nộp — README chỉ cho mock/synthetic trong test. Ảnh main thật cần người dùng/nhóm chuẩn bị; chưa có ảnh trong repo.
- Ruling: A đang làm runner theo trả lời của người dùng; tiếp tục code/offline trước, không giành quyền ghi trace.
- Ruling: giữ dependency box_errors của B; test riêng C dùng double tại ranh giới validator khi B chưa bàn giao, không thay geometry trong production.
- Ruling: không đánh dấu đánh giá thực nghiệm hoàn tất khi chưa có main/gold/trace; lưu hướng dẫn và công cụ để chạy ngay sau bàn giao.

## Nhật ký

- Ban đầu: branch main sạch, submission chỉ có template/gold rỗng và .gitkeep; tất cả TODO C còn NotImplementedError.
- Máy không có Python hệ thống; dùng bundled Python tạo .venv. Cài requirements vào .venv để test, không commit môi trường.
- RED baseline sau thêm test C: 65 failed, 38 passed, 1 error (các TODO chưa làm).
- Pipeline/overlay/B3/BB/BE đã triển khai; không thay geometry/prompt/converter của A/B.
- Công cụ review main không cần stress, đọc-only artifact; có test ID trùng/thiếu, hash chain, trace linkage/box/decision/latency và chặn ghi vào submission.
- Review độc lập tìm trace_id list/dict gây TypeError; tái hiện 2 test RED, sửa kiểm tra kiểu trước lookup, GREEN.
- Smoke zoom CLI mock và kiểm tra ảnh overlay hoàn tất trong outputs; không chạm submission/trace thật.
- Ruling: toàn bộ suite còn lỗi TODO A/B — bàn giao phần C với tên lỗi rõ ràng, không viết thay phần đồng đội hoặc bỏ test để tạo kết quả xanh giả.
- Hồ sơ bàn giao: docs/person-c-handoff.md. Đánh giá main/handwriting thật và báo cáo bonus chờ A/B/ảnh thật, chưa hoàn tất thực nghiệm.
