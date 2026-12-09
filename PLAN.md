# Kế hoạch thực hiện Day 23 · Cabin Data QC (Nhóm 4 người)

Danh sách thành viên:
- **Nguyễn Bá Duy**
- **Hoàng Nhật Anh**
- **Phạm Mạnh Hùng**
- **Nguyễn Đức Cường**

Tài liệu tham chiếu: [README.md](README.md) · [CHECKPOINTS.md](CHECKPOINTS.md) · [RUBRIC.md](RUBRIC.md) · [SUBMISSION.md](SUBMISSION.md) · [docs/ma-quy-tac.md](docs/ma-quy-tac.md)

---

## 1. Phân công tổng thể

| Thành viên | Vai trò chính | Code bắt buộc (`src/kiem_cabin.py`) | Điểm cộng (+10đ) | Kiểm cờ & Hồ sơ nhóm | Người kiểm chéo |
| --- | --- | --- | --- | --- | --- |
| **Nguyễn Bá Duy** | Nhóm trưởng, tích hợp & chốt nộp | **TODO-4** (EAR theo clip) + tích hợp `main()`, tối ưu P/R trên lô luyện | `tuychon_dms_mar_kich_ban` (MAR + lệch kịch bản) | Xác nhận 5–6 cờ **DMS**; tổng hợp & chốt **Ô 4** (`report/team/group_report.md`); chạy lại `report_CAB-B01.csv` & soát fork | Nguyễn Đức Cường |
| **Hoàng Nhật Anh** | Phụ trách Hồ sơ & Quy tắc AI | **TODO-1** (kiểm phiếu, bỏ `hoso_thieu_phieu_co_ban`) + **TODO-2** (chia tập & ma trận phủ) | `tuychon_danh_tinh_nang_cao` (tên thường, tọa độ, biển số) | Xác nhận 5–6 cờ **Hồ sơ**; hoàn thiện **Quy tắc nhờ AI** (`ket-qua/prompt_ai.md` — 10đ: prompt 4 phần, 5 ca sai, 5 ca đúng) | Nguyễn Bá Duy |
| **Phạm Mạnh Hùng** | Phụ trách OMS (Bài 2 & Bài 4) | **TODO-6** (mặt nạ dây an toàn, PIL/numpy) + **TODO-7** (pose 17 điểm) | `tuychon_oms_nang_cao` (seat theo hông, dây thiếu căn cứ, ghế trẻ em) | Xác nhận cờ **OMS mức `cao`** (chia đôi với Cường nếu nhiều), cắt ảnh lưu `ket-qua/issue/` | Hoàng Nhật Anh |
| **Nguyễn Đức Cường** | Phụ trách DMS & Bài 3 Landmark | **TODO-3** (sự kiện ↔ frame, ngoài `GIA_TRI`, chồng lấn) + **TODO-5** (Bài 3 cấu trúc 50 điểm) | `tuychon_bai3_vi_tri` (điểm ngoài hộp, nhảy điểm, thứ tự dọc) | Xác nhận phần còn lại của cờ **OMS mức `cao`** + cờ Bài 3; review chéo **Ô 4** và đối chiếu bảng mã QC | Phạm Mạnh Hùng |

### 4 đầu việc cốt lõi trong `TEAM.md`
- **Setup và tích hợp script:** Nguyễn Bá Duy
- **Đối chiếu cờ DMS, OMS và hồ sơ:** Phạm Mạnh Hùng (chủ trì OMS), Nguyễn Đức Cường (DMS/Bài 3), Hoàng Nhật Anh (Hồ sơ)
- **Tổng hợp Ô 4 và quyết định lô:** Nguyễn Bá Duy (viết chính), Nguyễn Đức Cường (soát số liệu)
- **Soát fork và hồ sơ nộp:** Nguyễn Bá Duy, Hoàng Nhật Anh

---

## 2. Kế hoạch 60 phút trên lớp

| Mốc thời gian | Nguyễn Bá Duy | Nguyễn Đức Cường | Hoàng Nhật Anh | Phạm Mạnh Hùng |
| --- | --- | --- | --- | --- |
| **0–10 phút** | Clone/setup `.venv`, cài `requirements.txt`, chạy bản gốc trên `luyen/CAB-L01` và 3 lệnh `xem.py` | Setup môi trường, đọc `src/cabin_chuan.py` & `docs/ma-quy-tac.md` | Setup môi trường, đọc dữ liệu `hoso/` & mẫu `mau/issue_list.csv` | Setup môi trường, đọc `oms/so_do_ghe.json` & quy ước Bài 2, 4 |
| **10–40 phút** | Code **TODO-4** (EAR theo từng clip) trên lô luyện | Code **TODO-3** (sự kiện ↔ frame) trên lô luyện | Khởi động **TODO-1** (kiểm phiếu) & tạo khung `ket-qua/issue_list.csv` | Khởi động **TODO-7** (pose 17 điểm) |
| **40–55 phút** | Ghép TODO-3 + TODO-4, chạy `cham_report.py` ghi P/R; chạy trên `lo/CAB-B01`, mở 2–3 cờ DMS | Mở 2–3 cờ DMS còn lại bằng `src/xem.py`, điền đủ 5 dòng đầu của `issue_list.csv` | Rà định dạng 4 trường của 5 dòng `issue_list.csv`, chuẩn bị bảng `TEAM.md` | Hỗ trợ xem nhanh ảnh/frame và ghi bằng chứng tọa độ |
| **55–60 phút** | Đại diện nhóm báo cáo P/R lô luyện & 1 ca *"cờ đúng nhưng sửa khác chỗ"* | Bổ sung giải thích kỹ thuật (sửa nhãn vs sửa điểm vs giữ nguyên) | Cập nhật phân công chính thức vào `TEAM.md` | Thống nhất mốc ghép code ngoài giờ |

---

## 3. Lộ trình Lab Assignment (ngoài giờ)

### Giai đoạn 1 — Hoàn thiện script & chấm lô luyện
- **Mục tiêu:** Recall bắt buộc ≥ 85% (25/25đ), Precision bắt buộc ≥ 75% (15/15đ) trên `CAB-B01` (lô luyện tối thiểu ≥ 80% / ≥ 70%).
- **Quy ước nhánh Git (tránh conflict trên `src/kiem_cabin.py`):**
  - `feat/hoso-todo1-2` (**Hoàng Nhật Anh**): hoàn thiện TODO-1, TODO-2, bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()`, làm thêm `tuychon_danh_tinh_nang_cao`.
  - `feat/dms-todo3-5` (**Nguyễn Đức Cường**): bổ sung `gia_tri_khong_hop_le` và `chong_lan` cho TODO-3, hoàn thiện TODO-5 và `tuychon_bai3_vi_tri`.
  - `feat/dms-todo4` (**Nguyễn Bá Duy**): tinh chỉnh TODO-4, hoàn thiện `tuychon_dms_mar_kich_ban`.
  - `feat/oms-todo6-7` (**Phạm Mạnh Hùng**): hoàn thiện TODO-6, TODO-7 và `tuychon_oms_nang_cao`.
- **Tích hợp & kiểm thử (Duy):**
  ```sh
  python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv
  python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv
  ```
  Đối chiếu toàn bộ mã quy tắc với `docs/ma-quy-tac.md` và loại bỏ cờ trùng.

### Giai đoạn 2 — Chạy lô chấm `CAB-B01` & Xác nhận cờ (`ket-qua/issue_list.csv` — 25đ)
- Duy chạy lệnh chốt report trên commit đã ghép đủ TODO-1…7:
  ```sh
  python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
  ```
- Xác nhận **tối thiểu 20 cờ**, bắt buộc gồm **100% cờ OMS mức `cao`** + mẫu DMS và Hồ sơ:
  - **Phạm Mạnh Hùng & Nguyễn Đức Cường:** xác nhận toàn bộ cờ OMS mức `cao` (dùng `src/xem.py oms`, lưu ảnh cắt vào `ket-qua/issue/` hoặc ghi tọa độ).
  - **Nguyễn Bá Duy:** xác nhận 5–6 cờ DMS (dùng `src/xem.py dms` / `ear`).
  - **Hoàng Nhật Anh:** xác nhận 5–6 cờ Hồ sơ (ghi tên bảng, khóa dòng, cột kiểm).
- Mỗi dòng trong `ket-qua/issue_list.csv` phải ghi rõ vị trí, bằng chứng, điều khoản guideline, người xử lý, việc cần làm và phân biệt rõ **lỗi thật** vs **hợp lệ (cờ nhầm)**.

### Giai đoạn 3 — Quy tắc nhờ AI (`ket-qua/prompt_ai.md` — 10đ) & Ô 4 (`report/team/group_report.md` — 20đ)
- **Hoàng Nhật Anh:** hoàn thiện `ket-qua/prompt_ai.md` theo mẫu trong `mau/` (prompt đủ 4 phần, chỉ cung cấp schema/code giả danh hóa, thử trên **5 ca sai + 5 ca đúng** và ghi kết quả).
- **Nguyễn Bá Duy** (chủ trì) & **Nguyễn Đức Cường** (soát): điền Ô 4 trong `report/team/group_report.md` — đảm bảo số liệu khớp tuyệt đối `ket-qua/report_CAB-B01.csv`, mô tả cách chọn mẫu kiểm tay, nêu phần có thể bỏ lọt và chốt quyết định lô (**Release / Hold / Rework**) kèm mã issue.

### Giai đoạn 4 — Phần cá nhân & Soát nộp (5đ + điều kiện tính điểm)
- **Cả 4 thành viên** tự hoàn thành:
  - [ ] Báo cáo cá nhân: `report/team/<MSSV>_<HoTen>.md` (commit & push lên fork).
  - [ ] Ô 5 tự chấm: sao chép `mau/tu_cham.csv` thành `local/tu_cham_<MSSV>.csv`, điền đủ bằng chứng & việc cụ thể trước Day 24 → **nộp riêng lên LMS** (không push lên Git).
  - [ ] Tự nộp **URL fork public** trên LMS bằng tài khoản cá nhân.
- **Checklist chốt cuối (Nguyễn Bá Duy & Hoàng Nhật Anh):**
  - [ ] Điền đủ `TEAM.md` (tên nhóm, lớp, URL fork public, MSSV 4 thành viên).
  - [ ] Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` trên commit cuối cùng.
  - [ ] Chạy `git status --short` xác nhận không sửa dữ liệu gốc trong `lo/` hoặc `luyen/`, không commit file tạm (`r_luyen.csv`, PNG tạm) hay thư mục `local/`.
  - [ ] Kiểm tra fork ở chế độ **public** và có đủ 7 hạng mục theo `SUBMISSION.md`.
