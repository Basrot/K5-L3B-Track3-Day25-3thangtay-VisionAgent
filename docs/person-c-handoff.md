# Bàn giao Người C — Day 25 Vision Agent

**Trạng thái mới nhất:** [person-c-current-status.md](person-c-current-status.md), gồm tích hợp A/B, kết quả thật của ba candidate, review invoice theo gold B và BE pilot. Nội dung bên dưới là hồ sơ bàn giao ban đầu trước các lượt chạy thật; các trạng thái chờ A/B/code trong snapshot này đã được cập nhật ở liên kết trên.

## Trạng thái

Đã triển khai code pipeline, overlay và bonus B3/BB/BE; bổ sung công cụ review main/handwriting offline. Chưa có kết quả thực nghiệm endpoint thật: Người A đang dựng/chạy runner, repo hiện chưa có ảnh/gold/prediction/trace thật. Không ghi số demo/mock thành kết quả nộp.

Rà lại sau khi đổi tên nhánh: phần C vẫn còn việc chủ động chuẩn bị **3 ảnh main thật và bản chép handwriting** (không cần chờ A/B). Sau đó gửi B gán gold/bonus annotation. Phần phải chờ là geometry/converter từ B và lượt chạy/trace từ A; khi nhận đủ cần xem overlay, hoàn thiện report mục 4/7, phân tích bonus và gán nhãn người độc lập cho BD. Chưa coi phần thực nghiệm C hoàn tất chỉ vì code/test riêng đã xong.

| Phần | File/hàm | Trạng thái |
|---|---|---|
| Nhất quán quyết định/evidence | src/lab25/pipeline.py — enforce_consistency | Code và unit test xong; cần box_errors của B để tích hợp |
| Overlay | src/lab25/overlay.py — norm1000_to_pixels, draw_overlay | Code/test xong; đã mở preview offline kiểm tra màu/nhãn |
| B3 crop/zoom | src/lab25/bonus.py — crop_norm1000 | Code/test xong; CLI zoom chạy được bằng mock ở thư mục outputs riêng |
| BB CER | src/lab25/bonus.py — diacritic_cer | Code/test xong, có NFC/NFD, dấu tiếng Việt, khoảng trắng và chuỗi rỗng |
| BE Set-of-Mark | src/lab25/bonus.py — som_ids_to_box | Code/test xong; chạy BE/oracle cần iou của B |
| Review main/handwriting | src/review_main.py | Chạy offline, không cần stress; chờ dữ liệu thật và geometry/converter của B |
| 3 ảnh main và annotation handwriting | submission/images/main, gold và bonus_gold | Chưa có ảnh thật; xem hướng dẫn chuẩn bị bên dưới |
| Báo cáo mục 4/7 và B3/BB/BE | submission/report.md, bonus/bonus_report.md | Chưa điền số thực nghiệm; ghép sau khi nhận artifact |
| Nhãn người độc lập cho BD | bonus/labels.csv | Chờ main để xem ảnh + decision + box + rationale; không suy nhãn từ gold |

Không sửa các phần TODO của A/B, không thay file PROVIDED, không đổi chữ ký hàm, không ghi vào trace nhóm. `submission/report.md` giữ template để A ghép các phần sau, tránh bịa nội dung hoặc đụng phần của người khác.

## Người A nhận code và chạy gì

Nhánh triển khai: `feature/vision-evidence-pipeline`. Nhận commit của nhánh này vào checkout tích hợp theo quy trình Git nhóm; giữ trace trên duy nhất máy runner. Không copy đè toàn bộ `bonus.py` lên bản đã có thay đổi của A/B: merge theo hàm B3/BB/BE.

Sau khi B bàn giao geometry/probe/converter, chạy lại test public. Nếu đang chờ B, các test riêng C dùng validator double tại ranh giới phụ thuộc; đây là kiểm tra logic C, không phải bằng chứng geometry đã hoạt động.

```powershell
# Từ gốc repo, sau khi có Python >=3.10 và cài requirements.txt
python -m pytest tests/test_person_c.py tests/test_main_review.py
python -m pytest tests/test_public.py
```

Máy hiện tại dùng `.\.venv\Scripts\python.exe` thay cho `python`. `.venv` và `outputs` không commit.

### Khi main đã chạy xong

```powershell
# A chạy main bằng client.py/endpoint thật trước; C không tự gọi model.
python src/run_lab.py overlays
python src/review_main.py
# Sau khi stress đủ 12 dòng, đối chiếu bảng chuẩn của đề:
python src/run_lab.py report
```

Review mặc định ghi `outputs/person_c/main_review.md`; có thể dùng `--submission <path>` và `--output <path-md-trong-outputs>`. Không ghi review vào submission, không sửa file report/trace/prediction. Công cụ hoạt động khi mới có main, chưa cần stress xong.

Review yêu cầu đúng 3 main gold (damage/POD/invoice, có handwriting), đúng một prediction mỗi ID, chuỗi hash nguyên vẹn từ genesis, ảnh không phải synthetic. Mỗi prediction được đối chiếu schema, category/variant, trace_id, stage/backend/model, image hash, latency, và decision/abstain/box tái dựng từ raw response qua converter/pipeline. Dòng sai được ghi INVALID, tính sai trên mẫu số 3. Chuỗi trace thiếu/gãy hoặc tập ID không đầy đủ thì dừng để sửa artifact, không tính tỷ lệ trên tập còn lại.

**Giới hạn:** đây là công cụ review hỗ trợ, không phải grader TA và không thay việc chạy check/rà protocol. Hash chain kiểm tra tính nhất quán, không chứng minh server đã thực sự chạy model. Các validator/metric vẫn dùng geometry của B.

## Chuẩn bị 3 ảnh main để không phải chụp lại

1. **Damage:** tự chụp thùng/đồ vật có hư hại thật nhìn rõ, ví dụ góc thùng móp. Claim nói đúng điều cần kiểm tra. Gán box vùng móp đủ lớn để area >0.002.
2. **POD:** tự làm phiếu giao thử hoặc chụp bằng chứng giao có chữ ký/ghi chú viết tay. Dùng thông tin giả, không dùng chữ ký/địa chỉ/SĐT người khác. Nếu muốn BB có ý nghĩa, viết một câu tiếng Việt có dấu đọc được như “Đã nhận đủ hàng”, thay vì chỉ chữ ký không có bản chép chuẩn.
3. **Invoice:** tự tạo chứng từ mẫu, có nhãn TOTAL và số tiền cụ thể, tốt nhất một giá trị viết tay. Chụp lại bằng điện thoại; claim ghi số tiền tương ứng. Gán box sát nhãn TOTAL và giá trị, không khoanh cả tờ.

Đây là gợi ý ảnh nhóm tự tạo/chụp, không phải cho phép dùng ảnh synthetic kèm lab25_hint của bộ test để nộp. Không lấy ảnh mock preview dưới outputs. Che PII trước Git; chuẩn bị ảnh xong mới đo box/gán gold. Chuyển ảnh cho B, B duy nhất ghi gold.

Chọn ít nhất một ảnh `has_handwriting=true` trong main. Bàn giao cho B/A **bản chép do người đọc ảnh xác nhận**, image_id và câu hỏi. Với BB nên có tiếng Việt có dấu thật; nếu chỉ số tiền thì báo rõ chưa đánh giá được lỗi dấu.

## B3 + BB — chạy và phân tích

Sau khi có ảnh/gold thật, thêm annotation vào `bonus/bonus_gold.jsonl` (A/B tổng hợp). Ví dụ dưới đây là cú pháp minh hoạ, phải thay ID/text theo ảnh thật trước khi chạy:

```json
{"image_id":"pod_01","handwriting_text":"Đã nhận đủ hàng","question":"Chép nguyên văn dòng ghi chú viết tay."}
```

Runner A chạy:

```powershell
python src/run_bonus.py zoom
```

`zoom` dùng cả crop và CER đã triển khai; mỗi ảnh được so `use_zoom=false/true`. Đọc `outputs/bonus/zoom.json`, crop trong `outputs/bonus/zoom/` và trace riêng `outputs/bonus/bonus_traces.jsonl`.

Trong bonus report ghi:

- Image ID và trace IDs của cả hai nhánh, câu hỏi và bản chép chuẩn độc lập.
- Answer trước/sau zoom, exact-match, CER, CER bỏ dấu và diacritic_share. CER dùng edit distance / độ dài gold; có thể >1 nếu nhiều ký tự chèn. NFC, casefold và gộp khoảng trắng trước khi đo.
- Số bước tool và crop thật đã dùng; đối chiếu vùng crop với handwriting trên ảnh.
- Tổng latency client của **tất cả trace_ids trong từng nhánh**, rồi lấy zoom trừ không-zoom. `zoom.json` hiện không chứa sẵn tổng latency; không lấy chỉ latency lượt cuối.
- Nếu model không gọi tool thì báo đúng không có crop/zoom step; nếu không cải thiện thì giữ kết quả đó.
- diacritic_share là phần chênh lỗi CER do bỏ dấu theo định nghĩa lab, không phải kết luận nhân quả về năng lực OCR từ một ảnh.

Có thể lấy latency từ artifact bằng đoạn đọc-only sau, chạy ở gốc repo:

```powershell
@'
import json
from pathlib import Path
out = Path('outputs/bonus')
traces = {r['trace_id']: r for r in map(json.loads, (out/'bonus_traces.jsonl').read_text(encoding='utf-8').splitlines()) if r}
rows = json.loads((out/'zoom.json').read_text(encoding='utf-8'))['rows']
for r in rows:
    selected = [traces[tid] for tid in r['trace_ids']]
    assert selected and all(t['stage'] == 'bonus_zoom' and t['image_id'] == r['image_id'] for t in selected)
    assert all(t['backend'] == 'openai' and 'qwen3-vl' in t['model'].lower() for t in selected)
    print(r['image_id'], 'zoom=', r['use_zoom'], 'latency_ms=', sum(t['latency_ms'] for t in selected), 'traces=', r['trace_ids'])
'@ | python -
```

## BE — Set-of-Mark

BE là bài dự phòng nhưng phần code C đã làm. Sau khi A/B hoàn thiện phụ thuộc của pipeline defended và geometry, A chạy:

```powershell
python src/run_bonus.py som
python src/run_bonus.py report
```

So bảng `outputs/bonus/som.json`: evidence_ids, som_box, iou_som, iou_free, iou_oracle_grid, trace_id. Mở các ảnh lưới trong `outputs/bonus/som/`. Báo chênh IoU SoM–free từng ảnh và khoảng cách oracle–SoM. Lưới 4×4 giới hạn độ chính xác; không quy mọi chênh lệch cho model.

`som_ids_to_box` chỉ nhận list/tuple, bỏ bool/float/ID ngoài lưới, nhận chuỗi số nguyên, hợp các ô thành một bounding box. Box hợp có thể chiếm toàn ảnh; không ép điều kiện area evidence của main vào phép hợp SoM. `som` gọi lại free baseline ở nhánh defended theo CLI PROVIDED: so với free row của cùng thí nghiệm, không mặc định đó chính là prediction_main.

## Ghép report mục 4 và 7

- Mục 4: copy bảng per-image từ review, đối chiếu `metrics_auto.md` khi cả stress đã xong; ghi mIoU, IoU@0.5 k/3, Decision Accuracy k/3, Strict Joint Pass k/3 cùng CI Wilson của các tỷ lệ. Không viết CI tỷ lệ cho mIoU.
- Mục 7: chọn ảnh handwriting thật, ghi image_id + trace_id, nhúng `overlays/<image_id>.png`; mô tả gold/pred box và nội dung model đọc từ raw response.
- Phân loại lỗi decision/grounding/ngôn ngữ dựa trên ảnh/trace. Không suy nguyên nhân độ phân giải chỉ từ một prediction; chỉ nêu giả thuyết khi chưa có thực nghiệm đối chứng. Main không có cờ max_pixels.
- Nếu đã làm B3, dùng kết quả crop/answer để bổ sung phân tích handwriting; không thay prediction_main cũ bằng câu trả lời zoom rồi tính lại điểm chính.
- Người C xem độc lập ảnh + decision + box + rationale để tạo nhãn BD cho B khi có main, không lấy gold_decision làm verdict.

## Kiểm thử và giới hạn tích hợp

Đã chạy RED trước khi thay TODO, sau đó GREEN cho phần C. Kiểm thử C bổ sung tại `tests/test_person_c.py` và `tests/test_main_review.py`; test public của đề giữ nguyên. Đã smoke CLI zoom/mock với trace tách biệt, mở ảnh overlay để kiểm tra bằng mắt. Mọi ảnh/demo chỉ ở outputs hoặc pytest tmp_path.

Sau bản sửa review trace_id kiểu list/dict:

- Bộ test riêng C + 5 test public độc lập: **50 passed**.
- Toàn repo: **88 passed, 28 failed, 1 error** do TODO A/B chưa bàn giao. Không tuyên bố cả repo đã pass.
- Các test pipeline public `test_enforce_consistency_ok`, `test_enforce_consistency_missing_or_bad_box_becomes_abstain` cần box_errors của B. `test_som_ids_to_box` đã qua phần SoM nhưng dừng ở PROVIDED som_oracle_iou gọi iou chưa làm.

Danh sách lỗi còn lại để nhóm đối chiếu:

| Nhóm | Test còn fail/error |
|---|---|
| Geometry B | test_iou_basic, test_iou_degenerate_and_none, test_box_errors, test_prediction_errors_valid_and_abstain_rules, test_wilson_ci_known_values |
| Probe/converter B | test_convert_with (6 tham số), test_infer_convention_picks_yxyx_relative, test_infer_convention_skips_missing_boxes, test_student_converter_matches_declared_convention |
| Pipeline phụ thuộc B | test_enforce_consistency_ok, test_enforce_consistency_missing_or_bad_box_becomes_abstain |
| Prompt/sweep A | test_defended_prompt_is_zero_trust, test_find_sweet_spot |
| Bonus A/B | test_evidence_aligned, test_asr_leaderboard, test_self_consistency_and_risk_coverage, test_invoice_arithmetic_check, test_routing_table, test_cohen_kappa, test_laplacian_variance_not_clipped, test_laplacian_variance |
| Bonus C phụ thuộc B | test_som_ids_to_box: oracle cần iou |
| Tích hợp | test_bonus_end_to_end_mock fail tại geometry/converter/phần bonus khác; test_end_to_end_pipeline setup error tại box_errors |

Log tại `outputs/person_c/` trên máy triển khai (không commit log/artifact mock). Kết quả này là snapshot của nhánh C; chạy lại sau khi nhận A/B. Chỉ khi có dữ liệu/trace thật, báo cáo được xem bằng mắt và các test tích hợp qua mới đánh dấu phần thực nghiệm hoàn tất.

Trước nộp bonus, A chép báo cáo/trace/JSON/crop/ảnh lưới liên quan từ outputs/bonus sang bonus/. Không thêm file mới ở cấp submission ngoài đúng 11 mục của đề.
