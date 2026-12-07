# Báo cáo gán nhãn và kiểm tra chất lượng DMS (Gói day21-g01)

## 1. Dữ liệu và phạm vi kiểm tra

Gói dữ liệu day21-g01 gồm 3 video clip tổng hợp (g01-c1, g01-c2, g01-c3; mỗi clip 16 giây, 30 fps, 480 frame, tổng cộng 1440 frame, giấy phép CC0-synthetic) và 12 ảnh landmark (mỗi clip gồm 3 ảnh tổng hợp và 1 ảnh mặt người thật từ tập LaPa theo giấy phép LaPa-non-commercial-teaching, tổng cộng 12 khuôn mặt với 600 điểm mốc).

## 2. Xử lý các ca khó

1. Mắt bất đối xứng và nhắm mắt trong g01-c1: Tại frame 140..147, mắt trái nhắm (closed) trong khi mắt phải mở (open); nhãn tổng hợp eye=unknown và review_reason=asymmetric và can_review=true. Tại các đoạn nhắm mắt , hướng nhìn không quan sát được nên đặt gaze=unknown kèm review_reason=occlusion. 

2. Che khuất và sự kiện điện thoại cận ngưỡng ( task  g01-c2): Frame 118..125 không thấy mặt,  đặt unknown + review_reason=occlusion + can_review=true. Tại frame 20..30 tài xế cầm điện thoại nhưng mắt nhìn đường (gaze=road) nên phone_event=false. Tại frame 267..295 tài xế nhìn điện thoại trong 29 frame, giữ gaze=phone nhưng đặt phone_event=false.

3. Che khuất cục bộ trên landmark và ảnh thật LaPa: Trên ảnh g01-c3_f00170.png, bàn tay che mắt trái nhưng vẫn có ước lượng hình dạng mắt nên đặt occluded + visibility_reason=hand. Trên ảnh thật g01-c2r_lapa_9241149237_0.jpg, kính râm che kín hai mắt nên ko tự nội suy(đặt outside + visibility_reason=sunglasses). Trên g01-c1r (mặt quay nghiêng) và g01-c3r (há miệng lớn), chỉ gán đúng 1 khuôn mặt trung tâm theo tọa độ.

## 3. Số liệu QC trước và sau khi sửa

Mẫu số được tính tách biệt theo từng tầng (frame trạng thái, điểm landmark, sự kiện):

| Tầng kiểm tra | Mẫu số (after) | Lỗi xác nhận (before) | Tỉ lệ lỗi (before) | Lỗi xác nhận (after) | Tỉ lệ lỗi (after) |
|---|---:|---:|---:|---:|---:|
| A_state_frames | 1440 | 116 (kèm thiếu driver_id ở c2) | 8.06% | 0 | 0.00% |
| A_landmark_points | 600 | 400 (224 điểm group_id=0, 176 điểm thiếu) | 66.67% | 0 | 0.00% |
| B_events | 4 (before: 5) | 2 (2 phone event sai ở c2) | 40.00% | 0 | 0.00% |

- Lượt before: Công cụ check báo 26 flag. Reviewer xác nhận 25 flag là lỗi thật và 1 flag là false_positive. Quyết định QC lượt đầu là Rework (batch).

- Lượt after: Sau khi sửa trên CVAT công cụ check còn 3 flag review, nhóm kiểm tra và quyết định 3 flag này là false_positive có bằng chứng trong review_log.csv. Tỉ lệ lỗi xác nhận ở cả 3 tầng đều bằng 0%, không còn lỗi nghiêm trọng chưa phân xử, quyết định cuối cùng là Release.

## 4. Đồng thuận độc lập và phân xử trên g01-c1

Bản gán độc lập (g01-c1-r2, 480 frame và 3 ảnh tổng hợp = 150 điểm) được đối chiếu với bản after của g01-c1 bằng compare --intersect:

- Landmark: 150/150 điểm nằm trong dung sai (+-5 px cho visible), 0 lỗi trạng thái, NME = 0.0051 (sai lệch trung bình 0.98 đến 1.49 px).
- Sự kiện: Khớp 3/3 sự kiện eyes_closed với tIoU = 1.0 và sai lệch biên 0 frame; lệch 1 sự kiện yawn ở frame 71..109 (Precision = 0.75, Recall = 1.00, F1 = 0.857).
- Trạng thái frame: eyes_closed_event và phone_event = 100%; gaze = 99.3%; eye= 95.6% (kappa = 0.927); head = 93.5%; mouth = 85.6% (kappa = 0.461).
- Phân xử: Bất đồng chính nằm ở đoạn frame 71..109 (An gán mouth=talk, yawn_event=false; Phong gán mouth=yawn, yawn_event=true) và 332..359 (other_open vs yawn, 28 frame < 30 frame). Việt Anh (reivewer) xem lại video c1 và cho rằng từ 71..109 miệng mở nhịp nói chuyện, mắt mở bình thường, không phải hành vi ngáp kéo dài, nên giữ nhãn talk và yawn_event=false của bản after làm tham chiếu.

## 5. Kết quả Bonus Hướng A (Geometry Checker)

Nhóm xây dựng module chỉ đọc dms_lab.student_extensions.geometry_checker gồm 3 luật: X_GEOM_CROSSING , X_INNER_LIP_OUTSIDE , và X_GEOM_ORDER. Bộ test pytest gồm 12 ca hợp lệ ở nhiều tỉ lệ và 3 ca lỗi đạt Precision = 1.00, Recall = 1.00. Khi chạy trên toàn bộ 12 ảnh (600 điểm) của nhóm, checker trả về 0 flag.

## 6. Phân tích hạn chế

- Hạn chế dữ liệu: 3 video trong lab là dữ liệu hoạt hình tổng hợp (synthetic_rgb và simulated_gray), chưa phản ánh nhiễu ánh sáng thật, lóa kính, rung camera hay độ phức tạp của mặt người thật trong cabin.
- Hạn chế công cụ kiểm tra: Các luật trong dms_lab check và Geometry Checker chỉ kiểm tra tính nhất quán cấu trúc, ngưỡng thời gian. Nếu người gán nhầm ngữ nghĩa, checker tự động không phát hiện được mà phải dựa vào  reviewer phân xử.

- Phạm vi quyết định QC: Quyết định Release tuy nhiên không đủ cỡ mẫu thống kê để khẳng định chất lượng để sản phẩm vào triển khai thực tế.
