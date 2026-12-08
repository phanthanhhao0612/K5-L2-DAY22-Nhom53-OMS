"""Bonus tool: cross-check Pose 17 skeletons against the final OMS boxes.

The starter checker only verifies that each skeleton has a person box on the same seat.
This tool adds three checks a reviewer otherwise does by eye:

* P_OUT_OF_BOX  - a non-outside keypoint lies outside its person box (beyond a margin).
* P_SIDE_SWAP   - a left/right pair is mirrored: the even ID (image-right) sits clearly
                  left of its odd partner. Hint only; crossed limbs can be legitimate.
* P_NO_SKELETON - a person box on a pose image has no skeleton and no recorded reason.

Run from the repo root:

    python src/pose_box_check.py --oms exports/after/oms.xml --pose exports/after/pose.xml \
        --out reports/pose_box_check.csv [--skip d22_wa05.jpg:S3]

Exit code is 0 even with findings; findings are hints for the reviewer, not errors.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from oms_lab.xmlio import parse_cvat_images  # noqa: E402

PAIRS = ((2, 3), (4, 5), (6, 7), (8, 9), (10, 11), (12, 13), (14, 15), (16, 17))
FIELDS = ("rule_id", "image", "seat", "detail")


def _in_box(x: float, y: float, bbox, margin: float) -> bool:
    x1, y1, x2, y2 = bbox
    return x1 - margin <= x <= x2 + margin and y1 - margin <= y <= y2 + margin


def check_side_order(points: list[dict], tol: float = 15.0, pairs=PAIRS) -> list[str]:
    """Return pair labels where the even (image-right) ID is left of the odd one by more than tol px."""
    by_id = {pt["id"]: pt for pt in points}
    swapped = []
    for even, odd in pairs:
        a, b = by_id.get(even), by_id.get(odd)
        if not a or not b or "outside" in (a.get("state"), b.get("state")):
            continue
        if a.get("x") is None or b.get("x") is None:
            continue
        if float(a["x"]) + tol < float(b["x"]):
            swapped.append(f"{even}/{odd}")
    return swapped


def check_points_in_box(points: list[dict], bbox, margin: float = 10.0) -> list[int]:
    """Return IDs of visible/occluded points outside the person box (with a margin)."""
    bad = []
    for pt in points:
        if pt.get("state") == "outside" or pt.get("x") is None:
            continue
        if not _in_box(float(pt["x"]), float(pt["y"]), bbox, margin):
            bad.append(pt["id"])
    return bad


def run(oms_path: Path, pose_path: Path, *, margin: float = 10.0, tol: float = 15.0,
        skip: set[tuple[str, str]] | None = None) -> list[dict]:
    skip = skip or set()
    oms = {img["name"]: img for img in parse_cvat_images(oms_path)["images"]}
    poses = {img["name"]: img for img in parse_cvat_images(pose_path)["images"]}
    findings = []
    for name, pimg in sorted(poses.items()):
        boxes = [b for b in oms.get(name, {}).get("boxes", []) if b["label"] == "person"]
        by_seat: dict[str, list] = {}
        for box in boxes:
            by_seat.setdefault(box["attributes"].get("seat"), []).append(box)
        covered = set()
        for sk in pimg["poses"]:
            seat = sk["attributes"].get("seat")
            covered.add(seat)
            candidates = by_seat.get(seat, [])
            if not candidates:
                findings.append({"rule_id": "P_NO_BOX", "image": name, "seat": seat, "detail": "no person box on this seat"})
                continue
            # the box that contains most points is the owner (handles adult holding child)
            best = max(candidates, key=lambda b: -len(check_points_in_box(sk["points"], b["bbox"], margin)))
            outside_ids = check_points_in_box(sk["points"], best["bbox"], margin)
            if outside_ids:
                findings.append({"rule_id": "P_OUT_OF_BOX", "image": name, "seat": seat,
                                 "detail": "points " + ",".join(map(str, outside_ids)) + " outside the person box"})
            swaps = check_side_order(sk["points"], tol)
            if swaps:
                findings.append({"rule_id": "P_SIDE_SWAP", "image": name, "seat": seat,
                                 "detail": "even id left of odd id for pairs " + ",".join(swaps)})
        for seat in sorted(set(by_seat) - covered):
            if (name, seat) in skip:
                continue
            findings.append({"rule_id": "P_NO_SKELETON", "image": name, "seat": seat,
                             "detail": "person box without skeleton; record the scope reason in the report"})
    return findings


def write_csv(rows: list[dict], dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--oms", required=True)
    parser.add_argument("--pose", required=True)
    parser.add_argument("--out", default="reports/pose_box_check.csv")
    parser.add_argument("--margin", type=float, default=10.0)
    parser.add_argument("--tol", type=float, default=15.0)
    parser.add_argument("--skip", action="append", default=[],
                        help="image:seat pairs whose missing skeleton is already explained (out of scope)")
    args = parser.parse_args(argv)
    skip = {tuple(item.split(":", 1)) for item in args.skip}
    rows = run(Path(args.oms), Path(args.pose), margin=args.margin, tol=args.tol, skip=skip)
    write_csv(rows, Path(args.out))
    for row in rows:
        print(f"{row['rule_id']:14} {row['image']} {row['seat']}: {row['detail']}")
    print(f"{len(rows)} finding(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
