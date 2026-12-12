# Tin nhắn bàn giao để hoàn tất phần C

**Cập nhật thay các việc đã được làm bên dưới:** người dùng đã giao C trực tiếp chạy probe/cập nhật converter. Đã nhận B dccbf91, chạy probe xác nhận và chốt norm1000/xyxy, 117 test pass, đủ 3 main/12 stress/4 sweep và BE 3 candidate. A/B nhận bản mới trước khi chạy tiếp, không tạo/merge chuỗi trace độc lập. Việc còn lại: nguồn BYOD, handwriting thật và B3/BB, thông tin nhóm/QA. Xem [lượt mới nhất](real-probe-candidate-run.md); không cần chạy lại chỉ để chốt hai hằng số trên bộ hiện tại.

Nhánh tích hợp: `feature/vision-evidence-pipeline`. Tài liệu kết quả mới: [person-c-report-draft.md](person-c-report-draft.md). Đã nhận B đến `a5f37e7` và A đến `052d2c9`; không cần làm lại code/nhãn đã có.

## Gửi A

A ơi, bạn nhận bản mới nhất nhánh `feature/vision-evidence-pipeline` giúp mình. C đã có pipeline/overlay/B3/BB/BE, 48 test liên quan pass; gold damage và invoice của B đã được tích hợp. Bản nháp phân tích và overlay ở `docs/person-c-report-draft.md`.

Việc A làm tiếp:

1. Cùng B khoá bộ nguồn hợp lệ trước lượt nộp; damage hiện là ảnh CC0 ngoài nhóm, POD chưa có chữ viết tay thật, 6 gold probe/abstention đang ghi AI-generated. Rà cả nguồn sweep/injection. Giấy phép ảnh và check/hash đúng không thay điều kiện BYOD.
2. Khi bộ probe hợp lệ sẵn sàng, chạy `python src/run_lab.py probe` qua endpoint thật và đẩy nguyên `submission/convention_probe.json` cùng trace nhóm cho B chốt converter. Phần này có thể làm trước khi POD main xong. Không lấy convention từ pilot synthetic của C để khai production.
3. Sau khi B chốt converter và main đủ 3 gold có handwriting thật, chạy lần lượt sweep → main → stress → overlays → report. Bàn giao converter, convention_probe, token_sweep, predictions_main đúng 3 dòng, predictions_stress đúng 12 dòng và raw_traces nguyên chuỗi. Chỉ một runner ghi trace; không nối trace pilot dưới docs vào trace nộp.
4. Khi annotation handwriting có, chạy `python src/run_bonus.py zoom` (B3/BB) và `python src/run_bonus.py som` (BE); gửi JSON, crop/ảnh lưới, bonus trace nguyên chuỗi cho C phân tích và chép artifact cần nộp sang bonus/. C sẽ bàn giao nhãn độc lập để B chạy BD sau main. Ghép report mục 4/7 và bonus từ bản C chốt, cùng TEAM/group_info và QA cuối.

Bạn có thể xử lý nguồn/probe trước; chưa cần chờ POD để bắt đầu các phần đó. C sẽ ghép metric/report ngay sau artifact chính thức.

## Gửi B

B ơi, C đã nhận cả gold invoice và damage đến commit `a5f37e7`, không cần gán lại hai ảnh này. Bạn nhận bản mới nhánh `feature/vision-evidence-pipeline` để đồng bộ. C đã vẽ overlay gold/pred và đo IoU damage 0.1559, invoice defended 0.8082; đây là đánh giá pilot, không phải main chính thức.

Việc B làm tiếp:

1. Rà nguồn bộ ảnh với A: 6 probe/abstention hiện ghi AI-generated, còn damage là ảnh CC0 ngoài nhóm. Giải quyết yêu cầu BYOD trước khi khoá gold; nếu đổi ảnh phải prepare rồi gán lại box/hash, không giữ nhãn cũ.
2. Nhận `convention_probe.json` từ lượt probe thật của A, kiểm 3 probe/6 giả thuyết rồi chốt INFERRED_SCALE và INFERRED_ORDER trong `submission/converter.py`; chạy các test converter/public/bonus liên quan và đẩy lại để A tiếp tục sweep/main/stress.
3. POD hiện vẫn là screenshot chữ gõ, bạn chờ C gửi bản ký/ghi tay thật rồi mới prepare và gán row `pod_01`: category pod, split main, has_handwriting=true khi ảnh thật sự có. Xác nhận decision và box chữ ký từ ảnh, không dựa theo model.
4. Phối hợp với C điền `bonus/bonus_gold.jsonl` cho POD: image_id, bản chép nguyên văn handwriting_text từ ảnh thật, question. Sau bước này gold cần đủ 13 dòng/13 ảnh khác nhau, main đủ damage/POD/invoice và ít nhất 1 handwriting; đối chiếu hash/kích thước/category/claim/reasons/injection targets.
5. Sau main chính thức, nhận `bonus/labels.csv` do C xem độc lập rồi chạy BD judge; không tự lấy gold_decision làm human verdict.

Bạn làm nguồn/converter ngay khi A có probe; riêng POD đợi ảnh cuối để tránh gán lại. Nhắn lại commit của converter/gold/bonus annotation để C kiểm tra và chốt báo cáo.

## Phần C đã làm tiếp và phần còn chờ

C đã nhận gold damage mới, hoàn thành review per-image cho hai ảnh có gold, xuất overlay gold/pred, bổ sung BE pilot damage và viết bản nháp report mục 4/7/BE cùng quy trình B3/BB/BD. Chưa gửi tin nhắn tự động cho A/B; nội dung trên để người dùng chuyển tiếp.

C còn cần người dùng gửi POD chữ viết tay thật; A/B chốt nguồn/convention/gold và chạy artifact chính thức. Khi có, C hoàn thiện đánh giá N=3/Wilson, phân tích handwriting, zoom/CER/SoM, nhãn độc lập BD và QA bản nộp. Không còn việc viết thêm các hàm C bắt buộc đang chờ.
