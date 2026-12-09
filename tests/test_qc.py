"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


def _eye_points(ear_left, ear_right, outside_left="0", outside_right="0"):
    """Tao 6 diem cho moi mat voi EAR chinh xac = ear_left / ear_right (ngang = 10)."""
    pts = []
    for base, val, out in ((14, ear_left, outside_left), (22, ear_right, outside_right)):
        dy = val * 10.0 / 2.0  # dung = 2 * (2*dy) -> EAR = (4*dy)/(2*10) = 2*dy/10 = val
        coords = {
            base + 0: (0.0, 0.0),
            base + 4: (10.0, 0.0),
            base + 1: (3.0, -dy),
            base + 7: (3.0, dy),
            base + 3: (7.0, -dy),
            base + 5: (7.0, dy),
        }
        for pid, (x, y) in coords.items():
            pts.append({"point_id": str(pid), "x": "" if out == "1" else str(x),
                        "y": "" if out == "1" else str(y), "outside": out, "occluded": "0"})
    return pts


def _make_clip_lot(clip, spec):
    """spec: list of (eye_label, ear_left, ear_right[, out_l, out_r])."""
    frames = []
    diem = {}
    for i, item in enumerate(spec):
        eye_lbl, el, er = item[0], item[1], item[2]
        ol = item[3] if len(item) > 3 else "0"
        or_ = item[4] if len(item) > 4 else "0"
        frames.append({"clip": clip, "frame": str(i), "eye": eye_lbl})
        diem[(clip, i)] = _eye_points(el, er, ol, or_)
    return {"frames": {clip: frames}, "diem": diem}


class PromptAIRuleTest(unittest.TestCase):
    """Kiem thu 5 ca SAI co y (ra du 5/5) va 5 ca DUNG hop le (ra 0/5) cho todo4_dms_ear."""

    def _run_ear(self, lot):
        with patch.object(qc, "FLAGS", []):
            qc.todo4_dms_ear(lot)
            return list(qc.FLAGS)

    def test_five_deliberate_error_cases(self):
        # Sai-1: 10 frame mo (0.30) + 6 frame eye=open nhung EAR=0.05
        f1 = self._run_ear(_make_clip_lot("clip_s1", [("open", 0.30, 0.30)] * 10 + [("open", 0.05, 0.05)] * 6))
        self.assertEqual(len(f1), 1)
        self.assertEqual(f1[0]["vi_tri"], "10-15")

        # Sai-2: nguoi deo kinh nen mo 0.20 + dung 5 frame eye=open, EAR=0.06 < 0.09
        f2 = self._run_ear(_make_clip_lot("clip_s2", [("open", 0.20, 0.20)] * 10 + [("open", 0.06, 0.06)] * 5))
        self.assertEqual(len(f2), 1)
        self.assertEqual(f2[0]["vi_tri"], "10-14")

        # Sai-3: chi mattrai bi loa kinh (EAR=0.04) 8 frame, matphai van 0.30
        f3 = self._run_ear(_make_clip_lot("clip_s3", [("open", 0.30, 0.30)] * 10 + [("open", 0.04, 0.30)] * 8))
        self.assertEqual(len(f3), 1)
        self.assertEqual(f3[0]["vi_tri"], "10-17")

        # Sai-4: 2 doan tach roi trong cung clip -> ra du 2 co
        f4 = self._run_ear(_make_clip_lot(
            "clip_s4",
            [("open", 0.30, 0.30)] * 5 + [("open", 0.05, 0.05)] * 6
            + [("open", 0.30, 0.30)] * 9 + [("open", 0.05, 0.05)] * 6
        ))
        self.assertEqual([x["vi_tri"] for x in f4], ["5-10", "20-25"])

        # Sai-5: matphai tut 7 frame, mattrai tut chong o giua -> gop dung 1 co, khong trung
        f5 = self._run_ear(_make_clip_lot(
            "clip_s5",
            [("open", 0.32, 0.32)] * 10 + [("open", 0.32, 0.10)] * 2
            + [("open", 0.08, 0.10)] * 3 + [("open", 0.32, 0.10)] * 2
        ))
        self.assertEqual(len(f5), 1)
        self.assertEqual(f5[0]["vi_tri"], "10-16")

    def test_five_valid_cases_zero_flags(self):
        # Dung-1: deo kinh EAR mo on dinh 0.21
        self.assertEqual(self._run_ear(_make_clip_lot("clip_d1", [("open", 0.21, 0.21)] * 20)), [])
        # Dung-2: chop mat ngan 4 frame (< 5)
        self.assertEqual(self._run_ear(_make_clip_lot("clip_d2", [("open", 0.30, 0.30)] * 10 + [("open", 0.05, 0.05)] * 4)), [])
        # Dung-3: nham mat 15 frame nhung nhan da ghi eye=closed
        self.assertEqual(self._run_ear(_make_clip_lot("clip_d3", [("open", 0.30, 0.30)] * 10 + [("closed", 0.05, 0.05)] * 15)), [])
        # Dung-4: diem mat outside=1 (EAR=None)
        self.assertEqual(self._run_ear(_make_clip_lot("clip_d4", [("open", 0.30, 0.30)] * 10 + [("open", 0.0, 0.0, "1", "1")] * 10)), [])
        # Dung-5: eye=half hoac EAR=0.15 >= 0.45*0.30=0.135
        self.assertEqual(self._run_ear(_make_clip_lot(
            "clip_d5",
            [("open", 0.30, 0.30)] * 10 + [("half", 0.10, 0.10)] * 8 + [("open", 0.15, 0.15)] * 8
        )), [])


if __name__ == "__main__":
    unittest.main()
