# Rà soát hoàn thiện — 11/12/2026

**Cập nhật sau đồng bộ main 0070578:** xem [resolution-status.md](resolution-status.md). Thông tin A/B và conflict Git đã được xử lý; canonical hiện là gói A (28 main trace + 74 bonus), bộ C trước đây được lưu riêng. Các dòng còn thiếu A/B hoặc canonical C dưới đây là snapshot lịch sử, không phải trạng thái mới nhất.

## Đã hoàn thiện trên nhánh feature/vision-evidence-pipeline

- Tích hợp lịch sử A mới đến 28796d0/main d98729e bằng merge 50eeeb9. Lượt A được giữ nguyên riêng ở docs/experiments/person-a-reference-run; giữ một bộ canonical C có 28 trace, 3 main, 12 stress, 4 sweep, 15 overlay. Không nối hai chuỗi có common prefix bằng 0.
- Điền người C: **Nguyễn Gia Nam — MSSV 2A202603761** vào TEAM.md, group_info.json, report.md. Chuẩn hoá đúng 3 vai trò; A/B để TODO_A/TODO_B cho họ tự khai.
- Nhóm 3thangtay và lớp K5-L3B lấy từ tên repo hiện có. Không suy tên/MSSV A/B.
- Điền nội dung report mục 1/2/3/5/6/8 từ gold, convention, sweep và trace/prediction thực tế; mục 4 đã có bảng/CI, mục 7 ghi rõ chưa có handwriting thật. Không để chỉ dẫn template thay cho phân tích đã có bằng chứng.
- Bổ sung đóng góp C và các nhận xét kỹ thuật gắn commit/artifact, không khai chữ ký AI là handwriting.
- BE có đủ ba candidate và bằng chứng; B3/BB chỉ có code/test, chưa có ca chữ viết tay thật. Không tạo labels.csv giả làm người duyệt.

## Chỉnh metadata POD khi tích hợp

B 314d76b đổi has_handwriting thành true và ghi user confirms handwriting, nhưng SHA-256 ảnh vẫn bằng screenshot Word chứa dòng chữ gõ C đã tạo trước đó. Không có ảnh mới để chứng minh thay đổi. Nhánh tích hợp giữ false; notes/source của canonical không thay thành handwriting. Box/trace từ lượt A dùng evidence_hint khác được lưu riêng, không thay prediction canonical.

## Những việc không thể hoàn thành bằng code hoặc điền mẫu

1. **Nguồn BYOD:** 6 probe/abstention ghi AI-generated và damage là ảnh mạng CC0. Cần nguồn nhóm tự chụp/tự tạo phù hợp đề hoặc xác nhận quy định của người chấm; không đổi metadata để giả thành ảnh tự chụp.
2. **Chữ viết tay thật:** cần ảnh có chữ ký/ghi chú thực tế và bản chép do người đọc xác nhận. POD ký AI chỉ là minh hoạ riêng, không giải quyết yêu cầu handwriting. Sau thay ảnh phải prepare/gán gold/hash và chạy lại phần liên quan.
3. **Thông tin A/B:** mỗi người tự bổ sung họ tên/MSSV và tự đánh giá đóng góp vào ba nơi đồng bộ: TEAM, group_info và report mục 0. Người dùng chỉ yêu cầu điền C, không tự bịa A/B.
4. **B3/BB, BD và QA cuối:** chạy zoom/no-zoom trên ca handwriting thật, chốt CER/latency/crop và phân tích; có nhãn người độc lập đúng bộ main cuối trước BD judge. Sau khi khoá nguồn/metadata chạy lại check, report, review và kiểm toàn bộ trace/overlay.

Test code pass không thay cho các điều kiện dữ liệu/metadata trên. Các metric hiện tại là quan sát candidate, không phải tuyên bố bộ nộp đã hợp lệ. Nhánh vẫn để review; chưa merge main hay đánh dấu phần C hoàn tất thực nghiệm khi thiếu dữ liệu bắt buộc.

## Kiểm chứng cuối sau tích hợp và điền C

Full suite chạy mới sau merge: **117 passed in 9.90s**, tắt riêng cache pytest để tránh cảnh báo quyền ghi cache; không bỏ test. Đã kiểm lại 28 trace canonical và 9 bonus trace, tái dựng prediction/box/latency, hash 13 ảnh và đúng main/stress/variant. Lượt A 28 record được kiểm chain riêng và không có prefix chung với canonical. `check` hiện chỉ còn hai lỗi máy kiểm được: group_info còn TODO_A/TODO_B và main chưa có handwriting=true. Các giới hạn nguồn BYOD vẫn cần rà ngoài validator.
