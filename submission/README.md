# Day 21 DMS Submission - Nhóm 7 (Gói day21-g01)

## Phiên bản công cụ và guideline

- CVAT Community: 2.75.0
- Toolkit: dms_lab 1.1.0
- Guideline và schema: dms-lab-v1.1
- Python: 3.11+

## Lệnh tái lập kết quả

Chạy từ thư mục gốc của repo:

```powershell
# 1. Kiểm tra môi trường và chuẩn hóa lượt before
python -m dms_lab preflight --cvat off
python -m dms_lab normalize --manifest submission/manifest --input submission/exports/before --out work/before
python -m dms_lab check --input work/before --out reports/before

# 2. Chuẩn hóa và kiểm tra lượt after
python -m dms_lab normalize --manifest submission/manifest --input submission/exports/after --out work/after
python -m dms_lab check --input work/after --out reports/after

# 3. Chuẩn hóa bản overlap (-r2) và đo đồng thuận trên phần giao
python -m dms_lab normalize --manifest submission/manifest --input submission/exports/overlap --out work/overlap
python -m dms_lab compare --ref work/after --pred work/overlap --intersect --out qc/agreement.json

# 4. Ra quyết định QC theo từng tầng mẫu số riêng
python -m dms_lab qc --input submission/qc/qc_input_after.yaml --before submission/qc/qc_input_before.yaml --out qc/qc_summary.json

# 5. Chạy kiểm thử và công cụ Bonus Hướng A (Geometry Checker)
python -m pytest -q tests/test_bonus_geometry.py
python -m dms_lab.student_extensions.run --module dms_lab.student_extensions.geometry_checker --input submission/normalized --out reports/x_geometry
```

## Bảng đóng góp thành viên

| Thành viên | Đóng góp |
|---|---|
| A - NGuyễn Trường An - 2A202603110 | Gán nhãn clip g01-c1 và 4 ảnh landmark c1/c1r, sửa lỗi tổng hợp trạng thái mắt và lý do unknown, gom bài và chạy pipeline QC, phát triển bonus Geometry Checker và viết báo cáo. |
| B - Trương Duy Anh - 2A202603027| Gán nhãn clip g01-c2 và 4 ảnh landmark c2/c2r, bổ sung driver_id, gộp group cho 4 ảnh landmark và chỉnh lại sự kiện phone theo ngưỡng 30 frame. |
| C - Nguyễn Hoàng Việt Anh - 2A202603109| Gán nhãn clip g01-c3 và 4 ảnh landmark c3/c3r, xử lý ca che khuất mắt do tay trên ảnh f00170 và ảnh biểu cảm thật LaPa c3r. Review và kiểm thử lỗi và phân xử bất đồng và viết báo cáo |
| D - Đinh Trường Phong - 2A202603126 | Gán nhãn độc lập bản overlap g01-c1-r2 (video c1 và 3 ảnh tổng hợp), sửa xung đột sự kiện đầu clip, rà soát flag trên CVAT. Review và viết báo cáo.|
