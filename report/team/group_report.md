# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Bá Duy (kiểm chéo: Nguyễn Đức Cường, Hoàng Nhật Anh, Phạm Mạnh Hùng)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---:|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame | 21 | 15 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 21 | 9 |
| **Tổng cộng** | **354 dòng · 8 clip · 40 ảnh** | **71** | **50** |

*Ghi chú:* Script `src/kiem_cabin.py` đã hoàn thành đủ TODO-1…7 và 4 nhóm quy tắc nâng cao (+). Trên lô luyện `luyen/CAB-L01`, phiên bản này đạt **Recall bắt buộc 100,0% (26/26)**, **Precision bắt buộc 100,0% (40/40 điểm)** và **Recall điểm cộng 100,0% (5/5)**. Toàn bộ số liệu trên khớp tuyệt đối với `ket-qua/report_CAB-B01.csv`.

## 2. Người xem gì
- **Đã mở ảnh/video/bảng xác nhận:** **28 cờ** (cách chọn: **100% cờ OMS mức `cao`** gồm 9/9 cờ, bổ sung 6 cờ OMS mức `tb`/`thap`, 7 cờ DMS và 6 cờ đại diện Hồ sơ; chi tiết ghi trong `ket-qua/issue_list.csv` kèm 21 ảnh bằng chứng trong `ket-qua/issue/`).
- **Trong số đã mở:** **26 lỗi thật**, **2 hợp lệ** (`I-014`: ghế trẻ em trống ở ảnh `oms_0037`; `I-019`: tài xế ngẩng đầu `head=up` ở `cab_1006` làm sống mũi hơi cao hơn mắt) → **precision ước lượng = 26 / 28 = 92,9%**.
  - Đáng chú ý có ca **"cờ đúng nhưng sửa khác chỗ"** (`I-016`, `cab_1003` frame `154–171`): máy cờ `ear_vs_nhan`, mở ảnh thấy mắt vẫn mở (`eye=open` đúng) nhưng lóa kính làm điểm landmark `mattrai` (14–21) bị xẹp → giữ nguyên nhãn `eye`, sửa tọa độ điểm Bài 3.
- **Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):** đã mở kiểm trực tiếp **4 ảnh OMS không có bất kỳ cờ nào** (`oms_0001`, `oms_0002`, `oms_0004`, `oms_0005` — tổng 10 box person, 2 box item, 10 mặt nạ dây và 10 pose), thấy **0 lỗi** → ước lượng tỷ lệ lỗi lọt trên nhóm ngoài cờ ≈ **0% (CI mẫu nhỏ, cần tiếp tục kiểm mẫu khi rework xong)**.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- **Loại lỗi script không thấy được:**
  - Hộp bao (bbox) vẽ hơi lỏng/chật nhẹ hoặc dịch vài pixel nhưng vẫn đúng ghế, đúng nhãn.
  - Bỏ sót hoàn toàn một đối tượng `item` bỏ quên hoặc một `person` không ngồi trong `child_seat` (script chỉ phát hiện được trẻ thiếu box khi có `child_seat` trống đi kèm như `I-013`).
  - Sai nhãn `head` (`left/right/down`) hoặc `gaze` (`road/mirror/cluster/side`) khi không vi phạm miền `GIA_TRI` và không nằm trong sự kiện `phone`.
  - Lệch điểm landmark Bài 3 nhỏ (< 10% bề rộng mặt) vẫn nằm trong hộp mặt và chưa làm đảo EAR/MAR.
- **Quy tắc còn báo nhầm nhiều (cờ ứng viên mức thấp/trung bình):**
  - `ghe_tre_khong_tre` (`muc=thap`, 6 cờ trên `CAB-B01`): không phân biệt được giữa ghế trẻ em trống hợp lệ (`I-014`) và trẻ bị bỏ sót nhãn (`I-013`) nếu không mở ảnh.
  - `thu_tu_doc` (`muc=thap`): dễ báo nhầm khi tài xế ngẩng đầu (`head=up`) trước camera táp-lô (`I-019`).
  - `seat_theo_hong` có thể báo song song với `trung_ghe` / `ghe_tre_lech` trên cùng một đối tượng sai ghế (`oms_0003` #18, `oms_0015` #107).

## 4. Quyết định lô: Release / Hold / Rework
- **Quyết định:** **Rework (Hold — không Release lô `CAB-B01` ở trạng thái hiện tại)**.
- **Lý do (dẫn mã issue):**
  1. **Vi phạm pháp lý & quyền riêng tư (chặn Release bắt buộc):** còn 5 clip của người đã rút đồng ý `C021` (`I-025`), 4 clip phiếu do nhân viên tick hộ `C045` (`I-026`), 5 clip phiếu `C026` thiếu tick `rut_lai`, 2 clip thiếu phiếu, 1 clip sai người; lộ họ tên thật (`I-023`), tọa độ GPS (`I-024`) và biển số xe trong `manifest.csv`.
  2. **Rò rỉ tập kiểm (ảnh hưởng trực tiếp đánh giá model):** `P002` xuất hiện ở cả `train` và `test`, và 3 ảnh `synthetic` nằm trong tập `test` (`I-027`).
  3. **Thiếu độ phủ dữ liệu thật:** 3 ô ma trận phủ nhóm đeo khẩu trang chưa đạt mục tiêu 10 clip thật, đặc biệt `khau_trang|nang_gat` = 0/10 (`I-028`).
  4. **Lỗi nhãn nặng trên DMS & OMS:** có đủ lỗi mức `cao` ở cả Bài 1–4 và DMS: trùng ghế (`I-001`), trẻ ở ghế lái (`I-002`), thiếu `belt` (`I-003`), thiếu mặt nạ dây (`I-004`), mặt nạ trùng (`I-005`), mặt nạ phủ tay (`I-006`), pose đảo L/R (`I-007`), pose `occ+out` (`I-008`), thiếu pose (`I-009`), thiếu box trẻ trong ghế trẻ em (`I-013`), nhãn mắt/miệng sai (`I-017`, `I-020`), landmark lóa kính & đảo trái/phải (`I-016`, `I-018`), sự kiện lệch/chồng lấn (`I-021`, `I-022`).
- **Việc phải xong trước khi gửi khách:**
  1. **Hồ sơ (ưu tiên số 1):** Xóa ngay 5 clip + nhãn thuộc phiếu `C021` đã rút (`I-025`); tạm giữ và xin lại phiếu hợp lệ cho `C045`, `C026`, 2 clip thiếu phiếu và 1 clip sai người (`I-026`); giả danh hóa tên file, xóa GPS và biển số (`I-023`, `I-024`); tách lại `chia_tap.csv` để hết rò rỉ `P002` và chuyển `syn_0001..0003.png` về `train` (`I-027`); lên kế hoạch thu bổ sung 15 clip thật cho 3 ô ma trận thiếu (`I-028`).
  2. **OMS (Bài 1, 2, 4):** Sửa toàn bộ 14 lỗi thật đã xác nhận (`I-001`–`I-013`, `I-015`) và kiểm nốt 4 cờ `ghe_tre_khong_tre` còn lại (`oms` 10, 15, 18, 39).
  3. **DMS & Bài 3:** Sửa nhãn frame, sự kiện và tọa độ landmark theo `I-016`–`I-018`, `I-020`–`I-022` cùng các cờ DMS mức `cao` còn lại (`cab_1002` `end<start`, `cab_1004` ngoài `GIA_TRI`, `cab_1005` `su_kien_qua_ngan` & `trung_point_id`, `cab_1006` `thieu_skeleton` & `occ_va_out`, `cab_1007` `diem_ngoai_hop`).
  4. **Tái kiểm (Re-QC):** Chạy lại `python src/kiem_cabin.py lo/CAB-B01` sau rework, yêu cầu **0 cờ mức `cao`** ở Hồ sơ/DMS/OMS trước khi chuyển trạng thái sang **Release**.
