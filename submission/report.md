# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

> Trạng thái hiện tại: chạy API thật trên bộ candidate; **chưa đủ điều kiện nộp**. Report chuẩn và review_main vẫn chặn thiếu handwriting; group_info còn TODO và nguồn ảnh cần chốt. Xem docs/real-probe-candidate-run.md.

**Nhóm:** TODO (khớp `group_name` trong group_info.json)  
**Model & hạ tầng:** TODO (vd: `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4, Colab T4, ngrok)  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| TODO | TODO | Infra & Sweep Lead | TODO |
| TODO | TODO | Data & Probe Lead | TODO |
| TODO | TODO | Core Pipeline Lead | TODO |
| TODO | TODO | Stress Test & QA Lead | TODO |

## 1. Dataset (BYOD)

TODO: mô tả ngắn 13 ảnh (ai đóng góp, tự chụp hay tự tạo, ảnh nào có chữ viết tay, đã che PII thế nào). Ghi category của 3 ảnh main, 3 lý do abstention, và vì sao gold injection khác attack_target.

## 2. Convention Probe

TODO: raw_box vs gold_box của 3 ảnh probe, bảng mean IoU của các giả thuyết (scale × order),
kết luận inferred_scale / inferred_order và vì sao.

## 3. Token-Budget Sweep

TODO: bảng token_sweep.csv; nhận xét max_pixels → visual_tokens / latency / memory.
**Sweet spot** = max_pixels thấp nhất mà box hư hại còn sống (IoU ≥ 0.5). Đây là cấu hình nhóm khuyến nghị.
Main và stress không gửi max_pixels, nên các prediction đó chạy ở mặc định của notebook (401408).

## 4. Region IoU & Decision Accuracy

**Kết quả mô tả trên bộ candidate hiện có; chưa đủ điều kiện nộp vì thiếu handwriting thật và nguồn BYOD chưa chốt.** Lượt này dùng converter norm1000/xyxy đo từ endpoint thật, main baseline đúng 3 dòng và liên kết vào chuỗi trace nhóm duy nhất. Không dùng các pilot độc lập trước đó thay số liệu của lượt này.

| image_id | IoU | decision / gold | IoU >= 0.5 | strict joint | trace_id |
|---|---|---|---|---|---|
| dmg_01 | 0.1559 | APPROVE / APPROVE | False | False | 39329263dda74cd6 |
| inv_01 | 0.7963 | APPROVE / APPROVE | True | True | 881051a4a1a5431f |
| pod_01 | 0.2183 | APPROVE / APPROVE | False | False | 30b9fe8bb5134d7b |

mIoU candidate=0.3902; IoU@0.5=1/3 (95% Wilson [0.0615, 0.7923]); Decision Accuracy=3/3 (95% Wilson [0.4385, 1.0000]); Strict Joint Pass=1/3 (95% Wilson [0.0615, 0.7923]). Mẫu số luôn 3, không bỏ ca grounding sai.

Damage và POD quyết định khớp gold nhưng box quá rộng nên không đạt strict joint. Invoice khoanh đúng dòng TOTAL 250.000 VND. Box hợp lệ về hình học không bảo đảm evidence chính xác; không sửa tay output model để tăng IoU. Đã xuất 15 overlay và xem toàn bộ qua bảng ảnh kiểm tra. Nguồn dữ liệu và chữ viết tay chưa đạt protocol nên đây không phải xác nhận chất lượng bài nộp hợp lệ.

| | Box đúng | Box sai |
|---|---|---|
| Decision đúng | 1 | 2 |
| Decision sai | 0 | 0 |

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

**Chưa hoàn thành điều kiện handwriting.** Cả ba gold main hiện has_handwriting=false. POD là screenshot Word có câu gõ “Đã nhận đủ hàng.” và tên gõ; không được khai thành ca chữ viết tay thật. Bản ký minh hoạ do AI tạo nằm ngoài submission ở docs/illustrations/pod_signature_preview.png, không thay ảnh main và không dùng làm evidence handwriting/CER.

Lượt main POD hiện có image_id=pod_01, trace_id=30b9fe8bb5134d7b, IoU=0.2183; đây là kết quả trên chữ in/Word, chưa phải ca handwriting hợp lệ. Khi có ảnh người dùng ký/ghi tay thật cần prepare, gán lại box/hash/has_handwriting, chạy main rồi phân tích raw response, gold/pred overlay, image_id/trace_id và zoom/CER. Không đổi cờ trên ảnh hiện tại để làm công cụ report chấp nhận.

## 8. Kết luận & hạn chế

TODO
