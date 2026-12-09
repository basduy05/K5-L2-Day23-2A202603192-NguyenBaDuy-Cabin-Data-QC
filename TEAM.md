# Nhóm Day 23 · Cabin Data QC

- **Tên nhóm:** K5-L2-Day23-2A202603192-NguyenBaDuy
- **Level/lớp:** K5 · L2
- **URL fork public:** https://github.com/basduy05/K5-L2-Day23-2A202603192-NguyenBaDuy-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603192 | Nguyễn Bá Duy | Setup & tích hợp `src/kiem_cabin.py`; TODO-4 (EAR) + `tuychon_dms_mar_kich_ban`; kiểm 6 cờ DMS; tổng hợp Ô 4 (`report/team/group_report.md`); chốt `report_CAB-B01.csv` | Nguyễn Đức Cường |
| 2A202603183 | Hoàng Nhật Anh | TODO-1 (kiểm phiếu) + TODO-2 (chia tập & ma trận) + `tuychon_danh_tinh_nang_cao`; kiểm 6 cờ Hồ sơ; quy tắc AI (`ket-qua/prompt_ai.md`) | Nguyễn Bá Duy |
| 2A202603240 | Phạm Mạnh Hùng | TODO-6 (Bài 2 mặt nạ dây) + TODO-7 (Bài 4 pose 17 điểm) + `tuychon_oms_nang_cao`; kiểm cờ OMS mức `cao` & ảnh cắt `ket-qua/issue/` | Hoàng Nhật Anh |
| 2A202603040 | Nguyễn Đức Cường | TODO-3 (DMS sự kiện ↔ frame) + TODO-5 (Bài 3 cấu trúc 50 điểm) + `tuychon_bai3_vi_tri`; kiểm cờ OMS pose & DMS chồng lấn; soát Ô 4 & `tests/test_qc.py` | Phạm Mạnh Hùng |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Nguyễn Bá Duy | `src/kiem_cabin.py` (CAB-L01: Recall 100%, Precision 100%, 40/40đ; điểm cộng 5/5) & `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Phạm Mạnh Hùng, Nguyễn Đức Cường, Hoàng Nhật Anh | `ket-qua/issue_list.csv` (28 cờ xác nhận, đủ 9/9 OMS mức `cao`) & 21 ảnh bằng chứng tại `ket-qua/issue/` |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Bá Duy, Nguyễn Đức Cường | `report/team/group_report.md` (số liệu khớp 100% report, quyết định Rework kèm mã issue) |
| Soát fork và hồ sơ nộp | Nguyễn Bá Duy, Hoàng Nhật Anh | `ket-qua/prompt_ai.md`, `tests/test_qc.py` PASS, `PLAN.md`, `git status` sạch dữ liệu gốc |
