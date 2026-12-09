# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603040
- **Họ và tên:** Nguyễn Đức Cường
- **Tên nhóm:** K5-L2-Day23-2A202603192-NguyenBaDuy

## Phần việc và bằng chứng

- **Kiểm tra DMS & Bài 3 Landmark (`src/kiem_cabin.py`):** hoàn thiện `todo3_dms_su_kien_vs_frame` (đối chiếu hai chiều `events.csv` ↔ `frames.csv`, bắt `gia_tri_khong_hop_le` ngoài `GIA_TRI` và `chong_lan` hai sự kiện cùng loại; chuẩn hóa khoảng đảo `end<start` và bỏ qua sự kiện quá ngắn khi đối chiếu để tránh cờ dây chuyền), `todo5_bai3_cau_truc` (`trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` theo ảnh) và `tuychon_bai3_vi_tri` (`diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`).
- **Xác nhận cờ OMS Bài 4 & DMS (`ket-qua/issue_list.csv`):** mở ảnh và đối chiếu bảng cho 6 issue `I-007`, `I-008`, `I-009`, `I-010`, `I-015`, `I-022` (gồm 3/9 cờ OMS mức `cao` phần pose: `pose_dao_lr`, `pose_occ_out`, `thieu_pose`; `pose_thieu_scope`, `seat_theo_hong` ở `oms_0038` và `chong_lan` ở `cab_1007`).
- **Kiểm thử & soát Ô 4 (`tests/test_qc.py`, `report/team/group_report.md`):** bổ sung `PromptAIRuleTest` (10/10 unit tests PASS) và soát chéo số liệu Ô 4 với `ket-qua/report_CAB-B01.csv`.

## Điều rút ra

- **Cờ dễ nhầm và cách xử lý (`I-015` và `nhay_diem`):** ở `oms_0038` (`I-015`), người ngồi ghế S3 nhưng nghiêng đầu sang S4 khiến annotator gán nhầm `seat=S4`; kiểm tra trung điểm hông (12–13) so với `so_do_ghe.json` phát hiện chính xác lỗi này để sửa về `S3`. Với `nhay_diem` ở Bài 3, các frame bị `dao_trai_phai` hoặc `diem_ngoai_hop` dễ kéo theo cờ nhảy điểm giả ở frame biên nên cần tách riêng khi tính bước nhảy giữa hai frame liên tiếp.
- **Lỗi có thể bỏ lọt:** các đoạn nhắm mắt hoặc ngáp sai nhãn nhưng ngắn hơn ngưỡng sự kiện tối thiểu (`< 16` hoặc `< 30` frame) hoặc lệch ranh giới sự kiện dưới 3 frame khó bị cờ tự động; cần rà trực tiếp trên biểu đồ `xem.py ear` đối với các clip trọng yếu.
