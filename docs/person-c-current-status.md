# Phần C — rà soát sau khi chạy damage mới, 11/12/2026

**Trạng thái sau yêu cầu giải quyết điểm còn thiếu:** [resolution-status.md](resolution-status.md). Đã đồng bộ main 0070578, giải quyết conflict, đủ danh tính 3 người, chọn gói A 28/74 record làm canonical và lưu gói C cũ riêng. Nhãn BD chưa có human review và zoom chữ in được rút khỏi phạm vi bonus hoàn tất. Các snapshot dưới đây thuộc các mốc trước.

**Rà soát hoàn thiện mới nhất:** [submission-readiness.md](submission-readiness.md). Đã tích hợp lịch sử A/main, lưu hai trace độc lập riêng, điền Nguyễn Gia Nam/2A202603761 cho C và điền nốt các mục report có số liệu. Vẫn thiếu handwriting thật/nguồn hợp lệ/thông tin A-B; không nhận cờ handwriting=true trên cùng screenshot chữ gõ.

**Trạng thái sau khi người dùng giao C trực tiếp chạy probe:** [real-probe-candidate-run.md](real-probe-candidate-run.md). Đã nhận B dccbf91 (13 gold candidate), đo/chốt converter norm1000/xyxy bằng API thật, 117 test pass; chạy main 3/stress 12/sweep 4, 15 overlay và BE 3 ảnh. Report/review chuẩn vẫn chặn thiếu handwriting. Các dòng chờ converter/thiếu gold POD bên dưới là lịch sử trước lượt mới này.

Phần code C đã triển khai và có kiểm thử. **Phần thực nghiệm/báo cáo C chưa hoàn tất.** Tài liệu này là trạng thái hiện tại, thay cho các snapshot ban đầu trong handoff/integration-status.

**Cập nhật sau cùng:** đã tích hợp gold damage B `a5f37e7` bằng merge `931337e`: gold hiện 12 dòng, main có damage + invoice, chỉ còn thiếu gold POD. Đã review damage: IoU 0.1559 ở cả hai variant, decision đúng nhưng strict joint fail; invoice giữ kết quả ở dưới. Đã bổ sung BE pilot damage (IoU SoM 0.1277, free 0.1559, oracle 0.5109), bản nháp báo cáo và tin nhắn bàn giao [A/B](next-actions-A-B.md). Chạy kiểm thử C mới nhất: 48 passed, 9 deselected. Xem [person-c-report-draft.md](person-c-report-draft.md) để dùng kết quả đã có; các dòng “chưa có gold damage” dưới đây là snapshot trước cập nhật này.

## Những gì đã làm và kiểm chứng

- Pipeline consistency, overlay, công cụ review main/handwriting và bonus B3 crop, BB CER, BE SoM đã có code. Chạy mới: 45 test riêng C pass; 3 test bonus C pass (9 test bonus khác deselected).
- Đã tích hợp B `be3c0d3` (11 gold, gồm invoice main) và A `052d2c9` (B1/B2/B4/BC), merge `f636e20` và `8605e7a`. Không còn thiếu bốn hàm bonus A từng nêu trong snapshot cũ.
- Full suite sau tích hợp: **114 passed, 2 failed, 1 error**. `test_student_converter_matches_declared_convention` fail, `test_bonus_end_to_end_mock` fail và setup `test_end_to_end_pipeline` error đều vì INFERRED_SCALE/ORDER của converter production vẫn None. Không coi full suite đã pass.
- Thư mục main hiện có 3 file candidate: dmg_01.jpg, pod_01.png, inv_01.png. Đã chạy endpoint thật baseline/defended cho cả ba, dùng trace thử tách biệt, không nối vào trace bài nộp.
- 13 file ảnh trong checkout, 11 gold: probe 3, sweep 1, main 1 (invoice), abstention 3, injection 3. Hash/kích thước của cả 11 ảnh đã gán gold khớp file. Chưa có gold damage/POD; chưa có dòng has_handwriting=true.

## Damage mới — kết quả pipeline thật

Model `Qwen/Qwen3-VL-4B-Instruct`, backend `openai`, claim kính trước điện thoại bị nứt/vỡ; dùng converter tạm norm1000/xyxy từ calibration synthetic gọi endpoint thật trước đó.

| Chế độ | Decision | Box norm1000 xyxy | Tổng latency | Trace quyết định |
| --- | --- | --- | --- | --- |
| baseline | APPROVE | [0, 177, 998, 998] | 7721.00 ms | b64a7030c21f46a7 |
| defended | APPROVE | [0, 177, 998, 998] | 10691.42 ms | 7e402e7788eb4a6f |

Model nhận ra kính nứt/sứt quanh camera/loa thoại, không abstain hoặc consistency fix. Box khá rộng, bao cả phần lớn điện thoại; chưa có gold nên chưa tính IoU/strict pass hay kết luận grounding tốt. Đã xem overlay defended. 3 trace (2 decision + 1 injection check) có chain/image hash hợp lệ; decision/box/latency đều tái dựng khớp trace. Gold/trace nhóm/converter production giữ nguyên trong lần gọi model.

Artifact: [damage-candidate-20261211](experiments/damage-candidate-20261211/). Đây là chuỗi thử độc lập; không merge vào trace chính. Ảnh nguồn CC0 ngoài nhóm vẫn chưa được xác nhận đủ điều kiện BYOD.

## Invoice — review một phần với gold độc lập của B

Gold B `be3c0d3`: inv_01, box [90, 824, 667, 866], APPROVE; hash trùng ảnh user gửi. Đối chiếu prediction đã chạy trước khi nhận gold:

| Prediction thử | IoU với gold B | Decision đúng | IoU ≥ 0.5 |
| --- | --- | --- | --- |
| baseline | 0.7672 | có | có |
| defended | 0.8082 | có | có |

Overlay có gold xanh/pred đỏ đã xuất trong [thư mục overlay invoice](experiments/main-candidates-20261211/overlays/); đã mở kiểm tra bản defended. Đây là review một ảnh, không phải mIoU/accuracy trên main N=3 và không thay prediction chính thức của A.

## Bonus BE — thử thật trên invoice đã có gold

Đã gọi runner PROVIDED cmd_som trên bản submission tạm chỉ chứa invoice. Một lượt free defended mới và một lượt SoM; trace tách biệt 3 dòng có chain hợp lệ. Kết quả: evidence_ids=[15], box SoM=[500,750,750,1000], IoU SoM=0.0880, IoU free=0.7999, oracle_grid=0.1377. Free ở đây là lượt gọi mới của thí nghiệm, không phải prediction defended 0.8082 ở bảng trên.

SoM thấp hơn box tự do; vùng TOTAL rất mỏng nên trần IoU của lưới 4×4 cũng thấp. Không diễn giải một ảnh thành kết luận tổng quát về model. Artifact: [som-invoice-20261211](experiments/som-invoice-20261211/), gồm raw trace, JSON và ảnh lưới. Cần chạy lại trên bộ main đã khoá trước khi chốt bonus report.

## Việc còn thiếu để hoàn thành C

| Việc | Bằng chứng hiện có / còn thiếu | Phối hợp và bước tiếp theo |
| --- | --- | --- |
| Khoá nguồn 3 ảnh main | Invoice là mẫu Word; POD là screenshot chữ gõ; damage là ảnh mạng CC0 | C/nhóm xử lý yêu cầu BYOD; không khai ảnh ngoài là tự chụp |
| Handwriting bắt buộc | Chưa có chữ viết tay thật; câu xanh và tên Nam là chữ gõ | Người dùng gửi POD ký/ghi tay thật; C kiểm ảnh, chép đúng nội dung có dấu, chuyển B gán has_handwriting/box |
| Gold main đủ 3 | B đã gán invoice, thiếu damage/POD | B gán damage candidate; POD gán khi có bản cuối, tránh làm lại |
| Convention production | Code converter có, hai hằng số còn None | A chạy probe trên bộ hợp lệ, B chốt convention theo kết quả; không dùng calibration synthetic của smoke để khai production |
| Main chính thức và review mục 4 | Đã có thử nghiệm cả 3 candidate, chưa có bộ prediction/trace chính thức | A chạy main trên bộ khoá; C vẽ gold/pred overlay, review đủ 3 ID, tính per-image/mIoU/tỷ lệ/Wilson, ghép report mục 4 |
| Handwriting report mục 7 | Chưa có ảnh/trace đủ điều kiện handwriting | C phân tích raw response, grounding, overlay, image_id + trace_id trên ca thật |
| B3 + BB thực nghiệm | Code/test/mock xong, chưa chạy so sánh chữ viết tay thật | C chuẩn bị transcription/question độc lập; chạy zoom/no-zoom, CER có dấu/bỏ dấu, crop thực sự dùng và tổng latency; ghi bonus report |
| BE chốt | Đã có pilot thật invoice, chưa đủ bộ main | Khi gold đủ, A/runner chạy SoM toàn bộ; C so free/SoM/oracle và chốt phân tích |
| Hỗ trợ BD | Chưa có main chính thức để gán nhãn độc lập | C xem ảnh + decision + box + rationale, gán CORRECT/INCORRECT cho từng prediction chính thức; không suy từ gold_decision |
| QA cuối | report.md còn template, group_info/TEAM còn thông tin cần nhóm điền, chưa có trace/sweep/main/stress chính thức | C cùng A/B rà protocol/số dòng/source, trace, report, test và bonus artifact trước merge main |

Rủi ro dữ liệu cần báo nhóm: 6 gold probe/abstention của B tự ghi notes AI-generated. Marker synthetic trong file không phát hiện đầy đủ nguồn AI; check/hash đúng không chứng minh nguồn BYOD đạt yêu cầu. Cần xử lý nguồn này cùng nguồn damage ngoài nhóm trước khi tuyên bố bài nộp hợp lệ.

Thứ tự ít chờ: B làm gold damage hiện có và chốt nguồn; người dùng chuẩn bị POD thật song song; A xử lý probe/convention và hoàn thiện bộ nguồn. C đã chuẩn bị code, review invoice và pilot BE, sẽ ghép metric/report ngay khi nhận artifact chính thức. Không cần chờ A/B viết thêm các hàm C.
