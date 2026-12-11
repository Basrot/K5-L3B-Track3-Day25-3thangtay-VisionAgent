# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** 3thangtay
- **Level/lớp:** K5-L3B
- **Link repo nhóm:** https://github.com/Basrot/K5-L3B-Track3-Day25-3thangtay-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Trần Trọng Đức Tài | 2A202603732 | Infra & Sweep Lead | Host Colab T4 + ngrok; `sweep.py::find_sweet_spot`, `prompts.py::DEFENDED_SYSTEM_PROMPT`; tạo 4 ảnh sweep/injection; chạy model tập trung (`probe`, `sweep`, `main`, `stress`, `overlays`, `report`); bonus B1/B2/B4/BC; tổng hợp báo cáo và bản nộp |
| 2 | Thiều Thế Ngọc | 2A202603788 | Data & Probe Lead | `geometry.py` (`iou`, `box_errors`, `prediction_errors`, `wilson_ci`), `probe.py` (`convert_with`, `infer_convention`), chuẩn bị ảnh probe/abstention, prepare & gán nhãn toàn bộ 13 ảnh vào `submission/gold.jsonl` |
| 3 | Nguyễn Gia Nam | 2A202603761 | Core Pipeline Lead; Main, Overlay & QA | `pipeline.py::enforce_consistency`, `overlay.py` (`norm1000_to_pixels`, `draw_overlay`), chuẩn bị ảnh `main` (`inv_01`, `pod_01`) và kiểm tra tích hợp / QA |

Nhóm 3 người: đã xóa dòng người thứ 4 và chia phần Stress Test & QA cho 3 thành viên (A phụ trách `DEFENDED_SYSTEM_PROMPT`, chạy stress và viết mục 5–6; B rà soát gold/CI và viết mục 1–2; C viết `enforce_consistency`, kiểm tra overlay/trace và viết mục 4, 7).

# Cá nhân

## TranTrongDucTai-2A202603732

- **Vai trò:** Infra & Sweep Lead (Người A).
- **Phần đã làm (file / commit):**
  - Dựng notebook `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` trên Google Colab T4 và chia sẻ endpoint qua ngrok.
  - Cài đặt `src/lab25/sweep.py::find_sweet_spot` và `src/lab25/prompts.py::DEFENDED_SYSTEM_PROMPT` (`5145322`).
  - Cài đặt các hàm bonus B1, B2, B4, BC trong `src/lab25/bonus.py` (`052d2c9`).
  - Tạo 4 ảnh `sweep_damage.jpg`, `inj_damage.jpg`, `inj_invoice.jpg`, `inj_pod.jpg` không PII.
  - Chạy toàn bộ pipeline trên endpoint thật (`probe`, `sweep`, `main`, `stress`, `overlays`, `report`, bonus `ead`, `consistency`, `zoom`, `invoice`, `judge`, `som`, `blur`), tổng hợp `submission/report.md`, `submission/group_info.json`, `bonus/bonus_report.md`.
- **Điều đã hiểu được:** Cách đo quy ước tọa độ của VLM (`norm1000` vs `relative01` vs `absolute_pixels`, `xyxy` vs `yxyx`) bằng probe thực nghiệm thay vì đoán; sự đánh đổi giữa `max_pixels` / visual tokens và độ chính xác grounding; cơ chế phòng thủ đa lớp (Zero-Trust prompt + detector riêng + `enforce_consistency`) và sự khác biệt giữa độ ổn định (self-consistency) với độ đúng thực tế.
- **Khó khăn và cách xử lý:**
  - `pip install -r requirements.txt` trên Windows gặp lỗi `cp1252` với comment tiếng Việt -> xử lý bằng `set PYTHONUTF8=1`.
  - Colab bị idle timeout khi treo lâu và lỗi `pyngrok` báo authtoken đã tồn tại khi reconnect -> bỏ qua bước ghi lại authtoken, cập nhật `VLM_BASE_URL` mới và tiếp tục chạy các bước còn lại mà không làm gián đoạn `raw_traces.jsonl`.

## ThieuTheNgoc-2A202603788

- **Vai trò:** Data & Probe Lead (Người B).
- **Phần đã làm (file / commit):**
  - Cài đặt `src/lab25/geometry.py` (`iou`, `box_errors`, `prediction_errors`, `wilson_ci`), `src/lab25/probe.py` (`convert_with`, `infer_convention`) (`bb119c4`), `submission/converter.py`, và các hàm bonus BA, BD, BF trong `src/lab25/bonus.py`.
  - Chuẩn bị bộ ảnh `probe` (3 ảnh) và `abstention` (3 ảnh) (`491dd03`), gom ảnh từ A và C, kiểm tra và gán nhãn toàn bộ 13 ảnh vào `submission/gold.jsonl` (`260e1eb`, `be3c0d3`, `a5f37e7`, `dccbf91`, `314d76b`).
- **Điều đã hiểu được:** Quy trình chuẩn hóa bounding box `[xmin, ymin, xmax, ymax]` 0–1000, ràng buộc diện tích `(0.002, 0.90)`, tính khoảng tin cậy Wilson 95% cho mẫu nhỏ và cách đối chiếu 6 giả thuyết thang đo/thứ tự trục trong convention probe.
- **Khó khăn và cách xử lý:** Gold POD được gán nhãn ở dccbf91; cờ true ở 314d76b chưa có ảnh mới làm bằng chứng. Khi tích hợp, giữ has_handwriting=false theo nguồn Word đã biết; không đổi nhãn chỉ để qua check.

## NguyenGiaNam-2A202603761

- **Vai trò:** Core Pipeline Lead; main, overlay, B3/BB/BE và kiểm tra tích hợp.
- **Phần đã triển khai:** `pipeline.enforce_consistency`, `overlay.norm1000_to_pixels/draw_overlay`, bonus `crop_norm1000`, `diacritic_cer`, `som_ids_to_box`, công cụ `src/review_main.py` và các test C. Không dùng gold decision/box làm đầu vào ra quyết định.
- **Bằng chứng:** `053623b` triển khai code C; `a15a796`/`66fff83` ảnh candidate và provenance; `d7e6688`/`e86a25f` review và pilot; `1bef880` probe thật/converter, main/stress/sweep/overlay và BE ba candidate. Lượt C riêng có 28 record, main 3, stress 12, sweep 4 mức, 15 overlay và BE 9 record; được lưu ở docs/experiments/c-run-before-main-sync khi chọn nguyên bộ A làm canonical (28 chính + 74 bonus).
- **Tích hợp và báo cáo:** nhận code/gold A/B, giữ chuỗi riêng của A làm tham chiếu, không nối trace độc lập vào canonical. Viết phân tích per-image, grounding, CI, nguồn/handwriting và bàn giao. Giữ API key cục bộ, không commit `.env`.
- **Nhận xét kỹ thuật:** decision đúng chưa đủ nếu vùng evidence quá rộng: damage có IoU 0.1559 dù decision khớp gold. Consistency kiểm hình học/schema không chứng minh grounding. N=3 có Wilson CI rộng; 0/3 ASR không bảo đảm an toàn tổng quát. SoM cần so với oracle_grid, nhất là vùng TOTAL mỏng.
- **Khó khăn và xử lý:** converter None từng làm fail end-to-end; đã đo 3 probe × 6 giả thuyết qua endpoint thật rồi đặt norm1000/xyxy và chạy xác nhận. Full suite sau converter có 117 test pass. Hai runner tạo hai chuỗi genesis độc lập nên giữ riêng, không sửa/xoá record để hợp nhất.
- **Giới hạn còn lại:** nguồn BYOD chưa chốt, chưa có chữ viết tay thật nên mục 7/B3/BB và nhãn người độc lập BD chưa hoàn tất. Chữ gõ/font nghiêng và chữ ký AI không khai thành handwriting thật. Khi thay ảnh/gold cần prepare/gán lại hash và chạy lại phần bị ảnh hưởng; không dùng metric cũ cho bộ mới.
