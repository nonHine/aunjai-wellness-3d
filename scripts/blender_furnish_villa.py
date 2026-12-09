import bpy
import bmesh
import math
from mathutils import Euler, Matrix, Vector
from pathlib import Path

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home\assets\3d")
OUT_BLEND = ROOT / "aunjai_building.blend"
OUT_GLB = ROOT / "aunjai_building.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)

# =============================================================================
# PBR MATERIAL LIBRARY (Rich Architectural + Wellness Interior Palette)
# =============================================================================
MATS = {}
def get_mat(name, rgba, rough=0.65, metal=0.0, alpha=1.0, emit=None, emit_str=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    bsdf = m.node_tree.nodes.get("Principled BSDF") if getattr(m, "use_nodes", True) else None
    if bsdf is None:
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (rgba[0], rgba[1], rgba[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    if emit is not None and emit_str > 0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (emit[0], emit[1], emit[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    MATS[name] = m
    return m

M_STUCCO        = get_mat("pbr_stucco",           (0.88, 0.85, 0.79), rough=0.82)
M_CUT_CAP       = get_mat("pbr_cut_cap",          (0.14, 0.23, 0.21), rough=0.62)
M_CREAM_TRIM    = get_mat("pbr_cream_trim",       (0.86, 0.82, 0.75), rough=0.72)
M_FLOOR_WOOD    = get_mat("pbr_floor_oak",        (0.58, 0.44, 0.30), rough=0.56)
M_FLOOR_STONE   = get_mat("pbr_floor_travertine", (0.76, 0.71, 0.62), rough=0.68)
M_TILE_BATH     = get_mat("pbr_tile_bath",        (0.52, 0.69, 0.68), rough=0.38)
M_TILE_KITCHEN  = get_mat("pbr_tile_kitchen",     (0.60, 0.64, 0.67), rough=0.40)
M_LAWN          = get_mat("pbr_lawn",             (0.32, 0.54, 0.30), rough=0.90)
M_COURTYARD     = get_mat("pbr_courtyard",        (0.67, 0.63, 0.56), rough=0.82)
M_WALKWAY       = get_mat("pbr_walkway",          (0.75, 0.69, 0.59), rough=0.78)
M_STONE         = get_mat("pbr_stone_plinth",     (0.58, 0.55, 0.50), rough=0.80)
M_GRANITE_BENCH = get_mat("pbr_granite_bench",    (0.48, 0.46, 0.43), rough=0.58)
M_POOL_TILE     = get_mat("pbr_pool_tile",        (0.14, 0.48, 0.58), rough=0.24)
M_LOTUS_PETAL   = get_mat("pbr_lotus_petal",      (0.90, 0.86, 0.79), rough=0.46)
M_TEAK          = get_mat("pbr_teak",             (0.41, 0.23, 0.11), rough=0.48)
M_TEAK_DARK     = get_mat("pbr_teak_dark",        (0.24, 0.13, 0.06), rough=0.42)
M_OAK           = get_mat("pbr_oak",              (0.57, 0.40, 0.24), rough=0.54)
M_ROOF_TILE     = get_mat("pbr_roof_tile",        (0.32, 0.24, 0.19), rough=0.56, metal=0.06)
M_ROOF_RIDGE    = get_mat("pbr_roof_ridge",       (0.20, 0.14, 0.10), rough=0.44, metal=0.12)
M_BRONZE        = get_mat("pbr_bronze_frame",     (0.15, 0.14, 0.12), rough=0.32, metal=0.68)
M_CHROME        = get_mat("pbr_chrome",           (0.76, 0.79, 0.82), rough=0.18, metal=0.90)
M_STEEL_LIFT    = get_mat("pbr_steel_lift",       (0.58, 0.62, 0.66), rough=0.26, metal=0.84)
M_KITCHEN_STEEL = get_mat("pbr_kitchen_steel",    (0.52, 0.57, 0.61), rough=0.24, metal=0.84)
M_MIRROR        = get_mat("pbr_mirror",           (0.82, 0.89, 0.94), rough=0.06, metal=0.95)
M_LINEN         = get_mat("pbr_linen",            (0.91, 0.88, 0.83), rough=0.86)
M_BLANKET_G     = get_mat("pbr_sage",             (0.16, 0.38, 0.29), rough=0.82)
M_BLANKET_T     = get_mat("pbr_terracotta",       (0.68, 0.28, 0.16), rough=0.82)
M_RUNNER_GOLD   = get_mat("pbr_runner_gold",      (0.78, 0.58, 0.28), rough=0.38, metal=0.45)
M_PILLOW        = get_mat("pbr_pillow",           (0.96, 0.94, 0.90), rough=0.88)
M_CURTAIN_SHEER = get_mat("pbr_curtain_sheer",    (0.94, 0.92, 0.88), rough=0.90, alpha=0.72)
M_RUG           = get_mat("pbr_rug",              (0.69, 0.61, 0.50), rough=0.92)
M_SOFA          = get_mat("pbr_sofa",             (0.74, 0.68, 0.58), rough=0.85)
M_ARMCHAIR      = get_mat("pbr_armchair",         (0.20, 0.40, 0.35), rough=0.82)
M_CERAMIC       = get_mat("pbr_ceramic",          (0.94, 0.95, 0.96), rough=0.18)
M_AC_WHITE      = get_mat("pbr_ac_white",         (0.78, 0.82, 0.85), rough=0.32)
M_SILVER_APP    = get_mat("pbr_appliance_silver", (0.50, 0.54, 0.58), rough=0.28, metal=0.78)
M_TV_SCREEN     = get_mat("pbr_tv_screen",        (0.06, 0.08, 0.10), rough=0.12, metal=0.18)
M_EMERGENCY     = get_mat("pbr_emergency_red",    (0.84, 0.15, 0.12), rough=0.38)
M_WASTE_GREEN   = get_mat("pbr_waste_green",      (0.16, 0.48, 0.30), rough=0.55)
M_WASTE_YELLOW  = get_mat("pbr_waste_yellow",     (0.80, 0.62, 0.14), rough=0.55)
M_GLASS         = get_mat("pbr_glass",            (0.66, 0.84, 0.88), rough=0.06, metal=0.08, alpha=0.30)
M_VILLA_WINDOW  = get_mat("pbr_villa_window_glass", (0.58, 0.78, 0.84), rough=0.06, metal=0.12, alpha=0.42, emit=(1.0, 0.78, 0.42), emit_str=0.04)
M_SOFFIT_LIGHT  = get_mat("pbr_soffit_light",     (1.00, 0.94, 0.80), rough=0.20, emit=(1.00, 0.82, 0.48), emit_str=0.45)
M_KITCHEN_LIGHT = get_mat("pbr_kitchen_light",    (0.98, 0.99, 1.00), rough=0.20, emit=(0.95, 0.96, 0.92), emit_str=0.45)
M_SCREEN        = get_mat("pbr_screen",           (0.12, 0.24, 0.22), rough=0.15, emit=(0.35, 0.85, 0.75), emit_str=1.6)
M_LAMP_GLOW     = get_mat("pbr_lamp_glow",        (1.00, 0.92, 0.72), rough=0.22, emit=(1.00, 0.82, 0.46), emit_str=0.60)
M_FOUNTAIN_LED  = get_mat("pbr_fountain_led",     (0.38, 0.92, 0.96), rough=0.16, emit=(0.28, 0.90, 0.98), emit_str=0.70)
M_PLANT_LEAF    = get_mat("pbr_leaf",             (0.18, 0.46, 0.26), rough=0.72)
M_POT           = get_mat("pbr_pot",              (0.65, 0.34, 0.22), rough=0.75)
M_MAT_REHAB     = get_mat("pbr_rehab_mat",        (0.22, 0.50, 0.48), rough=0.78)
M_BOOK1         = get_mat("pbr_book1",            (0.68, 0.28, 0.18), rough=0.65)
M_BOOK2         = get_mat("pbr_book2",            (0.15, 0.32, 0.26), rough=0.65)
M_BOOK3         = get_mat("pbr_book3",            (0.78, 0.60, 0.32), rough=0.65)
M_FOUNTAIN_W    = get_mat("pbr_fountain_water",   (0.26, 0.68, 0.76), rough=0.12, alpha=0.75)
M_UD_BLUE       = get_mat("pbr_ud_blue",          (0.11, 0.37, 0.56), rough=0.68)
M_SAFETY_YEL    = get_mat("pbr_safety_yellow",    (0.88, 0.68, 0.16), rough=0.58)
M_TIRE_DARK     = get_mat("pbr_tire_dark",        (0.10, 0.11, 0.12), rough=0.88)
M_CAR_SUV       = get_mat("pbr_car_suv",          (0.74, 0.67, 0.56), rough=0.30, metal=0.38)
M_CAR_SHUTTLE   = get_mat("pbr_car_shuttle",      (0.94, 0.91, 0.85), rough=0.28, metal=0.20)
M_CAR_SLATE     = get_mat("pbr_car_slate",        (0.22, 0.33, 0.32), rough=0.30, metal=0.42)
M_CAR_PEARL     = get_mat("pbr_car_pearl",        (0.88, 0.90, 0.91), rough=0.26, metal=0.25)
M_CAR_GLASS     = get_mat("pbr_car_glass",        (0.20, 0.28, 0.32), rough=0.12, metal=0.25)

# =============================================================================
# PURE BMESH LOGICAL GROUPS (37 Unit-Scale Nodes — Zero Unapplied Scale!)
# =============================================================================
GROUP_NAMES = [
    "site_compound",
    "fence_compound",
    "garden_sala",
    "fountain_pond",
    "ext_gate_upgrade",
    "ext_parking",
    "ext_greenery",
    "f1_slab",
    "f1_ramps",
    "f1_handrails",
    "f1_front_canopy",
    "f1_teak_cols",
    "f1_walls",
    "f1_partitions",
    "f1_window_glow",
    "ext_facade_f1",
    "f1_glass_frames",
    "f1_window_trim",
    "f1_furn_beds",
    "f1_furn_common",
    "f1_ceiling_lights",
    "f1_stairs",
    "f2_slab",
    "f2_walls",
    "f2_partitions",
    "f2_window_glow",
    "f2_facade_detail",
    "f2_glass_frames",
    "f2_window_trim",
    "f2_furn_beds",
    "f2_furn_common",
    "f2_ceiling_lights",
    "lift_shaft_f1",
    "lift_shaft_f2",
    "lift_door_f1_l",
    "lift_door_f1_r",
    "lift_door_f2_l",
    "lift_door_f2_r",
    "lift_cab_moving",
    "roof_villa_clean",
]

bm_groups = {g: bmesh.new() for g in GROUP_NAMES}
group_mats = {g: [] for g in GROUP_NAMES}
group_mat_idx = {g: {} for g in GROUP_NAMES}

def _mat_slot(grp, mat):
    idx = group_mat_idx[grp].get(mat.name)
    if idx is None:
        idx = len(group_mats[grp])
        group_mats[grp].append(mat)
        group_mat_idx[grp][mat.name] = idx
    return idx

def _xform_mat(loc, size, rot):
    return Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))

def add_box(grp, loc, size, mat, rot=(0, 0, 0)):
    bm = bm_groups[grp]
    slot = _mat_slot(grp, mat)
    prev = set(bm.faces)
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=_xform_mat(loc, size, rot))
    for v in res["verts"]:
        for f in v.link_faces:
            if f not in prev:
                f.material_index = slot

def add_cyl(grp, loc, r, h, mat, segs=8, rot=(0, 0, 0)):
    bm = bm_groups[grp]
    slot = _mat_slot(grp, mat)
    prev = set(bm.faces)
    mat4 = Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h, matrix=mat4)
    for v in res["verts"]:
        for f in v.link_faces:
            if f not in prev:
                f.material_index = slot

def add_cone(grp, loc, r1, r2, h, mat, segs=8, rot=(0, 0, 0)):
    bm = bm_groups[grp]
    slot = _mat_slot(grp, mat)
    prev = set(bm.faces)
    mat4 = Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h, matrix=mat4)
    for v in res["verts"]:
        for f in v.link_faces:
            if f not in prev:
                f.material_index = slot

def add_sphere(grp, loc, r, mat, scale=(1, 1, 1)):
    bm = bm_groups[grp]
    slot = _mat_slot(grp, mat)
    prev = set(bm.faces)
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=_xform_mat(loc, scale, (0, 0, 0)))
    for v in res["verts"]:
        for f in v.link_faces:
            if f not in prev:
                f.material_index = slot

def add_bmesh_poly(grp, verts, faces, mat):
    bm = bm_groups[grp]
    slot = _mat_slot(grp, mat)
    bm_verts = [bm.verts.new(v) for v in verts]
    created = []
    for f in faces:
        nf = bm.faces.new([bm_verts[i] for i in f])
        nf.material_index = slot
        created.append(nf)
    bmesh.ops.recalc_face_normals(bm, faces=created)

# =============================================================================
# PARAMETRIC PIERCED WALL & ARCHITECTURAL WINDOW BUILDER (Clean Cutaway Trim!)
# =============================================================================
def add_pierced_wall(wall_grp, glass_grp, trim_grp, curtain_grp, axis, fixed_coord, u_min, u_max, z_bot, z_top, thick, openings, out_dir=1.0):
    """
    Carves real physical window/door holes along axis ('x' or 'y').
    All window bronze frames, stone sills, teak sunhoods, and interior drapes go into trim_grp/curtain_grp
    so cutaway modes (f1/f2) hide them cleanly with zero floating parts!
    """
    openings_sorted = sorted(openings, key=lambda o: o[0])
    cur_u = u_min

    def put_seg(u0, u1, zb, zt):
        if u1 - u0 < 0.02 or zt - zb < 0.02:
            return
        uc = 0.5 * (u0 + u1)
        ul = u1 - u0
        zc = 0.5 * (zb + zt)
        zh = zt - zb
        if axis == 'x':
            add_box(wall_grp, (uc, fixed_coord, zc), (ul, thick, zh), M_STUCCO)
        else:
            add_box(wall_grp, (fixed_coord, uc, zc), (thick, ul, zh), M_STUCCO)

    def put_rel(grp, u, n_off, z, su, sn, sz, mat):
        if axis == 'x':
            add_box(grp, (u, fixed_coord + n_off * out_dir, z), (su, sn, sz), mat)
        else:
            add_box(grp, (fixed_coord + n_off * out_dir, u, z), (sn, su, sz), mat)

    for (uc, w, sill_h, head_h, kind) in openings_sorted:
        u0 = max(cur_u, uc - w * 0.5)
        u1 = min(u_max, uc + w * 0.5)
        put_seg(cur_u, u0, z_bot, z_top)                       # Left solid wall pier
        put_seg(u0, u1, z_bot, z_bot + sill_h)                 # Sill wall below opening
        put_seg(u0, u1, z_bot + head_h, z_top)                 # Header wall above opening
        cur_u = u1

        oh = head_h - sill_h
        oz = z_bot + sill_h + oh * 0.5
        ft = 0.07

        # Outer dark-bronze frame
        put_rel(trim_grp, u0 + ft * 0.5, 0.0, oz, ft, thick + 0.02, oh, M_BRONZE)
        put_rel(trim_grp, u1 - ft * 0.5, 0.0, oz, ft, thick + 0.02, oh, M_BRONZE)
        put_rel(trim_grp, uc, 0.0, z_bot + head_h - ft * 0.5, w, thick + 0.02, ft, M_BRONZE)

        if kind == 'door_service':
            # Solid commercial steel back-of-house service door with exterior push bar & canopy lip
            put_rel(trim_grp, uc, 0.0, oz, w - ft * 2, 0.07, oh - ft, M_STEEL_LIFT)
            put_rel(trim_grp, uc, 0.07, z_bot + 1.02, w * 0.58, 0.05, 0.06, M_BRONZE)
            put_rel(trim_grp, uc, thick * 0.5 + 0.16, z_bot + head_h + 0.06, w + 0.36, 0.42, 0.07, M_BRONZE)
        elif kind == 'door_glass':
            n_panes = max(2, int(round(w / 1.8)))
            for ip in range(1, n_panes):
                mu = u0 + (w * ip) / n_panes
                put_rel(trim_grp, mu, 0.0, oz, 0.06, 0.10, oh - ft, M_BRONZE)
            put_rel(glass_grp, uc, 0.0, oz, w - ft * 2, 0.03, oh - ft, M_GLASS)
        else:
            if sill_h > 0.05:
                put_rel(trim_grp, uc, 0.0, z_bot + sill_h + ft * 0.5, w, thick + 0.02, ft, M_BRONZE)
                put_rel(trim_grp, uc, thick * 0.5 + 0.06, z_bot + sill_h - 0.03, w + 0.24, 0.16, 0.08, M_STONE)
                put_rel(trim_grp, uc, thick * 0.5 + 0.14, z_bot + head_h + 0.06, w + 0.28, 0.34, 0.07, M_TEAK_DARK)
            put_rel(trim_grp, uc, 0.0, oz, 0.055, 0.09, oh - ft * 2, M_BRONZE)
            put_rel(glass_grp, uc, 0.0, oz, w - ft * 2, 0.03, oh - ft * 2, M_VILLA_WINDOW)
            if kind == 'win_curtain' and curtain_grp:
                in_off = -(thick * 0.5 + 0.09)
                rod_z = z_bot + head_h + 0.14
                drape_bot = z_bot + 0.16
                drape_h = rod_z - drape_bot
                drape_zc = 0.5 * (rod_z + drape_bot)
                put_rel(curtain_grp, uc, in_off, rod_z, w + 0.56, 0.04, 0.04, M_BRONZE)
                put_rel(curtain_grp, uc, in_off + 0.02, oz, w - 0.16, 0.02, oh - 0.1, M_CURTAIN_SHEER)
                put_rel(curtain_grp, u0 - 0.06, in_off - 0.02, drape_zc, 0.36, 0.08, drape_h, M_BLANKET_G)
                put_rel(curtain_grp, u1 + 0.06, in_off - 0.02, drape_zc, 0.36, 0.08, drape_h, M_BLANKET_G)

    put_seg(cur_u, u_max, z_bot, z_top)

# =============================================================================
# 1. EXPANDED 56x34m COMPOUND, NORTH SERVICE GATE, UPGRADED SALA & LOTUS FOUNTAIN
# =============================================================================
def build_compound_and_garden():
    # Plinth, Courtyard, Garden Lawn & Stone Walkway
    add_box("site_compound", (0.0, 0.0, -0.12), (56.0, 34.0, 0.24), M_STONE)
    add_box("site_compound", (-20.5, 0.0, 0.04), (14.2, 32.4, 0.08), M_COURTYARD)
    add_box("site_compound", (21.0, 0.0, 0.04), (13.2, 32.4, 0.08), M_LAWN)

    # -------------------------------------------------------------------------
    # UPGRADED 6-BAY COVERED PARKING ARCHITECTURE (South Visitor/UD + North Staff/Shuttle)
    # -------------------------------------------------------------------------
    def add_static_parked_vehicle(grp, cx, cy, face_north, body_mat, is_van=False, is_suv=False, has_stripe=False):
        """Sculpted unit-scale static vehicle parked cleanly nose-in with wheels, sloped cabin & lamps."""
        dir_y = 1.0 if face_north else -1.0
        length = 4.35 if is_van else (4.05 if is_suv else 3.85)
        width = 1.82 if is_van else 1.74
        body_h = 1.18 if is_van else (0.78 if is_suv else 0.66)
        body_z = 0.34 + body_h * 0.5
        # Lower sculpted body + chrome bumpers
        add_box(grp, (cx, cy, body_z), (width, length, body_h), body_mat)
        add_box(grp, (cx, cy + dir_y * (length * 0.5 + 0.03), 0.44), (width * 0.94, 0.10, 0.22), M_BRONZE)
        add_box(grp, (cx, cy - dir_y * (length * 0.5 + 0.03), 0.44), (width * 0.94, 0.10, 0.22), M_BRONZE)
        if is_van:
            # High-roof AunJai Wellness Shuttle greenhouse + emerald/gold brand stripe
            add_box(grp, (cx, cy + dir_y * 0.05, 1.48), (width - 0.10, length - 0.55, 0.58), M_CAR_GLASS)
            add_box(grp, (cx, cy + dir_y * 0.02, 1.82), (width - 0.14, length - 0.72, 0.12), body_mat)
            if has_stripe:
                add_box(grp, (cx, cy, 0.88), (width + 0.03, length - 0.06, 0.18), M_BLANKET_G)
                add_box(grp, (cx, cy, 1.02), (width + 0.03, length - 0.06, 0.07), M_RUNNER_GOLD)
        else:
            cab_l = 2.25 if is_suv else 1.90
            cab_h = 0.58 if is_suv else 0.52
            cab_y = cy - dir_y * (0.28 if is_suv else 0.18)
            cab_z = (0.34 + body_h) + cab_h * 0.5 - 0.03
            add_box(grp, (cx, cab_y, cab_z), (width - 0.20, cab_l, cab_h), M_CAR_GLASS)
            add_box(grp, (cx, cab_y, cab_z + cab_h * 0.5), (width - 0.26, cab_l - 0.24, 0.08), body_mat)
        # 4 Tires + Alloy Hubs
        for wx in (-width * 0.49, width * 0.49):
            for wy in (-length * 0.30, length * 0.30):
                add_cyl(grp, (cx + wx, cy + wy, 0.34), 0.33, 0.22, M_TIRE_DARK, segs=10, rot=(0, math.pi / 2, 0))
                add_cyl(grp, (cx + wx * 1.04, cy + wy, 0.34), 0.18, 0.18, M_CHROME, segs=8, rot=(0, math.pi / 2, 0))
        # Headlights (nose) & Taillights (rear)
        for lx in (-width * 0.32, width * 0.32):
            add_box(grp, (cx + lx, cy + dir_y * (length * 0.5 + 0.02), 0.72), (0.32, 0.06, 0.15), M_LAMP_GLOW)
            add_box(grp, (cx + lx, cy - dir_y * (length * 0.5 + 0.02), 0.74), (0.32, 0.06, 0.14), M_EMERGENCY)

    def add_cantilever_canopy(x0, x1, y_back, y_front, face_in_dir):
        """Cantilevered Timber-Steel Parking Canopy (rear posts along fence only -> zero front turning obstacles!)."""
        xc = 0.5 * (x0 + x1)
        span_x = x1 - x0
        yc = 0.5 * (y_back + y_front)
        depth_y = abs(y_front - y_back)
        # 3 Bronze Rear Columns along fence edge + stone plinths
        for px in (x0 + 0.45, xc, x1 - 0.45):
            add_box("ext_parking", (px, y_back, 0.22), (0.36, 0.36, 0.28), M_STONE)
            add_box("ext_parking", (px, y_back, 1.50), (0.18, 0.18, 2.74), M_BRONZE)
            # Cantilevered roof support rib reaching forward
            add_box("ext_parking", (px, yc, 2.86), (0.14, depth_y, 0.14), M_BRONZE)
            # Diagonal knee brace near rear post
            add_box("ext_parking", (px, y_back + face_in_dir * 0.72, 2.48), (0.12, 1.15, 0.10), M_BRONZE, (face_in_dir * 0.55, 0, 0))
        # Perimeter Bronze Roof Fascia + Warm Teak Louver Slats
        add_box("ext_parking", (xc, y_back, 2.94), (span_x, 0.14, 0.16), M_BRONZE)
        add_box("ext_parking", (xc, y_front, 2.94), (span_x, 0.14, 0.16), M_BRONZE)
        add_box("ext_parking", (x0, yc, 2.94), (0.14, depth_y, 0.16), M_BRONZE)
        add_box("ext_parking", (x1, yc, 2.94), (0.14, depth_y, 0.16), M_BRONZE)
        n_slats = 10
        for si in range(n_slats):
            sy_s = y_back + face_in_dir * (0.28 + si * ((depth_y - 0.56) / (n_slats - 1)))
            add_box("ext_parking", (xc, sy_s, 2.98), (span_x - 0.20, 0.26, 0.06), M_TEAK)
        # Warm Underside Linear Canopy LED Strip (illuminates parked cars at night!)
        add_box("ext_parking", (xc, yc, 2.81), (span_x - 1.2, 0.12, 0.04), M_SOFFIT_LIGHT)

    # --- SOUTH VISITOR & UD WHEELCHAIR PARKING WING (Blender y = -15.8..-10.6 -> Three.z = +10.6..+15.8) ---
    # Stall divider white stripes
    for sx in (-25.15, -22.20, -18.90, -14.95):
        add_box("site_compound", (sx, -13.30, 0.086), (0.12, 5.10, 0.012), M_LINEN)
    # Bay S1 (x=-16.4): Blue UD Wheelchair Accessible Stall + Yellow Hatched Transfer Aisle!
    add_box("site_compound", (-16.35, -13.30, 0.088), (2.60, 4.95, 0.012), M_UD_BLUE)
    # Minimalist crisp white Wheelchair Symbol on Blue UD Pavement
    add_cyl("site_compound", (-16.35, -13.10, 0.096), 0.42, 0.008, M_LINEN, segs=12)
    add_cyl("site_compound", (-16.35, -13.10, 0.098), 0.27, 0.008, M_UD_BLUE, segs=12)
    add_box("site_compound", (-16.25, -12.68, 0.097), (0.12, 0.52, 0.008), M_LINEN)
    add_box("site_compound", (-16.46, -12.88, 0.097), (0.44, 0.12, 0.008), M_LINEN)
    add_cyl("site_compound", (-16.25, -12.34, 0.097), 0.12, 0.008, M_LINEN, segs=8)
    # Yellow Hatched Wheelchair Transfer Aisle beside Bay S1 (x=-18.30)
    for hy in (-15.1, -14.3, -13.5, -12.7, -11.9, -11.1):
        add_box("site_compound", (-18.28, hy, 0.089), (0.98, 0.22, 0.010), M_SAFETY_YEL, (0, 0, 0.42))
    # Blue UD Signpost at head of Bay S1
    add_cyl("ext_parking", (-16.35, -15.80, 1.05), 0.04, 1.95, M_CHROME, segs=8)
    add_box("ext_parking", (-16.35, -15.76, 1.98), (0.58, 0.06, 0.68), M_UD_BLUE)
    add_box("ext_parking", (-16.35, -15.72, 1.98), (0.34, 0.03, 0.38), M_LINEN)
    # Concrete Wheel Stops for South Bays S1, S2 (dynamic open!), S3
    for wsx in (-16.35, -20.55, -23.70):
        add_box("ext_parking", (wsx, -15.32, 0.14), (1.75, 0.22, 0.13), M_STONE)
        add_box("ext_parking", (wsx - 0.42, -15.32, 0.145), (0.28, 0.23, 0.13), M_SAFETY_YEL)
        add_box("ext_parking", (wsx + 0.42, -15.32, 0.145), (0.28, 0.23, 0.13), M_SAFETY_YEL)
    # Static Parked Champagne SUV in Bay S3 (Bay S2 left OPEN for live animated Family Car pull-in/reverse-out!)
    add_static_parked_vehicle("ext_parking", -23.70, -13.05, face_north=False, body_mat=M_CAR_SUV, is_suv=True)
    add_cantilever_canopy(-25.40, -14.85, y_back=-15.75, y_front=-10.85, face_in_dir=1.0)

    # --- NORTH STAFF & AUNJAI SHUTTLE PARKING WING (Blender y = +10.6..+15.8 -> Three.z = -15.8..-10.6) ---
    for sx in (-25.15, -22.15, -18.85, -14.95):
        add_box("site_compound", (sx, 13.30, 0.086), (0.12, 5.10, 0.012), M_LINEN)
    for wsx in (-16.90, -20.50, -23.65):
        add_box("ext_parking", (wsx, 15.32, 0.14), (1.75, 0.22, 0.13), M_STONE)
        add_box("ext_parking", (wsx - 0.42, 15.32, 0.145), (0.28, 0.23, 0.13), M_SAFETY_YEL)
        add_box("ext_parking", (wsx + 0.42, 15.32, 0.145), (0.28, 0.23, 0.13), M_SAFETY_YEL)
    # Bay N1: AunJai Wellness Shuttle Van | Bay N2: Staff Slate Sedan | Bay N3: Staff Pearl EV + EV Charger
    add_static_parked_vehicle("ext_parking", -16.90, 12.95, face_north=True, body_mat=M_CAR_SHUTTLE, is_van=True, has_stripe=True)
    add_static_parked_vehicle("ext_parking", -20.50, 13.10, face_north=True, body_mat=M_CAR_SLATE)
    add_static_parked_vehicle("ext_parking", -23.65, 13.10, face_north=True, body_mat=M_CAR_PEARL)
    # Compact EV Charging Wallbox Pedestal next to Bay N3
    add_box("ext_parking", (-25.20, 15.10, 0.68), (0.34, 0.28, 1.20), M_BRONZE)
    add_box("ext_parking", (-25.02, 15.10, 0.92), (0.04, 0.16, 0.34), M_SCREEN)
    add_cantilever_canopy(-25.40, -14.85, y_back=15.75, y_front=10.85, face_in_dir=-1.0)

    # --- AUTOMATIC BARRIER GATE PEDESTAL BESIDE GUARD HOUSE (Blender (-25.7, -4.45) -> Three.js (-25.7, +4.45)) ---
    add_box("ext_gate_upgrade", (-25.70, -4.45, 0.58), (0.42, 0.42, 1.00), M_SAFETY_YEL)
    add_box("ext_gate_upgrade", (-25.70, -4.45, 0.16), (0.52, 0.52, 0.18), M_BRONZE)
    add_box("ext_gate_upgrade", (-25.70, -4.45, 1.12), (0.46, 0.46, 0.10), M_BRONZE)
    add_cyl("ext_gate_upgrade", (-25.70, -4.45, 1.24), 0.08, 0.14, M_SCREEN, segs=8)
    # Opposite Rest Fork for Barrier Arm tip (Center Divider at Blender (-25.7, -0.35) -> Three.js (-25.7, +0.35))
    add_cyl("ext_gate_upgrade", (-25.70, -0.35, 0.46), 0.055, 0.78, M_BRONZE, segs=8)
    add_box("ext_gate_upgrade", (-25.70, -0.35, 0.88), (0.14, 0.14, 0.10), M_SAFETY_YEL)

    # Dedicated North Back-of-House Service Walkway + Exterior Service Loading Bay Markings (G7)
    add_box("site_compound", (-0.3, 14.8, 0.08), (2.8, 5.8, 0.08), M_COURTYARD)
    for hy in (-2.4, -1.35, -0.30, 0.75, 1.80):
        add_box("site_compound", (hy, 18.10, 0.06), (0.55, 1.80, 0.012), M_SAFETY_YEL, (0, 0, 0.35))

    # Garden Stone Loop Path (x=16.4..25.9, y=-14.0..+14.0)
    add_box("site_compound", (21.15, -13.3, 0.095), (9.6, 1.5, 0.04), M_WALKWAY)
    add_box("site_compound", (21.15,  13.3, 0.095), (9.6, 1.5, 0.04), M_WALKWAY)
    add_box("site_compound", (17.1,   0.0, 0.095), (1.5, 28.0, 0.04), M_WALKWAY)
    add_box("site_compound", (25.2,   0.0, 0.095), (1.5, 28.0, 0.04), M_WALKWAY)
    add_box("site_compound", (21.15,  0.0, 0.095), (9.4, 1.8, 0.04), M_WALKWAY)
    # Stone plaza surround around SE Fountain Pond (21.2, -6.2)
    add_cyl("site_compound", (21.2, -6.2, 0.095), 3.65, 0.04, M_WALKWAY, segs=12)

    # Garden Benches along loop
    for bx, by in [(16.1, -9.8), (16.1, 10.6), (26.2, -9.8), (26.2, 10.6)]:
        add_box("site_compound", (bx, by, 0.46), (0.55, 1.9, 0.09), M_TEAK)
        add_box("site_compound", (bx, by - 0.72, 0.24), (0.48, 0.09, 0.42), M_TEAK_DARK)
        add_box("site_compound", (bx, by + 0.72, 0.24), (0.48, 0.09, 0.42), M_TEAK_DARK)

    # Perimeter Safety Fence (x = ±27.6, y = ±16.6)
    # South Fence (continuous)
    add_box("fence_compound", (0.0, -16.6, 0.22), (55.4, 0.28, 0.45), M_CREAM_TRIM)
    for sz in (0.68, 1.02, 1.36):
        add_box("fence_compound", (0.0, -16.6, sz), (55.0, 0.06, 0.16), M_TEAK)
    for px in range(-27, 28, 5):
        add_box("fence_compound", (float(px), -16.6, 0.90), (0.38, 0.38, 1.80), M_CREAM_TRIM)
        add_box("fence_compound", (float(px), -16.6, 1.84), (0.46, 0.46, 0.08), M_STONE)

    # North Fence (split around x=-1.6..+1.0 for dedicated Back-of-House Service Gate!)
    for nx0, nx1 in [(-27.6, -1.6), (1.0, 27.6)]:
        nc, nl = 0.5 * (nx0 + nx1), nx1 - nx0
        add_box("fence_compound", (nc, 16.6, 0.22), (nl, 0.28, 0.45), M_CREAM_TRIM)
        for sz in (0.68, 1.02, 1.36):
            add_box("fence_compound", (nc, 16.6, sz), (nl - 0.2, 0.06, 0.16), M_TEAK)
    for px in [-27, -22, -17, -12, -7, -1.6, 1.0, 7, 12, 17, 22, 27]:
        add_box("fence_compound", (float(px), 16.6, 0.90), (0.38, 0.38, 1.80), M_CREAM_TRIM)
        add_box("fence_compound", (float(px), 16.6, 1.84), (0.46, 0.46, 0.08), M_STONE)
    # Bronze Back-of-House Service Double Gate at North Fence (x=-1.6..+1.0)
    add_box("ext_gate_upgrade", (-0.95, 16.6, 0.88), (1.18, 0.08, 1.56), M_BRONZE)
    add_box("ext_gate_upgrade", ( 0.35, 16.6, 0.88), (1.18, 0.08, 1.56), M_BRONZE)
    for slz in (0.52, 0.88, 1.24):
        add_box("ext_gate_upgrade", (-0.95, 16.62, slz), (1.06, 0.05, 0.14), M_TEAK_DARK)
        add_box("ext_gate_upgrade", ( 0.35, 16.62, slz), (1.06, 0.05, 0.14), M_TEAK_DARK)

    # East Fence
    add_box("fence_compound", (27.6, 0.0, 0.22), (0.28, 33.4, 0.45), M_CREAM_TRIM)
    for sz in (0.68, 1.02, 1.36):
        add_box("fence_compound", (27.6, 0.0, sz), (0.06, 33.0, 0.16), M_TEAK)
    for py in [-16.6, -11.0, -5.5, 0.0, 5.5, 11.0, 16.6]:
        add_box("fence_compound", (27.6, py, 0.90), (0.38, 0.38, 1.80), M_CREAM_TRIM)
        add_box("fence_compound", (27.6, py, 1.84), (0.46, 0.46, 0.08), M_STONE)

    # West Fence (North & South wings leaving 9.2m clear West Gate opening)
    for wy_c in (-10.6, 10.6):
        add_box("fence_compound", (-27.6, wy_c, 0.22), (0.28, 12.0, 0.45), M_CREAM_TRIM)
        for sz in (0.68, 1.02, 1.36):
            add_box("fence_compound", (-27.6, wy_c, sz), (0.06, 11.8, 0.16), M_TEAK)
    for py in [-16.6, -10.6, 10.6, 16.6]:
        add_box("fence_compound", (-27.6, py, 0.90), (0.38, 0.38, 1.80), M_CREAM_TRIM)

    # West Gate Arch, Retracted Sliding Gate Leaves, Monument Sign Wall & Guard House
    for py in (-4.6, 4.6):
        add_box("ext_gate_upgrade", (-27.6, py, 1.98), (0.68, 0.68, 3.96), M_TEAK_DARK)
        add_box("ext_gate_upgrade", (-27.6, py, 0.26), (0.86, 0.86, 0.52), M_STONE)
        add_box("ext_gate_upgrade", (-27.6, py, 4.02), (0.84, 0.84, 0.14), M_STONE)
        add_cyl("ext_gate_upgrade", (-27.6, py, 4.30), 0.18, 0.34, M_LAMP_GLOW, segs=8)
    add_box("ext_gate_upgrade", (-27.6, 0.0, 3.85), (0.64, 9.8, 0.62), M_TEAK_DARK)
    add_box("ext_gate_upgrade", (-27.6, 0.0, 4.20), (0.88, 10.3, 0.14), M_ROOF_RIDGE)
    for sy_base in (-7.2, 7.2):
        add_box("ext_gate_upgrade", (-27.38, sy_base, 0.78), (0.08, 4.4, 1.32), M_BRONZE)
        for slz in (0.45, 0.78, 1.12):
            add_box("ext_gate_upgrade", (-27.42, sy_base, slz), (0.06, 4.2, 0.15), M_TEAK)

    # Entrance Monument Sign Wall (North of Gate: Blender y=+7.4 -> Three.js z=-7.4)
    add_box("ext_gate_upgrade", (-27.68, 7.40, 0.22), (0.68, 4.20, 0.44), M_STONE)
    add_box("ext_gate_upgrade", (-27.68, 7.40, 1.16), (0.46, 3.92, 1.44), M_CREAM_TRIM)
    add_box("ext_gate_upgrade", (-27.68, 7.40, 1.94), (0.62, 4.15, 0.16), M_TEAK_DARK)

    # Architectural Guard House (South of Gate: Blender (-25.7, -6.8) -> Three.js (-25.7, +6.8))
    gx, gy = -25.7, -6.8
    add_box("ext_gate_upgrade", (gx, gy, 0.09), (2.4, 3.0, 0.18), M_STONE)
    add_box("ext_gate_upgrade", (gx, gy, 0.68), (2.1, 2.6, 1.00), M_CREAM_TRIM)
    add_box("ext_gate_upgrade", (gx + 0.96, gy, 1.70), (0.18, 2.6, 1.06), M_CREAM_TRIM)
    add_box("ext_gate_upgrade", (gx, gy - 1.21, 1.70), (2.1, 0.18, 1.06), M_CREAM_TRIM)
    add_box("ext_gate_upgrade", (gx, gy, 2.40), (2.15, 2.65, 0.36), M_CREAM_TRIM)
    add_box("f1_window_glow", (gx - 1.02, gy + 0.12, 1.70), (0.05, 2.20, 1.04), M_VILLA_WINDOW)
    add_box("f1_window_glow", (gx - 0.05, gy + 1.26, 1.70), (1.92, 0.05, 1.04), M_VILLA_WINDOW)
    add_box("ext_gate_upgrade", (gx - 1.05, gy + 1.26, 1.70), (0.10, 0.10, 1.10), M_BRONZE)
    add_box("ext_gate_upgrade", (gx - 1.18, gy + 0.10, 1.18), (0.30, 1.80, 0.08), M_TEAK)
    add_box("ext_gate_upgrade", (gx - 0.25, gy + 0.20, 0.72), (0.58, 1.35, 0.66), M_OAK)
    add_box("ext_gate_upgrade", (gx - 0.15, gy + 0.25, 1.26), (0.08, 0.55, 0.36), M_SCREEN)
    add_cyl("ext_gate_upgrade", (gx, gy, 2.20), 0.16, 0.05, M_SOFFIT_LIGHT, segs=8)
    add_box("ext_gate_upgrade", (gx - 0.1, gy, 2.68), (3.0, 3.6, 0.20), M_ROOF_TILE)
    add_box("ext_gate_upgrade", (gx - 0.1, gy, 2.84), (2.3, 2.9, 0.14), M_ROOF_RIDGE)

    # -------------------------------------------------------------------------
    # UPGRADED 2-TIER THAI-MODERN TEAK GARDEN SALA (NE: Blender (21.2, +6.8) -> Three.js (21.2, -6.8))
    # -------------------------------------------------------------------------
    sx, sy = 21.2, 6.8
    # Stone sub-plinth + raised teak timber deck (4.8 x 4.8m, top z=0.36)
    add_box("garden_sala", (sx, sy, 0.12), (5.05, 5.05, 0.16), M_STONE)
    add_box("garden_sala", (sx, sy, 0.28), (4.80, 4.80, 0.16), M_TEAK)

    # Universal Design 1:12 Timber Ramp on West face connecting stone path (x=17.45) to deck (x=18.80)!
    v_sr = [
        (17.45, sy - 0.80, 0.10), (18.82, sy - 0.80, 0.36), (18.82, sy + 0.80, 0.36), (17.45, sy + 0.80, 0.10),
        (17.45, sy - 0.80, 0.04), (18.82, sy - 0.80, 0.04), (18.82, sy + 0.80, 0.04), (17.45, sy + 0.80, 0.04),
    ]
    add_bmesh_poly("garden_sala", v_sr, [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)], M_OAK)
    for ry in (sy - 0.76, sy + 0.76):
        add_box("garden_sala", (18.14, ry, 1.00), (1.42, 0.045, 0.045), M_CHROME, (0, -0.185, 0))
        add_cyl("garden_sala", (17.52, ry, 0.48), 0.022, 0.82, M_CHROME, segs=6)
        add_cyl("garden_sala", (18.74, ry, 0.66), 0.022, 0.90, M_CHROME, segs=6)

    # 4 Sculpted Teak Columns + Stone Bases + Upper Ring Beams + Knee Braces
    for dx in (-2.05, 2.05):
        for dy in (-2.05, 2.05):
            add_box("garden_sala", (sx + dx, sy + dy, 0.44), (0.38, 0.38, 0.22), M_STONE)
            add_box("garden_sala", (sx + dx, sy + dy, 1.82), (0.24, 0.24, 2.76), M_TEAK_DARK)
            # Decorative angled knee braces under eaves
            add_box("garden_sala", (sx + dx * 0.84, sy + dy, 2.86), (0.48, 0.10, 0.10), M_TEAK, (0, 0.65 if dx < 0 else -0.65, 0))
            add_box("garden_sala", (sx + dx, sy + dy * 0.84, 2.86), (0.10, 0.48, 0.10), M_TEAK, (-0.65 if dy < 0 else 0.65, 0, 0))
    for by_b in (-2.05, 2.05):
        add_box("garden_sala", (sx, sy + by_b, 3.12), (4.42, 0.20, 0.20), M_TEAK_DARK)
        add_box("garden_sala", (sx + by_b, sy, 3.12), (0.20, 4.42, 0.20), M_TEAK_DARK)

    # Vertical Teak Shade Louver Screens (East & North sides for soft tropical sunlight!)
    for i in range(9):
        u_l = -1.65 + i * 0.41
        add_box("garden_sala", (sx + 2.12, sy + u_l, 1.82), (0.05, 0.09, 2.38), M_TEAK)
        add_box("garden_sala", (sx + u_l, sy + 2.12, 1.82), (0.09, 0.05, 2.38), M_TEAK)

    # L-Shaped Teak Benches + Plush Cushions + Colored Throw Pillows
    # North Bench (faces South -Y in Blender -> +Z in Three.js)
    add_box("garden_sala", (sx - 0.10, sy + 1.50, 0.56), (3.45, 0.84, 0.40), M_TEAK)
    add_box("garden_sala", (sx - 0.10, sy + 1.50, 0.81), (3.32, 0.76, 0.12), M_SOFA)
    add_box("garden_sala", (sx - 0.10, sy + 1.86, 1.12), (3.32, 0.14, 0.54), M_SOFA)
    add_box("garden_sala", (sx - 1.25, sy + 1.72, 1.06), (0.42, 0.14, 0.36), M_BLANKET_T, (0.18, 0, 0.12))
    add_box("garden_sala", (sx + 1.15, sy + 1.72, 1.06), (0.42, 0.14, 0.36), M_BLANKET_G, (0.18, 0, -0.15))

    # East Bench (faces West -X)
    add_box("garden_sala", (sx + 1.50, sy - 0.35, 0.56), (0.84, 2.75, 0.40), M_TEAK)
    add_box("garden_sala", (sx + 1.50, sy - 0.35, 0.81), (0.76, 2.62, 0.12), M_SOFA)
    add_box("garden_sala", (sx + 1.86, sy - 0.35, 1.12), (0.14, 2.62, 0.54), M_SOFA)
    add_box("garden_sala", (sx + 1.72, sy - 1.20, 1.06), (0.14, 0.42, 0.36), M_BLANKET_T, (0, -0.18, 0.12))

    # Center Low Teak Tea Table + Teak Tray + Ceramic Teapot + 3 Teacups!
    tx_s, ty_s = sx - 0.25, sy - 0.25
    add_box("garden_sala", (tx_s, ty_s, 0.64), (1.16, 1.16, 0.08), M_OAK)
    for dlx in (-0.46, 0.46):
        for dly in (-0.46, 0.46):
            add_box("garden_sala", (tx_s + dlx, ty_s + dly, 0.48), (0.08, 0.08, 0.30), M_TEAK_DARK)
    add_box("garden_sala", (tx_s, ty_s, 0.70), (0.64, 0.48, 0.03), M_TEAK_DARK)                 # Serving tray
    add_sphere("garden_sala", (tx_s - 0.06, ty_s + 0.02, 0.80), 0.11, M_CERAMIC, (1.1, 1.1, 0.85)) # Teapot body
    add_cyl("garden_sala", (tx_s - 0.06, ty_s + 0.02, 0.90), 0.05, 0.04, M_RUNNER_GOLD, segs=8)    # Teapot lid
    for cx_o, cy_o in [(0.16, 0.10), (0.18, -0.10), (-0.18, -0.14)]:
        add_cyl("garden_sala", (tx_s + cx_o, ty_s + cy_o, 0.755), 0.045, 0.075, M_CERAMIC, segs=8) # Teacups

    # Warm Hanging Pendant Lantern under Sala Center Ceiling (z=2.76)
    add_cyl("garden_sala", (sx, sy, 3.10), 0.025, 0.56, M_BRONZE, segs=6)
    add_cyl("garden_sala", (sx, sy, 2.74), 0.18, 0.28, M_LAMP_GLOW, segs=8)
    add_cyl("garden_sala", (sx, sy, 2.90), 0.24, 0.06, M_BRONZE, segs=8)
    add_cyl("garden_sala", (sx, sy, 2.58), 0.21, 0.05, M_BRONZE, segs=8)

    # 2-Tier Sculpted Thai Hip Roof + Ridge Trim + Golden Lotus Finial
    f_hip = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    v_s1 = [(sx-3.25,sy-3.25,3.16),(sx+3.25,sy-3.25,3.16),(sx+3.25,sy+3.25,3.16),(sx-3.25,sy+3.25,3.16),
            (sx-1.52,sy-1.52,4.24),(sx+1.52,sy-1.52,4.24),(sx+1.52,sy+1.52,4.24),(sx-1.52,sy+1.52,4.24)]
    add_bmesh_poly("garden_sala", v_s1, f_hip, M_ROOF_TILE)
    # Recessed clerestory vent strip between tiers
    add_box("garden_sala", (sx, sy, 4.22), (2.78, 2.78, 0.22), M_TEAK_DARK)
    v_s2 = [(sx-1.88,sy-1.88,4.30),(sx+1.88,sy-1.88,4.30),(sx+1.88,sy+1.88,4.30),(sx-1.88,sy+1.88,4.30),
            (sx-0.18,sy-0.18,5.12),(sx+0.18,sy-0.18,5.12),(sx+0.18,sy+0.18,5.12),(sx-0.18,sy+0.18,5.12)]
    add_bmesh_poly("garden_sala", v_s2, f_hip, M_ROOF_RIDGE)
    add_cone("garden_sala", (sx, sy, 5.34), 0.16, 0.02, 0.44, M_RUNNER_GOLD, segs=8)              # Thai roof finial!

    # -------------------------------------------------------------------------
    # UPGRADED OCTAGONAL 3-TIER LOTUS FOUNTAIN POND (SE: Blender (21.2, -6.2) -> Three.js (21.2, +6.2))
    # -------------------------------------------------------------------------
    fx, fy = 21.2, -6.2
    # 8-segment Ring Granite Seating Curb (hollow center basin so water sits recessed inside!)
    for k in range(8):
        ang = k * (math.pi / 4.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Wide outer granite seating block (r_mid=2.62, radial depth=0.66, side length=2.24, height=0.48)
        add_box("fountain_pond", (fx + ca * 2.62, fy + sa * 2.62, 0.28), (0.64, 2.26, 0.46), M_GRANITE_BENCH, (0, 0, ang))
        # Polished bevel cap lip on seating bench
        add_box("fountain_pond", (fx + ca * 2.62, fy + sa * 2.62, 0.53), (0.72, 2.34, 0.06), M_CREAM_TRIM, (0, 0, ang))
        # Inner turquoise pool tile wall
        add_box("fountain_pond", (fx + ca * 2.24, fy + sa * 2.24, 0.26), (0.08, 1.90, 0.36), M_POOL_TILE, (0, 0, ang))
    # Recessed pool floor
    add_cyl("fountain_pond", (fx, fy, 0.12), 2.32, 0.08, M_POOL_TILE, segs=8)

    # 8 Underwater Emissive Cyan-Turquoise LED Uplight Capsules around center pedestal
    for k in range(8):
        ang = k * (math.pi / 4.0) + math.pi / 8.0
        add_cyl("fountain_pond", (fx + math.cos(ang) * 1.38, fy + math.sin(ang) * 1.38, 0.38), 0.10, 0.08, M_FOUNTAIN_LED, segs=8)

    # Center Sculpted 3-Tier Lotus Fountain Pedestal & Scalloped Petals
    add_cyl("fountain_pond", (fx, fy, 0.52), 0.62, 0.72, M_STONE, segs=8)                         # Base plinth
    add_cone("fountain_pond", (fx, fy, 0.96), 0.56, 1.18, 0.30, M_LOTUS_PETAL, segs=12)           # Tier 1 bowl
    add_cyl("fountain_pond", (fx, fy, 1.09), 1.06, 0.05, M_FOUNTAIN_W, segs=12)                   # Tier 1 water
    for k in range(8):
        ang = k * (math.pi / 4.0)
        add_box("fountain_pond", (fx + math.cos(ang) * 1.08, fy + math.sin(ang) * 1.08, 1.02),
                (0.28, 0.44, 0.18), M_LOTUS_PETAL, (0, 0.55, ang))
    add_cyl("fountain_pond", (fx, fy, 1.36), 0.34, 0.52, M_CREAM_TRIM, segs=8)                    # Mid stem
    add_cone("fountain_pond", (fx, fy, 1.68), 0.34, 0.76, 0.24, M_LOTUS_PETAL, segs=12)           # Tier 2 bowl
    add_cyl("fountain_pond", (fx, fy, 1.79), 0.66, 0.04, M_FOUNTAIN_W, segs=12)                   # Tier 2 water
    for k in range(8):
        ang = k * (math.pi / 4.0) + math.pi / 8.0
        add_box("fountain_pond", (fx + math.cos(ang) * 0.68, fy + math.sin(ang) * 0.68, 1.74),
                (0.20, 0.30, 0.14), M_LOTUS_PETAL, (0, 0.50, ang))
    add_cyl("fountain_pond", (fx, fy, 2.04), 0.18, 0.48, M_CREAM_TRIM, segs=8)                    # Top nozzle stem
    add_cone("fountain_pond", (fx, fy, 2.38), 0.22, 0.04, 0.38, M_RUNNER_GOLD, segs=8)            # Golden Lotus Bud Apex!

    # Exterior Shrubs
    for sx_p, sy_p in [(-15.8,-8.8),(-15.8,-11.2),(-15.8,8.8),(-15.8,11.2),(15.8,-11.2),(15.8,11.2),
                       (26.0,-14.5),(26.0,14.5),(-26.0,11.5),(-26.0,-11.5),(17.6,-6.2),(24.8,-6.2)]:
        add_sphere("ext_greenery", (sx_p, sy_p, 0.52), 0.72, M_PLANT_LEAF, (1.2, 1.2, 0.74))

# =============================================================================
# 2. EXPANDED 28x24m VILLA STRUCTURE, G7, WC, STAIRS, SPLIT PANORAMIC LIFT & ROOF
# =============================================================================
Z1 = 0.35
Z2 = 4.20
BAY_XS = [-12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0]

def build_villa_structure():
    # Floor 1 Slab + Zone Flooring
    add_box("f1_slab", (0.0, 0.0, 0.175), (33.2, 25.6, 0.35), M_FLOOR_STONE)
    add_box("f1_slab", (0.0, -8.0, 0.355), (27.6, 7.6, 0.012), M_FLOOR_WOOD)         # Warm oak South wing bedrooms
    add_box("f1_slab", (8.8,  5.2, 0.355), (10.0, 13.0, 0.012), M_FLOOR_WOOD)        # Wellness & Dining Hall G2 wood
    add_box("f1_slab", (-0.3, 8.6, 0.355), (7.6,  6.6, 0.012), M_TILE_KITCHEN)       # Service Zone G7 commercial tile
    add_box("f1_slab", (0.5,  3.5, 0.355), (5.2,  2.9, 0.012), M_TILE_BATH)          # Common UD Restrooms G8-WC tile

    # Front & Rear 1:12 Accessibility Ramps + Dual Chrome Handrails
    v_fr = [(-19.8,-5.0,0.08),(-16.6,-5.0,0.35),(-16.6,-2.6,0.35),(-19.8,-2.6,0.08),
            (-19.8,-5.0,0.0),(-16.6,-5.0,0.0),(-16.6,-2.6,0.0),(-19.8,-2.6,0.0)]
    add_bmesh_poly("f1_ramps", v_fr, [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)], M_FLOOR_STONE)
    v_rr = [(16.6,-1.4,0.35),(19.8,-1.4,0.08),(19.8,1.4,0.08),(16.6,1.4,0.35),
            (16.6,-1.4,0.0),(19.8,-1.4,0.0),(19.8,1.4,0.0),(16.6,1.4,0.0)]
    add_bmesh_poly("f1_ramps", v_rr, [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)], M_FLOOR_STONE)
    for hy in (-4.92, -2.68):
        add_box("f1_handrails", (-18.2, hy, 1.02), (3.3, 0.05, 0.05), M_CHROME, (0, -0.084, 0))
        for hx in (-19.6, -18.2, -16.8):
            add_cyl("f1_handrails", (hx, hy, 0.56), 0.025, 0.90, M_CHROME, segs=6)
    for hy in (-1.32, 1.32):
        add_box("f1_handrails", (18.2, hy, 1.02), (3.3, 0.05, 0.05), M_CHROME, (0, 0.084, 0))
        for hx in (16.8, 18.2, 19.6):
            add_cyl("f1_handrails", (hx, hy, 0.56), 0.025, 0.90, M_CHROME, segs=6)

    # F1 Canopy + Veranda Columns + Soffit Downlights
    add_box("f1_front_canopy", (-0.2, 0.0, 3.78), (34.4, 24.8, 0.26), M_TEAK_DARK)
    for cx in (-16.2, 16.0):
        for cy in (-11.2, -5.6, 5.6, 11.2):
            add_box("f1_teak_cols", (cx, cy, 1.98), (0.28, 0.28, 3.30), M_TEAK)
            add_box("ext_facade_f1", (cx, cy, 0.22), (0.46, 0.46, 0.36), M_STONE)
    for ly in (-9.0, -3.0, 3.0, 9.0):
        add_cyl("f1_front_canopy", (-15.6, ly, 3.63), 0.16, 0.04, M_SOFFIT_LIGHT, segs=8)
        add_cyl("f1_front_canopy", ( 15.4, ly, 3.63), 0.16, 0.04, M_SOFFIT_LIGHT, segs=8)

    # FLOOR 1 PIERCED EXTERIOR WALLS (All window frames/hoods/curtains routed into f1_window_trim!)
    f1_south_wins = [(bx, 2.20, 0.85, 2.40, 'win_curtain') for bx in BAY_XS]
    add_pierced_wall("f1_walls", "f1_window_glow", "f1_window_trim", "f1_window_trim", 'x', -12.0, -14.0, 14.0, Z1, 3.65, 0.24, f1_south_wins, out_dir=-1.0)
    f1_north_wins = [
        (-11.4, 2.4, 0.80, 2.45, 'win_curtain'),  # Rehab G4
        ( -7.2, 2.4, 0.80, 2.45, 'win_curtain'),  # Rehab G4
        ( -0.3, 1.4, 0.00, 2.25, 'door_service'), # Dedicated Back-of-House Service Door G7!
        (  2.1, 1.4, 1.25, 2.25, 'win_plain'),    # Kitchen G7 vent window
        (  6.8, 2.6, 0.80, 2.45, 'win_plain'),    # Wellness Hall G2
        ( 11.0, 2.6, 0.80, 2.45, 'win_plain'),    # Wellness Hall G2
    ]
    add_pierced_wall("f1_walls", "f1_window_glow", "f1_window_trim", "f1_window_trim", 'x', 12.0, -14.0, 14.0, Z1, 3.65, 0.24, f1_north_wins, out_dir=1.0)
    f1_west_open = [(-8.2, 2.1, 0.85, 2.40, 'win_curtain'), (0.8, 6.2, 0.0, 2.85, 'door_glass'), (8.6, 2.4, 0.80, 2.45, 'win_plain')]
    add_pierced_wall("f1_walls", "f1_glass_frames", "f1_window_trim", "f1_window_trim", 'y', -14.0, -12.0, 12.0, Z1, 3.65, 0.24, f1_west_open, out_dir=-1.0)
    f1_east_open = [(-8.2, 2.1, 0.85, 2.40, 'win_curtain'), (4.2, 10.4, 0.0, 2.85, 'door_glass')]
    add_pierced_wall("f1_walls", "f1_glass_frames", "f1_window_trim", "f1_window_trim", 'y', 14.0, -12.0, 12.0, Z1, 3.65, 0.24, f1_east_open, out_dir=1.0)

    # FLOOR 1 INTERIOR PARTITIONS (7 South Bedrooms + G4 Rehab + G7 Service + G8-WC Common UD Restrooms)
    for ix in [-10.0, -6.0, -2.0, 2.0, 6.0, 10.0]:
        add_box("f1_partitions", (ix, -8.1, Z1 + 1.62), (0.16, 7.6, 3.24), M_STUCCO)
    cor_doors = [(bx + 1.15, 1.15, 0.0, 2.18, 'door_gap') for bx in BAY_XS]
    cur_x = -13.9
    for (dc, dw, _, dh, _) in cor_doors:
        x0, x1 = dc - dw * 0.5, dc + dw * 0.5
        if x0 > cur_x:
            add_box("f1_partitions", (0.5*(cur_x+x0), -4.2, Z1 + 1.62), (x0 - cur_x, 0.16, 3.24), M_STUCCO)
        add_box("f1_partitions", (dc, -4.2, Z1 + dh + 0.53), (dw, 0.16, 1.06), M_STUCCO)
        cur_x = x1
    if cur_x < 13.9:
        add_box("f1_partitions", (0.5*(cur_x+13.9), -4.2, Z1 + 1.62), (13.9 - cur_x, 0.16, 3.24), M_STUCCO)

    # G4 Rehab Room South & East Divider (x=-13.9..-4.2, y=5.2..12.0; doorway at x=-6.0..-4.4)
    add_box("f1_partitions", (-10.0, 5.2, Z1 + 1.62), (7.8, 0.16, 3.24), M_STUCCO)
    add_box("f1_partitions", (-4.2, 8.6, Z1 + 1.62), (0.16, 6.8, 3.24), M_STUCCO)

    # G7 Back-of-House Service Zone Walls (x=-4.2..+3.6, y=5.2..12.0)
    # South wall (x=-4.2..+2.2 solid + 1.4m service doorway at x=+2.2..+3.6)
    add_box("f1_partitions", (-1.0, 5.2, Z1 + 1.62), (6.4, 0.16, 3.24), M_STUCCO)
    add_box("f1_partitions", ( 2.9, 5.2, Z1 + 2.72), (1.4, 0.16, 1.04), M_STUCCO)
    # East wall facing Wellness Hall (x=+3.6) with 1.8m Food Pass-Through Serving Hatch (y=6.8..8.6)!
    add_box("f1_partitions", (3.6, 6.0, Z1 + 1.62), (0.16, 1.6, 3.24), M_STUCCO)
    add_box("f1_partitions", (3.6, 10.3, Z1 + 1.62), (0.16, 3.4, 3.24), M_STUCCO)
    add_box("f1_partitions", (3.6, 7.7, Z1 + 0.46), (0.16, 1.8, 0.92), M_STUCCO)     # Hatch lower wall
    add_box("f1_partitions", (3.6, 7.7, Z1 + 2.70), (0.16, 1.8, 1.08), M_STUCCO)     # Hatch header
    # Internal Laundry / Kitchen partial divider inside G7 (x=-0.3, y=5.2..9.6)
    add_box("f1_partitions", (-0.3, 7.4, Z1 + 1.35), (0.14, 4.4, 2.70), M_STUCCO)

    # G8-WC 2 Common UD Restrooms behind Panoramic Elevator (x=-2.2..+3.2, y=2.0..5.0)
    add_box("f1_partitions", (0.5, 2.0, Z1 + 1.35), (5.4, 0.14, 2.70), M_STUCCO)     # South wall behind lift/stairs
    add_box("f1_partitions", (0.5, 3.5, Z1 + 1.35), (0.14, 3.0, 2.70), M_STUCCO)     # Center divider (WC1 | WC2)
    # West wall of WC1 (x=-2.2) with 1.05m pocket doorway at y=2.2..3.25
    add_box("f1_partitions", (-2.2, 4.15, Z1 + 1.35), (0.14, 1.70, 2.70), M_STUCCO)
    # East wall of WC2 (x=+3.2) with 1.05m pocket doorway at y=2.2..3.25
    add_box("f1_partitions", ( 3.2, 4.15, Z1 + 1.35), (0.14, 1.70, 2.70), M_STUCCO)

    # -------------------------------------------------------------------------
    # MAIN & EMERGENCY U-TURN STAIRCASE (f1_stairs: x=+1.8..+4.6, y=-1.4..+1.8, Z1=0.35 -> Z2=4.20)
    # -------------------------------------------------------------------------
    # Flight 1 (West run x=1.95..3.15, 10 steps going North from y=-1.15 -> +0.65, z=0.35 -> 2.28)
    n_steps = 10
    rise1 = (2.28 - Z1) / n_steps
    for s in range(n_steps):
        sy_t = -1.15 + s * 0.19
        sz_t = Z1 + (s + 1) * rise1
        add_box("f1_stairs", (2.55, sy_t, sz_t - 0.04), (1.18, 0.21, 0.08), M_TEAK)
        add_box("f1_stairs", (2.55, sy_t - 0.09, sz_t - rise1 * 0.5), (1.16, 0.04, rise1), M_CREAM_TRIM)
    # Mid-Landing (x=1.88..4.52, y=+0.76..+1.74, z=2.28)
    add_box("f1_stairs", (3.20, 1.25, 2.22), (2.66, 1.02, 0.14), M_TEAK)
    add_box("f1_stairs", (3.20, 1.72, 1.15), (2.66, 0.10, 2.10), M_STUCCO)
    # Flight 2 (East run x=3.28..4.48, 10 steps going South from y=+0.65 -> -1.15, z=2.28 -> 4.20)
    rise2 = (Z2 - 2.28) / n_steps
    for s in range(n_steps):
        sy_t = 0.65 - s * 0.19
        sz_t = 2.28 + (s + 1) * rise2
        add_box("f1_stairs", (3.88, sy_t, sz_t - 0.04), (1.18, 0.21, 0.08), M_TEAK)
        add_box("f1_stairs", (3.88, sy_t + 0.09, sz_t - rise2 * 0.5), (1.16, 0.04, rise2), M_CREAM_TRIM)
    # Staircase Structural Stringers & Chrome Handrails
    add_box("f1_stairs", (1.92, -0.25, 2.15), (0.06, 2.15, 0.06), M_CHROME, (0.76, 0, 0))
    add_box("f1_stairs", (3.22, -0.25, 2.15), (0.06, 2.15, 0.06), M_CHROME, (0.76, 0, 0))
    add_box("f1_stairs", (4.50, -0.25, 4.05), (0.06, 2.15, 0.06), M_CHROME, (-0.76, 0, 0))
    add_box("f1_stairs", (3.22, -0.25, 4.05), (0.06, 2.15, 0.06), M_CHROME, (-0.76, 0, 0))
    # Glass & Bronze Guard Enclosure on East outer flank of staircase
    add_box("f1_stairs", (4.58, 0.2, 2.20), (0.05, 3.16, 3.70), M_GLASS)

    # -------------------------------------------------------------------------
    # FLOOR 2 SLAB (4 Non-Overlapping Slabs framing UNIFIED Lift+Stair Core Hole x=[-1.6, +4.6], y=[-1.4, +1.8]!)
    # -------------------------------------------------------------------------
    add_box("f2_slab", (-8.7,  0.0, 4.06), (14.2, 25.6, 0.28), M_FLOOR_STONE)        # West (-15.8..-1.6)
    add_box("f2_slab", (10.2,  0.0, 4.06), (11.2, 25.6, 0.28), M_FLOOR_STONE)        # East (+4.6..+15.8)
    add_box("f2_slab", ( 1.5, -7.1, 4.06), ( 6.2, 11.4, 0.28), M_FLOOR_STONE)        # South center (-1.6..+4.6, -12.8..-1.4)
    add_box("f2_slab", ( 1.5,  7.3, 4.06), ( 6.2, 11.0, 0.28), M_FLOOR_STONE)        # North center (-1.6..+4.6, +1.8..+12.8)
    add_box("f2_slab", ( 0.0, -8.0, 4.205), (27.6, 7.8, 0.012), M_FLOOR_WOOD)
    add_box("f2_slab", ( 0.0,  8.0, 4.205), (27.6, 7.8, 0.012), M_FLOOR_WOOD)

    # F2 Glass & Teak Safety Guardrail around Floor 2 Stairwell Opening (x=+1.7..+4.6, y=-1.4..+1.8; open South-East exit!)
    add_box("f2_furn_common", (3.20, 1.80, Z2 + 0.52), (2.96, 0.05, 1.02), M_GLASS)
    add_box("f2_furn_common", (3.20, 1.80, Z2 + 1.04), (3.00, 0.09, 0.07), M_TEAK)
    add_box("f2_furn_common", (4.60, 0.20, Z2 + 0.52), (0.05, 3.20, 1.02), M_GLASS)
    add_box("f2_furn_common", (4.60, 0.20, Z2 + 1.04), (0.09, 3.24, 0.07), M_TEAK)
    add_box("f2_furn_common", (2.45, -1.40, Z2 + 0.52), (1.46, 0.05, 1.02), M_GLASS) # Guards lower flight 1
    add_box("f2_furn_common", (2.45, -1.40, Z2 + 1.04), (1.50, 0.09, 0.07), M_TEAK)

    # F2 Slab Cornice, Glass Balcony Balustrades & Teak Louvers
    add_box("f2_facade_detail", (0.0, -12.82, 4.06), (31.7, 0.12, 0.30), M_CREAM_TRIM)
    add_box("f2_facade_detail", (0.0,  12.82, 4.06), (31.7, 0.12, 0.30), M_CREAM_TRIM)
    add_box("f2_facade_detail", (-15.82, 0.0, 4.06), (0.12, 25.7, 0.30), M_CREAM_TRIM)
    add_box("f2_facade_detail", ( 15.82, 0.0, 4.06), (0.12, 25.7, 0.30), M_CREAM_TRIM)
    for bx_bal in (-15.65, 15.65):
        add_box("f2_facade_detail", (bx_bal, 0.0, 4.72), (0.05, 24.4, 0.94), M_GLASS)
        add_box("f2_facade_detail", (bx_bal, 0.0, 5.22), (0.11, 24.6, 0.09), M_TEAK)
        for ly in (-11.0, -7.2, -3.6, 3.6, 7.2, 11.0):
            add_box("f2_window_trim", (bx_bal, ly, 5.95), (0.14, 0.14, 3.50), M_TEAK_DARK)

    # FLOOR 2 PIERCED EXTERIOR WALLS (All window frames/hoods/curtains routed into f2_window_trim!)
    f2_wing_wins = [(bx, 2.20, 0.85, 2.40, 'win_curtain') for bx in BAY_XS]
    add_pierced_wall("f2_walls", "f2_window_glow", "f2_window_trim", "f2_window_trim", 'x', -12.0, -14.0, 14.0, Z2, 7.70, 0.24, f2_wing_wins, out_dir=-1.0)
    add_pierced_wall("f2_walls", "f2_window_glow", "f2_window_trim", "f2_window_trim", 'x',  12.0, -14.0, 14.0, Z2, 7.70, 0.24, f2_wing_wins, out_dir=1.0)
    f2_side_open = [(-8.2, 2.1, 0.85, 2.40, 'win_curtain'), (0.0, 6.2, 0.0, 2.75, 'door_glass'), (8.2, 2.1, 0.85, 2.40, 'win_curtain')]
    add_pierced_wall("f2_walls", "f2_glass_frames", "f2_window_trim", "f2_window_trim", 'y', -14.0, -12.0, 12.0, Z2, 7.70, 0.24, f2_side_open, out_dir=-1.0)
    add_pierced_wall("f2_walls", "f2_glass_frames", "f2_window_trim", "f2_window_trim", 'y',  14.0, -12.0, 12.0, Z2, 7.70, 0.24, f2_side_open, out_dir=1.0)

    # FLOOR 2 INTERIOR PARTITIONS (7 South Rooms + 7 North Rooms)
    for ix in [-10.0, -6.0, -2.0, 2.0, 6.0, 10.0]:
        add_box("f2_partitions", (ix, -8.0, Z2 + 1.70), (0.16, 7.8, 3.40), M_STUCCO)
        add_box("f2_partitions", (ix,  8.0, Z2 + 1.70), (0.16, 7.8, 3.40), M_STUCCO)
    for cy_cor in (-4.0, 4.0):
        cur_x = -13.9
        for (dc, dw, _, dh, _) in cor_doors:
            x0, x1 = dc - dw * 0.5, dc + dw * 0.5
            if x0 > cur_x:
                add_box("f2_partitions", (0.5*(cur_x+x0), cy_cor, Z2 + 1.70), (x0 - cur_x, 0.16, 3.40), M_STUCCO)
            add_box("f2_partitions", (dc, cy_cor, Z2 + dh + 0.61), (dw, 0.16, 1.22), M_STUCCO)
            cur_x = x1
        if cur_x < 13.9:
            add_box("f2_partitions", (0.5*(cur_x+13.9), cy_cor, Z2 + 1.70), (13.9 - cur_x, 0.16, 3.40), M_STUCCO)

    # -------------------------------------------------------------------------
    # SPLIT PANORAMIC 2-STORY ELEVATOR SHAFT (lift_shaft_f1 + lift_shaft_f2)
    # + 4 SEPARATE ANIMATED STAINLESS SLIDING DOORS (lift_door_f1_l/r, lift_door_f2_l/r)
    # -------------------------------------------------------------------------
    lx0, lx1, ly0, ly1 = -1.6, 1.6, -1.4, 1.8

    def build_lift_tier(shaft_grp, door_l_grp, door_r_grp, z0, z1, zf):
        h_seg = z1 - z0
        zc = 0.5 * (z0 + z1)
        for px in (lx0, lx1):
            for py in (ly0, ly1):
                add_box(shaft_grp, (px, py, zc), (0.16, 0.16, h_seg), M_BRONZE)
        for hz in (z0 + 0.06, z1 - 0.06):
            add_box(shaft_grp, (0.0, ly0, hz), (3.32, 0.16, 0.14), M_BRONZE)
            add_box(shaft_grp, (0.0, ly1, hz), (3.32, 0.16, 0.14), M_BRONZE)
            add_box(shaft_grp, (lx0, 0.2, hz), (0.16, 3.32, 0.14), M_BRONZE)
            add_box(shaft_grp, (lx1, 0.2, hz), (0.16, 3.32, 0.14), M_BRONZE)
        # Clear panoramic glass enclosure on W, E, N faces
        add_box(shaft_grp, (lx0, 0.2, zc), (0.04, 3.04, h_seg - 0.18), M_GLASS)
        add_box(shaft_grp, (lx1, 0.2, zc), (0.04, 3.04, h_seg - 0.18), M_GLASS)
        add_box(shaft_grp, (0.0, ly1, zc), (3.04, 0.04, h_seg - 0.18), M_GLASS)
        # Fixed brushed-steel side jambs (x=-1.53..-0.77 and +0.77..+1.53 -> pockets for sliding doors!)
        add_box(shaft_grp, (-1.15, ly0, zf + 1.25), (0.76, 0.12, 2.50), M_STEEL_LIFT)
        add_box(shaft_grp, ( 1.15, ly0, zf + 1.25), (0.76, 0.12, 2.50), M_STEEL_LIFT)
        # Upper bronze transom header + LED housing frame (Dynamic CanvasTexture LED plaque mounts in front!)
        add_box(shaft_grp, ( 0.0,  ly0, zf + 2.52), (1.56, 0.14, 0.44), M_BRONZE)
        # Tactile UD call-button panel on right jamb
        add_box(shaft_grp, ( 1.06, ly0 - 0.07, zf + 1.08), (0.16, 0.05, 0.34), M_BRONZE)
        add_box(shaft_grp, ( 1.06, ly0 - 0.095, zf + 1.14), (0.055, 0.03, 0.055), M_LAMP_GLOW)
        add_box(shaft_grp, ( 1.06, ly0 - 0.095, zf + 1.02), (0.055, 0.03, 0.055), M_LAMP_GLOW)

        # SEPARATE ANIMATED SLIDING DOOR LEAVES (shift ±0.64m along X in Three.js -> 1.30m clear opening!)
        # Left door leaf (spans x=-0.69..-0.01 when closed)
        add_box(door_l_grp, (-0.35, ly0 - 0.02, zf + 1.12), (0.68, 0.05, 2.22), M_CHROME)
        add_box(door_l_grp, (-0.03, ly0 - 0.03, zf + 1.12), (0.04, 0.06, 2.22), M_BRONZE)
        add_box(door_l_grp, (-0.28, ly0 - 0.025, zf + 1.38), (0.14, 0.06, 0.92), M_GLASS)
        # Right door leaf (spans x=+0.01..+0.69 when closed)
        add_box(door_r_grp, ( 0.35, ly0 - 0.02, zf + 1.12), (0.68, 0.05, 2.22), M_CHROME)
        add_box(door_r_grp, ( 0.03, ly0 - 0.03, zf + 1.12), (0.04, 0.06, 2.22), M_BRONZE)
        add_box(door_r_grp, ( 0.28, ly0 - 0.025, zf + 1.38), (0.14, 0.06, 0.92), M_GLASS)

    build_lift_tier("lift_shaft_f1", "lift_door_f1_l", "lift_door_f1_r", Z1, 4.10, Z1)
    build_lift_tier("lift_shaft_f2", "lift_door_f2_l", "lift_door_f2_r", 4.10, 7.68, Z2)

    # ANIMATED MOVING ELEVATOR CAB (Separate GLB Object at Z1=0.35 -> Three.js animates Y += 0..3.85m!)
    cz = Z1 + 0.03
    add_box("lift_cab_moving", (0.0, 0.2, cz), (2.68, 2.68, 0.08), M_OAK)                        # Warm oak cab floor
    add_box("lift_cab_moving", (0.0, 0.2, cz + 2.38), (2.68, 2.68, 0.12), M_STEEL_LIFT)          # Cab roof
    add_box("lift_cab_moving", (0.0, 0.2, cz + 2.30), (2.16, 2.16, 0.05), M_SOFFIT_LIGHT)        # Warm glowing cab ceiling
    add_box("lift_cab_moving", (-1.30, 0.2, cz + 1.18), (0.04, 2.55, 2.24), M_GLASS)
    add_box("lift_cab_moving", ( 1.30, 0.2, cz + 1.18), (0.04, 2.55, 2.24), M_GLASS)
    add_box("lift_cab_moving", ( 0.0,  1.50, cz + 1.18), (2.55, 0.05, 2.24), M_GLASS)
    add_box("lift_cab_moving", (0.0, 1.44, cz + 1.45), (1.75, 0.04, 1.15), M_MIRROR)
    add_cyl("lift_cab_moving", (0.0, 1.38, cz + 0.92), 0.028, 2.20, M_CHROME, segs=6, rot=(0, math.pi/2, 0))
    add_cyl("lift_cab_moving", (-1.18, 0.2, cz + 0.92), 0.028, 2.10, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
    add_cyl("lift_cab_moving", ( 1.18, 0.2, cz + 0.92), 0.028, 2.10, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
    add_box("lift_cab_moving", (1.22, -0.65, cz + 1.18), (0.06, 0.28, 0.72), M_BRONZE)
    add_box("lift_cab_moving", (1.18, -0.65, cz + 1.32), (0.04, 0.16, 0.16), M_SCREEN)

    # CLEAN 2-TIER THAI-MODERN ROOF
    grp = "roof_villa_clean"
    add_box(grp, (0.0, 0.0, 7.76), (34.4, 28.4, 0.18), M_TEAK_DARK)
    add_box(grp, (0.0, -14.22, 7.82), (34.6, 0.12, 0.20), M_CREAM_TRIM)
    add_box(grp, (0.0,  14.22, 7.82), (34.6, 0.12, 0.20), M_CREAM_TRIM)
    add_box(grp, (-17.22, 0.0, 7.82), (0.12, 28.6, 0.20), M_CREAM_TRIM)
    add_box(grp, ( 17.22, 0.0, 7.82), (0.12, 28.6, 0.20), M_CREAM_TRIM)

    v_hip = [(-17.4,-14.4,7.86),(17.4,-14.4,7.86),(17.4,14.4,7.86),(-17.4,14.4,7.86),
             (-14.6,-10.2,9.70),(14.6,-10.2,9.70),(14.6,10.2,9.70),(-14.6,10.2,9.70)]
    f_hip = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    add_bmesh_poly(grp, v_hip, f_hip, M_ROOF_TILE)

    x0, x1, hw, ze, zr, th = -17.6, 17.6, 6.8, 8.65, 12.05, 0.24
    v_main = [(x0,-hw,ze),(x0,0,zr),(x0,hw,ze),(x0,hw,ze-th),(x0,0,zr-th),(x0,-hw,ze-th),
              (x1,-hw,ze),(x1,0,zr),(x1,hw,ze),(x1,hw,ze-th),(x1,0,zr-th),(x1,-hw,ze-th)]
    f_main = [(0,1,4,5),(1,2,3,4),(6,11,10,7),(7,10,9,8),(0,6,7,1),(1,7,8,2),(5,4,10,11),(4,3,9,10),(0,5,11,6),(2,8,9,3)]
    add_bmesh_poly(grp, v_main, f_main, M_ROOF_TILE)
    add_box(grp, (0.0, 0.0, zr + 0.05), (x1 - x0 + 0.20, 0.38, 0.22), M_ROOF_RIDGE)
    for gx, ds in [(x0 + 0.32, -1.0), (x1 - 0.32, 1.0)]:
        v_tri = [(gx,-5.8,8.95),(gx,5.8,8.95),(gx,0,zr-0.36),(gx-ds*0.18,-5.8,8.95),(gx-ds*0.18,5.8,8.95),(gx-ds*0.18,0,zr-0.36)]
        add_bmesh_poly(grp, v_tri, [(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)], M_CREAM_TRIM)
        for ky in [-3.6,-2.7,-1.8,-0.9,0.0,0.9,1.8,2.7,3.6]:
            max_z = zr - 0.48 - (abs(ky)/hw)*(zr - ze)
            h_s = max(0.26, max_z - 9.05)
            add_box(grp, (gx + ds * 0.04, ky, 9.05 + h_s * 0.5), (0.06, 0.18, h_s), M_TEAK_DARK)

    hwx, wy0, wy1, wze, wzr = 7.4, 4.6, 13.8, 8.55, 10.85
    v_w = [(-hwx,wy0,wze),(0,wy0,wzr),(hwx,wy0,wze),(hwx,wy0,wze-th),(0,wy0,wzr-th),(-hwx,wy0,wze-th),
           (-hwx,wy1,wze),(0,wy1,wzr),(hwx,wy1,wze),(hwx,wy1,wze-th),(0,wy1,wzr-th),(-hwx,wy1,wze-th)]
    add_bmesh_poly(grp, v_w, f_main, M_ROOF_TILE)
    add_box(grp, (0.0, 0.5*(wy0+wy1), wzr + 0.05), (0.34, wy1 - wy0 + 0.15, 0.20), M_ROOF_RIDGE)
    for lx in [-15.8, -8.0, 0.0, 8.0, 15.8]:
        add_cyl(grp, (lx, -13.2, 7.64), 0.18, 0.04, M_SOFFIT_LIGHT, segs=8)
        add_cyl(grp, (lx,  13.2, 7.64), 0.18, 0.04, M_SOFFIT_LIGHT, segs=8)

# =============================================================================
# 3. ULTRA-DETAILED BEDROOM SUITE (ALL 21 ROOMS = 30 BEDS + APPLIANCES + UD BATH)
# =============================================================================
def add_detailed_bed(grp, x, y, z, rot_z=0.0, alt_color=False, wide=False):
    c, s = math.cos(rot_z), math.sin(rot_z)
    def p(dx, dy, dz):
        return (x + dx * c - dy * s, y + dx * s + dy * c, z + dz)
    bw = 1.38 if wide else 1.12
    b_mat = M_BLANKET_T if alt_color else M_BLANKET_G
    add_box(grp, p(0, 0, 0.22), (bw, 2.08, 0.24), M_TEAK, (0, 0, rot_z))
    add_box(grp, p(0, -1.00, 0.68), (bw + 0.08, 0.12, 1.06), M_TEAK_DARK, (0, 0, rot_z))
    add_box(grp, p(0, -0.92, 0.72), (bw - 0.12, 0.06, 0.72), M_SOFA, (0, 0, rot_z))
    add_box(grp, p(0, 0.03, 0.45), (bw - 0.08, 1.96, 0.24), M_LINEN, (0, 0, rot_z))
    add_box(grp, p(0, 0.36, 0.58), (bw - 0.04, 1.18, 0.08), b_mat, (0, 0, rot_z))
    add_box(grp, p(0, 0.78, 0.625), (bw - 0.02, 0.36, 0.03), M_RUNNER_GOLD, (0, 0, rot_z))
    px_off = 0.30 if wide else 0.24
    add_box(grp, p(-px_off, -0.66, 0.64), (0.46, 0.34, 0.15), M_PILLOW, (0, 0, rot_z))
    add_box(grp, p( px_off, -0.66, 0.64), (0.46, 0.34, 0.15), M_PILLOW, (0, 0, rot_z))
    ns_x = bw * 0.5 + 0.30
    add_box(grp, p(ns_x, -0.74, 0.28), (0.48, 0.46, 0.56), M_OAK, (0, 0, rot_z))
    add_cyl(grp, p(ns_x, -0.74, 0.69), 0.12, 0.24, M_LAMP_GLOW, segs=8)
    add_box(grp, p(ns_x, -0.96, 0.92), (0.12, 0.04, 0.16), M_EMERGENCY, (0, 0, rot_z))

def add_ensuite_ud_bathroom(grp, bx, y_cor, z, sign_y):
    x0, x1 = bx - 1.90, bx + 0.25
    cx = 0.5 * (x0 + x1)
    y_in = y_cor + sign_y * 2.15
    cy = 0.5 * (y_cor + y_in)
    add_box(grp, (cx, cy, z + 0.015), (2.15, 2.15, 0.03), M_TILE_BATH)
    add_box(grp, (cx, y_in, z + 0.95), (2.15, 0.10, 1.90), M_STUCCO)
    add_box(grp, (cx, y_in, z + 1.915), (2.17, 0.11, 0.03), M_CUT_CAP)
    add_box(grp, (x1, y_cor + sign_y * 0.55, z + 0.95), (0.10, 1.05, 1.90), M_STUCCO)
    add_box(grp, (x1, y_cor + sign_y * 0.55, z + 1.915), (0.11, 1.07, 0.03), M_CUT_CAP)
    tx, ty = x0 + 0.48, y_cor + sign_y * 0.58
    add_box(grp, (tx, ty - sign_y * 0.22, z + 0.52), (0.42, 0.20, 0.44), M_CERAMIC)
    add_cyl(grp, (tx, ty + sign_y * 0.05, z + 0.22), 0.20, 0.44, M_CERAMIC, segs=8)
    add_cyl(grp, (tx - 0.30, ty + sign_y * 0.08, z + 0.72), 0.022, 0.65, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
    add_cyl(grp, (tx + 0.30, ty + sign_y * 0.08, z + 0.72), 0.022, 0.65, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
    vx, vy = cx + 0.35, y_cor + sign_y * 0.36
    add_box(grp, (vx, vy, z + 0.42), (0.85, 0.46, 0.76), M_OAK)
    add_box(grp, (vx, vy, z + 0.82), (0.88, 0.48, 0.06), M_CERAMIC)
    add_box(grp, (vx, y_cor + sign_y * 0.12, z + 1.38), (0.72, 0.04, 0.68), M_MIRROR)
    add_cyl(grp, (x1 - 0.10, cy, z + 0.92), 0.018, 0.55, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
    shy = y_in - sign_y * 0.58
    add_box(grp, (x0 + 1.15, shy, z + 0.92), (0.04, 0.96, 1.82), M_GLASS)
    add_cyl(grp, (x0 + 0.12, shy, z + 1.48), 0.022, 1.10, M_CHROME, segs=6)
    add_cyl(grp, (x0 + 0.26, shy, z + 1.98), 0.10, 0.04, M_CHROME, segs=8)
    add_box(grp, (x0 + 0.36, y_in - sign_y * 0.26, z + 0.46), (0.56, 0.36, 0.06), M_TEAK)

def add_full_bedroom_suite(grp, bx, is_south, z, is_twin, idx):
    sign_y = -1.0 if is_south else 1.0
    y_cor = -4.20 if (is_south and z < 2.0) else (-4.00 if is_south else 4.00)
    y_win = -11.80 if is_south else 11.80
    rot_in = 0.0 if is_south else math.pi
    add_ensuite_ud_bathroom(grp, bx, y_cor, z, sign_y)
    add_box(grp, (bx, y_win - sign_y * 2.5, z + 0.02), (2.7, 3.2, 0.03), M_RUG)

    if not is_twin:
        add_detailed_bed(grp, bx - 0.72, y_win - sign_y * 2.45, z, rot_z=-math.pi/2, alt_color=(idx % 2 == 1), wide=True)
        add_box(grp, (bx + 1.62, y_win - sign_y * 2.45, z + 0.32), (0.46, 1.85, 0.62), M_TEAK)
        add_box(grp, (bx + 1.78, y_win - sign_y * 2.45, z + 1.28), (0.06, 1.32, 0.78), M_TV_SCREEN)
        add_box(grp, (bx + 1.56, y_win - sign_y * 3.85, z + 0.44), (0.54, 0.56, 0.86), M_SILVER_APP)
        add_box(grp, (bx + 1.72, y_win - sign_y * 2.45, z + 2.42), (0.24, 1.05, 0.30), M_AC_WHITE)
        add_box(grp, (bx + 1.52, y_cor + sign_y * 1.45, z + 1.02), (0.60, 1.30, 2.02), M_OAK)
        add_box(grp, (bx + 1.20, y_cor + sign_y * 1.38, z + 1.05), (0.04, 0.04, 0.32), M_BRONZE)
        add_box(grp, (bx + 1.20, y_cor + sign_y * 1.52, z + 1.05), (0.04, 0.04, 0.32), M_BRONZE)
        add_box(grp, (bx + 0.75, y_win - sign_y * 0.92, z + 0.34), (0.82, 0.80, 0.42), M_ARMCHAIR)
        add_box(grp, (bx + 0.75, y_win - sign_y * 0.62, z + 0.66), (0.82, 0.18, 0.56), M_ARMCHAIR)
        add_cyl(grp, (bx - 0.10, y_win - sign_y * 0.92, z + 0.28), 0.30, 0.54, M_TEAK_DARK, segs=8)
    else:
        add_detailed_bed(grp, bx - 0.95, y_win - sign_y * 1.65, z, rot_z=rot_in, alt_color=False, wide=False)
        add_detailed_bed(grp, bx + 0.95, y_win - sign_y * 1.65, z, rot_z=rot_in, alt_color=True, wide=False)
        add_box(grp, (bx + 1.64, y_win - sign_y * 3.85, z + 0.32), (0.44, 1.55, 0.62), M_TEAK)
        add_box(grp, (bx + 1.78, y_win - sign_y * 3.85, z + 1.26), (0.06, 1.22, 0.72), M_TV_SCREEN)
        add_box(grp, (bx + 1.72, y_win - sign_y * 3.85, z + 2.42), (0.24, 1.05, 0.30), M_AC_WHITE)
        add_box(grp, (bx - 1.56, y_win - sign_y * 3.95, z + 0.44), (0.54, 0.56, 0.86), M_SILVER_APP)
        add_box(grp, (bx + 1.52, y_cor + sign_y * 1.40, z + 1.02), (0.58, 1.35, 2.02), M_OAK)
        add_box(grp, (bx - 0.45, y_win - sign_y * 4.15, z + 0.34), (0.76, 0.76, 0.42), M_ARMCHAIR)
        add_box(grp, (bx - 0.45, y_win - sign_y * 4.44, z + 0.66), (0.76, 0.18, 0.56), M_ARMCHAIR)

# =============================================================================
# 4. UPGRADED COMMON AREAS (LOBBY, SMART DESK, G7 SERVICE, G8-WC, WELLNESS, REHAB, F2)
# =============================================================================
def add_plant(grp, x, y, z, scale=1.0):
    add_cyl(grp, (x, y, z + 0.22 * scale), 0.22 * scale, 0.44 * scale, M_POT, segs=8)
    add_sphere(grp, (x, y, z + 0.68 * scale), 0.34 * scale, M_PLANT_LEAF, (1.0, 1.0, 1.2))
    add_sphere(grp, (x + 0.12 * scale, y - 0.08 * scale, z + 0.94 * scale), 0.24 * scale, M_PLANT_LEAF, (1.1, 0.9, 1.0))

def add_doorway_frame(grp, cx, cy, z, open_angle=0.80):
    add_box(grp, (cx - 0.56, cy, z + 1.08), (0.08, 0.18, 2.16), M_TEAK_DARK)
    add_box(grp, (cx + 0.56, cy, z + 1.08), (0.08, 0.18, 2.16), M_TEAK_DARK)
    add_box(grp, (cx, cy, z + 2.18), (1.20, 0.18, 0.08), M_TEAK_DARK)
    hx, hy = cx - 0.50, cy
    dc, ds = math.cos(open_angle), math.sin(open_angle)
    add_box(grp, (hx + 0.48 * dc, hy + 0.48 * ds, z + 1.06), (0.96, 0.05, 2.10), M_OAK, (0, 0, open_angle))

def add_dining_set_detailed(grp, cx, cy, z):
    add_cyl(grp, (cx, cy, z + 0.74), 0.88, 0.07, M_TEAK, segs=12)
    add_cyl(grp, (cx, cy, z + 0.37), 0.12, 0.74, M_TEAK_DARK, segs=8)
    add_cyl(grp, (cx, cy, z + 0.04), 0.44, 0.06, M_TEAK_DARK, segs=10)
    add_cyl(grp, (cx, cy, z + 0.86), 0.09, 0.18, M_CERAMIC, segs=8)
    add_sphere(grp, (cx, cy, z + 1.01), 0.14, M_PLANT_LEAF)
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        add_cyl(grp, (cx + ca * 0.56, cy + sa * 0.56, z + 0.79), 0.14, 0.025, M_CERAMIC, segs=8)
        add_cyl(grp, (cx + ca * 0.48 - sa * 0.18, cy + sa * 0.48 + ca * 0.18, z + 0.82), 0.045, 0.09, M_RUNNER_GOLD, segs=6)
        px, py = cx + ca * 1.15, cy + sa * 1.15
        add_box(grp, (px, py, z + 0.44), (0.46, 0.46, 0.07), M_SOFA, (0, 0, ang))
        add_box(grp, (px + ca * 0.21, py + sa * 0.21, z + 0.70), (0.07, 0.44, 0.48), M_TEAK, (0, 0, ang))
        for lx_o in (-0.18, 0.18):
            for ly_o in (-0.18, 0.18):
                add_box(grp, (px + lx_o*ca - ly_o*sa, py + lx_o*sa + ly_o*ca, z + 0.21), (0.045, 0.045, 0.42), M_TEAK_DARK, (0, 0, ang))

def populate_all_interiors():
    # FLOOR 1: 7 Ultra-Detailed South Bedrooms (4 Single + 3 Twin = 10 Beds) + Door Frames
    for idx, bx in enumerate(BAY_XS):
        add_full_bedroom_suite("f1_furn_beds", bx, True, Z1, is_twin=(idx >= 4), idx=idx)
        add_doorway_frame("f1_furn_common", bx + 1.15, -4.20, Z1, open_angle=0.85)
    add_cyl("f1_furn_common", (0.0, -4.06, Z1 + 0.90), 0.028, 26.5, M_TEAK, segs=6, rot=(0, math.pi/2, 0))

    # G1 RECEPTION LOBBY (x=-13.6..-7.4, y=-1.8..+4.8) — widened staff standing space behind counter!
    add_box("f1_furn_common", (-10.8, 1.4, Z1 + 0.02), (4.4, 5.0, 0.04), M_RUG)
    add_box("f1_furn_common", (-9.0, 2.4, Z1 + 0.54), (0.85, 3.4, 1.08), M_TEAK)
    add_box("f1_furn_common", (-8.9, 2.4, Z1 + 1.10), (0.96, 3.5, 0.08), M_LINEN)
    add_box("f1_furn_common", (-8.95, 2.6, Z1 + 1.38), (0.08, 0.68, 0.42), M_SCREEN)
    add_box("f1_furn_common", (-7.55, 2.4, Z1 + 1.62), (0.14, 3.6, 3.15), M_TEAK_DARK)
    # Plush L-Shaped Guest Sofa + Coffee Table
    add_box("f1_furn_common", (-11.9, -0.3, Z1 + 0.34), (0.95, 3.0, 0.62), M_SOFA)
    add_box("f1_furn_common", (-12.3, -0.3, Z1 + 0.64), (0.22, 3.0, 0.58), M_SOFA)
    add_box("f1_furn_common", (-10.7, -1.4, Z1 + 0.34), (1.8, 0.90, 0.62), M_SOFA)
    add_box("f1_furn_common", (-10.5, 0.1, Z1 + 0.24), (1.0, 1.5, 0.44), M_TEAK_DARK)
    add_cyl("f1_furn_common", (-10.5, 0.1, Z1 + 0.56), 0.10, 0.20, M_CERAMIC, segs=8)
    add_plant("f1_furn_common", -13.0, 4.2, Z1, 1.25)
    add_plant("f1_furn_common", -13.0, -2.8, Z1, 1.25)

    # G3 SMART COMMAND DESK (x=-6.6..-2.6, y=-1.2..+3.4)
    add_box("f1_furn_common", (-4.7, 1.8, Z1 + 0.54), (3.2, 0.85, 1.06), M_BLANKET_T)
    add_box("f1_furn_common", (-3.3, 0.3, Z1 + 0.54), (0.85, 2.8, 1.06), M_BLANKET_T)
    add_box("f1_furn_common", (-4.7, 1.8, Z1 + 1.09), (3.3, 0.94, 0.08), M_OAK)
    add_box("f1_furn_common", (-3.3, 0.3, Z1 + 1.09), (0.94, 2.9, 0.08), M_OAK)
    add_box("f1_furn_common", (-5.1, 1.8, Z1 + 1.38), (0.72, 0.08, 0.42), M_SCREEN)
    add_box("f1_furn_common", (-4.1, 1.8, Z1 + 1.38), (0.72, 0.08, 0.42), M_SCREEN)
    add_box("f1_furn_common", (-3.3, 0.3, Z1 + 1.38), (0.08, 0.72, 0.42), M_SCREEN)
    add_box("f1_furn_common", (-6.0, -0.3, Z1 + 0.52), (0.62, 0.82, 0.88), M_AC_WHITE)
    add_box("f1_furn_common", (-6.0, -0.3, Z1 + 1.15), (0.10, 0.45, 0.32), M_SCREEN)
    add_box("f1_furn_common", (-6.2, 4.6, Z1 + 1.15), (1.4, 0.45, 2.10), M_AC_WHITE)

    # G8-WC: 2 COMMON UD RESTROOMS BEHIND ELEVATOR CORE (x=-2.2..+3.2, y=2.0..5.0)
    for w_idx, wx_c in enumerate([-0.85, 1.85]):
        # Ceramic Toilet + Cistern + Dual Chrome UD Grab Bars
        add_box("f1_furn_common", (wx_c - 0.55, 4.55, Z1 + 0.52), (0.42, 0.22, 0.44), M_CERAMIC)
        add_cyl("f1_furn_common", (wx_c - 0.55, 4.25, Z1 + 0.22), 0.20, 0.44, M_CERAMIC, segs=8)
        add_cyl("f1_furn_common", (wx_c - 0.85, 4.25, Z1 + 0.72), 0.022, 0.65, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
        add_cyl("f1_furn_common", (wx_c - 0.25, 4.25, Z1 + 0.72), 0.022, 0.65, M_CHROME, segs=6, rot=(math.pi/2, 0, 0))
        # Teak Vanity + Ceramic Sink + Mirror + Red Emergency Pull Unit
        add_box("f1_furn_common", (wx_c + 0.50, 4.52, Z1 + 0.42), (0.85, 0.48, 0.76), M_OAK)
        add_box("f1_furn_common", (wx_c + 0.50, 4.52, Z1 + 0.82), (0.88, 0.50, 0.06), M_CERAMIC)
        add_box("f1_furn_common", (wx_c + 0.50, 4.86, Z1 + 1.38), (0.72, 0.04, 0.68), M_MIRROR)
        add_box("f1_furn_common", (wx_c - 0.95, 4.85, Z1 + 0.92), (0.12, 0.04, 0.16), M_EMERGENCY)

    # G7 BACK-OF-HOUSE SERVICE ZONE (Kitchen + Laundry + Waste: x=-4.2..+3.6, y=5.2..12.0)
    # 1. Commercial Kitchen (East half of G7: x=-0.1..+3.4)
    add_box("f1_furn_common", (1.65, 8.20, Z1 + 0.46), (1.30, 2.80, 0.90), M_KITCHEN_STEEL)      # Center prep island
    add_box("f1_furn_common", (1.65, 8.20, Z1 + 0.93), (1.36, 2.86, 0.05), M_CHROME)
    add_box("f1_furn_common", (3.50, 7.70, Z1 + 0.94), (0.48, 1.84, 0.06), M_OAK)                # Food pass-through sill!
    # North Kitchen Counter + Double Sink + Commercial Range Stove + Exhaust Hood
    add_box("f1_furn_common", (1.60, 11.35, Z1 + 0.46), (3.10, 0.74, 0.90), M_KITCHEN_STEEL)
    add_box("f1_furn_common", (0.75, 11.35, Z1 + 0.93), (0.88, 0.54, 0.04), M_BRONZE)            # Double sink basin
    add_box("f1_furn_common", (2.15, 11.35, Z1 + 0.94), (0.95, 0.58, 0.06), M_TV_SCREEN)         # 4-burner commercial stove
    add_box("f1_furn_common", (2.15, 11.35, Z1 + 2.28), (1.20, 0.80, 0.42), M_KITCHEN_STEEL)     # Overhead exhaust hood
    add_box("f1_furn_common", (3.12, 10.65, Z1 + 1.05), (0.76, 1.10, 2.08), M_SILVER_APP)        # Double-door commercial fridge
    # 2. Laundry & Waste Sorting Nook (West half of G7: x=-4.0..-0.4)
    for wy_l in (7.8, 9.2):
        add_box("f1_furn_common", (-3.55, wy_l, Z1 + 0.52), (0.82, 0.86, 1.02), M_AC_WHITE)      # Commercial washer/dryer
        add_cyl("f1_furn_common", (-3.12, wy_l, Z1 + 0.54), 0.28, 0.06, M_BRONZE, segs=12, rot=(0, math.pi/2, 0))
        add_cyl("f1_furn_common", (-3.09, wy_l, Z1 + 0.54), 0.21, 0.05, M_GLASS, segs=12, rot=(0, math.pi/2, 0))
    add_box("f1_furn_common", (-3.55, 6.20, Z1 + 0.46), (0.80, 1.55, 0.90), M_OAK)               # Linen folding bench
    add_box("f1_furn_common", (-3.55, 6.20, Z1 + 0.98), (0.52, 0.72, 0.14), M_LINEN)             # Folded towels stack
    # Sealed 3-Color Waste Sorting Bins next to North Service Door
    add_box("f1_furn_common", (-2.40, 11.35, Z1 + 0.42), (0.48, 0.48, 0.82), M_WASTE_GREEN)
    add_box("f1_furn_common", (-1.82, 11.35, Z1 + 0.42), (0.48, 0.48, 0.82), M_WASTE_YELLOW)
    add_box("f1_furn_common", (-1.24, 11.35, Z1 + 0.42), (0.48, 0.48, 0.82), M_EMERGENCY)

    # G2 WELLNESS & DINING HALL (x=+4.8..+13.8, y=-1.2..+11.6 — 4 Round Tables clear of Staircase!)
    for (tx, ty) in [(6.8, 1.4), (11.2, 1.4), (6.8, 6.8), (11.2, 6.8)]:
        add_dining_set_detailed("f1_furn_common", tx, ty, Z1)
    # Buffet Pantry Counter + Coffee Machine + Water Dispenser + Activity Smart TV
    add_box("f1_furn_common", (8.8, 11.2, Z1 + 0.48), (5.4, 0.78, 0.94), M_TEAK)
    add_box("f1_furn_common", (8.8, 11.2, Z1 + 0.97), (5.5, 0.84, 0.06), M_LINEN)
    add_box("f1_furn_common", (6.7, 11.2, Z1 + 1.24), (0.55, 0.45, 0.48), M_BRONZE)
    add_box("f1_furn_common", (7.6, 11.2, Z1 + 1.32), (0.42, 0.42, 0.64), M_SILVER_APP)
    for tray_x in (9.0, 10.0, 11.0):
        add_box("f1_furn_common", (tray_x, 11.2, Z1 + 1.06), (0.68, 0.48, 0.14), M_CHROME)
    add_box("f1_furn_common", (3.74, 10.0, Z1 + 1.75), (0.08, 2.20, 1.25), M_TV_SCREEN)          # Activity TV on G7 East wall
    add_plant("f1_furn_common", 12.8, 10.8, Z1, 1.35)
    add_plant("f1_furn_common", 12.8, -2.8, Z1, 1.35)

    # G4 REHAB & MOBILITY STUDIO (NW: x=-13.6..-4.3, y=+5.4..+11.6)
    add_box("f1_furn_common", (-9.6, 8.6, Z1 + 0.04), (4.2, 1.8, 0.06), M_MAT_REHAB)
    for py in (8.05, 9.15):
        add_cyl("f1_furn_common", (-9.6, py, Z1 + 0.94), 0.036, 3.8, M_CHROME, segs=6, rot=(0, math.pi/2, 0))
        for px in (-11.3, -9.6, -7.9):
            add_cyl("f1_furn_common", (px, py, Z1 + 0.47), 0.03, 0.94, M_CHROME, segs=6)
    add_box("f1_furn_common", (-4.34, 8.6, Z1 + 1.45), (0.06, 4.6, 2.10), M_MIRROR)              # Wall Mirror on G4/G7 divider
    add_box("f1_furn_common", (-6.0, 7.2, Z1 + 0.16), (1.35, 0.56, 0.24), M_BRONZE)              # Recumbent Bike
    add_cyl("f1_furn_common", (-6.5, 7.2, Z1 + 0.52), 0.26, 0.12, M_CHROME, segs=10, rot=(math.pi/2, 0, 0))
    add_box("f1_furn_common", (-5.6, 7.2, Z1 + 0.62), (0.42, 0.44, 0.48), M_ARMCHAIR)
    add_cyl("f1_furn_common", (-6.45, 7.2, Z1 + 0.95), 0.04, 0.85, M_BRONZE, segs=6)
    add_sphere("f1_furn_common", (-6.2, 10.4, Z1 + 0.42), 0.42, M_BLANKET_T)
    add_sphere("f1_furn_common", (-5.1, 10.4, Z1 + 0.38), 0.38, M_BLANKET_G)
    add_box("f1_furn_common", (-12.4, 10.4, Z1 + 0.22), (1.2, 0.7, 0.44), M_OAK)

    # FLOOR 2: ALL 14 Ultra-Detailed Bedrooms (7 South + 7 North = 20 Beds!) + Door Frames
    for idx, bx in enumerate(BAY_XS):
        add_full_bedroom_suite("f2_furn_beds", bx, True,  Z2, is_twin=(idx >= 4), idx=idx)
        add_full_bedroom_suite("f2_furn_beds", bx, False, Z2, is_twin=(idx >= 4), idx=idx + 7)
        add_doorway_frame("f2_furn_common", bx + 1.15, -4.00, Z2, open_angle=0.80)
        add_doorway_frame("f2_furn_common", bx + 1.15,  4.00, Z2, open_angle=-0.80)
    add_cyl("f2_furn_common", (0.0, -3.86, Z2 + 0.90), 0.028, 26.5, M_TEAK, segs=6, rot=(0, math.pi/2, 0))
    add_cyl("f2_furn_common", (0.0,  3.86, Z2 + 0.90), 0.028, 26.5, M_TEAK, segs=6, rot=(0, math.pi/2, 0))

    # U4 FLOOR 2 QUIET READING LOUNGE & TEA PANTRY (East Atrium x=+8.0..+13.4, y=-3.2..+3.2)
    add_box("f2_furn_common", (10.6, 0.0, Z2 + 0.02), (4.2, 4.8, 0.04), M_RUG)
    add_box("f2_furn_common", (8.2, -1.8, Z2 + 1.05), (0.48, 2.2, 2.08), M_TEAK)
    for bi, bm in enumerate([M_BOOK1, M_BOOK2, M_BOOK3, M_BOOK1, M_BOOK2, M_BOOK3]):
        add_box("f2_furn_common", (8.26, -2.5 + bi * 0.28, Z2 + 1.25), (0.28, 0.16, 0.30), bm)
        add_box("f2_furn_common", (8.26, -2.5 + bi * 0.28, Z2 + 0.72), (0.28, 0.16, 0.28), bm)
    for ax, ay in [(10.2, 1.4), (10.2, -1.4), (11.8, 1.4), (11.8, -1.4)]:
        add_box("f2_furn_common", (ax, ay, Z2 + 0.34), (0.82, 0.82, 0.44), M_SOFA)
        add_box("f2_furn_common", (ax + 0.32, ay, Z2 + 0.66), (0.18, 0.82, 0.56), M_SOFA)
    add_cyl("f2_furn_common", (10.9, 0.0, Z2 + 0.28), 0.52, 0.50, M_TEAK_DARK, segs=10)
    add_box("f2_furn_common", (8.2, 2.0, Z2 + 0.48), (0.65, 1.8, 0.94), M_OAK)
    add_cyl("f2_furn_common", (8.2, 2.1, Z2 + 1.08), 0.12, 0.24, M_SILVER_APP, segs=8)
    add_plant("f2_furn_common", 12.8, 2.8, Z2, 1.15)
    add_plant("f2_furn_common", 12.8, -2.8, Z2, 1.15)

    # U3 FLOOR 2 NURSE CARE DESK + CLEAN LINEN CLOSET (West Atrium x=-13.6..-9.8, y=-2.4..+2.4)
    add_box("f2_furn_common", (-11.0, 0.0, Z2 + 0.52), (0.88, 2.8, 1.02), M_BLANKET_T)
    add_box("f2_furn_common", (-10.95, 0.0, Z2 + 1.05), (0.96, 2.9, 0.07), M_OAK)
    add_box("f2_furn_common", (-10.9, -0.5, Z2 + 1.34), (0.08, 0.64, 0.40), M_SCREEN)
    add_box("f2_furn_common", (-10.9,  0.5, Z2 + 1.34), (0.08, 0.64, 0.40), M_SCREEN)
    add_box("f2_furn_common", (-13.35, 0.0, Z2 + 1.08), (0.76, 2.50, 2.16), M_AC_WHITE)          # Clean Linen Closet

    # -------------------------------------------------------------------------
    # 5. ARCHITECTURAL INTERIOR NIGHT LIGHTING FIXTURES
    #    (A) Low-Z Under-Counter LED Strips, Wall Sconces & Reading Lamps (stay visible in Cutaway!)
    #    (B) Ceiling Downlight Fixtures (f1_ceiling_lights & f2_ceiling_lights — auto-hidden in Cutaway!)
    # -------------------------------------------------------------------------
    # (A1) Floor 1 Under-Counter Warm LED Strips & Corridor Sconces (Z <= Z1 + 1.18m)
    add_box("f1_furn_common", (-9.46, 2.4, Z1 + 0.98), (0.04, 3.20, 0.05), M_LAMP_GLOW)           # G1 Reception counter glow
    add_box("f1_furn_common", (-4.70, 1.34, Z1 + 0.98), (3.00, 0.04, 0.05), M_LAMP_GLOW)          # G3 Smart Desk front glow
    add_box("f1_furn_common", (-3.76, 0.30, Z1 + 0.98), (0.04, 2.50, 0.05), M_LAMP_GLOW)          # G3 Smart Desk side glow
    add_box("f1_furn_common", ( 8.80, 10.78, Z1 + 0.90), (5.10, 0.04, 0.05), M_LAMP_GLOW)         # G2 Buffet counter strip
    add_box("f1_furn_common", ( 1.65, 10.96, Z1 + 0.88), (2.80, 0.04, 0.05), M_KITCHEN_LIGHT)     # G7 Kitchen task LED
    for sx in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):
        add_box("f1_furn_common", (sx, -4.08, Z1 + 1.18), (0.24, 0.07, 0.14), M_LAMP_GLOW)        # F1 Corridor warm sconces
    # G1 Lounge Floor Lamp next to L-Sofa
    add_cyl("f1_furn_common", (-12.5, -1.65, Z1 + 0.68), 0.03, 1.36, M_BRONZE, segs=6)
    add_cyl("f1_furn_common", (-12.5, -1.65, Z1 + 1.38), 0.20, 0.28, M_LAMP_GLOW, segs=10)

    # (A2) Floor 2 Under-Counter Glow, Corridor Sconces & U4 Reading Table Lamp
    add_box("f2_furn_common", (-10.52, 0.0, Z2 + 0.96), (0.04, 2.65, 0.05), M_LAMP_GLOW)          # U3 F2 Care Desk strip
    add_cyl("f2_furn_common", (10.90, 0.0, Z2 + 0.64), 0.16, 0.24, M_LAMP_GLOW, segs=10)          # U4 Reading table lamp
    for sx in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):
        add_box("f2_furn_common", (sx, -3.88, Z2 + 1.18), (0.24, 0.07, 0.14), M_LAMP_GLOW)        # F2 South corridor sconces
        add_box("f2_furn_common", (sx,  3.88, Z2 + 1.18), (0.24, 0.07, 0.14), M_LAMP_GLOW)        # F2 North corridor sconces

    # (B1) Floor 1 Ceiling Downlights & Linear Cove Bars (z = Z1 + 3.45 = 3.80, beneath f2_slab)
    def add_ceiling_downlight(grp_l, x, y, z, r=0.22, mat_l=M_SOFFIT_LIGHT):
        add_cyl(grp_l, (x, y, z + 0.03), r + 0.04, 0.05, M_BRONZE, segs=10)
        add_cyl(grp_l, (x, y, z),        r,        0.04, mat_l,    segs=10)

    z_c1 = Z1 + 3.44
    # G1 Reception & G3 Smart Desk ceiling downlights
    for (lx, ly) in [(-11.2, 1.2), (-9.0, 2.4), (-11.2, -1.2), (-5.2, 1.4), (-3.8, -0.6)]:
        add_ceiling_downlight("f1_ceiling_lights", lx, ly, z_c1, 0.24)
    # G2 Wellness Hall 4 Pendant Warm Disks over Dining Tables + Linear Buffet Cove
    for (lx, ly) in [(6.8, 1.4), (11.2, 1.4), (6.8, 6.8), (11.2, 6.8)]:
        add_cyl("f1_ceiling_lights", (lx, ly, z_c1 - 0.14), 0.025, 0.28, M_BRONZE, segs=6)
        add_cyl("f1_ceiling_lights", (lx, ly, z_c1 - 0.28), 0.42,  0.07, M_BRONZE, segs=12)
        add_cyl("f1_ceiling_lights", (lx, ly, z_c1 - 0.31), 0.36,  0.04, M_SOFFIT_LIGHT, segs=12)
    add_box("f1_ceiling_lights", (8.8, 10.6, z_c1), (4.8, 0.22, 0.06), M_SOFFIT_LIGHT)
    # G4 Rehab & G7 Kitchen Bright Clean Ceiling Panels
    for (lx, ly) in [(-10.5, 8.6), (-7.2, 8.6)]:
        add_box("f1_ceiling_lights", (lx, ly, z_c1), (1.8, 0.42, 0.05), M_KITCHEN_LIGHT)
    for (lx, ly) in [(-2.2, 8.4), (1.6, 8.4), (1.6, 10.6)]:
        add_box("f1_ceiling_lights", (lx, ly, z_c1), (1.6, 0.36, 0.05), M_KITCHEN_LIGHT)
    # G8-WC Common Restrooms + F1 Main Corridor + 7 South Bedrooms ceiling downlights
    for lx in (-0.85, 1.85):
        add_ceiling_downlight("f1_ceiling_lights", lx, 3.6, z_c1, 0.20, M_KITCHEN_LIGHT)
    for lx in (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0):
        add_ceiling_downlight("f1_ceiling_lights", lx, -2.9, z_c1, 0.20)
    for bx in BAY_XS:
        add_ceiling_downlight("f1_ceiling_lights", bx, -8.5, z_c1, 0.26)

    # (B2) Floor 2 Ceiling Downlights (z = Z2 + 3.36 = 7.56, beneath roof)
    z_c2 = Z2 + 3.36
    for (lx, ly) in [(-11.4, 0.0), (-11.4, 2.0), (-11.4, -2.0), (10.8, 0.0), (10.8, 2.0), (10.8, -2.0)]:
        add_ceiling_downlight("f2_ceiling_lights", lx, ly, z_c2, 0.26)
    for lx in (-10.0, -5.0, 0.0, 5.0, 10.0):
        add_ceiling_downlight("f2_ceiling_lights", lx, -2.8, z_c2, 0.20)
        add_ceiling_downlight("f2_ceiling_lights", lx,  2.8, z_c2, 0.20)
    for bx in BAY_XS:
        add_ceiling_downlight("f2_ceiling_lights", bx, -8.5, z_c2, 0.24)
        add_ceiling_downlight("f2_ceiling_lights", bx,  8.5, z_c2, 0.24)

# =============================================================================
# EXECUTE BUILD & EXPORT CLEAN UNIT-SCALE GLB + BLEND
# =============================================================================
build_compound_and_garden()
build_villa_structure()
populate_all_interiors()

# Paint crisp dark architectural section-cut caps on top faces of structural & partition walls
# (Completely hidden beneath f2_slab / roof in exterior mode; reveals razor-sharp wall plans in f1/f2 cutaway!)
for w_grp, z_min_cap in [("f1_walls", 3.45), ("f1_partitions", 2.95), ("f2_walls", 7.45), ("f2_partitions", 7.35)]:
    bm = bm_groups[w_grp]
    cap_slot = _mat_slot(w_grp, M_CUT_CAP)
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.normal.z > 0.85 and f.calc_center_median().z >= z_min_cap:
            f.material_index = cap_slot

for gname in GROUP_NAMES:
    bm = bm_groups[gname]
    if len(bm.verts) == 0:
        bm.free()
        continue
    mesh = bpy.data.meshes.new(gname)
    bm.to_mesh(mesh)
    bm.free()
    for m in group_mats[gname]:
        mesh.materials.append(m)
    obj = bpy.data.objects.new(gname, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)

bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
bpy.ops.export_scene.gltf(
    filepath=str(OUT_GLB),
    export_format='GLB',
    export_materials='EXPORT',
    export_apply=True
)
print(f"SAVED_BLEND={OUT_BLEND} ({OUT_BLEND.stat().st_size:,} bytes)")
print(f"SAVED_GLB={OUT_GLB} ({OUT_GLB.stat().st_size:,} bytes)")
print(f"FINAL_OBJECT_COUNT={len(bpy.data.objects)}")
