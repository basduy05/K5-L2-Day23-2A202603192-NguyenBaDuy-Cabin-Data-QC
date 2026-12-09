# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603192
- **Họ và tên:** Nguyễn Bá Duy
- **Tên nhóm:** K5-L2-Day23-2A202603192-NguyenBaDuy

## Phần việc và bằng chứng

- **Setup fork, tích hợp script và chấm tối ưu (`src/kiem_cabin.py`):** hoàn thiện `todo4_dms_ear` (tính trung vị EAR mở theo từng clip và từng mắt, gộp khoảng vi phạm giữa hai mắt để tránh cờ trùng) và quy tắc điểm cộng `tuychon_dms_mar_kich_ban` (`mar_vs_nhan`, `lech_kich_ban`). Ghép toàn bộ TODO-1…7 và 4 nhóm điểm cộng, chạy đối chiếu bằng `src/cham_report.py` trên `luyen/CAB-L01` đạt **Recall bắt buộc 100,0% (26/26), Precision bắt buộc 100,0% (40/40 điểm)** và **Recall điểm cộng 100,0% (5/5)**.
- **Chạy chốt lô chấm và kiểm cờ DMS:** chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` (71 cờ, 50 cờ mức cao). Mở frame và biểu đồ EAR/MAR bằng `src/xem.py` xác nhận 6 cờ DMS (`I-016`, `I-017`, `I-018`, `I-019`, `I-020`, `I-021`) kèm 6 ảnh bằng chứng trong `ket-qua/issue/`.
- **Tổng hợp Ô 4 và chốt hồ sơ nộp:** điền đầy đủ `report/team/group_report.md` khớp 100% số liệu `report_CAB-B01.csv`, dẫn mã issue cho quyết định **Rework (Hold)**, và kiểm chéo `ket-qua/prompt_ai.md` cùng `ket-qua/issue_list.csv`.

## Điều rút ra

- **Cờ cần kiểm tay điển hình (`I-016` — `cab_1003` frame 154–171):** script gắn cờ `ear_vs_nhan` vì `eye=open` nhưng EAR `mattrai` tụt xuống dưới 45% trung vị mở. Khi mở ảnh `ket-qua/issue/xem_cab_1003_f160.png`, mắt tài xế thực tế vẫn mở bình thường (`eye=open` đúng), còn nguyên nhân là lóa kính làm 8 điểm Bài 3 (`mattrai` 14–21) bị xẹp thành đường thẳng. Cách xử lý đúng là **giữ nguyên nhãn `eye=open` và sửa tọa độ điểm Bài 3**, tránh sửa hàng loạt nhãn `eye` theo cờ máy.
- **Lỗi có thể bỏ lọt:** sai lệch tọa độ landmark nhỏ hơn 10% bề rộng mặt hoặc sai nhãn `head`/`gaze` không vi phạm `GIA_TRI` sẽ không bị script bắt; cần kết hợp kiểm mẫu ngẫu nhiên ngoài cờ khi tái kiểm sau rework.
