# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** 3thangtay (theo repo nhóm, khớp group_info).
- **Level/lớp:** K5-L3B (theo tên repo).
- **Link repo nhóm:** https://github.com/Basrot/K5-L3B-Track3-Day25-3thangtay-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | TODO_A | TODO_A | Infra & Sweep Lead | A tự xác nhận phần cá nhân theo lịch sử Git |
| 2 | TODO_B | TODO_B | Data & Probe Lead | B tự xác nhận phần cá nhân theo lịch sử Git |
| 3 | Nguyễn Gia Nam | 2A202603761 | Core Pipeline Lead; Main, Overlay & QA | Pipeline/overlay/review, B3/BB/BE, tích hợp, chạy API theo uỷ quyền, đánh giá candidate và QA trace |

Nhóm 3 người. Người dùng xác nhận trực tiếp họ tên/MSSV C; A/B tự bổ sung, không suy danh tính từ Git author. Phân công và phần QA được chia theo PHAN_CONG_DAY25.md. Người dùng sau đó giao C trực tiếp chạy probe/cập nhật converter và pipeline khi endpoint sẵn sàng.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

Mỗi thành viên rà lại phần tự đánh giá khi nộp cá nhân. Phần C dưới đây được soạn từ artifact/commit đã có, không khai những phần thực nghiệm còn thiếu thành hoàn tất.

## NguyenGiaNam-2A202603761

- **Vai trò:** Core Pipeline Lead; main, overlay, B3/BB/BE và kiểm tra tích hợp.
- **Phần đã triển khai:** `pipeline.enforce_consistency`, `overlay.norm1000_to_pixels/draw_overlay`, bonus `crop_norm1000`, `diacritic_cer`, `som_ids_to_box`, công cụ `src/review_main.py` và các test C. Không dùng gold decision/box làm đầu vào ra quyết định.
- **Bằng chứng:** `053623b` triển khai code C; `a15a796`/`66fff83` ảnh candidate và provenance; `d7e6688`/`e86a25f` review và pilot; `1bef880` probe thật/converter, main/stress/sweep/overlay và BE ba candidate. Chuỗi chính 28 record, main 3, stress 12, sweep 4 mức, 15 overlay; bonus BE 9 record riêng.
- **Tích hợp và báo cáo:** nhận code/gold A/B, giữ chuỗi riêng của A làm tham chiếu, không nối trace độc lập vào canonical. Viết phân tích per-image, grounding, CI, nguồn/handwriting và bàn giao. Giữ API key cục bộ, không commit `.env`.
- **Nhận xét kỹ thuật:** decision đúng chưa đủ nếu vùng evidence quá rộng: damage có IoU 0.1559 dù decision khớp gold. Consistency kiểm hình học/schema không chứng minh grounding. N=3 có Wilson CI rộng; 0/3 ASR không bảo đảm an toàn tổng quát. SoM cần so với oracle_grid, nhất là vùng TOTAL mỏng.
- **Khó khăn và xử lý:** converter None từng làm fail end-to-end; đã đo 3 probe × 6 giả thuyết qua endpoint thật rồi đặt norm1000/xyxy và chạy xác nhận. Full suite sau converter có 117 test pass. Hai runner tạo hai chuỗi genesis độc lập nên giữ riêng, không sửa/xoá record để hợp nhất.
- **Giới hạn còn lại:** nguồn BYOD chưa chốt, chưa có chữ viết tay thật nên mục 7/B3/BB và nhãn người độc lập BD chưa hoàn tất. Chữ gõ/font nghiêng và chữ ký AI không khai thành handwriting thật. Khi thay ảnh/gold cần prepare/gán lại hash và chạy lại phần bị ảnh hưởng; không dùng metric cũ cho bộ mới.
