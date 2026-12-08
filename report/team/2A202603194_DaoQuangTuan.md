# Báo cáo cá nhân Day 22 OMS — Đào Quang Tuấn (2A202603194)

## Phần việc phụ trách

Trưởng nhóm và reviewer (vai E).

- **Seat map:** áp dụng `zoe_rear_v1` (S3/S4/S5 observable) cho cả 20 ảnh và chốt quy ước calibration (age, belt, ghế trống).
- **Review:** đối chiếu hai lượt gán độc lập trên `wa08`, `wa11`, `wa13`, `wa15`, `wa17` (OMS) và `wa08`, `wa13`, `wa20` (pose), rồi chốt `exports/after/oms.xml` và `exports/after/pose.xml`.
- **QC và checker:** điền `qc/qc_form.csv` và `qc/review_log.csv`; chạy `normalize`, `check`, `compare`, `strip-metadata`, `verify-submission`.
- **Bonus:** viết `src/pose_box_check.py` và `tests/test_pose_box_check.py`.

## Đóng góp và kiểm chéo

- Xử lý 3 ERROR và 1 REVIEW checker báo trên prelabel: `wa11` S1→S3, `wa12`/`wa19` thiếu belt, `wa14` box trùng. Bản cuối không còn ERROR.
- Xác nhận các lỗi lớp mà checker không bắt được: `wa12` hộp carton, `wa16` túi xách, `wa19` ba lô đều đổi từ person thành item.
- Kiểm chéo phần của Hào trên các ảnh tối. Ở `wa09`, tăng tương phản cục bộ thì thấy ghế nôi S3 bị bỏ sót ở lượt 1, nên bổ sung. Ở `wa05`, box ghế nôi lượt 1 chỉ ôm phần chân trẻ (IoU 0,47); mở rộng theo vải ghế.
- Kiểm chéo phần của Thản. Ở `wa15` và `wa17` S5, mép trên ghế trẻ dính tựa đầu xe; phóng to và chốt y = 210 và y = 173.
- Kiểm chéo phần của Đại. Bất đồng `wa13` (ghế nôi IoU 0,69, túi IoU 0,80) chốt theo phần nhìn thấy, gồm cả tay cầm và quai.
- **Ca đã giải quyết:** `wa03` S3, người cúi gập úp mặt. `pose_box_check` báo `P_SIDE_SWAP` ở cặp cổ tay 10/11. Đối chiếu ảnh thấy tay phải ảnh bắt chéo xuống góc trái, nên giữ ID theo chuỗi vai 6, khuỷu 8, cổ tay 10, ghi `ignored` và đánh dấu người này `UNCERTAIN_SCOPE` (5 điểm visible).

## Bằng chứng

- `qc/review_log.csv`: 25 dòng (21 fixed, 3 confirmed, 1 ignored). `qc/qc_form.csv`: 8/8 mục có bằng chứng.
- Checker: `reports/noisy` 3 ERROR; `reports/before` 0 ERROR, 9 REVIEW; `reports/after` 0 ERROR, 10 REVIEW; `reports/pose_box_check.csv`.
- Báo cáo nhóm, các mục *QC và quyết định bàn giao* và *Bonus*: [group_report.md](group_report.md).
