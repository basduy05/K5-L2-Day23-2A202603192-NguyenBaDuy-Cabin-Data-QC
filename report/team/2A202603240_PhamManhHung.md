# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603240
- **Họ và tên:** Phạm Mạnh Hùng
- **Tên nhóm:** K5-L2-Day23-2A202603192-NguyenBaDuy

## Phần việc và bằng chứng

- **Kiểm tra OMS Bài 2 & Bài 4 (`src/kiem_cabin.py`):** hoàn thiện `todo6_bai2_mat_na` (vẽ polygon dây an toàn bằng `PIL.ImageDraw` + `numpy` để kiểm `thieu_mat_na`, `mat_na_phu_tay` với cổ tay pose 10/11 Visible, `mat_na_trung > 30%`; tránh cờ trùng khi ngực bị che cả 2 vai hoặc khi mask nằm trong bbox person), `todo7_bai4_pose` (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` chỉ kiểm vai 6/7 và hông 12/13) và `tuychon_oms_nang_cao` (`seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`).
- **Xác nhận trực quan OMS (`ket-qua/issue_list.csv` & `ket-qua/issue/`):** mở ảnh bằng `src/xem.py oms` và xác nhận 10 cờ OMS (`I-001`–`I-006`, `I-011`–`I-014`), bao phủ nhóm cờ OMS mức `cao` Bài 1–2 (`trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `thieu_mat_na`, `mat_na_trung`, `mat_na_phu_tay`) cùng 4 ảnh không bị cờ (`oms_0001`, `oms_0002`, `oms_0004`, `oms_0005` — 0 lỗi).

## Điều rút ra

- **Cờ cần mở ảnh để phân biệt lỗi thật vs hợp lệ (`I-013` và `I-014`):** quy tắc `ghe_tre_khong_tre` gắn cờ mức thấp cho mọi `child_seat` không có `person child` cùng ghế. Khi mở ảnh thực tế: ở `oms_0036` (`I-013`) có trẻ ngồi rõ trong ghế trẻ em S3 nhưng bị bỏ sót box `person` (`loi_that` → phải gán bổ sung box `person` `age=child`, `can_review=true` và pose); ngược lại ở `oms_0037` (`I-014`) ghế trẻ em S4 hoàn toàn trống (`hop_le` → giữ nguyên).
- **Lỗi có thể bỏ lọt:** box vẽ hơi lỏng/chật nhẹ hoặc vật bỏ quên `item` bị bỏ sót hoàn toàn không thể phát hiện bằng quy tắc hình học; cần giữ bước kiểm mẫu ngẫu nhiên bằng mắt trên tập ảnh không bị cờ.
