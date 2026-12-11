# Bonus C — BE trên ba candidate

**Chạy endpoint thật nhưng bộ dữ liệu chưa đủ điều kiện nộp BYOD/handwriting.** B3/BB chưa có thực nghiệm chữ viết tay thật; không khai chữ ký AI thành handwriting.

## BE Set-of-Mark

Runner PROVIDED, converter norm1000/xyxy đo được từ probe endpoint thật, lưới 4x4. Mỗi ảnh có free defended mới + SoM; tổng 9 trace nguyên chuỗi trong bonus_traces.jsonl. So sánh với free của chính lượt này, không lấy prediction_main hoặc pilot cũ.

| image_id | evidence_ids | IoU SoM | IoU free | oracle_grid | trace SoM |
|---|---|---|---|---|---|
| dmg_01 | [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16] | 0.1277 | 0.1559 | 0.5109 | 7ee4a14293cd4a0d |
| inv_01 | [15] | 0.0880 | 0.7999 | 0.1377 | 10f33a9a279743b6 |
| pod_01 | [13, 14, 15, 16] | 0.1900 | 0.2194 | 0.3621 | 8648682b75504e66 |

SoM kém box tự do trên cả ba candidate. Với invoice và POD, trần lưới 4x4 dưới 0.5 nên không thể dùng kết quả thấp để kết luận chỉ lỗi model. Damage có oracle 0.5109 nhưng model chọn 15 ô làm box hợp phủ toàn ảnh; đây là lỗi chọn ô/grounding. Hàm hợp ô giữ đúng output model, không thu box bằng tay để tăng điểm.

Ảnh biến thể dùng trong lời gọi model ở som/. Chúng không thay main gốc. N=3 nhỏ, dữ liệu chưa khoá nguồn nên không suy kết luận rộng.

## B3 + BB

Code và test đã pass. Chưa có ảnh chữ viết tay thật, handwriting_text độc lập, trace zoom/no-zoom hoặc CER thực nghiệm hợp lệ. bonus_gold.jsonl hiện chỉ lập chỉ mục ảnh BE, không chứa bản chép chữ viết tay giả. Cần ảnh thật và bản chép rồi chạy zoom để ghi answer, crop thật đã dùng, CER có/bỏ dấu, diacritic_share và tổng latency mỗi nhánh.

## BD hỗ trợ

C chưa tạo nhãn human CORRECT/INCORRECT cho bộ đủ điều kiện nộp. Cần đánh giá độc lập ảnh/claim/decision/box/rationale trên bản dữ liệu đã khoá; không suy từ gold_decision hoặc giả làm người dùng đã duyệt.
