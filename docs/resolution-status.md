# Kết quả giải quyết các điểm còn thiếu

**Audit 12/12/2026:** kiểm trực tiếp snapshot main 3ada1c9: 117 test pass, check OK, 11 mục/13 ảnh/hash đúng, trace 28/74 nguyên vẹn. Tuy nhiên main vẫn POD cũ; feature có POD ký thật nhưng chưa có prediction mới, API vẫn ngrok offline. PR #1 có hai conflict báo cáo sau tích hợp riêng main, được đồng bộ/giải quyết trong lần kiểm tra này. Xem [kết quả audit và các điểm chưa hoàn tất](git-audit-20261212.md).

**Mới nhất — đã tự gán POD theo uỷ quyền người dùng:** ảnh ký gốc đã vào `submission/images/main/pod_01.png`, 616×558; gold APPROVE, has_handwriting=true, box norm1000 [127,771,422,943]. Nhãn do assistant, chưa phải human review độc lập. Prediction main/overlay POD cũ được lưu riêng, chờ API để sinh lại; không dùng metric cũ cho ảnh mới. Xem [biên bản gán nhãn](experiments/user-signed-pod-annotation-20261211/README.md). Không còn phải chờ B gán POD để chạy thử main; vẫn cần nét chữ tiếng Việt có bản chép cho B3/BB và nguồn dữ liệu cuối.

**Cập nhật 11/12/2026 sau POD mới:** đã nhận screenshot có chữ ký người dùng tự vẽ bằng Draw; lưu bản gốc riêng để B duyệt/gán lại gold. Bản thêm câu bằng AI chỉ dùng smoke test. Chạy lại pipeline với bộ candidate mới bị chặn vì API hiện trả `404 ERR_NGROK_3200` (ngrok offline), chưa có metric mới. Test lại đủ 117 pass, hash/kích thước ảnh và chuỗi 28/74 record vẫn khớp. Xem [lượt thử POD và checklist C mới nhất](experiments/pod-ai-acknowledgment-20261211/README.md). Các mô tả thiếu handwriting bên dưới nói về **ảnh canonical cũ**, không phủ nhận chữ ký thật ở candidate vừa nhận.

## Đã giải quyết

1. Đồng bộ main 0070578 vào feature và giải quyết toàn bộ conflict. Chọn nguyên bộ A làm canonical (submission 28 trace, bonus 74 trace); lưu nguyên bộ C cũ riêng ở docs/experiments/c-run-before-main-sync. Không ghép record giữa hai chuỗi.
2. Đồng bộ họ tên/MSSV đủ ba thành viên từ main, giữ phần đóng góp và thông tin Nguyễn Gia Nam/2A202603761 đã được người dùng xác nhận. TEAM/group_info/report cùng danh sách 3 thành viên.
3. Sửa POD metadata về has_handwriting=false, hint không gọi chữ in là handwriting. Giữ nguyên ảnh/hash/gold box/decision và toàn bộ model output; report ghi rõ lượt A đã dùng hint chưa chính xác, không giả rằng lượt cũ chạy với metadata mới.
4. Viết lại các bảng/report theo đúng canonical A, tránh trộn trace ID hoặc IoU của lượt C. Bonus report được sinh lại từ JSON còn hợp lệ về phạm vi, bổ sung giới hạn EAD/counterfactual, risk ties, routing, invoice controls, SoM oracle và blur/occluded.
5. Người dùng xác nhận chưa có human review BD: chuyển labels/judge sang docs/experiments/unverified-bd, không nhận chúng là nhãn human hoặc điểm BD. Record model vẫn nằm nguyên trong chuỗi.
6. Zoom/CER đã chạy trên chữ in, chưa phải handwriting: giữ JSON/crop ở docs/experiments/printed-text-zoom, bỏ handwriting_text giả khỏi chỉ mục bonus hiện tại; không khai B3/BB hoàn tất. Không tự ghi gói này đạt 10 điểm.
7. Lập registry nguồn cho cả 13 ảnh ở docs/data_sources/dataset_source_audit.jsonl; phân biệt giấy phép CC0 với điều kiện BYOD, không đổi nguồn thành tự chụp.

## Còn hai nhóm đầu vào cần người dùng/nhóm cung cấp

- **Handwriting thực tế:** có thể dùng bút trên giấy hoặc tự vẽ/viết bằng chuột/bút cảm ứng rồi gửi ảnh. Không bắt buộc in; cần nét viết tay thực tế, không phải font nghiêng/chữ ký AI. Với một dòng Việt có dấu, người đọc xác nhận bản chép độc lập để chạy lại POD main, mục 7 và B3/BB. Bản AI ký Nam được giữ riêng theo yêu cầu, không thay ca này.
- **Nguồn BYOD và người duyệt:** 6 ảnh AI và damage ngoài nhóm cần thay bằng nguồn nhóm phù hợp đề hoặc được người chấm xác nhận chấp nhận; 4 ảnh A cung cấp cần xác nhận nguồn. Sau khoá nguồn, một người độc lập gán BD trên bộ cuối. Đây là dữ kiện không thể tạo thay bằng code/metadata.

Các bước này không thể hoàn tất trung thực bằng cách đổi cờ handwriting, đổi tên nguồn hoặc tự gán người dùng đã duyệt. Sau khi có đầu vào, prepare/gán lại hash/gold và chạy lại các bước bị ảnh hưởng; trace cũ giữ nguyên.

## Trạng thái merge

Conflict Git được giải quyết trong nhánh feature; PR được giữ Draft khi chưa đạt protocol dữ liệu. Không dùng test code xanh thay điều kiện handwriting/BYOD. Nhánh không được tự merge vào main như một bản nộp hoàn chỉnh khi hai nhóm đầu vào trên chưa có.

Kiểm chứng cuối: **117 test pass (6.64s)**, không bỏ test. Đã tính lại EAD IoU, invoice arithmetic, risk/coverage, routing, SoM/oracle và Laplacian scores; 74 hash ảnh bonus khớp ảnh gốc/biến thể/crop tương ứng. `check` hiện xác nhận group_info OK và chỉ còn lỗi protocol handwriting; audit nguồn vẫn cần xử lý ngoài validator. Các record chính và bonus so byte với 0070578 không đổi nội dung, chỉ tổ chức/phân loại lại artifact và sửa report/metadata nguồn.
