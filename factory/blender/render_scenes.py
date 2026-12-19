"""episode.json의 장면마다 "scene3d" 설명을 읽어 Blender로 3D 그림(PNG)을 렌더링한다.

사용법 (Blender 파이썬으로 실행):
    ~/.venv-blender/bin/python factory/blender/render_scenes.py episodes/001-franklin [--only 3] [--preview]
결과: episodes/<id>/build/s01.png ... (make.py가 그대로 사용)
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
import sets  # noqa: E402


def build_scene(spec):
    kit.reset()
    kit._mats.clear()
    sets.SETS[spec["set"]](**spec.get("set_args", {}))
    for p in spec.get("props", []):
        sets.PROPS[p["type"]](p)
    for a in spec.get("actors", []):
        a = dict(a)
        kind = a.pop("kind")
        loc = tuple(a.pop("pos", (0, 0, 0)))
        rot = a.pop("rot", 0)
        import math
        kit.character(kind, loc, math.radians(rot), **a)
    c = spec["camera"]
    kit.camera(c["pos"], c["target"], c.get("lens", 40), c.get("focus"), c.get("fstop", 2.4))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--only", type=int, help="이 장면 번호만")
    ap.add_argument("--preview", action="store_true", help="작게, 빠르게")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    ep_dir = Path(a.episode_dir).resolve()
    ep = json.loads((ep_dir / "episode.json").read_text())
    out = ep_dir / "build"
    out.mkdir(exist_ok=True)
    for i, sc in enumerate(ep["scenes"], 1):
        if a.only and i != a.only:
            continue
        if "scene3d" not in sc:
            continue
        build_scene(sc["scene3d"])
        path = out / (f"preview_s{i:02}.png" if a.preview else f"s{i:02}.png")
        kit.render(path, samples=16 if a.preview else 64, res_pct=35 if a.preview else 100)
        print(f"✓ 장면 {i} → {path.name}", flush=True)


if __name__ == "__main__":
    main()
