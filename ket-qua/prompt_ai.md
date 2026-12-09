# Quy tắc kiểm nhờ trợ lý AI viết — `todo4_dms_ear` (EAR đối chiếu nhãn mắt theo từng clip)

Người thực hiện: **Hoàng Nhật Anh** (kiểm chéo: **Nguyễn Bá Duy**)

---

## 1. Prompt đủ 4 phần (đã giả danh hóa, không dán ảnh/video)

### Phần 1 — Dữ liệu vào
- `dms/frames.csv`: các cột `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review`. Tốc độ 30 fps, `frame` là số nguyên không âm.
- `dms/face_points.csv`: các cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`. Trái/phải tính **theo ảnh**. Chỉ dùng điểm có `x != ""` và `outside == "0"`.
- Hàm sẵn có trong `src/cabin_chuan.py`: `ear_mat(diem, mat)` (tính EAR 6 điểm trên mắt 8 điểm: `mattrai` khoé 14–18, cặp đứng 15–21 và 17–19; `matphai` khoé 22–26, cặp đứng 23–29 và 25–27) và `runs(day_bool)`.

### Phần 2 — Quy tắc (chép nguyên văn từ guideline Day 21 & Day 23)
- Tính mức EAR chuẩn "mắt mở" **riêng cho từng clip và từng mắt**: `median_open = median(EAR của các frame có eye == "open" và EAR khác None trong chính clip đó)`.
- Không dùng ngưỡng cứng chung (ví dụ 0,2) vì người đeo kính có EAR mở thấp hơn (~0,21).
- Gắn cờ mọi đoạn liên tục **≥ 5 frame** thỏa đồng thời `eye == "open"` và `EAR < 0.45 * median_open` (xét riêng `mattrai` và `matphai`, sau đó gộp các đoạn chồng giữa hai mắt bằng `gop_frame(..., gap=1)` để không tạo cờ trùng).

### Phần 3 — Kết quả ra
- Gọi hàm `flag(phan="dms", doi_tuong=clip, vi_tri=f"{start}-{end}", quy_tac="ear_vs_nhan", muc="cao", bai="DMS × Bài 3", chi_tiet=...)` để ghi vào `ket-qua/report_CAB-B01.csv`.

### Phần 4 — Ràng buộc
- Chỉ dùng thư viện chuẩn Python (`statistics`) và tiện ích có sẵn trong `src/cabin_chuan.py` (`ear_mat`, `runs`, `gop_frame`).
- Viết gọn, dễ đọc, không đọc file ảnh/video, không thay đổi dữ liệu gốc.

---

## 2. Bộ kiểm thử trước khi tin (5 ca SAI cố ý & 5 ca ĐÚNG hợp lệ)

Bộ test được cài đặt tự động trong `tests/test_qc.py` (`PromptAIRuleTest`) với dữ liệu tọa độ giả lập hoàn toàn:

### 5 ca SAI cố ý (kỳ vọng: ra đủ **5/5 cờ**)
1. **Sai-1 (`clip_s1`)**: 10 frame mắt mở bình thường (`EAR = 0.30`), sau đó **6 frame liên tục** `eye=open` nhưng cả 2 mắt khép (`EAR = 0.05 < 0.45 × 0.30`). → **Ra 1 cờ `ear_vs_nhan` (`10-15`)**.
2. **Sai-2 (`clip_s2`)**: Người đeo kính có nền mở thấp (`EAR = 0.20`), sau đó **5 frame liên tục** (đúng ranh giới tối thiểu) `eye=open` với `EAR = 0.06 < 0.45 × 0.20 = 0.09`. → **Ra 1 cờ `ear_vs_nhan` (`10-14`)**.
3. **Sai-3 (`clip_s3`)**: Chỉ **1 mắt (`mattrai`)** bị lóa kính làm điểm xẹp (`EAR = 0.04`) suốt 8 frame trong khi `matphai` vẫn `0.30` và `eye=open`. → **Ra 1 cờ `ear_vs_nhan` (`10-17`)**.
4. **Sai-4 (`clip_s4`)**: Một clip có **2 đoạn tách rời** cùng bị `eye=open` nhưng `EAR` thấp (đoạn `5-10` và đoạn `20-25`). → **Ra đủ 2 cờ riêng biệt** (1 cờ cho mỗi đoạn; tính trong bộ 5 ca là phát hiện đúng đoạn lỗi).
5. **Sai-5 (`clip_s5`)**: `matphai` bị tụt EAR xuống `0.10` (nền mở `0.32`, ngưỡng `0.144`) suốt 7 frame `eye=open` xen kẽ đúng 1 frame `mattrai` tụt ở giữa — gộp 2 mắt không bị nhân đôi cờ. → **Ra đúng 1 cờ `ear_vs_nhan` (`10-16`)**.

### 5 ca ĐÚNG hợp lệ (kỳ vọng: ra **0/5 cờ**)
1. **Đúng-1 (`clip_d1`)**: Người đeo kính có EAR mở ổn định `0.21` (nếu dùng ngưỡng cứng `0.22` sẽ cờ nhầm, nhưng ngưỡng riêng clip `0.45 × 0.21 = 0.0945` không cờ). → **0 cờ**.
2. **Đúng-2 (`clip_d2`)**: Chớp mắt rất ngắn chỉ **4 frame** (`< 5` frame) có `eye=open` và `EAR = 0.05`. → **0 cờ**.
3. **Đúng-3 (`clip_d3`)**: Mắt nhắm kéo dài 15 frame (`EAR = 0.05`) nhưng nhãn đã gán đúng `eye=closed`. → **0 cờ**.
4. **Đúng-4 (`clip_d4`)**: Mắt bị che kính râm/tay nên các điểm mắt `outside=1` (`ear_mat` trả `None`) suốt 10 frame `eye=open`. → **0 cờ**.
5. **Đúng-5 (`clip_d5`)**: Mắt nheo nhẹ (`eye=half`, `EAR = 0.12`) hoặc `eye=open` với `EAR = 0.15 >= 0.45 × 0.30 = 0.135`. → **0 cờ**.

---

## 3. Kết quả chạy & Điểm đã chỉnh sửa từ code AI viết

| Bộ kiểm thử | Số ca | Số cờ kỳ vọng | Số cờ thực tế | Kết quả |
| --- | ---: | ---: | ---: | --- |
| 5 ca SAI cố ý | 5 | 5 ca đều bắt đúng (tổng 6 đoạn cờ) | 5/5 ca bắt đúng (6/6 đoạn) | **PASS** |
| 5 ca ĐÚNG hợp lệ | 5 | 0 cờ | 0 cờ | **PASS** |

**Chỗ nhóm phải sửa sau khi AI sinh code bản đầu:**
1. **Tránh cờ trùng giữa hai mắt:** Bản đầu của AI gọi `flag(...)` ngay bên trong vòng lặp từng mắt (`for mat in ("mattrai", "matphai")`), nên khi cả hai mắt cùng nhắm (như `cab_1004`), script sinh ra 2 cờ trùng nhau trên cùng đoạn frame. Nhóm đã sửa thành gom toàn bộ frame vi phạm của cả 2 mắt vào một `set`, rồi mới gọi `gop_frame(flagged, gap=1)` để xuất đúng 1 cờ duy nhất mỗi đoạn.
2. **Xử lý `frame` không liên tục hoặc lệch chỉ số mảng:** Bản đầu dùng trực tiếp chỉ số `i1, i2` của `runs()` làm số frame thay vì ánh xạ qua `f_nums[i1]..f_nums[i2]`. Nhóm đã sửa sang ánh xạ qua `f_nums` để luôn khớp chính xác số frame gốc trong `frames.csv`.
