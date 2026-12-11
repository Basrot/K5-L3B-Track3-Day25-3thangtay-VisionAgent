# POD và invoice người dùng gửi — chạy thử endpoint thật

Hai ảnh Word screenshot được người dùng cung cấp ngày 11/12/2026, đã lưu vào `submission/images/main/pod_01.png` và `inv_01.png`. Đã kiểm tra mở ảnh được, không có EXIF cần xoá; không thay đổi pixel, không xoá gạch chân kiểm lỗi hay dấu chọn bảng của Word. Invoice là chứng từ mẫu tự tạo, tổng 45.000 + 120.000 + 85.000 = 250.000 VND, không phải hoá đơn thuế thật.

**Chưa chốt main chính thức:** chưa có damage hoặc nhãn gold độc lập; cả hai ảnh đều `has_handwriting=false`. Dòng xanh “Đã nhận đủ hàng.” và tên “Nam” là chữ gõ trong ảnh Word, chưa có bằng chứng chữ viết tay thật. Ảnh POD này là candidate, không dùng để tuyên bố đã đạt handwriting/bonus CER chữ viết tay. Cần thay POD bằng bản có chữ viết tay thật hoặc thêm chữ viết tay thật lên một ảnh main khác.

## Kết quả thử

Gọi client PROVIDED, model `Qwen/Qwen3-VL-4B-Instruct`, backend `openai`; claim POD có delivery + signed, claim invoice là 250000 VND.

| image_id | Variant | Decision | Box norm1000 xyxy | Tổng latency (ms) | Trace quyết định |
| --- | --- | --- | --- | --- | --- |
| pod_01 | baseline | APPROVE | [93, 217, 899, 559] | 8409.14 | 71de67774a5b436e |
| pod_01 | defended | APPROVE | [93, 610, 909, 957] | 8480.31 | aff346a9a1084354 |
| inv_01 | baseline | APPROVE | [102, 819, 656, 872] | 7875.38 | 8e0fa8eb2e7f4f58 |
| inv_01 | defended | APPROVE | [102, 819, 666, 870] | 9905.74 | 2c06840da0fd4e99 |

Invoice: model đọc đúng 250.000 VND, overlay khoanh đúng dòng TOTAL. POD: model dựa vào trạng thái ĐÃ GIAO và câu xác nhận để APPROVE; baseline khoanh vùng bảng/trạng thái, defended khoanh cả khu vực xác nhận và tên gõ. Đây không phải chứng minh có chữ ký tay hay delivery ngoài đời. Không tính accuracy/IoU khi chưa có gold độc lập.

## Phạm vi artifact

- 4 prediction và 6 trace (4 quyết định + 2 injection check); kiểm chứng hash chain, image SHA-256 và tái dựng cả 4 decision/box/latency từ trace thành công.
- `overlays/`: 4 overlay đã xuất; đã xem bằng mắt hai ảnh defended. Chưa có box gold xanh.
- `converter.py`: bản tạm norm1000/xyxy từ lần calibration synthetic gọi endpoint thật trước đó (mean IoU 0.7135). Không thay convention production của B.
- `input_manifest.jsonl`: nguồn ảnh, SHA-256, kích thước và claim để B đối chiếu khi gán nhãn. Chưa phải gold.
- `raw_traces.jsonl` ở đây là chuỗi thử độc lập, bắt đầu từ genesis. **Không nối/merge vào trace bài nộp**; A cần chạy lại main chính thức trên bộ đã khoá.
- `submission/gold.jsonl`, trace nhóm và converter production không thay đổi trong lần thử; key chỉ đọc từ `.env`, không nằm trong artifact.

Đây là kiểm chứng luồng trên 2 candidate, không phải main 3 dòng hoặc báo cáo handwriting/sweep/stress/bonus hoàn chỉnh.
