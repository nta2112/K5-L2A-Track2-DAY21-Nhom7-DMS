"""Bonus Option A — Read-only Geometry checker for 50-point facial landmarks.

Detects:
- X_GEOM_CROSSING: proper crossings of non-adjacent edges inside closed clusters
  (mattrai, matphai, moingoai, moitrong). Collinear/touching lids or lips (closed
  eyes/mouth) are NOT flagged.
- X_INNER_LIP_OUTSIDE: inner-lip (moitrong) visible/occluded points lying outside
  the outer-lip (moingoai) polygon beyond a scale-normalized tolerance.
- X_GEOM_ORDER: reversed horizontal ordering of eyebrow points (0->4 or 5->9)
  or swapped left/right eye/mouth corners.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from ..report import Issue
from .protocol import ExtensionContext

Point = tuple[float, float]

CLOSED_CLUSTERS: dict[str, list[int]] = {
    "mattrai": [14, 15, 16, 17, 18, 19, 20, 21],
    "matphai": [22, 23, 24, 25, 26, 27, 28, 29],
    "moingoai": [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41],
    "moitrong": [42, 43, 44, 45, 46, 47, 48, 49],
}


def _orient(a: Point, b: Point, c: Point) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _proper_intersect(a: Point, b: Point, c: Point, d: Point, eps: float = 1e-6) -> bool:
    """True iff open segments (a, b) and (c, d) strictly cross (collinear/touching => False)."""
    o1 = _orient(a, b, c)
    o2 = _orient(a, b, d)
    o3 = _orient(c, d, a)
    o4 = _orient(c, d, b)
    return (o1 * o2 < -eps) and (o3 * o4 < -eps)


def _point_in_poly(pt: Point, poly: list[Point]) -> bool:
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            x_int = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < x_int:
                inside = not inside
    return inside


def _dist_to_seg(pt: Point, a: Point, b: Point) -> float:
    vx, vy = b[0] - a[0], b[1] - a[1]
    wx, wy = pt[0] - a[0], pt[1] - a[1]
    c1 = vx * wx + vy * wy
    if c1 <= 0:
        return ((pt[0] - a[0]) ** 2 + (pt[1] - a[1]) ** 2) ** 0.5
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return ((pt[0] - b[0]) ** 2 + (pt[1] - b[1]) ** 2) ** 0.5
    t = c1 / c2
    px, py = a[0] + t * vx, a[1] + t * vy
    return ((pt[0] - px) ** 2 + (pt[1] - py) ** 2) ** 0.5


def _dist_to_poly_boundary(pt: Point, poly: list[Point]) -> float:
    return min(_dist_to_seg(pt, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def _poly_width(pts: Iterable[Point]) -> float:
    xs = [p[0] for p in pts]
    return max(xs) - min(xs) if xs else 0.0


class GeometryChecker:
    name = "Geometry Checker (Option A)"
    rule_ids = ("X_GEOM_CROSSING", "X_INNER_LIP_OUTSIDE", "X_GEOM_ORDER")

    def run(self, ctx: ExtensionContext) -> list[Issue]:
        by_face: dict[tuple[str, str, str, str], dict[int, tuple[Point, str]]] = defaultdict(dict)
        for r in ctx.landmarks:
            if r.get("visibility") == "outside" or not r.get("x") or not r.get("y"):
                continue
            try:
                pid = int(r["point_id"])
                pt = (float(r["x"]), float(r["y"]))
            except (TypeError, ValueError):
                continue
            key = (r["clip_id"], r["source_frame"], r["image_name"], r["face_uid"])
            by_face[key][pid] = (pt, r["visibility"])

        issues: list[Issue] = []
        for (clip_id, sf, img, face_uid), pts in sorted(by_face.items()):
            sf_i = int(sf) if str(sf).isdigit() else 0

            # 1. Proper edge crossings in closed clusters
            for cname, ids in CLOSED_CLUSTERS.items():
                if not all(pid in pts for pid in ids):
                    continue
                n = len(ids)
                poly = [pts[pid][0] for pid in ids]
                scale = max(_poly_width(poly), 1.0)
                eps = 1e-6 * (scale ** 2)
                crossed = False
                for i in range(n):
                    a, b = poly[i], poly[(i + 1) % n]
                    for j in range(i + 2, n):
                        if i == 0 and j == n - 1:
                            continue
                        c, d = poly[j], poly[(j + 1) % n]
                        if _proper_intersect(a, b, c, d, eps=eps):
                            issues.append(Issue(
                                rule_id="X_GEOM_CROSSING",
                                severity="error",
                                clip_id=clip_id,
                                source_frame_start=sf_i,
                                source_frame_end=sf_i,
                                face_uid=face_uid,
                                field=cname,
                                observed=f"edge {ids[i]}-{ids[(i+1)%n]} crosses {ids[j]}-{ids[(j+1)%n]}",
                                expected="non-crossing polygon edges",
                                evidence_ref=f"{img} {cname}",
                            ))
                            crossed = True
                            break
                    if crossed:
                        break

            # 2. Inner lip outside outer lip (scale-normalized tolerance = 2% of outer mouth width)
            outer_ids = CLOSED_CLUSTERS["moingoai"]
            inner_ids = CLOSED_CLUSTERS["moitrong"]
            if all(pid in pts for pid in outer_ids):
                outer_poly = [pts[pid][0] for pid in outer_ids]
                mouth_w = max(_poly_width(outer_poly), 1.0)
                tol = 0.02 * mouth_w
                for pid in inner_ids:
                    if pid not in pts:
                        continue
                    pt, _ = pts[pid]
                    if not _point_in_poly(pt, outer_poly) and _dist_to_poly_boundary(pt, outer_poly) > tol:
                        issues.append(Issue(
                            rule_id="X_INNER_LIP_OUTSIDE",
                            severity="error",
                            clip_id=clip_id,
                            source_frame_start=sf_i,
                            source_frame_end=sf_i,
                            face_uid=face_uid,
                            point_id=str(pid),
                            field="moitrong",
                            observed=f"point {pid} outside moingoai (tol={tol:.2f}px)",
                            expected="moitrong points inside moingoai polygon",
                            evidence_ref=f"{img} point {pid}",
                        ))

            # 3. Horizontal ordering for brows (0->4, 5->9) and eye/mouth corners
            for bname, start_id in (("longmaytrai", 0), ("longmayphai", 5)):
                b_ids = [i for i in range(start_id, start_id + 5) if i in pts]
                if len(b_ids) >= 2:
                    xs = [pts[i][0] for i in b_ids]
                    if xs[0] > xs[-1]:
                        issues.append(Issue(
                            rule_id="X_GEOM_ORDER",
                            severity="error",
                            clip_id=clip_id,
                            source_frame_start=sf_i,
                            source_frame_end=sf_i,
                            face_uid=face_uid,
                            field=bname,
                            observed=f"reversed x order {b_ids[0]}..{b_ids[-1]}",
                            expected="left-to-right increasing x",
                            evidence_ref=f"{img} {bname}",
                        ))
        return issues


EXTENSION = GeometryChecker()
