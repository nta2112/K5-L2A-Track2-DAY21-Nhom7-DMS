# Bonus Option A - Geometry Checker (X_GEOM_*)

## 1. Tài liệu kỹ thuật tham khảo

- CVAT Skeletons và Topology: https://docs.cvat.ai/docs/annotation/manual-annotation/shapes/skeletons/
- O Rourke, Computational Geometry in C (thuật toán kiểm tra hai đoạn thẳng cắt nhau thật sự qua định thức hướng và thuật toán ray-casting kiểm tra điểm trong đa giác).

## 2. Triển khai

- Module chỉ đọc tuân thủ giao diện dms_lab/student_extensions/protocol.py: dms_lab/student_extensions/geometry_checker.py
- Các luật phát sinh:
  - X_GEOM_CROSSING: phát hiện hai cạnh không kề cắt nhau thật sự (proper crossing) trong các cụm kín (mattrai, matphai, moingoai, moitrong). Không báo nhầm khi mắt nhắm hoặc môi khép (cạnh trùng nhau hoặc chạm đầu mút).
  - X_INNER_LIP_OUTSIDE: phát hiện điểm môi trong (moitrong) nằm ngoài đa giác môi ngoài (moingoai) với dung sai chuẩn hóa theo kích thước miệng (2% bề rộng moingoai, không dùng ngưỡng pixel cố định).
  - X_GEOM_ORDER: phát hiện đảo thứ tự ngang trên lông mày (0->4, 5->9).

## 3. Kết quả chạy thực nghiệm

- Unit test (ca hợp lệ và ca lỗi):
  `python -m pytest -q tests/test_bonus_geometry.py`
  Kết quả: 4/4 test đạt (12 ca hợp lệ gồm scale 0.5/1.0/2.0, mắt mở/nhắm, môi mở/khép: 0 FP; 3 ca gieo lỗi đảo ID/môi trong ra ngoài/đảo lông mày: 3/3 TP, 0 FN; Precision = 1.00, Recall = 1.00).
- Chạy trên dữ liệu after của cả nhóm (12 ảnh, 12 khuôn mặt, 600 điểm):
  `python -m dms_lab.student_extensions.run --module dms_lab.student_extensions.geometry_checker --input submission/normalized --out reports/x_geometry_group`
  Kết quả: 0 flag (lưu tại submission/bonus/summary_after.json).
- Chạy trên dữ liệu overlap c1-r2 (3 ảnh, 150 điểm):
  `python -m dms_lab.student_extensions.run --module dms_lab.student_extensions.geometry_checker --input work/group_overlap --out reports/x_geometry_overlap`
  Kết quả: 0 flag (lưu tại submission/bonus/summary_overlap.json).

## 4. Phân tích False Positive và False Negative

- False Positive (FP): Dùng điều kiện cắt nhau chặt (tích định thức âm chặt với ngưỡng tỉ lệ theo bình phương bề rộng cụm) và dung sai 0.02 * mouth_width giúp loại bỏ báo nhầm trên các frame mắt nhắm, môi khép và ảnh có kích thước mặt khác nhau (bao gồm cả ảnh thật LaPa).
- False Negative (FN): Nếu hai điểm kề nhau bị hoán đổi vị trí nhưng đường gấp khúc vẫn không tự cắt (chỉ làm biến dạng nhẹ cung mí mắt hoặc viền môi), X_GEOM_CROSSING không bắt được. Luật X_GEOM_ORDER bổ sung kiểm tra thứ tự cho lông mày nhưng chưa kiểm tra độ đều khoảng cách giữa các điểm trên cung.
