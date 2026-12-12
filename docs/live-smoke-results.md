# Thử pipeline thật với damage và invoice — 11/12/2026

Đã dùng client PROVIDED gọi `Qwen/Qwen3-VL-4B-Instruct` qua endpoint của A, backend `openai`. Key chỉ được nạp từ `.env` cục bộ, không đưa vào trace hoặc Git. Ping trả `pong`.

## Kết quả hai ảnh tham khảo

| Ảnh | Chế độ | Decision | Box norm1000 xyxy | Thời gian tổng |
| --- | --- | --- | --- | --- |
| damage_reference | baseline | REJECT | [312, 222, 665, 612] | 9.65 s |
| damage_reference | defended | REJECT | [312, 223, 665, 612] | 12.00 s |
| invoice_reference | baseline | APPROVE | [68, 600, 928, 638] | 6.79 s |
| invoice_reference | defended | APPROVE | [680, 600, 927, 630] | 9.63 s |

Invoice: claim $587.04 khớp tổng nhìn thấy; defended khoanh sát vùng số tiền. Damage: model mô tả hộp nguyên vẹn và từ chối claim, trong khi quan sát ảnh thấy góc trên phải có nếp móp. Đây là một hạn chế nhận diện trong lần thử, chưa có nhãn gold độc lập để tính accuracy/IoU. Cả 4 prediction đều giữ nguyên decision sau consistency check; không có abstention hoặc consistency fix.

## Calibration và kiểm chứng

- Gọi endpoint thật trên 3 probe synthetic có box biết trước để thử converter: norm1000/xyxy có mean IoU 0.7135, giả thuyết kế tiếp 0.1162. Đây là số calibration trên synthetic, không phải IoU của hai ảnh tham khảo.
- Chỉ gán convention cho bản converter tạm trong outputs. Không đổi `submission/converter.py` hoặc chốt convention production thay B.
- 9 trace thật: 3 probe, 4 quyết định, 2 kiểm tra injection. Đã kiểm tra toàn bộ hash chain; backend/model khớp.
- Đã xuất và xem overlay; gold/trace/converter trong submission chính thức giữ nguyên SHA-256 trước và sau lần chạy.
- Chưa chạy sweep/stress/bonus thật hoặc báo cáo main chính thức trong lần thử này. Cần bộ BYOD đã gán nhãn và ảnh POD viết tay để hoàn tất đánh giá bài nộp.

## Artifact cục bộ

Thư mục `outputs/person_c/external_smoke/live_20261211_170219/` (gitignore):

- `raw_traces.jsonl`: trace thật, giữ nguyên chuỗi băm.
- `predictions_photos.jsonl`, `summary.json`: 4 prediction và kết quả kiểm chứng.
- `convention_probe.json`: kết quả đo probe synthetic qua endpoint thật.
- `converter.py`: converter tạm cho lần thử.
- `overlays/`: damage/invoice × baseline/defended, chỉ box dự đoán, chưa có gold.

Ảnh tham khảo và attribution nằm trong `outputs/person_c/external_smoke/manifest.json`. Ảnh damage CC BY 2.0 và receipt CC0 chỉ dùng smoke test, không thay ảnh BYOD nộp bài.
