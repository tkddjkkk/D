"""종이인형(컷아웃) 애니메이션용 캐릭터 스프라이트를 투명 배경 PNG로 렌더링한다.

episode.json의 "sprites": {"이름": {kind, pose, rot, expression, blush, head_turn, bangs_lift, ...}}
각 스프라이트마다 이름.png(눈 뜸)와 이름_blink.png(눈 감음)를 만든다.
조명은 "light" 값으로 고른다: night(따뜻한 정면 + 분홍/하늘색 네온 테두리) / day

사용법: ~/.venv-blender/bin/python factory/blender/render_sprites.py episodes/003-... [--only 이름] [--force]
결과: episodes/<id>/build/sprites/
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402

import kit  # noqa: E402

SIZE = 900  # 스프라이트 한 변(px)
ORTHO = 2.3  # 화면에 담기는 높이(m): 캐릭터 키는 약 1.75m


def setup(light):
    sc = kit.reset()
    kit._mats.clear()
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.cycles.samples = 32
    if light == "night":
        kit.world((0.18, 0.18, 0.3), 0.6)
        kit.area((-1.6, -3.4, 2.6), (0, 0, 1.0), 300, 2.5, (1.0, 0.86, 0.72))   # 정면 따뜻한 키
        kit.area((-2.0, 1.8, 2.0), (0, 0, 1.1), 220, 1.0, (1.0, 0.3, 0.6))      # 왼쪽 뒤 분홍 네온
        kit.area((2.0, 1.8, 2.0), (0, 0, 1.1), 200, 1.0, (0.3, 0.85, 1.0))     # 오른쪽 뒤 하늘색 네온
    else:
        kit.world((0.75, 0.72, 0.68), 0.7)
        kit.area((-1.6, -3.4, 2.6), (0, 0, 1.0), 380, 2.5, (1.0, 0.9, 0.8))
        kit.area((1.8, 1.8, 2.4), (0, 0, 1.1), 150, 1.5, (1.0, 1.0, 1.0))
    bpy.ops.object.camera_add(location=(0, -6, 0.95))
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ORTHO
    kit.look_at(cam, (0, 0, 0.95))
    sc.camera = cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    ep_dir = Path(a.episode_dir).resolve()
    ep = json.loads((ep_dir / "episode.json").read_text())
    out = ep_dir / "build" / "sprites"
    out.mkdir(parents=True, exist_ok=True)
    light = ep.get("sprite_light", "night")
    for name, spec in ep.get("sprites", {}).items():
        if a.only and name != a.only:
            continue
        for closed in (False, True):
            path = out / (f"{name}_blink.png" if closed else f"{name}.png")
            if path.exists() and not a.force:
                continue
            setup(light)
            s = dict(spec)
            kind = s.pop("kind")
            rot = s.pop("rot", 0)
            kit.character(kind, (0, 0, 0), math.radians(rot), eyes_closed=closed, **s)
            kit.render(path)
            print(f"✓ {path.name}", flush=True)


if __name__ == "__main__":
    main()
