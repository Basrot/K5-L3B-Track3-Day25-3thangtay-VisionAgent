# Tích hợp A/B với phần C

**Cập nhật mới nhất:** [person-c-current-status.md](person-c-current-status.md). Đã nhận B be3c0d3 và A 052d2c9: 114 passed, 2 failed, 1 error; bốn hàm bonus A đã có. Phần dưới giữ snapshot tích hợp trước đó, không phải danh sách chờ hiện tại.

## Code nhận từ GitHub

Đã fetch và merge vào `feature/vision-evidence-pipeline`:

- Người B, commit `bb119c4`: geometry, probe, converter và bonus BA/BD/BF. Merge commit `6344886`.
- Người A, commit `5145322`: `find_sweet_spot` và `DEFENDED_SYSTEM_PROMPT`. Merge commit `1ea0df6`.
- Giữ toàn bộ pipeline/overlay/B3/BB/BE/review của C. Không có conflict khi merge. Không merge vào main trong bước này.

## Kiểm chứng sau tích hợp

- Toàn repo: **110 passed, 6 failed, 1 error**.
- Kiểm tra riêng phần C và các public test không phụ thuộc convention production: **66 passed, 2 deselected**. Rà soát tích hợp A/B độc lập không phát hiện lỗi cần sửa; 18 test liên quan geometry/probe/sweep/BA/BD/BF đều pass.
- Các lỗi còn lại: `test_evidence_aligned`, `test_asr_leaderboard`, `test_self_consistency_and_risk_coverage`, `test_routing_table`, `test_bonus_end_to_end_mock`; `test_student_converter_matches_declared_convention` fail và `test_end_to_end_pipeline` setup error do convention production chưa được đo/gán.
- Bốn TODO bonus của A còn thiếu: `evidence_aligned`, `asr_leaderboard`, `risk_coverage`, `routing_table`.
- Converter đã có thuật toán, nhưng `INFERRED_SCALE` và `INFERRED_ORDER` vẫn None theo chủ đích của B. Chỉ cập nhật sau probe endpoint thật, không lấy convention của mock làm convention nộp bài.

## Hai ảnh ngoài để thử luồng

Ảnh damage CC BY 2.0 và receipt CC0 đã được tải vào `outputs/person_c/external_smoke/`, có nguồn/giấy phép/SHA-256 trong manifest. Đây là ảnh tham khảo thử code, không phải bộ BYOD nộp bài.

Đã chạy baseline và defended cho cả hai ảnh với mock qua pipeline tích hợp: tổng 4 prediction, đều ABSTAIN/MISSING_EVIDENCE vì mock không nhìn được ảnh thật. Đã xuất overlay và trace mock riêng trong outputs, không viết vào trace nhóm. Không tính IoU/accuracy trên các kết quả này và không coi chúng là đánh giá model.

Đã chạy đầy đủ probe → sweep → main (3 dòng) → stress (12 dòng) → overlays → report trên bộ synthetic/mock riêng. Convention được đo bằng probe mock và chỉ ghi vào converter tạm dưới outputs. Bonus B3/BB/BE chạy được trên bộ test đó. Không đưa số liệu demo vào báo cáo nhóm.

Log và summary tại `outputs/person_c/integrated_suite.log`, `integration_check.log`, `integration_summary.json`. Các artifact outputs chỉ ở máy triển khai, không commit.

## Endpoint thật và phần chờ

Đã khắc phục HTTP 401 bằng key người dùng lưu cục bộ trong `.env`: ping thật trả `pong`. Không commit key hoặc gửi key trong PR. Client PROVIDED không tự đọc .env; script chạy thử nạp cấu hình vào môi trường mà không in key.

Đã chạy thử hai ảnh với endpoint thật: xem [live-smoke-results.md](live-smoke-results.md). Convention norm1000/xyxy được đo trên 3 probe synthetic gọi endpoint thật, chỉ áp dụng vào converter tạm dưới outputs. B vẫn cần probe BYOD để chốt convention production. Kết quả thử hai ảnh không thay cho main đủ 3 ảnh của bài nộp. Chờ ảnh POD tự chụp trước khi chốt main chính thức, handwriting report và nhãn độc lập BD.

## Mẫu POD

- `docs/templates/Day25_POD_Invoice_VI.docx`: bản tiếng Việt để in và tự viết tay/ký.
- `docs/templates/Day25_POD_Invoice_VI_prefilled.docx`: đã điền sẵn “Đã nhận đủ hàng.” bằng chữ máy màu xanh; chưa ký. Bản này không được khai là chữ viết tay thật chỉ vì dùng chữ nghiêng. Khi cần đáp ứng handwriting, dùng bản trống và viết/ký bằng tay rồi chụp.
- Hai file đều đã được render và kiểm tra đủ 2 trang, không tràn chữ. Trang invoice có TOTAL 250.000 VND; không lẫn với receipt mạng có Total $587.04.
