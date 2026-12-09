# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603183
- **Họ và tên:** Hoàng Nhật Anh
- **Tên nhóm:** K5-L2-Day23-2A202603192-NguyenBaDuy

## Phần việc và bằng chứng

- **Kiểm tra Hồ sơ (`src/kiem_cabin.py`):** triển khai `todo1_hoso_phieu` (chỉ yêu cầu phiếu cho `source=real`, kiểm đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia`, `trang_thai != da_rut`, đúng `person_id`; bỏ `hoso_thieu_phieu_co_ban` trong `main()` để loại 21 cờ nhầm trên dữ liệu synthetic), `todo2_hoso_chia_tap_ma_tran` (`synth_trong_test`, `ro_ri_nguoi`, `o_thieu`), tinh chỉnh `hoso_danh_tinh_co_ban` để không cờ nhầm `"GPS tắt"`, và bổ sung `tuychon_danh_tinh_nang_cao` (tên chữ thường, tọa độ không chữ GPS, biển số xe).
- **Đối chiếu 6 nhóm cờ Hồ sơ (`ket-qua/issue_list.csv`):** xác nhận trực tiếp trên các bảng `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv` và `muc_tieu.json` cho các issue `I-023` đến `I-028` (lộ tên thật, GPS, phiếu `C021` đã rút còn 5 clip, phiếu `C045` nhân viên tick hộ, rò rỉ `P002` + synthetic ở test, và 3 ô ma trận phủ thiếu).
- **Quy tắc nhờ AI (`ket-qua/prompt_ai.md`):** xây dựng prompt đủ 4 phần đã giả danh hóa cho `todo4_dms_ear`, thiết kế bộ test 5 ca sai cố ý (ra đủ 5/5) và 5 ca đúng hợp lệ (ra 0/5 cờ), ghi rõ điểm phải chỉnh sửa từ code AI sinh ra.

## Điều rút ra

- **Cờ dễ nhầm và cách xử lý:** trong hồ sơ, bản starter bắt chữ `GPS` khiến ghi chú `"GPS tắt"` bị cờ nhầm, đồng thời bắt thiếu phiếu cho ảnh `synthetic` gây 21 cờ giả. Việc bám đúng guideline (chỉ bắt GPS khi có tọa độ số thực; synthetic không có người thật nên không cần phiếu đồng ý) giúp Precision phần Hồ sơ đạt 100%.
- **Lỗi có thể bỏ lọt:** tên thật viết tắt hoặc không theo mẫu họ Việt Nam phổ biến, hay thông tin định danh xuất hiện trong bảng phụ ngoài `file`/`ghi_chu` có thể lọt qua regex; khi bàn giao cần rà lại quy ước đặt tên giả danh ngay từ khâu thu thập.
