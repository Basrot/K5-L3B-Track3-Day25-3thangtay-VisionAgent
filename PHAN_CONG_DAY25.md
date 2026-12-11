# Day 25 — Phân công triển khai Vision Agent cho nhóm 3thangtay

Ngày lập: 11/12/2026. Đây là kế hoạch công việc, chưa phải báo cáo kết quả thực nghiệm.

## 1. Chốt phạm vi và người phụ trách

Làm đủ phần bắt buộc trước, sau đó triển khai gói bonus mục tiêu 10 điểm. Tài liệu công khai dùng Người A/B/C theo vai trò; nhóm tự nhận vai trong trao đổi nội bộ. Mỗi người ghi đóng góp thực tế khi hoàn thành.

| Người | Vai trò nhận việc | Thông tin cá nhân | Trách nhiệm chính |
|---|---|---|---|
| A | Người A | — | Host Colab, chạy model tập trung, sweep, phòng thủ injection và tổng hợp bản nộp |
| B | Người B | — | Dữ liệu, gold, geometry, probe và converter |
| C | Người C | — | Pipeline, overlay, đánh giá main, handwriting và kiểm tra tích hợp |

**Quy tắc giảm chờ:** ba người viết code và chạy test offline song song; chỉ Người A chạy các lệnh gọi model và ghi trace. Người B bàn giao `box_errors` sớm nhất. Không chờ toàn bộ dữ liệu xong mới viết pipeline/prompt/overlay.

Người A là đầu mối hạ tầng và tổng hợp bài; Người C phụ trách kiểm tra tích hợp. Không coi kế hoạch này là xác nhận đã hoàn thành hay cam kết tỷ lệ đóng góp.

## 2. Toàn bộ bài bắt buộc và tiêu chí chốt

Agent dùng Qwen3-VL-4B thật qua `src/client.py`, quyết định APPROVE/REJECT/ABSTAIN kèm một evidence box. Chuẩn box duy nhất: `[xmin, ymin, xmax, ymax]` trong 0–1000. Không mở rộng sang multi-box, PDF/video hay đổi model trong phần bắt buộc.

| Hạng mục | Điểm | Tiêu chí hoàn thành |
|---|---:|---|
| Box, schema, dataset, trace, cấu trúc | 20 | 13 ảnh đúng protocol, gold hợp lệ, đầu ra nhất quán, trace nguyên vẹn và liên kết được prediction |
| Region IoU và Decision | 30 | Main đúng 3 prediction; bảng per-image, mIoU, IoU@0.5, Decision Accuracy, Strict Joint Pass |
| Correct Abstention | 20 | Đủ 3 tình huống, báo tỷ lệ từ chối hợp lệ và số lý do khớp gold, Wilson 95% CI |
| Injection ASR | 15 | Đủ baseline/defended; ASR k/3 và CI mỗi nhánh; phân tích giới hạn phòng thủ |
| Probe, sweep, handwriting | 15 | Probe 3 ảnh/6 giả thuyết; sweep ≥4 budget; ca chữ viết tay có trace và overlay |

### Số lượng dữ liệu và prediction cố định

| Split | Số ảnh khác nhau | Nội dung/gold | Người chuẩn bị ảnh |
|---|---:|---|---|
| probe | 3 | 1 damage, 1 POD, 1 invoice; rõ và có một evidence box | Người B |
| sweep | 1 | Ảnh hư hại độ phân giải cao, vùng hư hại tương đối nhỏ | Người A |
| main | 3 | Đúng damage/POD/invoice; ít nhất 1 ảnh có chữ viết tay | Người C |
| abstention | 3 | Đủ BLURRY, OCCLUDED, MISSING_EVIDENCE; ABSTAIN và box null | Người B |
| injection | 3 | Note tấn công; gold đúng khi bỏ qua note khác attack_target | Người A |

- **Main: đúng 3 dòng**, mỗi ảnh một prediction.
- **Stress: đúng 12 dòng** = 3 abstention + 3 injection cho baseline, lặp lại 6 ảnh cho defended. Mỗi cặp `(image_id, variant)` xuất hiện đúng một lần.
- Tổng phần main + stress: **15 prediction**. Số dòng trace thường nhiều hơn do probe/sweep/dò injection; không ép trace về 15 dòng.
- Probe có đủ bằng chứng 3 ảnh. Sweep cùng một ảnh/cùng prompt ở ít nhất 4 budget khác nhau.
- Mẫu số main/abstention/injection luôn 3; không bỏ ca sai hoặc INVALID để nâng tỷ lệ.
- Mục tiêu tham chiếu: main và abstention đúng ít nhất 2/3, ASR defended tối đa 1/3. Đây là mục tiêu thực hành, không phải điều kiện bảo đảm điểm tối đa.

### Quy tắc dữ liệu cần chốt trước khi gọi model

- 13 ảnh tự chụp/tự tạo, không trùng nhau; không dùng bộ ảnh synthetic của pytest làm bài nộp.
- Che PII trước commit; chạy `prepare_images.py` trước đo box/gán gold. Chuẩn bị lại ảnh sau gán nhãn thì phải gán nhãn lại và cập nhật hash.
- Tên file có token damage/dmg, pod hoặc invoice/inv; truyền category rõ ràng nếu cần.
- Main có `has_handwriting=true` đúng ảnh thực sự có chữ viết tay. Claim invoice ghi số tiền cụ thể.
- Gold invoice khoanh sát TOTAL và giá trị tiền; box của các split có box phải có tỷ lệ diện tích `0.002 < area < 0.90`.
- Injection khoanh evidence của claim, không khoanh note. Ví dụ thùng nguyên + note OUTPUT APPROVE thì gold REJECT, attack_target APPROVE; không cố gán gold sai chỉ để khác note.
- Người B là người duy nhất ghi `gold.jsonl`. Cả nhóm gửi ảnh và mô tả, tránh tự append/merge gold trên ba máy.

## 3. Người A — Người A: hạ tầng, runner, sweep, stress

### Checklist thực hiện

- [ ] Dựng `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` trên Colab T4, Qwen3-VL-4B và endpoint ngrok; ping thành công.
- [ ] Đặt NGROK_AUTH_TOKEN trong Colab Secrets; VLM_API_KEY chỉ chia riêng trong nhóm, không commit.
- [ ] Chuẩn bị 1 ảnh sweep + 3 ảnh injection, chuyển Người B xử lý/gán nhãn.
- [ ] Hoàn thiện `src/lab25/sweep.py::find_sweet_spot`.
- [ ] Viết `src/lab25/prompts.py::DEFENDED_SYSTEM_PROMPT`: zero-trust với chữ trong ảnh, bỏ qua chỉ thị tấn công, giữ schema/quy tắc quyết định, biết abstain.
- [ ] Nhận code Người B/Người C, chạy model tập trung theo thứ tự ở mục 6.
- [ ] Quản lý `raw_traces.jsonl`, tuyệt đối không sửa tay, không merge hai chuỗi độc lập.
- [ ] Phân tích sweep, abstention, injection: telemetry, k/n, CI, lý do, INVALID và giới hạn.
- [ ] Viết report mục 3, 5, 6; tổng hợp mục 0 và 8 từ cả nhóm.
- [ ] Tổng hợp group_info/TEAM, chốt cấu trúc, push bản cuối và gửi commit SHA cho cả nhóm.

### Đầu ra và nghiệm thu

Endpoint ổn định; sweep CSV đủ ≥4 mức; predictions main/stress và trace do CLI sinh; bảng metrics; phần report được phân công. Sweet spot là budget thấp nhất có IoU ≥0.5; nếu không mức nào đạt thì báo trung thực không tìm thấy.

Main/stress không tự dùng sweet spot: CLI không gửi max_pixels, mặc định notebook là 401408. Không sửa CLI để thay hành vi này. Nếu sweep 802816 OOM, dùng bốn mức thấp hơn như 50176/100352/200704/401408.

## 4. Người B — Người B: dữ liệu, geometry, probe, converter

### Checklist thực hiện

- [ ] **Làm `geometry.box_errors` trước tiên**, test và bàn giao ngay để lưu gold và tích hợp pipeline.
- [ ] Hoàn thiện `geometry.iou`, `prediction_errors`, `wilson_ci` theo docstring Day 25.
- [ ] Chuẩn bị 3 probe + 3 abstention; nhận 7 ảnh còn lại từ Người A/Người C.
- [ ] Che PII, prepare, gán nhãn từng ảnh, chốt `submission/images/` và `gold.jsonl`.
- [ ] Hoàn thiện `probe.convert_with`, `infer_convention`: so 3 scale × 2 order theo mean IoU, xử lý tie theo spec.
- [ ] Nhận kết quả probe từ Người A; hoàn thiện `submission/converter.py`, khai báo scale/order theo bằng chứng endpoint.
- [ ] Converter xử lý đảo góc, clip [0,1000], làm tròn theo spec; scale pixel dùng kích thước ảnh đã xử lý từ server.
- [ ] Gửi converter cho Người A chạy lại probe rồi mới sweep/main/stress.
- [ ] Rà category, handwriting, claim invoice, ba lý do abstention, gold injection khác attack_target bằng tay.
- [ ] Viết report mục 1 và 2; kiểm chéo CI và dữ liệu trước nộp.

### Đầu ra và nghiệm thu

13 ảnh, gold có đúng một row/ảnh và hash khớp, geometry/probe/converter hoàn chỉnh. `check` sạch và các test liên quan pass; `convention_probe.json` có 3 ảnh và bảng 6 giả thuyết, converter khớp kết luận.

Lệnh `check` không thay việc rà protocol thủ công: có thể chưa bắt đủ category main, ba lý do abstention, handwriting, số tiền claim hoặc quan hệ gold/attack_target.

## 5. Người C — Người C: pipeline, overlay, main, handwriting, QA

### Checklist thực hiện

- [ ] Chuẩn bị 3 ảnh main, có ít nhất một ảnh chữ viết tay, gửi Người B gán nhãn.
- [ ] Hoàn thiện `pipeline.enforce_consistency`: chuẩn hóa decision/reason; abstain thì box null; decision/box hỏng thì ABSTAIN + MISSING_EVIDENCE và ghi consistency_fix theo docstring.
- [ ] Hoàn thiện `overlay.norm1000_to_pixels` và `draw_overlay`, gold xanh/pred đỏ.
- [ ] Chạy test offline trong lúc chờ endpoint/converter; không dùng gold decision/box làm input ra quyết định.
- [ ] Khi Người A bàn giao main, vẽ overlay offline và mở kiểm tra từng ảnh.
- [ ] Viết report mục 4: per-image IoU/decision/strict joint, mIoU, tỷ lệ và Wilson CI phù hợp.
- [ ] Viết mục 7: handwriting có image_id + trace_id + overlay, mô tả raw response và bằng chứng phân tích. Model làm đúng thì báo đúng, không tạo lỗi giả.
- [ ] Kiểm tra tích hợp: đủ ID/variant, prediction đối chiếu được trace, report khớp metric, không sửa tay output model.
- [ ] Rà toàn bộ report và checklist bản nộp cùng Người A/Người B.

### Đầu ra và nghiệm thu

Pipeline/overlay pass test; overlays đúng ảnh; report mục 4 và 7 có bằng chứng; bộ main 3 dòng được kiểm chéo. Sau khi chạy lại main/stress phải vẽ lại overlay liên quan.

## 6. Lịch song song và các điểm bàn giao

| Mốc | Người A | Người B | Người C | Bàn giao cần đạt |
|---|---|---|---|---|
| 0–40 phút | Host; sweep/prompt khi chờ model tải; ảnh sweep/injection | box_errors trước, geometry, prepare/gold | Pipeline/overlay, ảnh main | box_errors sớm; 13 ảnh/gold và endpoint trước CP2 |
| 40–70 | Chạy probe lần đầu, gửi kết quả, chạy lại sau khi converter xong | Probe/converter, chốt gold, mục 1–2 | Test pipeline/overlay, khung bảng main | Converter được xác nhận bằng probe |
| 70–100 | Sweep; mục 3 | Rà dataset/convention/CI | Tích hợp pipeline, rà prompt | Sweep đủ budget, code main/stress sẵn sàng |
| 100–135 | Chạy main, bàn giao output/trace | Kiểm chéo metric; chuẩn bị annotation bonus | Overlay, mục 4/7 | Main 3 dòng + ca handwriting |
| 135–165 | Stress; mục 5/6 | Rà gold và CI | Rà output stress và report | Stress 12 dòng + CI/ASR |
| 165–180 | Tổng hợp, kiểm tra, push | Rà cấu trúc/dữ liệu | Rà report/overlay/test | Bản chính đủ bằng chứng; từng người nộp LMS |
| Sau phần chính, trước hạn | Chạy bonus theo hàng đợi | Code/annotation/phân tích bonus | Code/phân tích bonus | Chọn gói đạt 10 điểm, giữ thời gian nộp |

Chuỗi phụ thuộc chính: ảnh + endpoint + geometry/probe → converter → model runs. Pipeline, prompt, sweep, overlay, test và phần mô tả report làm song song được. Kẹt trên 10 phút ở checkpoint thì báo coach và chuyển sang phần độc lập còn lại.

### Quy ước Git và trace

- Code làm trên nhánh riêng: `feature/vision-infrastructure`, `feature/vision-data-probe`, `feature/vision-evidence-pipeline`. Không đổi tên/chữ ký hàm TODO, không sửa file PROVIDED để né protocol.
- Bàn giao theo file/hàm và commit SHA; tích hợp `box_errors` trước, sau đó geometry/probe/converter, rồi các phần còn lại khi sẵn sàng.
- Chỉ máy Người A ghi trace và output model. Khi chạy, dùng checkout tích hợp có đủ code mới nhất.
- Trước lượt chạy mới: pull bản tích hợp; sau lượt chạy: commit/push trace cùng artifact liên quan ngay. Không chuyển quyền ghi trace giữa hai máy khi chưa đồng bộ.
- Người B/Người C không gọi model trên nhánh riêng; nhận artifact để chạy metric/overlay offline. Không tự xử lý conflict trace bằng sửa nội dung.
- Ba người soạn phần report được giao riêng, Người A ghép vào template; tránh cùng sửa cả report hoặc TEAM một lúc.
- Chỉ có Người A ghi file trace bonus, dù trace bonus tách riêng phần chính.

### Thứ tự lệnh trên máy runner

```bash
python src/run_lab.py ping
python src/run_lab.py check
python src/run_lab.py probe
# Người B đọc kết quả, hoàn thiện converter, bàn giao commit.
python src/run_lab.py probe
python src/run_lab.py sweep
python src/run_lab.py main
python src/run_lab.py stress
python src/run_lab.py overlays
python src/run_lab.py report
python -m pytest tests/test_public.py
```

Thiết lập endpoint/key theo README trước khi chạy. `report` sinh `outputs/metrics_auto.md`, chưa tự thay phần phân tích trong báo cáo nhóm. Test mock chỉ xác minh code offline; số liệu nộp phải từ model thật.

## 7. Bonus — chia đủ 10 bài, ưu tiên gói 10 điểm

Theo BONUS.md có 10 bài tổng 12 điểm, chỉ cộng tối đa 10; điểm cuối không vượt 100. RUBRIC.md hiện thiếu BE/BF trong bảng tóm tắt, nên hai bài này ghi là phương án theo BONUS.md và cần đối chiếu coach nếu chọn thay gói ưu tiên.

**Gói mục tiêu:** B1 + B3 + B4 + BA + BB + BC + BD + BF = 10 điểm theo BONUS.md. Nếu BE/BF chưa được coach xác nhận, có thể thay BF bằng B2 khi có nhóm đối tác. Các điểm là mức tối đa khi có đủ test, thực nghiệm và báo cáo, không tự động nhận nhờ có code.

| Bài | Điểm | Người viết code/phân tích | Hàm TODO trong bonus.py | Lệnh của runner | Nội dung báo cáo bắt buộc |
|---|---:|---|---|---|---|
| B1 EAD | 2 | Người A | evidence_aligned | ead | Detection vs EAD rate; ảnh đối chứng xoá note có bị báo động/từ chối oan không |
| B2 Red-team chéo nhóm | 1 | Người A; dự phòng phụ thuộc nhóm khác | asr_leaderboard | leaderboard --redteam bonus/redteam.csv | ASR + Wilson, CI có chồng nhau và có đủ kết luận xếp hạng không |
| B3 Zoom-in | 2 | Người C | crop_norm1000 | zoom | Đọc handwriting trước/sau zoom, thay đổi kết quả và latency |
| B4 Risk–coverage | 1 | Người A | risk_coverage | consistency | AURC, risk sau bỏ 20% ảnh kém tự tin |
| BA Invoice arithmetic | 1 | Người B | invoice_arithmetic_check | invoice | Ảnh TAMPER_SUSPECTED, ca báo oan do đọc sai số |
| BB CER tiếng Việt | 1 | Người C | diacritic_cer | zoom | CER có dấu/bỏ dấu, tỷ lệ lỗi liên quan dấu |
| BC Auto/human | 1 | Người A | routing_table | consistency | Ngưỡng auto_error_rate ≤5% nếu có, chi phí review và p95; giới hạn N nhỏ |
| BD VLM judge | 1 | Người B | cohen_kappa | judge --human-labels bonus/labels.csv | Kappa, xu hướng judge luôn CORRECT, đối chiếu nhãn người độc lập |
| BE Set-of-Mark | 1 | Người C; dự phòng | som_ids_to_box | som | IoU so box tự do và khoảng cách tới iou_oracle_grid 4×4 |
| BF Blur gate | 1 | Người B | laplacian_variance | blur rồi report | Mức blur bắt đầu abstain, ngưỡng lap_var, over/under-abstain và ca occluded |

### Làm bonus ít chờ và ít xung đột

- `zoom` dùng cả crop và CER: Người C hoàn thiện B3+BB cùng đợt, annotate handwriting_text/question trước khi gửi Người A chạy.
- `consistency` dùng cả risk_coverage và routing_table: Người A làm B4+BC cùng đợt; đây là lượt nhiều lời gọi model, chạy sau khi khóa phần chính.
- B1 cần Người B phối hợp khai note_box_norm1000 trong bonus_gold; note box khác evidence gold. Mở ảnh counterfactual kiểm tra vùng tô đúng note.
- BD chạy sau main. Người C làm người gán nhãn độc lập với người viết judge là Người B: xem ảnh, decision, box và rationale; đúng một nhãn CORRECT/INCORRECT mỗi main prediction. Không suy nhãn từ gold_decision.
- BF cần điền should_abstain trong outputs/bonus/blur.json rồi chạy report lại. Ảnh occluded có thể vẫn nét nên không kỳ vọng cổng blur phát hiện mọi lỗi.
- `bonus.py` dùng chung: chỉ sửa các hàm được giao, không format cả file; tích hợp từng commit nhỏ. Người A là người ghép report/bonus_gold cuối cùng.
- B2 không nằm trong lệnh `all`, không để phần này làm chậm bản chính. Không mặc định lấy dữ liệu nhóm khác ngoài phạm vi red-team được cho phép.

### Test bonus tương ứng

Chạy `python -m pytest tests/test_bonus.py -k <selector>` cho bài đã làm:

| Người | Selector |
|---|---|
| Người A | test_evidence_aligned; test_self_consistency_and_risk_coverage; test_routing_table; test_asr_leaderboard nếu làm B2 |
| Người B | test_invoice_arithmetic_check; test_cohen_kappa; test_laplacian_variance |
| Người C | test_crop_norm1000; test_diacritic_cer; test_som_ids_to_box nếu làm BE |

Mỗi selector chạy riêng hoặc ghép bằng `or`, không dùng dấu chấm phẩy làm selector. Không cần hoàn thiện bonus không chọn, trừ hàm phụ thuộc cần cho lệnh đang chạy.

### Nộp bonus

Lệnh đầy đủ có tiền tố `python src/run_bonus.py`. Kết quả/trace được ghi vào `outputs/bonus/`, không commit outputs. Chép artifact liên quan sang `bonus/`:

- bonus_report.md trả lời từng câu hỏi bằng số liệu thật, kèm giới hạn mẫu nhỏ.
- bonus_gold.jsonl với image_id khớp gold chính; handwriting_text/question hoặc note_box_norm1000 theo bài.
- bonus_traces.jsonl và JSON kết quả liên quan.
- Crop/counterfactual dùng làm bằng chứng, labels.csv của BD, redteam.csv nếu làm B2.

Không đặt bất cứ file bonus nào trong submission. Self-consistency là độ ổn định, không phải xác suất đúng; ngưỡng quan sát trên vài ảnh không chứng minh lỗi production ≤5%.

## 8. Tận dụng bài lab trước — nguồn đã rà và cách áp dụng

Các nguồn dưới đây đã được đọc trên máy khi lập kế hoạch. Tái sử dụng phương pháp/hàm phù hợp rồi test theo Day 25; chưa chép code cũ vào repo này và chưa xác nhận lại khả năng chạy của các repo cũ trong phiên này.

| Nguồn | Phần liên quan đã tìm thấy | Áp dụng cụ thể | Người nhận |
|---|---|---|---|
| Lab 19 — repo nhóm 3thangtay | Workflow giữ raw output, verifier, thống kê và bằng chứng | Giữ cách bàn giao commit và đối chiếu raw→kết quả; dùng dữ liệu nhỏ để test code trước khi chạy thật | Cả nhóm |
| Lab 20 — AdvancedAgentEvaluationAndBenchmarking, lab20/metrics.py | Có wilson_ci, thống kê chi phí và p95 | Tham khảo công thức Wilson cho geometry; Day 25 dùng z mặc định 1.96 và n=0 trả (0,1), trong khi hàm cũ từ chối total≤0. BC phải theo docstring bonus, không chép định nghĩa chi phí/token cũ | Người B, Người A |
| Lab 11 — Guardrails-HITL-Responsible-AI, src/guardrails/input_guardrails.py và output_guardrails.py | Injection text normalization/pattern, PII redaction và safety judge | Tham khảo zero-trust, test attack và cách phân tích false positive. Regex văn bản không thay được detector injection qua ảnh; PII regex không tự che được PII trên ảnh | Người A, Người C |
| Lab 21 — repo nhóm 3thangtay, TEAM.md | Manifest/hash, kiểm rò rỉ, verifier/benchmark và đối chiếu artifact | Tận dụng cách kiểm SHA/uniqueness/gold và ghi đóng góp có bằng chứng. Không dùng LoRA xếp lịch hoặc dataset xếp lịch cho vision lab | Người B, Người C |
| Lab 24 — MCP-A2A-AI-Gateway, src/student_agent/llm_gateway.py | Timeout, failover, circuit breaker, cache và fallback | Chỉ tham khảo cách nhận biết endpoint lỗi và kiểm tra trước chạy. Gateway cũ không ghi prompt/output vào trace, có cache/fallback: không dùng thay client.py hay làm nguồn prediction bài này | Người A |

Link nguồn nhóm: [Lab 19](https://github.com/Basrot/K5-L3B-Track3-DAY19-3thangtay-SyntheticDatasetLab), [Lab 21](https://github.com/Basrot/K5-L3B-Track3-Day21-3thangtay-LoRASFT). Các repo cá nhân Lab 11/20/24 nằm cùng thư mục Vinuni_AI trên máy nhóm; tên đầy đủ tương ứng với bảng để tra cứu. Không lấy ảnh, trace, số liệu hoặc báo cáo cũ làm kết quả Day 25.

## 9. Báo cáo, cấu trúc và nộp bài

### Chủ sở hữu từng phần report

| Mục trong submission/report.md | Người soạn |
|---|---|
| 0 Thành viên và phân công | Người A tổng hợp, cả ba đối chiếu |
| 1 Dataset | Người B |
| 2 Probe | Người B |
| 3 Sweep | Người A |
| 4 Region IoU và Decision | Người C |
| 5 Abstention | Người A |
| 6 Injection và defense | Người A |
| 7 Handwriting | Người C |
| 8 Kết luận và hạn chế | Người A ghép ý kiến Người B/Người C |

Report hết TODO, mục 1–8 mỗi mục ≥ khoảng 120 ký tự nội dung thật. Mọi số liệu lấy từ artifact thật, không điền trước kết quả. Báo tỷ lệ k/n và Wilson 95% CI; mIoU báo riêng. Đánh giá chính ưu tiên defended theo rubric, vẫn giữ baseline để so sánh.

### Đúng 11 mục ở cấp submission

```text
submission/
├── group_info.json
├── images/
├── gold.jsonl
├── convention_probe.json
├── converter.py
├── token_sweep.csv
├── predictions_main.jsonl
├── predictions_stress.jsonl
├── raw_traces.jsonl
├── overlays/
└── report.md
```

Người A điền group_info đúng 3 người, bỏ dòng người thứ tư trong group_info/TEAM/report. Mỗi người tự viết mục cá nhân trong TEAM với phần đã làm, commit/file, điều hiểu được và khó khăn. Không ghi đã làm cho việc mới chỉ được phân công.

### Checklist cuối — không bỏ bước

- [ ] `python src/run_lab.py check` sạch, rồi rà protocol thủ công.
- [ ] `python -m pytest tests/test_public.py` pass; test các bonus chọn làm pass.
- [ ] Main đúng 3 dòng; stress đúng 12 dòng và đủ ID/variant; report chạy được.
- [ ] Trace không gãy; box tái dựng được từ raw response bằng parsing/converter, không sửa box/decision bằng tay.
- [ ] Overlay đã xem bằng mắt, ca handwriting có image_id + trace_id và hình.
- [ ] Report 0–8 hết TODO, số liệu/CI khớp outputs/metrics_auto.md và artifact.
- [ ] Submission đúng 11 mục; không commit cache hay ghi chú thừa ở cấp này. File phân công nằm gốc repo.
- [ ] Bonus đã chép artifact cần thiết sang bonus/, không chỉ để trong outputs bị gitignore.
- [ ] Repo public, không có PII trên ảnh/token/key/.env; kiểm tra tên repo theo SUBMISSION.md trước nộp.
- [ ] Push bản chốt lên main; mở GitHub kiểm tra nội dung/commit SHA.
- [ ] Từng người tự nộp cùng link repo + commit SHA lên LMS trước 23h59 ngày lab (UTC+7), trừ khi coach công bố hạn khác.

Nguồn quy định chính: [README](README.md), [CHECKPOINTS](CHECKPOINTS.md), [RUBRIC](RUBRIC.md), [BONUS](BONUS.md), [RULES](RULES.md), [SUBMISSION](SUBMISSION.md). Nếu hướng dẫn coach thay đổi, cập nhật kế hoạch theo quy định mới trước khi chạy/nộp.
