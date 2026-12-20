"""숏폼 공장 3D 키트: 단순한 미니 피규어 캐릭터와 세트를 코드로 만든다 (Blender bpy).

레퍼런스 느낌: 큰 둥근 머리, 작은 반짝이는 점 눈, 짧은 팔다리, 무광 점토 질감, 부드러운 영화 조명.
"""
import math

import bpy
from mathutils import Vector

# ------------------------------------------------------------------ 기본
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.film_transparent = False
    return sc


_mats = {}


def mat(name, color, rough=0.6, spec=0.3, emit=None, emit_strength=0.0, sss=0.0):
    key = (name, tuple(color), rough)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)  # 단순(Workbench) 렌더용 색
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.2, 0.15)
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    _mats[key] = m
    return m


def srgb(hexstr):
    """'#RRGGBB' → 선형 RGB."""
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def smooth(obj, level=2):
    mod = obj.modifiers.new("sub", "SUBSURF")
    mod.levels = mod.render_levels = level
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def assign(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)
    return obj


def sphere(loc, scale, m, parent=None, name="s"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    for p in o.data.polygons:
        p.use_smooth = True
    assign(o, m)
    if parent:
        o.parent = parent
    return o


def box(loc, size, m, bevel=0.02, parent=None, name="b", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bm = o.modifiers.new("bev", "BEVEL")
        bm.width = bevel
        bm.segments = 3
    assign(o, m)
    if parent:
        o.parent = parent
    return o


def capsule(a, b, r, m, parent=None, name="c"):
    """두 점 a→b를 잇는 둥근 막대 (팔다리)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    for p in o.data.polygons:
        p.use_smooth = True
    assign(o, m)
    parts = [o, sphere(a, (r, r, r), m, name=name + "_a"), sphere(b, (r, r, r), m, name=name + "_b")]
    if parent:
        for p in parts:
            p.parent = parent
    return parts


def empty(name, loc=(0, 0, 0), rot_z=0.0):
    bpy.ops.object.empty_add(location=loc)
    e = bpy.context.object
    e.name = name
    e.rotation_euler[2] = rot_z
    return e


# ------------------------------------------------------------------ 캐릭터
SKIN = "#E8C3A0"


def character(kind="yunjae", loc=(0, 0, 0), rot_z=0.0, pose="stand", head_tilt=0.0, head_turn=0.0,
              look_down=0.0, bangs_lift=0.0, blush=False, expression="neutral", eyes_closed=False, rig=False, messy=False):
    """kind: yunjae(덥수룩 앞머리, 크림 니트) / seoa(단발, 남색 블레이저) / extra(회색 옷) / franklin, rival(18세기 신사)
    pose: "다리+팔"  다리 = stand / sit / walk / lie,  팔 = down / forward / desk / hug / shake
    bangs_lift: 0=눈을 덮은 앞머리, 1=바람에 넘어가 눈이 드러남
    """
    root = empty(kind, loc, rot_z)
    skin = mat("skin", srgb(SKIN), 0.55, 0.25, sss=0.08)
    styles = {
        # 교복: 남색 블레이저 + 흰 셔츠 + 넥타이. 윤재는 회색 바지, 서아는 회색 치마 + 남색 무릎 양말
        "yunjae": dict(top=srgb("#283149"), pants=srgb("#5E6168"), hair=srgb("#3A2A22"), shoe=srgb("#2A2422")),
        "seoa": dict(top=srgb("#283149"), pants=srgb("#283149"), hair=srgb("#15110F"), shoe=srgb("#2A2422")),
        "extra": dict(top=srgb("#283149"), pants=srgb("#5E6168"), hair=srgb("#2A201B"), shoe=srgb("#2A2422")),
        "extra_girl": dict(top=srgb("#283149"), pants=srgb("#283149"), hair=srgb("#4A3326"), shoe=srgb("#2A2422")),
        "franklin": dict(top=srgb("#5A3B2A"), pants=srgb("#3A2A20"), hair=srgb("#D8D4CC"), shoe=srgb("#1E1A18")),
        "rival": dict(top=srgb("#23324A"), pants=srgb("#2A2A30"), hair=srgb("#4A3A30"), shoe=srgb("#1E1A18")),
    }[kind]
    top = mat(kind + "_top", styles["top"], 0.9 if kind == "yunjae" else 0.7, 0.2)
    pants = mat(kind + "_pants", styles["pants"], 0.8)
    hair = mat(kind + "_hair", styles["hair"], 0.45, 0.4)
    shoe = mat(kind + "_shoe", styles["shoe"], 0.6)
    eye = mat("eye", (0.01, 0.01, 0.012), 0.08, 0.8)
    white = mat("eyewhite", (1, 1, 1), 0.2, 0.1, emit=(1, 1, 1), emit_strength=1.5)

    legs, _, arms = pose.partition("+")
    arms = arms or "down"
    sitting = legs == "sit"
    lying = legs == "lie"
    hip_z = 0.46 if sitting else 0.5
    # 다리
    if sitting:
        for s in (-1, 1):
            capsule((0.11 * s, 0.0, hip_z), (0.11 * s, -0.36, hip_z), 0.085, pants, root, f"thigh{s}")
            capsule((0.11 * s, -0.36, hip_z), (0.11 * s, -0.38, 0.12), 0.08, pants, root, f"shin{s}")
            sphere((0.11 * s, -0.44, 0.07), (0.09, 0.13, 0.07), shoe, root, f"shoe{s}")
    else:
        stride = 0.12 if legs == "walk" else 0.0
        for s in (-1, 1):
            capsule((0.11 * s, 0, hip_z), (0.11 * s, -stride * s, 0.14), 0.085, pants, root, f"leg{s}")
            sphere((0.11 * s, -stride * s - 0.04, 0.07), (0.09, 0.13, 0.07), shoe, root, f"shoe{s}")
    if kind in ("seoa", "extra_girl"):
        skirt = mat("skirt", srgb("#6B6E78"), 0.8)
        if sitting:
            sphere((0, -0.14, hip_z + 0.04), (0.27, 0.26, 0.07), skirt, root, "skirt")
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.3, radius2=0.22, depth=0.24, location=(0, 0, hip_z + 0.02))
            c = bpy.context.object
            for p_ in c.data.polygons:
                p_.use_smooth = True
            assign(c, skirt)
            c.parent = root
    # 몸통 (둥근 사다리꼴)
    body_z = hip_z + 0.22
    torso = sphere((0, 0, body_z), (0.24, 0.17, 0.27), top, root, "torso")
    if kind in ("franklin", "rival"):  # 코트 자락
        sphere((0, 0.01, hip_z + 0.02), (0.29, 0.21, 0.2), top, root, "coat")
    uniform = kind in ("yunjae", "seoa", "extra", "extra_girl")
    if uniform:  # 블레이저 앞의 흰 셔츠(V) + 넥타이
        shirt = mat("shirt", srgb("#F4F2EC"), 0.6)
        v = sphere((0, -0.15, body_z + 0.12), (0.085, 0.03, 0.13), shirt, root, "shirt_v")
        tie = box((0, -0.178, body_z + 0.08), (0.04, 0.012, 0.2), mat("tie", srgb("#8E2A2A"), 0.5), 0.008, root, "tie")
        box((0, -0.178, body_z + 0.19), (0.05, 0.014, 0.04), mat("tie", srgb("#8E2A2A"), 0.5), 0.008, root, "knot")
    # 팔
    sh_z = body_z + 0.13
    for s in (-1, 1):
        if arms == "forward":
            capsule((0.25 * s, 0, sh_z), (0.18 * s, -0.36, sh_z - 0.08), 0.07, top, root, f"arm{s}")
            sphere((0.17 * s, -0.43, sh_z - 0.1), (0.07, 0.07, 0.07), skin, root, f"hand{s}")
        elif arms == "desk":
            capsule((0.25 * s, 0, sh_z), (0.17 * s, -0.32, sh_z - 0.18), 0.07, top, root, f"arm{s}")
            sphere((0.15 * s, -0.37, sh_z - 0.2), (0.07, 0.07, 0.07), skin, root, f"hand{s}")
        elif arms == "hug":
            capsule((0.22 * s, 0, sh_z), (0.1 * s, -0.25, sh_z - 0.12), 0.07, top, root, f"arm{s}")
            sphere((0.06 * s, -0.28, sh_z - 0.12), (0.07, 0.07, 0.07), skin, root, f"hand{s}")
        elif arms == "shake" and s == -1:
            capsule((-0.22, 0, sh_z), (-0.05, -0.38, sh_z - 0.15), 0.07, top, root, "arm-1")
            sphere((-0.02, -0.43, sh_z - 0.16), (0.07, 0.07, 0.07), skin, root, "hand-1")
        else:
            swing = (0.1 * s) if legs == "walk" else 0.0
            capsule((0.22 * s, 0, sh_z), (0.27 * s, swing, sh_z - 0.28), 0.07, top, root, f"arm{s}")
            sphere((0.28 * s, swing, sh_z - 0.34), (0.07, 0.07, 0.07), skin, root, f"hand{s}")
    # 머리 (몸보다 크게)
    neck = empty(kind + "_neck", (0, 0, 0))
    neck.parent = root
    neck.location = (0, 0, body_z + 0.2)
    neck.rotation_euler = (math.radians(look_down), math.radians(head_tilt), math.radians(head_turn))
    hr = 0.4
    head = sphere((0, 0, hr * 0.95), (hr, hr * 0.95, hr), skin, neck, "head")
    # 눈: 작은 반짝 점
    eye_y = -hr * 0.92
    eye_z = hr * 0.95 + (-0.02 if expression != "sad" else -0.03)
    for s in (-1, 1):
        if eyes_closed:  # 깜빡임: 가는 선 눈
            sphere((0.105 * s, eye_y, eye_z - 0.01), (0.045, 0.018, 0.011), eye, neck, f"eye{s}")
        elif kind == "yunjae":  # 윤재: 조금 더 크고 맑은 눈 + 반짝이 두 개 + 얇은 눈썹 + 콧대
            sphere((0.11 * s, eye_y, eye_z), (0.048, 0.02, 0.06), eye, neck, f"eye{s}")
            sphere((0.11 * s + 0.014, eye_y - 0.016, eye_z + 0.022), (0.014, 0.006, 0.014), white, neck, f"glint{s}")
            brow = sphere((0.11 * s, eye_y + 0.01, eye_z + 0.095), (0.055, 0.012, 0.011), mat("brow", srgb("#2A1C16"), 0.6), neck, f"brow{s}")
            brow.rotation_euler = (0, math.radians(6 * s), 0)  # 부드러운 눈썹
        else:
            sphere((0.105 * s, eye_y, eye_z), (0.042, 0.02, 0.052), eye, neck, f"eye{s}")
            sphere((0.105 * s + 0.012, eye_y - 0.014, eye_z + 0.018), (0.011, 0.006, 0.011), white, neck, f"glint{s}")
        if blush:
            sphere((0.19 * s, -hr * 0.8, eye_z - 0.08), (0.06, 0.02, 0.035),
                   mat("blush", srgb("#F08C8C"), 0.7), neck, f"blush{s}")
    if kind == "yunjae":  # 작은 콧날 그림자
        sphere((0, -hr * 0.95, eye_z - 0.06), (0.016, 0.012, 0.022), mat("nose", srgb("#D9A887"), 0.6), neck, "nose")
    mouth_w = 0.05 if expression == "smile" else (0.026 if kind == "yunjae" else 0.03)
    sphere((0, -hr * 0.93, eye_z - 0.12), (mouth_w, 0.01, 0.012 if expression != "smile" else 0.018),
           mat("mouth", srgb("#5A2E2A"), 0.5), neck, "mouth")
    # 머리카락
    hz = hr * 0.95
    if kind == "yunjae":
        sphere((0, 0.07, hz + 0.08), (hr * 1.07, hr * 1.0, hr * 0.95), hair, neck, "hair_cap")
        # 앞머리: 눈썹 바로 위까지 내려와서 눈이 잘 보이는 길이
        sphere((0, -0.02, hz + 0.22 + bangs_lift * 0.05), (hr * 1.04, hr * 0.97, 0.16), hair, neck, "front_mass")
        for sx in (-1, 1):  # 귀 옆으로 내려오는 옆머리, 뒷머리 볼륨
            sphere((0.37 * sx, 0.02, hz - 0.02), (0.08, 0.13, 0.2), hair, neck, f"side_lock{sx}")
        sphere((0, 0.2, hz - 0.12), (hr * 0.95, hr * 0.6, 0.25), hair, neck, "nape")
    elif kind == "seoa":
        sphere((0, 0.07, hz + 0.08), (hr * 1.07, hr * 1.0, hr * 0.95), hair, neck, "hair_cap")
        # 긴 생머리: 뒤로 길게 + 얼굴 양옆으로 곧게 떨어지는 머리, 이마에는 가벼운 앞머리
        sphere((0, 0.15, hz - 0.22), (hr * 1.04, hr * 0.58, 0.56), hair, neck, "hair_long")
        for sx in (-1, 1):
            sphere((0.36 * sx, -0.02, hz - 0.22), (0.075, 0.1, 0.42), hair, neck, f"hair_side{sx}")
        sphere((0, 0.0, hz + 0.18), (hr * 1.04, hr * 0.97, hr * 0.74), hair, neck, "front_mass")
        if messy:  # 자고 일어나 뻗친 머리: 양옆으로 뻗친 삐침 + 정수리 바보털 (납작한 타원을 기울여 붙임)
            for loc, sc_, rot in (((-0.44, -0.05, hz + 0.12), (0.045, 0.07, 0.16), (0, -55, 0)),
                                  ((0.44, -0.05, hz + 0.1), (0.045, 0.07, 0.16), (0, 60, 0)),
                                  ((-0.36, -0.12, hz + 0.32), (0.04, 0.06, 0.13), (0, -35, 0)),
                                  ((0.02, -0.05, hz + 0.52), (0.035, 0.05, 0.15), (-20, 15, 0))):
                o = sphere(loc, sc_, hair, neck, "messy_strand")
                o.rotation_euler = tuple(math.radians(v) for v in rot)
    elif kind == "extra_girl":  # 묶은 머리
        sphere((0, 0.07, hz + 0.08), (hr * 1.07, hr * 1.0, hr * 0.95), hair, neck, "hair_cap")
        sphere((0, 0.0, hz + 0.17), (hr * 1.04, hr * 0.97, hr * 0.75), hair, neck, "front_mass")
        sphere((0, 0.42, hz + 0.05), (0.13, 0.13, 0.2), hair, neck, "ponytail")
    elif kind == "franklin":  # 18세기 흰 가발: 정수리는 살짝, 옆에 둥근 말림
        sphere((0, 0.08, hz + 0.1), (hr * 1.05, hr * 0.98, hr * 0.92), hair, neck, "hair_cap")
        for sx in (-1, 1):
            sphere((0.36 * sx, 0.05, hz - 0.08), (0.1, 0.16, 0.1), hair, neck, f"curl{sx}")
    else:
        sphere((0, 0.06, hz + 0.08), (hr * 1.08, hr * 1.02, hr * 0.95), hair, neck, "hair_cap")
    if lying:
        root.rotation_euler[0] = math.radians(-90)
    if rig:
        _rig(root, neck, hip_z, sh_z)
    return root


def _rig(root, neck, hip_z, sh_z):
    """애니메이션용: 팔(어깨)·다리(엉덩이)·몸통(골반) 관절 축을 만들어 부위별로 돌릴 수 있게 한다.
    root["joints"]에 이름 목록을 남긴다: armL/armR/legL/legR/body/neck"""
    def pivot(name, loc, parent):
        e = empty(root.name + "_" + name, (0, 0, 0))
        e.parent = parent
        e.location = loc
        return e

    bpy.context.view_layer.update()
    body = pivot("body", (0, 0, hip_z), root)
    groups = {}
    for s, side in ((-1, "L"), (1, "R")):
        groups["arm" + side] = (pivot("arm" + side, (0.23 * s, 0, sh_z - hip_z), body), (f"arm{s}", f"hand{s}"))
        groups["leg" + side] = (pivot("leg" + side, (0.11 * s, 0, hip_z), root), (f"leg{s}", f"shoe{s}", f"thigh{s}", f"shin{s}"))
    bpy.context.view_layer.update()
    for o in list(root.children):
        if o in (body,) or o.type == "EMPTY" and o is not neck:
            continue
        base = o.name.split(".")[0]
        target = None
        for g, (pv, prefixes) in groups.items():
            if any(base == p or base.startswith(p + "_") for p in prefixes):
                target = pv
        if target is None:
            target = body  # 몸통, 치마, 셔츠, 넥타이, 머리(neck)
        wl = o.matrix_world.copy()
        o.parent = target
        o.matrix_world = wl
    root["joints"] = True


# ------------------------------------------------------------------ 조명/카메라
def world(color=(0.6, 0.65, 0.75), strength=0.6):
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength
    w.color = color  # 단순(Workbench) 렌더의 배경색
    bpy.context.scene.world = w


def sun(rot=(50, 0, 30), energy=3.0, color=(1.0, 0.92, 0.82), angle=8):
    bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(r) for r in rot))
    l = bpy.context.object
    l.data.energy = energy
    l.data.color = color
    l.data.angle = math.radians(angle)
    return l


def area(loc, target, energy=300, size=3, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object
    l.data.energy = energy
    l.data.size = size
    l.data.color = color
    look_at(l, target)
    return l


def point(loc, energy=60, color=(1, 0.7, 0.4), radius=0.1):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object
    l.data.energy = energy
    l.data.color = color
    l.data.shadow_soft_size = radius
    return l


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=45, dof_target=None, fstop=2.2):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lens
    look_at(c, target)
    if dof_target is not None:
        c.data.dof.use_dof = True
        c.data.dof.focus_distance = (Vector(dof_target) - Vector(loc)).length
        c.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = c
    return c


def flat_style(sc=None):
    """디테일을 줄인 단순한 그림체: Workbench 렌더(평평한 색 + 부드러운 그림자). 아주 빠르다."""
    sc = sc or bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sh.show_cavity = False
    sh.show_specular_highlight = False
    sc.display.render_aa = "8"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.55


def render(path, samples=None, res_pct=100):
    sc = bpy.context.scene
    if __import__("os").environ.get("FLAT_STYLE"):
        flat_style(sc)
    if samples:
        sc.cycles.samples = samples
    sc.render.resolution_percentage = res_pct
    sc.render.filepath = str(path)
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
