# Báo cáo nhóm Day 22 OMS

Nhóm Nhom53, L2, ca sáng. Thành viên và phân công xem [TEAM.md](../../TEAM.md).

**Đề xuất bàn giao: Release** cho bản OMS cuối, kèm 3 rủi ro đã ghi ở mục QC. Pose có 2 người `UNCERTAIN_SCOPE` và 1 người ngoài scope, đều có bằng chứng.

## Seat map và bộ dữ liệu

| Mục | Giá trị |
|---|---|
| Ca và gói | Ca sáng, `class-a-student.zip`. `install-pack` kiểm SHA-256 của 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg`, ghi `qc/pack_manifest.jsonl` (20 ảnh, 8 ảnh `pose_required=true`) |
| Camera và seat map | Renault Zoe, camera hàng sau, [`config/seat_maps/zoe_rear.json`](../../config/seat_maps/zoe_rear.json) (`zoe_rear_v1`). S1/S2 `not_present`; S3 trái ảnh, S4 giữa, S5 phải ảnh. Seat lấy theo chỗ hông đặt lên bệ ghế. Bộ ảnh không có ai ngồi S4 |
| Nguồn và giấy phép | SVIRO (ảnh render tổng hợp), CC BY-NC-SA 4.0, xem [`data/licenses/SVIRO.md`](../../data/licenses/SVIRO.md) và [`docs/DATA_USAGE.md`](../../docs/DATA_USAGE.md). Chỉ dùng trong lớp, phi thương mại. JPEG của gói, `work_noisy.xml` và gold không nằm trong fork (`.gitignore` chặn `d22_w*.jpg`, `data/prelabels/`, `work/`, `reports/`) |
| Phạm vi | OMS: 20 ảnh. Pose: `wa01`, `wa03`, `wa04`, `wa05`, `wa08`, `wa09`, `wa13`, `wa20`. Prelabel có sẵn cho `wa11`–`wa20` |

Quy ước rút ra từ calibration `d22_c01`–`d22_c04` và guideline:

- `age=child` chỉ dùng khi người nhỏ ngồi trên ghế trẻ hoặc ghế nôi. Bật `can_review` cho mọi box child.
- Người dáng thiếu niên ngồi thẳng trên ghế xe vẫn là `adult` (`wa03` S5, `wa08` S5).
- `belt=not_fastened` khi thấy rõ thân trên mà không có dây; `unknown` khi tối hoặc bị che.
- Ghế trẻ trống vẫn gán. Khóa dây an toàn, tựa đầu xe và mảng nắng trên sàn không phải `item`.

Kết quả bản cuối: 41 box, gồm 20 `person` (12 adult, 8 child), 15 `child_seat` và 6 `item`. Có 9 skeleton trên 8 ảnh pose.

## Before/after và ca khó

### Lỗi prelabel đã sửa (`wa11`–`wa20`)

Checker trên prelabel ([`reports/noisy`](#phân-công-và-lệnh-chạy-lại)) báo 3 ERROR và 1 REVIEW. Nhóm còn tìm thêm các lỗi bằng mắt mà checker không bắt được:

| Ảnh | Prelabel | Bản cuối |
|---|---|---|
| `wa11` | person S1 (`E_SEAT_LAYOUT`), thiếu người bên phải | person S3; thêm person S5 |
| `wa12` | person S3 thiếu belt (`E_SCHEMA`); hộp carton S5 gán person | belt `unknown`; S5 đổi thành `item` |
| `wa13` | thiếu em bé | thêm person S3 child |
| `wa14` | 2 person trùng S3 (`R_DUP_SEAT`) | xóa box thừa |
| `wa15` | trẻ S5 ghi adult; thiếu ghế trẻ | child + `can_review`; thêm child_seat S5 |
| `wa16` | túi xách S3 gán person, belt fastened | `item` S3 |
| `wa17`, `wa18`, `wa20` | thiếu trẻ trong ghế | thêm person child |
| `wa19` | ba lô S3 gán person; S5 thiếu belt (`E_SCHEMA`) | `item` S3; S5 `not_fastened` |

### Hai lượt gán độc lập

Lượt 2 trên `wa08`, `wa11`, `wa13`, `wa15`, `wa17` gán lại từ ảnh, không mở XML lượt 1. Cả hai lượt đều có đủ 14 box trên 5 ảnh này, và 10/14 box có IoU ≥ 0,95. Các bất đồng reviewer đã xử lý:

- `wa13` ghế nôi S3 (IoU 0,69) và túi S5 (IoU 0,80). Lượt 2 cắt mất tay cầm và quai. Box chốt gồm cả hai phần.
- `wa17` ghế trẻ S3 (IoU 0,89) và `wa15` trẻ S5 (IoU 0,94). Lệch ở mép dưới và mép bên. Chốt theo mask SAM2 rồi kiểm bằng mắt.
- `wa17` ghế trẻ S5 (IoU 0,96). Lượt 2 lấy cả tựa đầu xe (mép trên 158). Phóng to và chốt y = 173.
- `wa15` ghế trẻ S5. Hai lượt trùng nhau (IoU 0,99) nhưng cùng dính tựa đầu xe. Reviewer phóng to và chốt y = 210.
- Không có bất đồng về lớp, seat hay age.

### Thay đổi từ before sang after

Checker: before 40 box, 0 ERROR, 9 REVIEW; after 41 box, 0 ERROR, 10 REVIEW. Sau review, 37/41 box có IoU ≥ 0,90 so với lượt 1. Bốn box thay đổi là `wa05` ghế nôi (IoU 0,47) và trẻ (0,89), `wa15` ghế trẻ (0,85), và `wa09` ghế nôi S3 (thiếu ở lượt 1). Đều là ảnh tối hoặc mép ghế lẫn với tựa đầu xe.

### Ca khó

- **`wa05` và `wa09`, ảnh thiếu sáng.** Trung vị độ sáng của `wa05` là 2/255. Nhóm tăng tương phản cục bộ (chia cho cực đại lân cận) mới thấy vải hoa của ghế nôi. `wa05` có em bé lộ chân và giày; `wa09` có tay cầm ghế nôi. Hai ca này nhóm kém chắc chắn nhất.
- **`wa12`.** Sau khi tăng sáng, S3 là một người cúi gập (giữ person, belt `unknown`) và S5 là hộp carton.

### Pose chưa đủ scope

| Ảnh | Ghế | Visible / occluded / outside | Kết luận và bằng chứng |
|---|---|---|---|
| `wa05` | S3 | không vẽ skeleton | Em bé trong ghế nôi, không thấy đầu (mốc 1–5) nên ngoài scope. Box OMS vẫn giữ |
| `wa03` | S3 | 5 / 8 / 4 | `UNCERTAIN_SCOPE`: cúi gập, tóc che mặt nên đầu chỉ ước lượng occluded. Gối và cổ chân bị thân che, để outside |
| `wa09` | S5 | 0 / 3 / 14 | `UNCERTAIN_SCOPE`: đầu sát mép phải và tối. Giữ mũi, mắt, vai occluded. Box OMS giữ |

Các skeleton còn lại đều `IN_SCOPE` (10–16 điểm visible). Điểm ngoài khung để `outside`, gồm cổ chân `wa01` S3, `wa03` S5 và `wa08` S5. Tai bị tóc hoặc đầu che để `occluded`. Ở `wa08` trẻ che mặt bằng tay, nên mũi và mắt để `occluded` và cổ tay 11 đặt tại bàn tay.

## QC và quyết định bàn giao

- Phiếu QC: [`qc/qc_form.csv`](../../qc/qc_form.csv), 8/8 mục `yes`, có bằng chứng.
- Review log: [`qc/review_log.csv`](../../qc/review_log.csv), 25 dòng: 21 `fixed`, 3 `confirmed`, 1 `ignored`.
- Kiểm skeleton theo box: `reports/pose_box_check.csv`. Còn 1 gợi ý `P_SIDE_SWAP` ở `wa03` S3, đã ghi `ignored` vì tay bắt chéo thân.

**Quyết định: Release.** Căn cứ:

1. Bản cuối có 0 ERROR. Mọi REVIEW còn lại đều có lý do. 8 `R_PENDING` là cờ `can_review` của trẻ, đặt có chủ đích. 2 `R_SCOPE` là pose đã ghi bằng chứng. Không còn `R_DUP_SEAT`, `R_CHILD_REVIEW_FLAG`, `R_BELT_OCC` hay `R_SMALL_ITEM`.
2. Hai lượt gán độc lập không lệch về lớp, seat hay age. Lệch hình học đã chốt trên ảnh.
3. Không có trẻ nào bị gán adult hoặc bỏ sót sau review. Không có kiểu lỗi nào lặp từ 3 đơn vị trở lên trong bản cuối.

Rủi ro Coach nên đối chiếu với gold:

- `wa05` S3: em bé và ghế nôi trong ảnh rất tối.
- `wa09` S3: ghế nôi bị bỏ sót ở lượt 1.
- Mép trên của ghế trẻ dính tựa đầu xe (`wa15`, `wa17`).

Nếu cả ba sai thì có 3/41 đơn vị lỗi (7,3 %), vào ngưỡng Hold theo [rubric](../../RUBRIC.md#release-hold-và-rework).

**Công cụ AI đã dùng** (theo [RULES.md](../../RULES.md)):

- YOLO26x-seg, YOLOE-26x (open-vocab) và SAM2.1-b của Ultralytics gợi ý box. Box bản cuối là bbox của mask SAM2, prompt bằng box lượt 1.
- YOLO26x-pose gợi ý keypoint.
- Mọi box, thuộc tính và keypoint đều được kiểm bằng mắt trên ảnh, phóng to và tăng sáng khi cần. Các keypoint model đặt sai đã sửa tay (xem review log).

## Phân công và lệnh chạy lại

Phân công xem [TEAM.md](../../TEAM.md). Chạy từ gốc fork trong `.venv`; gói ca sáng giải nén ở `../class-a-student`:

```text
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"

python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml

python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare

python src/pose_box_check.py --oms exports/after/oms.xml --pose exports/after/pose.xml --out reports/pose_box_check.csv --skip d22_wa05.jpg:S3

python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

### Bonus: `src/pose_box_check.py`

Checker gốc chỉ kiểm mỗi skeleton có box person cùng ghế. Công cụ này thêm ba kiểm tra mà reviewer vốn phải làm bằng mắt:

- `P_OUT_OF_BOX`: điểm không phải outside nằm ngoài box person.
- `P_SIDE_SWAP`: cặp trái/phải bị lật, tức ID chẵn (phải ảnh) nằm bên trái ID lẻ.
- `P_NO_SKELETON`: box person trên ảnh pose không có skeleton và chưa ghi lý do.

Khi chọn box sở hữu skeleton, công cụ lấy box chứa nhiều điểm nhất, nên xử lý được ca người lớn bế trẻ. Test nằm ở [`tests/test_pose_box_check.py`](../../tests/test_pose_box_check.py), gồm 6 ca: skeleton sạch, điểm ra ngoài box, vai bị lật, điểm outside được bỏ qua, thiếu skeleton với `--skip`, và người lớn bế trẻ.

Kết quả trên bài nhóm:

- Bản before có `P_NO_SKELETON` ở `wa05` S3. Nhóm đã ghi lý do ngoài scope nên dùng `--skip`.
- Bản after có `P_SIDE_SWAP` ở `wa03` S3. Reviewer đối chiếu ảnh và giữ nguyên vì cổ tay phải ảnh bắt chéo sang trái.
- Giới hạn: `P_SIDE_SWAP` chỉ là gợi ý, vì tay chéo thân có thể hợp lệ.
