# BD chưa có nhãn người độc lập

Người dùng xác nhận trực tiếp trong chat rằng chưa có người duyệt độc lập cho ba nhãn damage=INCORRECT, invoice=CORRECT, POD=INCORRECT. Vì vậy labels_unverified.csv không phải nhãn human đã được xác nhận, dù runner trước đây đọc từ CSV.

judge.json là kết quả thử nghiệm nguyên bản của A 0070578; kappa/raw agreement trong đó chỉ so model với CSV chưa có provenance human. Không dùng làm điểm BD/đồng thuận người-model. Chuỗi bonus 74 record vẫn giữ nguyên các lượt judge, không chỉnh hash hoặc bỏ record; chỉ rút artifact khỏi đường dẫn BD chính thức.

Để chốt BD: một người độc lập xem đúng ảnh, claim, decision, box và rationale của bản dữ liệu cuối; gán một CORRECT/INCORRECT mỗi main ID rồi lưu bonus/labels.csv. Chỉ sau đó mới chạy judge trên đúng bộ và báo kappa. Không suy human verdict từ gold_decision hay chính kết quả judge.
