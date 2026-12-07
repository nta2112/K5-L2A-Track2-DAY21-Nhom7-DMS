"""Tests for Bonus Option A (GeometryChecker): valid + invalid cases & precision/recall."""
from __future__ import annotations

from pathlib import Path

from dms_lab.config import load_config
from dms_lab.student_extensions.geometry_checker import EXTENSION
from dms_lab.student_extensions.protocol import ExtensionContext


def _make_face(scale: float = 1.0, closed_eye: bool = False, closed_mouth: bool = False) -> dict[int, tuple[float, float]]:
    pts: dict[int, tuple[float, float]] = {}
    # Brows 0..4, 5..9
    for i in range(5):
        pts[i] = ((100 + i * 10) * scale, 100 * scale)
        pts[5 + i] = ((200 + i * 10) * scale, 100 * scale)
    # Nose 10..13
    for i in range(4):
        pts[10 + i] = (170 * scale, (120 + i * 12) * scale)
    # Left eye 14..21
    pts[14] = (105 * scale, 130 * scale)
    pts[15] = (115 * scale, (130 if closed_eye else 124) * scale)
    pts[16] = (125 * scale, (130 if closed_eye else 123) * scale)
    pts[17] = (135 * scale, (130 if closed_eye else 124) * scale)
    pts[18] = (145 * scale, 130 * scale)
    pts[19] = (135 * scale, (130 if closed_eye else 136) * scale)
    pts[20] = (125 * scale, (130 if closed_eye else 137) * scale)
    pts[21] = (115 * scale, (130 if closed_eye else 136) * scale)
    # Right eye 22..29
    pts[22] = (195 * scale, 130 * scale)
    pts[23] = (205 * scale, (130 if closed_eye else 124) * scale)
    pts[24] = (215 * scale, (130 if closed_eye else 123) * scale)
    pts[25] = (225 * scale, (130 if closed_eye else 124) * scale)
    pts[26] = (235 * scale, 130 * scale)
    pts[27] = (225 * scale, (130 if closed_eye else 136) * scale)
    pts[28] = (215 * scale, (130 if closed_eye else 137) * scale)
    pts[29] = (205 * scale, (130 if closed_eye else 136) * scale)
    # Outer mouth 30..41
    pts[30] = (140 * scale, 200 * scale)
    for k, x in enumerate([150, 160, 170, 180, 190], start=31):
        pts[k] = (x * scale, (200 if closed_mouth else 190) * scale)
    pts[36] = (200 * scale, 200 * scale)
    for k, x in enumerate([190, 180, 170, 160, 150], start=37):
        pts[k] = (x * scale, (200 if closed_mouth else 210) * scale)
    # Inner mouth 42..49
    pts[42] = (145 * scale, 200 * scale)
    for k, x in enumerate([158, 170, 182], start=43):
        pts[k] = (x * scale, (200 if closed_mouth else 195) * scale)
    pts[46] = (195 * scale, 200 * scale)
    for k, x in enumerate([182, 170, 158], start=47):
        pts[k] = (x * scale, (200 if closed_mouth else 205) * scale)
    return pts


def _to_ctx(pts: dict[int, tuple[float, float]]) -> ExtensionContext:
    cfg = load_config()
    rows = [
        {
            "clip_id": "g01-c1",
            "source_frame": "24",
            "image_name": "test.png",
            "face_uid": "g01-c1-drv",
            "point_id": str(pid),
            "x": str(x),
            "y": str(y),
            "visibility": "visible",
        }
        for pid, (x, y) in pts.items()
    ]
    return ExtensionContext(Path("."), cfg, [], rows, [], [])


def test_valid_cases_no_false_positives():
    for scale in (0.5, 1.0, 2.0):
        for closed_eye in (False, True):
            for closed_mouth in (False, True):
                issues = EXTENSION.run(_to_ctx(_make_face(scale=scale, closed_eye=closed_eye, closed_mouth=closed_mouth)))
                assert issues == [], f"Unexpected FP for scale={scale}, closed_eye={closed_eye}, closed_mouth={closed_mouth}: {issues}"


def test_invalid_crossing_swapped_ids():
    pts = _make_face()
    pts[15], pts[21] = pts[21], pts[15]  # swap upper and lower lid -> crossing
    issues = EXTENSION.run(_to_ctx(pts))
    assert any(i.rule_id == "X_GEOM_CROSSING" and i.field == "mattrai" for i in issues)


def test_invalid_inner_lip_outside_outer_lip():
    pts = _make_face()
    pts[44] = (170.0, 180.0)  # above outer upper lip (y=190)
    issues = EXTENSION.run(_to_ctx(pts))
    assert any(i.rule_id == "X_INNER_LIP_OUTSIDE" and str(i.point_id) == "44" for i in issues)


def test_invalid_reversed_brow_order():
    pts = _make_face()
    pts[0], pts[4] = pts[4], pts[0]
    issues = EXTENSION.run(_to_ctx(pts))
    assert any(i.rule_id == "X_GEOM_ORDER" and i.field == "longmaytrai" for i in issues)
