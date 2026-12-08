# Báo cáo cá nhân Day 22 OMS — Nguyễn Thanh Thản (2A202603202)

## Phần việc phụ trách

Người gán C: sửa prelabel `work_noisy.xml` trên `d22_wa11.jpg`–`d22_wa20.jpg`, và gán pose lượt đầu trên `wa13`, `wa20`.

## Đóng góp và kiểm chéo

- Sửa 19 box prelabel thành 24 box lượt 1 (11 person, 9 child_seat, 4 item):
  - **Sai ghế:** `wa11` S1→S3.
  - **Box trùng:** xóa box thừa ở `wa14`.
  - **Sai lớp:** `wa12` hộp carton, `wa16` túi xách, `wa19` ba lô đổi từ person thành item.
  - **Thiếu box:** thêm person `wa11` S5; thêm trẻ ở `wa13`, `wa17`, `wa18`, `wa20`; thêm child_seat `wa15` S5.
  - **Sai thuộc tính:** `wa15` trẻ S5 ghi adult, sửa thành child; điền belt còn thiếu ở `wa12`, `wa19`.
- Gán skeleton lượt 1 cho trẻ `wa13` S3 và trẻ `wa20` S5, cả hai `IN_SCOPE` với 16 điểm visible.
- Kiểm chéo cho Hào: soát seat và age của `wa04`, `wa08` (trẻ trên ghế trẻ là child; người ngồi ghế xe là adult).
- **Ca đã giải quyết:** `wa12`. Ảnh tối, prelabel có 2 person. Tăng sáng thấy S3 là người cúi gập (giữ person, belt `unknown` vì không thấy dây) và S5 là hộp carton (đổi sang item).

## Bằng chứng

- `reports/noisy/issues.csv`: 3 ERROR và 1 REVIEW trước khi sửa. `exports/before/oms.xml` (ảnh `wa11`–`wa20`).
- `qc/review_log.csv`, các dòng `d22_wa11.jpg` đến `d22_wa20.jpg`.
- Báo cáo nhóm, mục *Lỗi prelabel đã sửa*: [group_report.md](group_report.md).
