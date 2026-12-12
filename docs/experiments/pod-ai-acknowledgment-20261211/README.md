# Thử pipeline với POD thêm câu xác nhận bằng AI — 11/12/2026

## Kết quả thực tế

Đã chuẩn bị một bộ thử riêng gồm damage/invoice hiện có và POD AI mới trong `candidate/`, dùng converter production và `VLMClient` PROVIDED. Hai lần thử (sandbox và có quyền mạng) đều dừng ở lời gọi đầu với `APIConnectionError`. Chẩn đoán HTTP độc lập: DNS phân giải được nhưng `/v1/models` trả **404, ERR_NGROK_3200**: tunnel ngrok đang offline. Không có prediction/overlay model mới; không báo IoU hay CER mới. `run_status.json` ghi trạng thái thất bại.

Không thay ảnh, gold, prediction hoặc trace canonical trong `submission/`; không sửa chuỗi bonus. Bộ canonical vẫn 28 trace chính, 74 trace bonus, main 3/stress 12. Kiểm lại hash/kích thước toàn bộ ảnh canonical và cả hai hash chain: khớp. Test toàn repo: 117 pass; `run_lab.py check` vẫn chặn metadata handwriting của POD canonical cũ.

## Nguồn ảnh và nhãn

- `pod_user_signature_original.png`: screenshot người dùng gửi sau khi tự dùng Draw ký bằng chuột. Có nét chữ ký người dùng thật; vùng xác nhận còn trống. Đây là candidate thích hợp để B duyệt lại vùng chữ ký và cập nhật gold/hash cho main. Không yêu cầu chữ ký phải đọc được tên; tuy nhiên nó chưa cung cấp câu tiếng Việt để đo CER B3/BB.
- `candidate/images/main/pod_01.png`: ảnh sửa bằng công cụ image_gen tích hợp từ screenshot trên, thêm “Đã nhận đủ hàng.” bằng nét xanh. Chữ xác nhận là AI; toàn ảnh đã qua mô hình sinh ảnh nên không giả định chữ ký giữ nguyên từng pixel. Chỉ smoke test, không dùng bản này chứng minh handwriting thật hoặc bonus CER trên nét người viết.
- Prompt đã dùng: giữ bố cục/chữ in/bảng/chữ ký; thêm đúng “Đã nhận đủ hàng.” bằng mực xanh trong vùng xác nhận; không thêm nhãn khác. Ảnh được tạo bằng built-in image_gen, không dùng CLI.
- Gold POD thử `[130,770,420,940]` khoanh vùng chữ ký theo xyxy norm1000, do agent đề xuất trước inference; **chưa phải gold B duyệt độc lập**. `has_handwriting=false` trên bản AI để tránh khai sai nguồn. Damage/invoice sao chép gold cũ.

## Chạy tiếp

A bật lại Colab/server/ngrok và cập nhật `VLM_BASE_URL` trong `.env` nếu URL đổi; giữ key ở máy, không dán vào chat. Sau đó từ gốc repo:

```powershell
$env:PYTHONIOENCODING='utf-8'
.\.venv\Scripts\python.exe docs/experiments/pod-ai-acknowledgment-20261211/run_experiment.py
```

Script dùng đúng pipeline main cho 3 candidate, tạo trace riêng, kiểm chain/hash, xuất overlay và IoU thử với nhãn POD tạm. Không dùng mock nếu endpoint lỗi. Lần thử này chưa ghi record nào.

## Việc C còn thiếu để chốt

1. Nhận endpoint hoạt động để chạy lại main cuối, overlay, report mục 4/7 và BE trên bộ ảnh đã khóa.
2. B duyệt **POD chữ ký gốc**, gán gold mới/hash/kích thước và xác nhận handwriting; hiện canonical vẫn là ảnh Word gõ chữ cũ. C có thể dùng ca chữ ký thật cho phần bắt buộc sau khi B xác nhận. Câu tiếng Việt tự viết vẫn cần nếu muốn hoàn tất B3/BB CER; câu AI không giải quyết mục này.
3. Khóa nguồn BYOD toàn bộ 13 ảnh: giải quyết 6 ảnh AI, ảnh damage CC0 ngoài nhóm, xác minh nguồn 4 ảnh A. Xem registry nguồn hiện có.
4. Một người độc lập xem ảnh + decision + box + rationale của prediction cuối và gán BD. Không tự suy nhãn từ gold_decision. Nếu không làm BD, ghi rõ không nhận điểm mục này.
5. Chạy check/review/đối chiếu trace và report sau đổi dữ liệu; chỉ chốt PR/merge khi protocol đã đáp ứng. B2 cần red-team chéo nhóm nếu nhóm chọn làm; không phải bonus C được giao.

Code C (consistency, overlay, review, crop/CER/SoM) đã có và test pass. Các việc còn lại là dữ liệu, endpoint và đánh giá cuối; không cần A/B viết lại code C.
