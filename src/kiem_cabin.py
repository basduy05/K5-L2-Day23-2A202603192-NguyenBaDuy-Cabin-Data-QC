"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt Ho_Ten và GPS kèm tọa độ số."""
    bt_ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_gps = re.compile(r"(?:GPS|gps)[^\n]*\d{1,2}\.\d{3,}")
    for r in L["manifest"]:
        for col in ("file", "ghi_chu"):
            txt = r[col]
            if bt_ten.search(txt):
                flag("hoso", r["file"], col, "danh_tinh_ten", "cao", "Ô 2", f"tên thật dạng Ho_Ten trong {col}: {txt}")
            if bt_gps.search(txt):
                flag("hoso", r["file"], col, "danh_tinh_gps", "cao", "Ô 2", f"tọa độ GPS trong {col}: {txt}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    """
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if not p:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", f"mã phiếu {cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", f"phiếu {cid} của {p['person_id']}, clip của {r['person_id']}")
        ly_do = []
        if p["trang_thai"] == "da_rut":
            ly_do.append("phiếu đã rút")
        thieu = [k for k in muc_tick if p.get(k) != "1"]
        if thieu:
            ly_do.append("thiếu tick " + ",".join(thieu))
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"phiếu {cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi = defaultdict(set)
    dem_o = Counter()
    for r in L["manifest"]:
        sp = L["chia_tap"].get(r["file"], "")
        if r["source"] != "real":
            if sp == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm ở tập test")
            continue
        if r["person_id"] and sp:
            tap_nguoi[r["person_id"]].add(sp)
        ng = L["nguoi"].get(r["person_id"])
        if ng:
            dem_o[(ng["phu_kien"], r["light"])] += 1
    for pid, sps in sorted(tap_nguoi.items()):
        if "train" in sps and "test" in sps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3", f"{pid} có clip ở cả train và test")
    mt = L["muc_tieu"]
    nguong = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lt in mt["cot"]:
            n = dem_o[(pk, lt)]
            if n < nguong:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1", f"{n} clip thật < mục tiêu {nguong}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame,
    bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    """
    anh_xa = (("eyes_closed", "eye", "closed"), ("yawn", "mouth", "yawn"), ("phone", "gaze", "phone"))
    for clip, frs in L["frames"].items():
        by_f = {int(r["frame"]): r for r in frs}
        # 1. Nhãn ngoài tập GIA_TRI
        bad_f = [int(r["frame"]) for r in frs if any(r[k] not in vals for k, vals in GIA_TRI.items())]
        for a, b in gop_frame(bad_f):
            flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS", "nhãn frame ngoài GIA_TRI")
        evs = L["events"].get(clip, [])
        # 2. Hai sự kiện cùng loại chồng lấn
        theo_loai = defaultdict(list)
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            s_lo, t_hi = (s, t) if t >= s else (t, s)
            theo_loai[e["event"]].append((s_lo, t_hi, e["row"], t >= s))
        for ten, ds in theo_loai.items():
            valid_ds = sorted((s, t, row) for s, t, row, ok in ds if ok)
            for i in range(1, len(valid_ds)):
                s1, t1, r1 = valid_ds[i - 1]
                s2, t2, r2 = valid_ds[i]
                if s2 <= t1:
                    flag("dms", clip, f"{s2}-{min(t1, t2)}", "chong_lan", "cao", "DMS",
                         f"{ten} dòng {r1} ({s1}-{t1}) chồng dòng {r2} ({s2}-{t2})")
        # 3. Sự kiện -> nhãn frame
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or (t - s + 1) < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            seg = [by_f[f] for f in range(s, t + 1) if f in by_f]
            if not seg:
                continue
            if ten == "eyes_closed":
                if any(r["eye"] == "open" for r in seg):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed chứa frame eye=open")
            elif ten == "yawn":
                ok = sum(1 for r in seg if r["mouth"] == "yawn")
                if ok < len(seg) / 2:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: yawn chỉ {ok}/{len(seg)} frame mouth=yawn")
            elif ten == "phone":
                ok = sum(1 for r in seg if r["gaze"] == "phone")
                if ok < len(seg) / 2:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: phone chỉ {ok}/{len(seg)} frame gaze=phone")
        # 4. Nhãn frame liên tục -> thiếu sự kiện
        f_nums = [int(r["frame"]) for r in frs]
        for ten, col, val in anh_xa:
            min_f = SO_FRAME_TOI_THIEU[ten]
            for i1, i2 in runs([r[col] == val for r in frs]):
                fs, fe = f_nums[i1], f_nums[i2]
                dur = fe - fs + 1
                if dur < min_f:
                    continue
                max_ov = 0
                for s, t, _, _ in theo_loai.get(ten, ()):
                    ov = max(0, min(fe, t) - max(fs, s) + 1)
                    if ov > max_ov:
                        max_ov = ov
                if max_ov < dur / 2:
                    flag("dms", clip, f"{fs}-{fe}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {dur} frame thiếu sự kiện {ten}")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP."""
    for clip, frs in L["frames"].items():
        f_nums = [int(r["frame"]) for r in frs]
        flagged = set()
        chi_tiet_mat = {}
        for mat in ("mattrai", "matphai"):
            ears = [ear_mat(diem_dung_duoc(L, clip, f), mat) for f in f_nums]
            open_vals = [v for r, v in zip(frs, ears) if r["eye"] == "open" and v is not None]
            if not open_vals:
                continue
            med = statistics.median(open_vals)
            nguong = 0.45 * med
            low = [r["eye"] == "open" and v is not None and v < nguong for r, v in zip(frs, ears)]
            for i1, i2 in runs(low):
                if i2 - i1 + 1 >= 5:
                    for idx in range(i1, i2 + 1):
                        flagged.add(f_nums[idx])
                    chi_tiet_mat[mat] = f"{mat} < 45%×{med:.3f}"
        for a, b in gop_frame(flagged, gap=1):
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 "eye=open nhưng EAR thấp (" + "; ".join(sorted(chi_tiet_mat.values())) + ")")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50)."""
    for clip, frs in L["frames"].items():
        f_trung, f_thieu, f_occ_out, f_dao = [], [], [], []
        for r in frs:
            fr = int(r["frame"])
            pts = L["diem"].get((clip, fr), [])
            if not pts:
                f_thieu.append(fr)
                continue
            seen = defaultdict(set)
            dup = False
            sks = set()
            occ_out = False
            for p in pts:
                g = p["group"]
                pid = int(p["point_id"])
                if pid in seen[g]:
                    dup = True
                seen[g].add(pid)
                sks.add(p["skeleton"])
                if p["occluded"] == "1" and p["outside"] == "1":
                    occ_out = True
            if dup:
                f_trung.append(fr)
            if any(s not in sks for s in SKELETON):
                f_thieu.append(fr)
            if occ_out:
                f_occ_out.append(fr)
            d = diem_dung_duoc(L, clip, fr)
            mt = [d[i][0] for i in SKELETON["mattrai"] if i in d]
            mp = [d[i][0] for i in SKELETON["matphai"] if i in d]
            lt = [d[i][0] for i in SKELETON["longmaytrai"] if i in d]
            lp = [d[i][0] for i in SKELETON["longmayphai"] if i in d]
            if (mt and mp and statistics.fmean(mt) >= statistics.fmean(mp)) or \
               (lt and lp and statistics.fmean(lt) >= statistics.fmean(lp)):
                f_dao.append(fr)
        for a, b in gop_frame(f_trung):
            flag("dms", clip, f"{a}-{b}", "trung_point_id", "cao", "Bài 3", "trùng point_id trong group")
        for a, b in gop_frame(f_thieu):
            flag("dms", clip, f"{a}-{b}", "thieu_skeleton", "cao", "Bài 3", "thiếu hẳn skeleton Bài 3")
        for a, b in gop_frame(f_occ_out):
            flag("dms", clip, f"{a}-{b}", "occ_va_out", "cao", "Bài 3", "điểm vừa occluded vừa outside")
        for a, b in gop_frame(f_dao):
            flag("dms", clip, f"{a}-{b}", "dao_trai_phai", "cao", "Bài 3", "đảo trái/phải theo ảnh (mat/longmay)")

def _ve_mat_na(ann, w, h):
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    for poly in ann.get("segmentation", []):
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
            dr.polygon(pts, fill=1)
    return np.asarray(im, dtype=bool)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat)."""
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in L["anh"].items():
        w, h = kich_thuoc[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        masks = [(b, _ve_mat_na(b, w, h)) for b in belts]
        diag_belts = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        diag_seats = {b.get("attributes", {}).get("seat") for b in diag_belts}
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened" or not at.get("seat"):
                continue
            if at["seat"] in diag_seats:
                continue
            # Tránh cờ trùng khi seatbelt nằm trong bbox person nhưng lệch nhãn seat
            px, py, pw, ph = p["bbox"]
            co_mask_trong_box = any(
                px <= b["bbox"][0] + b["bbox"][2] / 2.0 <= px + pw
                and py <= b["bbox"][1] + b["bbox"][3] / 2.0 <= py + ph
                for b in diag_belts
            )
            if co_mask_trong_box:
                continue
            # Nếu cả 2 vai đều bị che (không Visible), lỗi thuộc belt_khong_can_cu (ngực bị che)
            pts = L["pose"].get(p["id"], {})
            if pts and not any(pts.get(k) and pts[k]["x"] != "" and pts[k]["occluded"] == "0" and pts[k]["outside"] == "0"
                               for k in (6, 7)):
                continue
            flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                 f"ghế {at['seat']} belt=fastened nhưng thiếu mặt nạ diagonal")
        for b, m in masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pts = L["pose"].get(p["id"], {})
                for wp in (10, 11):
                    r = pts.get(wp)
                    if r and r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0":
                        ix, iy = int(round(float(r["x"]))), int(round(float(r["y"])))
                        if 0 <= ix < w and 0 <= iy < h and m[iy, ix]:
                            flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                                 f"cổ tay pose {wp} Visible của person #{p['id']} nằm trong mặt nạ dây #{b['id']}")
                            break
        for i in range(len(masks)):
            b1, m1 = masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(masks)):
                b2, m2 = masks[j]
                a2 = int(m2.sum())
                if a2 == 0:
                    continue
                inter = int((m1 & m2).sum())
                ty_le = inter / min(a1, a2)
                if ty_le > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {ty_le:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pts = L["pose"].get(a["id"])
            if not pts:
                flag("oms", img, f"ann={a['id']}", "thieu_pose", "cao", "Bài 4", "person không có skeleton pose")
                continue
            if any(r["occluded"] == "1" and r["outside"] == "1" for r in pts.values()):
                flag("oms", img, f"ann={a['id']}", "pose_occ_out", "cao", "Bài 4", "điểm pose vừa occluded vừa outside")
            vis = [pid for pid, r in pts.items() if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"]
            co_dau = any(pid in pts and pts[pid]["x"] != "" and pts[pid]["outside"] == "0" for pid in MOC_DAU)
            scopes = {r.get("scope", "").strip() for r in pts.values() if r.get("scope", "").strip()}
            if len(vis) < NGUONG_POSE_VISIBLE and co_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={a['id']}", "pose_thieu_scope", "tb", "Bài 4",
                     f"chỉ {len(vis)} điểm Visible (có mốc đầu) mà thiếu UNCERTAIN_SCOPE")
            def dung(pid):
                r = pts.get(pid)
                return r is not None and r["x"] != "" and r["outside"] == "0"
            dao = []
            if dung(6) and dung(7) and float(pts[7]["x"]) >= float(pts[6]["x"]):
                dao.append(f"vai x(7)={pts[7]['x']} >= x(6)={pts[6]['x']}")
            if dung(12) and dung(13) and float(pts[13]["x"]) >= float(pts[12]["x"]):
                dao.append(f"hông x(13)={pts[13]['x']} >= x(12)={pts[12]['x']}")
            if dao:
                flag("oms", img, f"ann={a['id']}", "pose_dao_lr", "cao", "Bài 4", "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Không cờ 'GPS tắt'."""
    bt_ten_cb = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    bt_ten_nc = re.compile(r"(?:^|[^a-zA-Z])(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)[._-][a-z]+(?:[._-][a-z]+)?(?=$|[^a-zA-Z])")
    bt_gps_cb = re.compile(r"(?:GPS|gps)[^\n]*\d{1,2}\.\d{3,}")
    bt_gps_nc = re.compile(r"\b\d{1,2}\.\d{3,}\s*[,;]\s*\d{2,3}\.\d{3,}\b")
    bt_bien_so = re.compile(r"\b\d{2}[A-Z]\d?[-.\s]\d{3}\.?\d{2}\b")
    for r in L["manifest"]:
        for col in ("file", "ghi_chu"):
            txt = r[col]
            if bt_ten_nc.search(txt) and not bt_ten_cb.search(txt):
                flag("hoso", r["file"], col, "danh_tinh_ten_nang_cao", "cao", "Ô 2 (+)", f"nghi tên thật chữ thường trong {col}: {txt}")
            if bt_gps_nc.search(txt) and not bt_gps_cb.search(txt):
                flag("hoso", r["file"], col, "danh_tinh_gps_nang_cao", "cao", "Ô 2 (+)", f"tọa độ không có chữ GPS trong {col}: {txt}")
            if bt_bien_so.search(txt):
                flag("hoso", r["file"], col, "danh_tinh_bien_so", "cao", "Ô 2 (+)", f"biển số xe trong {col}: {txt}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR cao >= 10 frame mà mouth != yawn; số sự kiện theo kich_ban.csv khác thực tế."""
    clip_to_sc = {}
    for r in L["manifest"]:
        stem = os.path.splitext(r["file"])[0]
        clip_to_sc[stem] = r["scenario"]
    for clip, frs in L["frames"].items():
        f_nums = [int(r["frame"]) for r in frs]
        high = []
        for r, f in zip(frs, f_nums):
            v = mar(diem_dung_duoc(L, clip, f))
            high.append(v is not None and v > 0.55 and r["mouth"] != "yawn")
        for i1, i2 in runs(high):
            if i2 - i1 + 1 >= 10:
                flag("dms", clip, f"{f_nums[i1]}-{f_nums[i2]}", "mar_vs_nhan", "tb", "DMS (+)",
                     f"MAR > 0.55 liên tục {i2-i1+1} frame nhưng mouth != yawn")
        sc = clip_to_sc.get(clip)
        if sc and sc in L["kich_ban"]:
            ky_vong_str = L["kich_ban"][sc]["su_kien_ky_vong"].strip()
            ky_vong = Counter()
            if ky_vong_str and ky_vong_str != "-":
                for muc in ky_vong_str.split(";"):
                    if "=" in muc:
                        k, v = muc.split("=", 1)
                        ky_vong[k.strip()] = int(v.strip())
            thuc_te = Counter(
                e["event"] for e in L["events"].get(clip, [])
                if abs(int(e["end"]) - int(e["start"])) + 1 >= SO_FRAME_TOI_THIEU.get(e["event"], 1)
            )
            if thuc_te != ky_vong:
                flag("dms", clip, "", "lech_kich_ban", "tb", "DMS (+)",
                     f"kịch bản {sc} kỳ vọng {dict(ky_vong)}, thực tế {dict(thuc_te)}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông; belt=fastened mà hai vai không Visible; person trong child_seat khác seat;
    child_seat không có trẻ."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pts = L["pose"].get(p["id"], {})
            # 1. seat theo hông (trung điểm 12-13)
            r12, r13 = pts.get(12), pts.get(13)
            if seat and r12 and r13 and r12["x"] != "" and r13["x"] != "" and r12["outside"] == "0" and r13["outside"] == "0":
                hx = (float(r12["x"]) + float(r13["x"])) / 2.0
                hy = (float(r12["y"]) + float(r13["y"])) / 2.0
                ghe_hong = None
                for g, (x1, y1, x2, y2) in vung.items():
                    if x1 <= hx <= x2 and y1 <= hy <= y2:
                        ghe_hong = g
                        break
                if ghe_hong and ghe_hong != seat:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "OMS (+)",
                         f"hông nằm ở {ghe_hong} nhưng gán seat={seat}")
            # 2. belt=fastened mà hai vai không Visible
            if at.get("belt") == "fastened" and pts:
                vai_vis = any(pts.get(k) and pts[k]["x"] != "" and pts[k]["occluded"] == "0" and pts[k]["outside"] == "0"
                              for k in (6, 7))
                if not vai_vis:
                    flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "OMS (+)",
                         "belt=fastened nhưng cả 2 vai (6,7) đều không Visible")
        # 3 & 4. child_seat
        for cs in cseats:
            cs_seat = cs.get("attributes", {}).get("seat")
            cx, cy, cw, ch = cs["bbox"]
            co_tre = False
            for p in persons:
                at = p.get("attributes", {})
                if at.get("age") == "child" and at.get("seat") == cs_seat:
                    co_tre = True
                px, py, pw, ph = p["bbox"]
                pcx, pcy = px + pw / 2.0, py + ph / 2.0
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch and cs_seat and at.get("seat") and at.get("seat") != cs_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "OMS (+)",
                         f"person #{p['id']} (seat={at.get('seat')}) nằm trong child_seat #{cs['id']} (seat={cs_seat})")
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "OMS (+)",
                     f"child_seat #{cs['id']} ở {cs_seat} không có person child cùng ghế (kiểm tra ghế trống hay thiếu trẻ)")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame; thứ tự dọc mắt < mũi < miệng."""
    for clip, frs in L["frames"].items():
        f_ngoai, f_nhay, f_doc = [], [], []
        prev_tam = {}
        prev_fr = None
        for r in frs:
            fr = int(r["frame"])
            x1, y1, x2, y2 = float(r["face_x1"]), float(r["face_y1"]), float(r["face_x2"]), float(r["face_y2"])
            fw = max(x2 - x1, 1.0)
            d = diem_dung_duoc(L, clip, fr)
            if not d:
                prev_tam = {}
                prev_fr = fr
                continue
            # 1. Điểm ngoài hộp mặt
            ngoai = any(x < x1 - 2 or x > x2 + 2 or y < y1 - 2 or y > y2 + 2 for x, y in d.values())
            if ngoai:
                f_ngoai.append(fr)
            # Kiểm tra đảo trái/phải để không kéo theo cờ nhảy điểm giả
            mt = [d[i][0] for i in SKELETON["mattrai"] if i in d]
            mp = [d[i][0] for i in SKELETON["matphai"] if i in d]
            lt = [d[i][0] for i in SKELETON["longmaytrai"] if i in d]
            lp = [d[i][0] for i in SKELETON["longmayphai"] if i in d]
            dao_lr = (mt and mp and statistics.fmean(mt) >= statistics.fmean(mp)) or \
                     (lt and lp and statistics.fmean(lt) >= statistics.fmean(lp))
            # 2. Skeleton nhảy > 10% bề rộng mặt giữa 2 frame liên tiếp (bỏ qua frame bị đảo L/R hoặc ngoài hộp)
            if ngoai or dao_lr:
                prev_tam = {}
                prev_fr = fr
            else:
                cur_tam = {}
                nhay = False
                for sk, ids in SKELETON.items():
                    ps = [d[i] for i in ids if i in d]
                    if ps:
                        cx = statistics.fmean(p[0] for p in ps)
                        cy = statistics.fmean(p[1] for p in ps)
                        cur_tam[sk] = (cx, cy)
                        if prev_fr is not None and fr - prev_fr == 1 and sk in prev_tam:
                            if math.hypot(cx - prev_tam[sk][0], cy - prev_tam[sk][1]) > 0.10 * fw:
                                nhay = True
                if nhay:
                    f_nhay.append(fr)
                prev_tam = cur_tam
                prev_fr = fr
            # 3. Thứ tự dọc mắt < mũi < miệng
            y_mat = [d[i][1] for i in SKELETON["mattrai"] + SKELETON["matphai"] if i in d]
            y_mui = [d[i][1] for i in SKELETON["songmui"] if i in d]
            y_mieng = [d[i][1] for i in SKELETON["moingoai"] + SKELETON["moitrong"] if i in d]
            if (y_mat and y_mui and statistics.fmean(y_mat) >= statistics.fmean(y_mui)) or \
               (y_mui and y_mieng and statistics.fmean(y_mui) >= statistics.fmean(y_mieng)):
                f_doc.append(fr)
        for a, b in gop_frame(f_ngoai):
            flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Bài 3 (+)", "điểm landmark nằm ngoài hộp mặt")
        for a, b in gop_frame(f_nhay):
            flag("dms", clip, f"{a}-{b}", "nhay_diem", "tb", "Bài 3 (+)", "skeleton nhảy > 10% bề rộng mặt giữa 2 frame")
        for a, b in gop_frame(f_doc):
            flag("dms", clip, f"{a}-{b}", "thu_tu_doc", "thap", "Bài 3 (+)", "thứ tự dọc mắt < mũi < miệng bị đảo (xem góc ngửa)")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
