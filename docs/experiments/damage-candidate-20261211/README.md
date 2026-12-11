# Damage mới — thử endpoint thật

Xem [kết quả và đánh giá](../../person-c-current-status.md). Hai prediction baseline/defended, ba trace (hai quyết định và một injection check), hai overlay không có gold. Dùng ảnh `submission/images/main/dmg_01.jpg`, nguồn ngoài nhóm được ghi tại `docs/data_sources/dmg_01.json`. Đây là thử nghiệm candidate, không phải artifact nộp chính thức hoặc xác nhận BYOD.

`converter.py` chỉ là bản tạm norm1000/xyxy đã dùng trong lượt thử. Chuỗi `raw_traces.jsonl` bắt đầu độc lập từ genesis, không nối vào trace của nhóm. Đã kiểm chain, image hash và tái dựng prediction/latency.
