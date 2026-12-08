import importlib.util
from pathlib import Path

from oms_lab.xmlio import write_images_xml

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("pose_box_check", ROOT / "src/pose_box_check.py")
pbc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pbc)


def skeleton(seat="S3", shift=0.0, swap=False):
    pts = []
    for pid in range(1, 18):
        side = 0 if pid == 1 else (1 if pid % 2 == 0 else -1)  # even ids on image right
        if swap and pid in (6, 7):
            side = -side
        pts.append({"id": pid, "x": 200 + side * 40 + shift, "y": 100 + pid * 20, "state": "visible"})
    return {"label": "person", "points": pts, "attributes": {"seat": seat}}


def person_box(seat="S3", bbox=(120, 80, 300, 480), age="adult"):
    return {"label": "person", "bbox": list(bbox), "occluded": False,
            "attributes": {"seat": seat, "age": age, "belt": "unknown", "can_review": "false"}}


def write_pair(tmp_path, boxes, poses):
    oms, pose = tmp_path / "oms.xml", tmp_path / "pose.xml"
    write_images_xml([{"name": "a.jpg", "width": 960, "height": 640, "boxes": boxes}], oms)
    write_images_xml([{"name": "a.jpg", "width": 960, "height": 640, "boxes": [], "poses": poses}], pose)
    return oms, pose


def test_clean_skeleton_has_no_findings(tmp_path):
    oms, pose = write_pair(tmp_path, [person_box()], [skeleton()])
    assert pbc.run(oms, pose) == []


def test_point_outside_person_box_is_reported(tmp_path):
    oms, pose = write_pair(tmp_path, [person_box()], [skeleton(shift=200)])
    rules = {row["rule_id"] for row in pbc.run(oms, pose)}
    assert "P_OUT_OF_BOX" in rules


def test_mirrored_shoulders_are_reported():
    swapped = pbc.check_side_order(skeleton(swap=True)["points"])
    assert swapped == ["6/7"]


def test_outside_points_are_ignored():
    pts = skeleton(swap=True)["points"]
    for pt in pts:
        if pt["id"] == 7:
            pt["state"] = "outside"
            pt["x"] = pt["y"] = 0.0
    assert pbc.check_side_order(pts) == []
    assert pbc.check_points_in_box(pts, (120, 80, 300, 480)) == []


def test_missing_skeleton_and_skip(tmp_path):
    oms, pose = write_pair(tmp_path, [person_box(), person_box("S5", (600, 80, 900, 600))], [skeleton()])
    rows = pbc.run(oms, pose)
    assert [(r["rule_id"], r["seat"]) for r in rows] == [("P_NO_SKELETON", "S5")]
    assert pbc.run(oms, pose, skip={("a.jpg", "S5")}) == []


def test_adult_holding_child_picks_matching_box(tmp_path):
    adult = person_box("S3", (100, 60, 420, 620))
    child = person_box("S3", (170, 300, 230, 400), age="child")
    oms, pose = write_pair(tmp_path, [child, adult], [skeleton()])
    assert pbc.run(oms, pose) == []
