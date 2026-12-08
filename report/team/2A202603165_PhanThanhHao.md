# Báo cáo cá nhân Day 22 OMS — Phan Thanh Hào (2A202603165)

## Phần việc phụ trách

Người gán A+B: OMS trên 10 ảnh trống `d22_wa01.jpg`–`d22_wa10.jpg` (`prelabel=none`) và pose lượt đầu trên `wa01`, `wa03`, `wa04`, `wa05`, `wa08`, `wa09`.

## Đóng góp và kiểm chéo

- Gán 16 box lượt 1 cho `wa01`–`wa10`:
  - 9 person: `wa04`, `wa05` và `wa08` S3 là trẻ trong ghế, `can_review=true`.
  - 5 child_seat, gồm ghế trống `wa06` S3 và `wa07` S3.
  - 2 item ở `wa10`: hộp giấy S3 và túi S5.
- Gán skeleton lượt 1 cho 7 người trên 6 ảnh pose. ID theo phía ảnh: chẵn là phải ảnh, lẻ là trái ảnh.
- Ảnh tối `wa05`, `wa09`: lượt 1 bỏ sót ghế nôi `wa09` S3, và box ghế nôi `wa05` S3 quá hẹp. Reviewer đã sửa; xem review log.
- Kiểm chéo cho Thản: soát `wa13` và `wa20` trước khi gán pose, xác nhận trẻ có box person khớp ghế.
- **Ca đã giải quyết:** `wa05`. Ảnh rất tối, chỉ thấy chân và giày trẻ trong ghế nôi S3, không thấy mốc đầu nào. Giữ box person child cho OMS, không vẽ skeleton vì ngoài scope (cần có mốc đầu 1–5), và ghi lý do vào review log.

## Bằng chứng

- `exports/before/oms.xml` (ảnh `wa01`–`wa10`), `exports/before/pose.xml`.
- `qc/review_log.csv`, các dòng `d22_wa05.jpg`, `d22_wa09.jpg`, `d22_wa01.jpg`.
- Báo cáo nhóm, mục *Before/after và ca khó*: [group_report.md](group_report.md).
