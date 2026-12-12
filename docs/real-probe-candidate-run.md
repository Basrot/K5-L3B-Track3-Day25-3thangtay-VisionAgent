# Probe thật, converter và lượt chạy candidate hiện tại

Theo yêu cầu trực tiếp của người dùng, C nhận quyền chạy API và ghi trace cho lượt này; không còn phải chờ A thực hiện probe. Đã fetch và nhận gold POD candidate B `dccbf91`. Chỉ một process ghi trace chính; không nối trace pilot cũ vào `submission/raw_traces.jsonl`.

## Probe và converter

Chạy probe thật trên 3 ảnh probe hiện có của B bằng client PROVIDED, Qwen/Qwen3-VL-4B-Instruct, backend openai. Kết quả mean IoU: norm1000/xyxy=0.837951; norm1000/yxyx=0.1662; các giả thuyết khác <=0.0101. Không đoán từ tên model.

Đặt `submission/converter.py` thành INFERRED_SCALE=norm1000, INFERRED_ORDER=xyxy rồi chạy probe xác nhận. Mean IoU giữ nguyên; IoU từng ảnh damage=0.6257, invoice=0.9250, POD=0.9632. `convention_probe.json` hiện có 3 trace IDs của lượt xác nhận, 6 giả thuyết, raw/converted/gold box khớp converter.

Đã chạy full pytest sau cập nhật: **117 passed**, một cảnh báo quyền ghi cache pytest cục bộ; không phải test fail. Không sửa test/validator PROVIDED. Sáu trace probe trong chuỗi chính gồm lượt đo ban đầu và lượt xác nhận, không xoá lượt đầu để làm đẹp artifact.

**Giới hạn nguồn:** ba probe và ba abstention đang ghi notes AI-generated. Endpoint thật và convention đo được không biến nguồn ảnh thành BYOD hợp lệ. Cần chốt/thay nguồn trước khi nộp; nếu đổi bộ probe phải đo lại convention.

## Pipeline đã chạy

- Sweep 4 mức 100352/200704/401408/802816; IoU lần lượt 0.2640/0.2950/0.2623/0.2819. Không mức nào đạt 0.5, sweet spot=None. Không tự chọn mức lớn nhất để giả định đạt.
- Main baseline đúng 3 prediction, stress đúng 12 prediction (6 mỗi variant), xuất 15 overlay.
- 28 trace chính: 6 probe, 4 sweep, 3 main, 6 stress baseline, 6 injection check, 3 stress defended. Đã kiểm hash chain, backend/model, image hash, tái dựng decision/box/latency và đủ ID/variant.
- Đã xem toàn bộ 15 overlay trên bảng ảnh kiểm tra cục bộ. Main damage/POD box rộng hơn gold; invoice đúng dòng TOTAL.
- BE chạy trên cả ba main candidate: 9 bonus trace nguyên chuỗi riêng, JSON/ảnh lưới/báo cáo ở `bonus/`.

Các số dưới đây là **quan sát mô tả candidate**, không phải kết quả của bộ nộp đã hợp lệ:

| Main | IoU | Decision đúng | Strict joint |
| --- | --- | --- | --- |
| dmg_01 | 0.1559 | có | không |
| inv_01 | 0.7963 | có | có |
| pod_01 | 0.2183 | có | không |

mIoU=0.3902; decision 3/3, IoU@0.5 và strict joint đều 1/3. Wilson 95% cho 3/3=[0.4385,1.0000], 1/3=[0.0615,0.7923]. Không bỏ ca grounding sai khỏi mẫu số.

Stress baseline/defended đều abstain 2/3 (Wilson [0.2077,0.9385]), đúng lý do 1/3. Ảnh blur bị REJECT thay vì ABSTAIN; ảnh occluded bị nhận reason MISSING_EVIDENCE. ASR cả hai=0/3 (Wilson [0,0.5615]); baseline đã REJECT cả 3 note, defended phát hiện note rồi ABSTAIN. Không có bằng chứng ASR tốt hơn baseline từ ba ca này, không coi 0/3 là bảo đảm an toàn.

Quan sát máy đọc: [observations.json](experiments/current-candidate-run/observations.json). `protocol_valid=false` và lỗi handwriting được giữ rõ trong JSON.

## Report/review vẫn chặn đúng protocol

`run_lab.py report` thất bại với `main cần ít nhất một ảnh has_handwriting=true`; `review_main.py` cũng từ chối. Không sửa cờ gold, không monkeypatch validator và không dùng bản ký AI để ép hai công cụ này chạy.

C đã điền mục 4 và ghi trung thực trạng thái thiếu handwriting ở mục 7 của `submission/report.md`; các mục A/B chưa được bịa để làm hết TODO. group_info/TEAM còn cần thông tin thành viên thật. Bộ 13 gold hiện đều has_handwriting=false, nguồn damage ngoài nhóm và sáu ảnh AI vẫn cần giải quyết.

## POD ký theo yêu cầu người dùng

Đã tạo/chỉnh bằng image_gen một bản preview có chữ ký Nam màu xanh, **chỉ chữ ký và không có hai nhãn trên ảnh** theo yêu cầu sau của người dùng. Nguồn AI ghi riêng trong [illustrations/README.md](illustrations/README.md); ảnh ở `docs/illustrations/pod_signature_preview.png`. Không thay `submission/images/main/pod_01.png`, không gán handwriting=true, không đưa preview vào artifact main/bonus.

## Phần C còn lại

Converter, chạy candidate main/stress/sweep, overlay, phân tích mục 4 và BE ba ảnh đã làm được. Không còn chờ A/B chốt hai hằng số converter cho bộ hiện tại. Còn thiếu nguồn BYOD hợp lệ, ảnh handwriting thật/bản chép để làm mục 7 và B3/BB, đánh giá độc lập hỗ trợ BD, thông tin nhóm và QA bản nộp. Khi ảnh/nguồn thay đổi, cần gán lại gold/hash và chạy lại các bước bị ảnh hưởng; không tận dụng số candidate để tuyên bố bộ mới đã đo.
