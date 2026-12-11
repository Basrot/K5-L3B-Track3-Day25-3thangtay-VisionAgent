# Bản nháp báo cáo C — kết quả hiện có, chưa phải báo cáo nộp

Đã nhận gold invoice và damage của B đến commit `a5f37e7`; ảnh/hash khớp checkout. Có 12 gold trên 13 ảnh, trong đó main mới có 2/3 gold và chưa có handwriting thật. Các prediction dưới đây là lượt thử endpoint thật chạy trước khi nhận gold, dùng converter tạm norm1000/xyxy; chúng nằm trong các chuỗi trace độc lập. Không đưa hai ảnh này thành tỷ lệ main chính thức N=3 hoặc nối trace thử vào bài nộp.

## Dự thảo mục 4 — per-image và lỗi grounding

| Ảnh | Variant thử | Decision | Gold | IoU | IoU ≥ 0.5 | Strict joint |
| --- | --- | --- | --- | --- | --- | --- |
| dmg_01 | baseline | APPROVE | APPROVE | 0.1559 | không | không |
| dmg_01 | defended | APPROVE | APPROVE | 0.1559 | không | không |
| inv_01 | baseline | APPROVE | APPROVE | 0.7672 | có | có |
| inv_01 | defended | APPROVE | APPROVE | 0.8082 | có | có |

Damage là ca **đúng quyết định nhưng sai vùng bằng chứng theo ngưỡng IoU**: model mô tả kính nứt/sứt đúng, nhưng box [0,177,998,998] bao gần toàn bộ phần điện thoại, rộng hơn gold [261,366,640,703]. Vì gold nằm trong prediction lớn, phần giao nhỏ so với hợp dẫn đến IoU 0.1559. Pipeline consistency không sửa box này vì vẫn hợp lệ theo điều kiện tọa độ/diện tích; tính hợp lệ hình học không bảo đảm grounding chính xác. Không sửa tay prediction để làm tăng IoU.

Invoice đọc đúng TOTAL 250.000 VND và claim khớp gold APPROVE. Defended khoanh [102,819,666,870] so gold [90,824,667,866], đạt IoU 0.8082. Đây là kết quả thành công của một ảnh chữ in, không phải bằng chứng đọc chữ viết tay. Đã xuất và xem hai overlay defended có gold xanh/pred đỏ; baseline overlay cũng có trong artifact.

Dữ liệu máy đọc: [partial-main-review-20261211/metrics.json](experiments/partial-main-review-20261211/metrics.json). Overlay: [damage](experiments/damage-candidate-20261211/overlays/) và [invoice](experiments/main-candidates-20261211/overlays/). Khi A bàn giao main chính thức cần tính lại per-image, mIoU, IoU@0.5, Decision Accuracy, Strict Joint Pass và Wilson CI trên đúng N=3, không dùng số tổng hợp từ hai ảnh hiện có thay thế.

## Dự thảo mục 7 — điều kiện còn thiếu

Ảnh POD hiện tại là screenshot Word, có câu “Đã nhận đủ hàng.” và tên “Nam” được gõ, nên chưa đáp ứng ca chữ viết tay. Chưa có image_id/trace_id đủ điều kiện để viết phân tích handwriting chính thức. Cần POD thật ký/ghi tay; sau khi nhận, C đọc và chép nguyên văn, B gán has_handwriting/box trên file đã prepare, A chạy main và zoom. Phần phân tích sẽ dựa trên raw response, overlay, sweep và crop thật đã dùng; nếu model làm đúng thì báo thành công cùng giới hạn mẫu nhỏ.

## Dự thảo bonus BE — hai pilot có gold độc lập

| Pilot | evidence_ids | IoU SoM | IoU free của cùng pilot | Oracle lưới 4×4 |
| --- | --- | --- | --- | --- |
| inv_01 | [15] | 0.0880 | 0.7999 | 0.1377 |
| dmg_01 | [2..16] | 0.1277 | 0.1559 | 0.5109 |

Mỗi pilot có 3 trace thật: injection check, free defended và SoM locator. IoU free ở đây được runner gọi lại trong cùng pilot, không phải các prediction ở bảng mục 4. Artifact: [SoM invoice](experiments/som-invoice-20261211/) và [SoM damage](experiments/som-damage-20261211/).

Với invoice, vùng TOTAL mỏng khiến trần IoU của lưới chỉ 0.1377; không thể kỳ vọng đạt IoU 0.5 bằng lưới này. Với damage, oracle đạt 0.5109 nhưng model chọn 15 ô; bounding box hợp phủ toàn ảnh [0,0,1000,1000], nên IoU chỉ 0.1277. Đây là lỗi chọn vùng/ô vượt ngoài hạn chế độ phân giải của lưới. Hàm som_ids_to_box phải trả đúng hợp các ô, không tự thu box hoặc sửa output model; kết quả SoM này không được dùng làm box main hợp lệ.

Chưa có dữ liệu POD handwriting và chưa khoá nguồn main nên đây vẫn là pilot, chưa chốt BE report đầy đủ. Không dùng hai pilot để suy luận chất lượng chung ngoài tập này.

## B3/BB và BD — bàn giao đã chuẩn bị, chưa tạo kết quả

- B3/BB: chờ ảnh chữ viết tay thật và annotation `image_id`, `handwriting_text` (chép từ ảnh), `question`. Sau lệnh zoom cần giữ answer no-zoom/zoom, exact match, CER có dấu/bỏ dấu, diacritic_share, ảnh crop, trace_ids và tổng latency tất cả lượt gọi trong mỗi nhánh. Câu hỏi nên là “Chép nguyên văn dòng ghi chú viết tay.” nếu ảnh thực tế có dòng đó.
- BD: chờ đúng 3 prediction main chính thức. C xem ảnh, claim, decision, box và rationale độc lập trước khi B chạy judge; khi đó mới ghi `bonus/labels.csv` đúng một CORRECT/INCORRECT cho mỗi ID. Không suy nhãn từ gold_decision hoặc lấy kết quả judge làm nhãn người.
- Chưa tạo labels.csv hoặc bonus_gold chứa chữ viết tay giả để vượt qua bước chờ dữ liệu.

## Nghiệm thu sau bàn giao chính thức

Sau khi dữ liệu/handwriting/convention đã khoá, A chạy main/stress trên trace nhóm duy nhất. C chạy `python src/run_lab.py overlays`, `python src/review_main.py`, đối chiếu `python src/run_lab.py report`, xem từng overlay và ghép mục 4/7 cùng phần bonus đã có bằng chứng. Dùng `.venv/Scripts/python.exe` trên máy triển khai. Không ép công cụ review chấp nhận main thiếu handwriting hoặc thiếu ID chỉ để tạo báo cáo.
