import base64
import json
from pathlib import Path

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
FIN_PATH = ROOT / "scripts" / "financial_summary.json"
MAP_META_PATH = ROOT / "assets" / "maps" / "map_coords.json"
ROADS_PATH = ROOT / "assets" / "maps" / "khon_kaen_roads.json"
GLB_PATH = ROOT / "assets" / "3d" / "aunjai_building.glb"
QR_JS_PATH = ROOT / "scripts" / "qr_encoder.js"
LIVING_WORLD_JS_PATH = ROOT / "scripts" / "living_world_3d.js"
OUT_HTML = ROOT / "aunjai_presentation.html"

fin = json.loads(FIN_PATH.read_text(encoding="utf-8"))
map_meta = json.loads(MAP_META_PATH.read_text(encoding="utf-8"))
roads_meta = json.loads(ROADS_PATH.read_text(encoding="utf-8"))
glb_b64 = base64.b64encode(GLB_PATH.read_bytes()).decode("ascii")
qr_encoder_js = QR_JS_PATH.read_text(encoding="utf-8")
living_world_js = LIVING_WORLD_JS_PATH.read_text(encoding="utf-8")

capex = fin["capex"]
opex = fin["opex_y1"]
base = fin["base_case"]
low = fin["low_occupancy_case"]
be = fin["breakeven_y3"]
demo = fin["prompt_demo"]
pts = map_meta["points"]
routes = roads_meta["routes"]

def fmt_thb(v: float) -> str:
    return f"{round(v):,}"

# ---------------------------------------------------------------------------
# ZERO-EMOJI EDITORIAL ARCHITECTURAL SVG ICONS (1.8px bold projector weight)
# ---------------------------------------------------------------------------
SVG_PATHS = {
    "building": '<path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 9h1"/><path d="M14 9h1"/><path d="M9 13h1"/><path d="M14 13h1"/><path d="M10 21v-4a2 2 0 0 1 4 0v4"/>',
    "heart_pulse": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l1.5-3 2 6 1.5-3h5.27"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><path d="m9 12 2 2 4-4"/>',
    "map_pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "trees": '<path d="M10 10v.2A3 3 0 0 1 8.9 16H5a3 3 0 0 1-1-5.8V10a3 3 0 0 1 6 0Z"/><path d="M7 16v6"/><path d="M13 19v3"/><path d="M12 19h8.3a1 1 0 0 0 .7-1.7L18 14h.3a1 1 0 0 0 .7-1.7L16 9h.2a1 1 0 0 0 .8-1.7L13 3l-1.4 1.5"/>',
    "tablet": '<rect width="16" height="20" x="4" y="2" rx="2" ry="2"/><line x1="12" x2="12.01" y1="18" y2="18"/>',
    "message": '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/><path d="M8 12h.01"/><path d="M12 12h.01"/><path d="M16 12h.01"/>',
    "chart_bar": '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
    "trending": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "ruler": '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>',
    "wheelchair": '<circle cx="10" cy="4" r="1.5"/><path d="M10 8v5h5l2 5"/><path d="M10 10h4"/><circle cx="9.5" cy="16.5" r="4"/>',
    "bell": '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "cube": '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>',
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "pause": '<circle cx="12" cy="12" r="10"/><line x1="10" x2="10" y1="15" y2="9"/><line x1="14" x2="14" y1="15" y2="9"/>',
    "sliders": '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="2" x2="6" y1="14" y2="14"/><line x1="10" x2="14" y1="8" y2="8"/><line x1="18" x2="22" y1="16" y2="16"/>',
    "arrow_right": '<line x1="5" x2="19" y1="12" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "arrow_down": '<line x1="12" x2="12" y1="5" y2="19"/><polyline points="19 12 12 19 5 12"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "sunset": '<path d="M12 10V2"/><path d="m4.93 10.93 1.41 1.41"/><path d="M2 18h2"/><path d="M20 18h2"/><path d="m19.07 10.93-1.41 1.41"/><path d="M22 22H2"/><path d="M16 18a4 4 0 0 0-8 0"/>',
    "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "eye": '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    "maximize": '<polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" x2="14" y1="3" y2="10"/><line x1="3" x2="10" y1="21" y2="14"/>',
    "minimize": '<polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" x2="21" y1="10" y2="3"/><line x1="3" x2="10" y1="21" y2="14"/>',
    "refresh": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    "chevron_left": '<polyline points="15 18 9 12 15 6"/>',
    "chevron_right": '<polyline points="9 18 15 12 9 6"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "handshake": '<path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L21 4"/><path d="m21 3 1 11h-2"/><path d="M3 3 2 14l6.5 6.5a1 1 0 1 0 3-3"/><path d="M3 4h8"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2v0a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    "book": '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    "plus": '<line x1="12" x2="12" y1="5" y2="19"/><line x1="5" x2="19" y1="12" y2="12"/>',
    "minus": '<line x1="5" x2="19" y1="12" y2="12"/>',
    "home": '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
    "stethoscope": '<path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/>',
    "qr": '<rect width="5" height="5" x="3" y="3" rx="1"/><rect width="5" height="5" x="16" y="3" rx="1"/><rect width="5" height="5" x="3" y="16" rx="1"/><path d="M21 16h-3a2 2 0 0 0-2 2v3"/><path d="M21 21v.01"/><path d="M12 7v3a2 2 0 0 1-2 2H7"/><path d="M3 12h.01"/><path d="M12 3h.01"/><path d="M12 16v.01"/><path d="M16 12h1"/><path d="M21 12v.01"/><path d="M12 21v-1"/>',
    "copy": '<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    "smartphone": '<rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/>',
}

def icon(name: str, size: int = 22, cls: str = "") -> str:
    paths = SVG_PATHS.get(name, SVG_PATHS["check"])
    c_attr = f' class="svg-ico {cls}"' if cls else ' class="svg-ico"'
    return f'<svg{c_attr} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'

def icon_inline_svg(name: str, x: float, y: float, size: float, color: str = "#FAF7F2") -> str:
    paths = SVG_PATHS.get(name, SVG_PATHS["check"])
    scale = size / 24.0
    tx = x - size / 2.0
    ty = y - size / 2.0
    return f'<g transform="translate({tx:.1f},{ty:.1f}) scale({scale:.3f})" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'

AUNJAI_SEAL_SVG = '''
<svg class="aunjai-seal-svg" width="68" height="68" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="AunJai Architectural Seal">
  <circle class="seal-ring" cx="32" cy="32" r="30" stroke="#D9A76A" stroke-width="2.2" fill="rgba(11,31,26,0.55)" pathLength="100"/>
  <path class="seal-roof" d="M16 32L32 17L48 32" stroke="#F3EFE6" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>
  <path class="seal-frame" d="M21 30V45H43V30" stroke="#D9A76A" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" pathLength="100"/>
  <path class="seal-heart" d="M32 39.5C32 39.5 26 35.8 26 31.6C26 29.6 27.5 28.2 29.2 28.2C30.5 28.2 31.5 29 32 29.9C32.5 29 33.5 28.2 34.8 28.2C36.5 28.2 38 29.6 38 31.6C38 35.8 32 39.5 32 39.5Z" fill="#C2593A"/>
</svg>
'''

def prov_seal(code: str, bg: str, fg: str) -> str:
    return f'<span class="prov-seal" style="background:{bg};color:{fg};">{code}</span>'

# ---------------------------------------------------------------------------
# SLIDE 13 FULL-HEIGHT 2D ANIMATED GROUPED BAR CHART + PAYBACK CURVE
# ---------------------------------------------------------------------------
def build_5yr_grouped_bar_svg() -> str:
    w, h = 780, 410
    pl, pr, pt, pb = 62, 20, 44, 52
    cw, ch = w - pl - pr, h - pt - pb
    max_v = 11.5
    def cy(val_m): return pt + ((max_v - val_m) / max_v) * ch
    base_y = cy(0)

    els = []
    # Grid lines
    for tick in [0, 2, 4, 6, 8, 10]:
        yy = cy(tick)
        col = "#1C1917" if tick == 0 else "#DFD7C8"
        sw = "2" if tick == 0 else "1.1"
        els.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{w-pr}" y2="{yy:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        els.append(f'<text x="{pl-10}" y="{yy+5:.1f}" font-size="15" font-weight="600" fill="#5C554F" text-anchor="end">{tick}M</text>')

    grp_w = cw / 5.0
    bar_w = 34
    gap = 7

    for i, y in enumerate(base["years"]):
        rev_m = y["total_rev"] / 1e6
        opex_m = y["total_cash_opex"] / 1e6
        np_m = y["net_profit"] / 1e6
        occ_p = round(y["res_occ"] * 100)
        cx_g = pl + i * grp_w + grp_w / 2.0
        x1 = cx_g - (bar_w * 1.5 + gap)
        x2 = cx_g - bar_w / 2.0
        x3 = cx_g + (bar_w / 2.0 + gap)

        for bx, val, fill, txt_col, delay in [
            (x1, rev_m, "#14332B", "#14332B", 0.34 + i * 0.085),
            (x2, opex_m, "#B8844C", "#7C5225", 0.34 + i * 0.085 + 0.06),
            (x3, np_m, "#C2593A", "#C2593A", 0.34 + i * 0.085 + 0.12),
        ]:
            top_y = cy(val)
            bh = max(base_y - top_y, 3)
            els.append(
                f'<rect class="anim-bar" x="{bx:.1f}" y="{top_y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="4" '
                f'fill="{fill}" style="transform-origin:{bx + bar_w/2:.1f}px {base_y:.1f}px;animation-delay:{delay:.2f}s;"/>'
            )
            els.append(
                f'<text class="anim-bar-lbl" x="{bx + bar_w/2:.1f}" y="{top_y - 7:.1f}" font-size="13.5" font-weight="700" '
                f'fill="{txt_col}" text-anchor="middle" style="animation-delay:{delay + 0.18:.2f}s;">{val:.2f}</text>'
            )

        els.append(f'<text x="{cx_g:.1f}" y="{base_y + 24:.1f}" font-size="16" font-weight="800" fill="#1C1917" text-anchor="middle">ปี {y["year"]}</text>')
        els.append(f'<text x="{cx_g:.1f}" y="{base_y + 44:.1f}" font-size="14" font-weight="700" fill="#3A6B57" text-anchor="middle">เข้าพัก {occ_p}%</text>')

    legend = '''<g transform="translate(52, 6)">
      <rect x="0" y="2" width="16" height="16" rx="3" fill="#14332B"/>
      <text x="22" y="15" font-size="15" font-weight="700" fill="#14332B">รายได้รวม (7.73→10.16M)</text>
      <rect x="224" y="2" width="16" height="16" rx="3" fill="#B8844C"/>
      <text x="246" y="15" font-size="15" font-weight="700" fill="#7C5225">Cash OPEX (6.12→7.16M)</text>
      <rect x="456" y="2" width="16" height="16" rx="3" fill="#C2593A"/>
      <text x="478" y="15" font-size="15" font-weight="700" fill="#C2593A">กำไรสุทธิ (0.40→1.58M)</text>
    </g>'''
    return f'<svg id="fin-5yr-bar-svg" viewBox="0 0 {w} {h}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">{legend}{"".join(els)}</svg>'

def build_payback_curve_svg() -> str:
    w, h = 780, 385
    pl, pr, pt, pb = 68, 28, 46, 46
    cw, ch = w - pl - pr, h - pt - pb
    min_v, max_v = -8_600_000, 5_600_000
    def cx(yr): return pl + (yr / 5.0) * cw
    def cy(v): return pt + ((max_v - v) / (max_v - min_v)) * ch

    els = []
    for tv in [-8_000_000, -4_000_000, 0, 4_000_000]:
        yy = cy(tv)
        col = "#1C1917" if tv == 0 else "#DFD7C8"
        sw = "2.2" if tv == 0 else "1.1"
        els.append(f'<line x1="{pl}" y1="{yy:.1f}" x2="{w-pr}" y2="{yy:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        els.append(f'<text x="{pl-10}" y="{yy+5:.1f}" font-size="15" font-weight="600" fill="#5C554F" text-anchor="end">{tv/1e6:+.0f}M</text>')

    b_pts = [(0, -capex["initial_capex_total"])] + [(y["year"], y["cum_net_cash_flow"]) for y in base["years"]]
    l_pts = [(0, -capex["initial_capex_total"])] + [(y["year"], y["cum_net_cash_flow"]) for y in low["years"]]
    b_poly = " ".join(f"{cx(x):.1f},{cy(v):.1f}" for x, v in b_pts)
    l_poly = " ".join(f"{cx(x):.1f},{cy(v):.1f}" for x, v in l_pts)

    # Shaded positive cash zone under Base Case after payback
    pb_x, y0 = cx(base["payback_years"]), cy(0)
    pos_area = f"{pb_x:.1f},{y0:.1f} {cx(4):.1f},{cy(b_pts[4][1]):.1f} {cx(5):.1f},{cy(b_pts[5][1]):.1f} {cx(5):.1f},{y0:.1f}"
    els.append(f'<polygon class="pb-pos-area" points="{pos_area}" fill="rgba(20,51,43,0.10)"/>')

    els.append(f'<polyline id="pb-base-line" class="pb-draw-base" pathLength="100" fill="none" stroke="#14332B" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round" points="{b_poly}"/>')
    els.append(f'<polyline id="pb-low-line" class="pb-draw-low" pathLength="100" fill="none" stroke="#C2593A" stroke-width="3.6" stroke-dasharray="9,5" stroke-linecap="round" points="{l_poly}"/>')

    els.append(f'<circle class="pb-pulse-ring" cx="{pb_x:.1f}" cy="{y0:.1f}" r="17" fill="rgba(194,89,58,0.22)" style="transform-origin:{pb_x:.1f}px {y0:.1f}px;"/>')
    els.append(f'<circle cx="{pb_x:.1f}" cy="{y0:.1f}" r="8.5" fill="#C2593A" stroke="#FAF7F2" stroke-width="2.4"/>')
    els.append(f'<g class="pb-callout-group"><rect x="{pb_x-96:.1f}" y="{y0-68:.1f}" width="192" height="38" rx="5" fill="#14332B" stroke="#D9A76A" stroke-width="1.8"/><text x="{pb_x:.1f}" y="{y0-43:.1f}" font-size="16" font-weight="800" fill="#F3EFE6" text-anchor="middle">จุดคืนทุน {base["payback_years"]:.2f} ปี</text><line x1="{pb_x:.1f}" y1="{y0-30:.1f}" x2="{pb_x:.1f}" y2="{y0-9:.1f}" stroke="#C2593A" stroke-width="2.4"/></g>')

    for x, v in b_pts:
        els.append(f'<circle class="pb-dot" data-yr="{x}" cx="{cx(x):.1f}" cy="{cy(v):.1f}" r="6.5" fill="#14332B" stroke="#FAF7F2" stroke-width="2"/>')
        if x == 0:
            els.append(f'<text x="{cx(x)+38:.1f}" y="{cy(v)-14:.1f}" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">{v/1e6:+.2f}M</text>')
        elif x in (2, 3, 4):
            els.append(f'<text x="{cx(x):.1f}" y="{cy(v)+26:.1f}" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">{v/1e6:+.2f}M</text>')
        elif x == 5:
            els.append(f'<text x="{cx(x)-6:.1f}" y="{cy(v)-16:.1f}" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="end">{v/1e6:+.2f}M</text>')

    for x, v in l_pts:
        els.append(f'<circle class="pb-dot-low" data-yr="{x}" cx="{cx(x):.1f}" cy="{cy(v):.1f}" r="5.5" fill="#C2593A" stroke="#FAF7F2" stroke-width="2"/>')
        if x == 5:
            els.append(f'<text x="{cx(x)-6:.1f}" y="{cy(v)-16:.1f}" font-size="15.5" font-weight="800" fill="#C2593A" text-anchor="end">ขาด {abs(v)/1e6:.2f}M ณ ปี 5</text>')

    for yr in range(6):
        els.append(f'<text x="{cx(yr):.1f}" y="{h-12}" font-size="16" font-weight="700" fill="#1C1917" text-anchor="middle">ปี {yr}</text>')

    els.append(f'<circle id="pb-active-ring" cx="{cx(5):.1f}" cy="{cy(base["years"][-1]["cum_net_cash_flow"]):.1f}" r="13" fill="none" stroke="#C2593A" stroke-width="3.5" opacity="0.95"/>')

    legend = '''<g transform="translate(275, 6)">
      <line x1="0" y1="10" x2="32" y2="10" stroke="#14332B" stroke-width="4.4"/><text x="40" y="15" font-size="15.5" font-weight="700" fill="#14332B">Base Case (80.6%)</text>
      <line x1="224" y1="10" x2="256" y2="10" stroke="#C2593A" stroke-width="3.6" stroke-dasharray="8,4"/><text x="264" y="15" font-size="15.5" font-weight="700" fill="#C2593A">Low-Occ (61.0%)</text>
    </g>'''
    return f'<svg id="payback-svg" viewBox="0 0 {w} {h}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">{legend}{"".join(els)}</svg>'

# ---------------------------------------------------------------------------
# SLIDE 07 OFFLINE REAL-ROAD SATELLITE OVERLAY (Fallback + Zoomable Canvas)
# ---------------------------------------------------------------------------
def build_offline_satellite_svg() -> str:
    sri = pts["kku_srinagarind"]
    z1 = pts["zone1_kangsdan"]
    bkh = pts["bangkok_hosp"]
    kkh = pts["khonkaen_hosp"]
    z2 = pts["zone2_selected"]
    bkn = pts["bueng_kaen_lake"]

    def px_poly(route_key):
        return " ".join(f"{x},{y}" for x, y in routes[route_key]["pixels"])

    return f'''
    <svg viewBox="0 0 1240 780" class="sat-overlay-svg" aria-label="Khon Kaen Satellite Real-Road Analysis">
      <defs>
        <filter id="pinShadow" x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#0C1714" flood-opacity="0.72"/>
        </filter>
        <radialGradient id="zone2Glow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#D9A76A" stop-opacity="0.38"/>
          <stop offset="100%" stop-color="#14332B" stop-opacity="0.12"/>
        </radialGradient>
        <radialGradient id="zone1Glow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#C2593A" stop-opacity="0.30"/>
          <stop offset="100%" stop-color="#C2593A" stop-opacity="0.06"/>
        </radialGradient>
      </defs>

      <ellipse cx="{z1['x']}" cy="{z1['y']}" rx="96" ry="60" fill="url(#zone1Glow)" stroke="#C2593A" stroke-width="2.5" stroke-dasharray="8,5"/>
      <path d="M {z2['x']-110} {z2['y']-54} Q {z2['x']+42} {z2['y']-72} {z2['x']+96} {z2['y']+10} Q {z2['x']+88} {z2['y']+98} {z2['x']-30} {z2['y']+88} Q {z2['x']-122} {z2['y']+44} {z2['x']-110} {z2['y']-54} Z"
            fill="url(#zone2Glow)" stroke="#D9A76A" stroke-width="3.2"/>

      <!-- REAL KHON KAEN ROAD POLYLINES (OSRM / OSM Street Geometry + Live Animated Pulse) -->
      <polyline fill="none" stroke="rgba(11,31,26,0.85)" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_sri')}"/>
      <polyline fill="none" stroke="#FAF7F2" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_sri')}"/>
      <polyline class="road-flow-dash" fill="none" stroke="#14332B" stroke-width="2.2" stroke-dasharray="10,16" stroke-linecap="round" points="{px_poly('z2_to_sri')}"/>

      <polyline fill="none" stroke="rgba(11,31,26,0.85)" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_bkh')}"/>
      <polyline fill="none" stroke="#E88B5A" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_bkh')}"/>
      <polyline class="road-flow-dash" fill="none" stroke="#FFF4EC" stroke-width="2.2" stroke-dasharray="10,16" stroke-linecap="round" points="{px_poly('z2_to_bkh')}"/>

      <polyline fill="none" stroke="rgba(11,31,26,0.85)" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_kkh')}"/>
      <polyline fill="none" stroke="#D9A76A" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round" points="{px_poly('z2_to_kkh')}"/>
      <polyline class="road-flow-dash" fill="none" stroke="#FFF8EA" stroke-width="2.2" stroke-dasharray="10,16" stroke-linecap="round" points="{px_poly('z2_to_kkh')}"/>

      <!-- Hospital Pins -->
      <g class="map-pin" data-map-id="kku_srinagarind" role="button" tabindex="0" aria-label="รพ.ศรีนครินทร์ มข." filter="url(#pinShadow)" style="cursor:pointer;">
        <circle cx="{sri['x']}" cy="{sri['y']}" r="16" fill="#C2593A" stroke="#FAF7F2" stroke-width="2.8"/>
        <path d="M {sri['x']-5} {sri['y']} h10 M {sri['x']} {sri['y']-5} v10" stroke="#FAF7F2" stroke-width="2.8" stroke-linecap="round"/>
        <rect x="{sri['x']+22}" y="{sri['y']-20}" width="262" height="40" rx="5" fill="rgba(250,247,242,0.97)" stroke="#C2593A" stroke-width="2"/>
        <text x="{sri['x']+34}" y="{sri['y']+6}" font-size="16.5" font-weight="800" fill="#1C1917">รพ.ศรีนครินทร์ มข. (7.1 กม.)</text>
      </g>

      <g class="map-pin" data-map-id="bangkok_hosp" role="button" tabindex="0" aria-label="รพ.กรุงเทพขอนแก่น" filter="url(#pinShadow)" style="cursor:pointer;">
        <circle cx="{bkh['x']}" cy="{bkh['y']}" r="16" fill="#C2593A" stroke="#FAF7F2" stroke-width="2.8"/>
        <path d="M {bkh['x']-5} {bkh['y']} h10 M {bkh['x']} {bkh['y']-5} v10" stroke="#FAF7F2" stroke-width="2.8" stroke-linecap="round"/>
        <rect x="{bkh['x']-276}" y="{bkh['y']-20}" width="254" height="40" rx="5" fill="rgba(250,247,242,0.97)" stroke="#C2593A" stroke-width="2"/>
        <text x="{bkh['x']-264}" y="{bkh['y']+6}" font-size="16.5" font-weight="800" fill="#1C1917">รพ.กรุงเทพขอนแก่น (5.7 กม.)</text>
      </g>

      <g class="map-pin" data-map-id="khonkaen_hosp" role="button" tabindex="0" aria-label="รพ.ขอนแก่น" filter="url(#pinShadow)" style="cursor:pointer;">
        <circle cx="{kkh['x']}" cy="{kkh['y']}" r="16" fill="#C2593A" stroke="#FAF7F2" stroke-width="2.8"/>
        <path d="M {kkh['x']-5} {kkh['y']} h10 M {kkh['x']} {kkh['y']-5} v10" stroke="#FAF7F2" stroke-width="2.8" stroke-linecap="round"/>
        <rect x="{kkh['x']+22}" y="{kkh['y']-20}" width="218" height="40" rx="5" fill="rgba(250,247,242,0.97)" stroke="#C2593A" stroke-width="2"/>
        <text x="{kkh['x']+34}" y="{kkh['y']+6}" font-size="16.5" font-weight="800" fill="#1C1917">รพ.ขอนแก่น (3.5 กม.)</text>
      </g>

      <g class="map-pin" data-map-id="zone1_kangsdan" role="button" tabindex="0" aria-label="โซน 1 กังสดาล-มข." filter="url(#pinShadow)" style="cursor:pointer;">
        <circle cx="{z1['x']}" cy="{z1['y']}" r="19" fill="#C2593A" stroke="#FAF7F2" stroke-width="2.8"/>
        <text x="{z1['x']}" y="{z1['y']+6}" font-size="15.5" font-weight="800" fill="#FAF7F2" text-anchor="middle">Z1</text>
        <rect x="{z1['x']+26}" y="{z1['y']-28}" width="272" height="56" rx="5" fill="rgba(250,247,242,0.97)" stroke="#C2593A" stroke-width="2"/>
        <text x="{z1['x']+38}" y="{z1['y']-4}" font-size="17" font-weight="800" fill="#9A3F25">โซน 1: กังสดาล-มข. (3.40)</text>
        <text x="{z1['x']+38}" y="{z1['y']+18}" font-size="14.5" font-weight="600" fill="#5C554F">ใกล้ รพ.ศรีฯ 2.0 กม. · รถหนาแน่น</text>
      </g>

      <g class="map-pin" data-map-id="zone2_selected" role="button" tabindex="0" aria-label="โซน 2 รอบบึงแก่นนคร" filter="url(#pinShadow)" style="cursor:pointer;">
        <circle cx="{z2['x']}" cy="{z2['y']}" r="24" fill="#14332B" stroke="#D9A76A" stroke-width="3.5"/>
        <text x="{z2['x']}" y="{z2['y']+7}" font-size="16.5" font-weight="800" fill="#D9A76A" text-anchor="middle">Z2</text>
        <rect x="{z2['x']-344}" y="{z2['y']-34}" width="314" height="68" rx="5" fill="#14332B" stroke="#D9A76A" stroke-width="2.4"/>
        <text x="{z2['x']-330}" y="{z2['y']-6}" font-size="17.5" font-weight="800" fill="#D9A76A">โซน 2: รอบบึงแก่นนคร (เลือก 4.44)</text>
        <text x="{z2['x']-330}" y="{z2['y']+20}" font-size="14.5" font-weight="600" fill="#F3EFE6">สงบ ร่มรื่น ติดสวนเดิน · อาคาร 820 ตร.ม.</text>
      </g>

      <g transform="translate({bkn['x']-12:.1f}, {bkn['y']+10:.1f})">
        <rect width="144" height="32" rx="4" fill="rgba(12,33,28,0.92)" stroke="#D9A76A" stroke-width="1.4"/>
        <text x="72" y="21" font-size="15.5" font-weight="800" fill="#D9A76A" text-anchor="middle">บึงแก่นนคร</text>
      </g>
    </svg>
    '''

svg_5yr_bar = build_5yr_grouped_bar_svg()
svg_payback = build_payback_curve_svg()
svg_offline_sat = build_offline_satellite_svg()

scrubber_years = [
    {"yr": 0, "base_cf": -capex["initial_capex_total"], "low_cf": -capex["initial_capex_total"], "base_np": 0, "low_np": 0}
] + [
    {
        "yr": b["year"],
        "base_cf": round(b["cum_net_cash_flow"]),
        "low_cf": round(l["cum_net_cash_flow"]),
        "base_np": round(b["net_profit"]),
        "low_np": round(l["net_profit"]),
    }
    for b, l in zip(base["years"], low["years"])
]
scrubber_json = json.dumps(scrubber_years, ensure_ascii=False)
map_info_json = json.dumps(pts, ensure_ascii=False)
roads_json = json.dumps(routes, ensure_ascii=False)

# CAPEX 2D Horizontal Bar Data (Single Source of Truth from financial_summary.json)
capex_items = [
    ("1. รีโนเวทอาคาร UD (820 ตร.ม.)", capex["renovation"], "#14332B", "47.6%"),
    ("2. เตียง 30 ชุด + อุปกรณ์กายภาพ", capex["equipment"], "#3A6B57", "21.9%"),
    ("3. เงินทุนหมุนเวียน 3 เดือน", capex["working_capital"], "#4A5552", "15.5%"),
    ("4. Smart Tech + เซนเซอร์ไร้สัมผัส", capex["smart_tech"], "#C2593A", "7.2%"),
    ("5. ใบอนุญาต + เตรียมเปิดศูนย์", capex["setup_licensing"], "#C98B4B", "4.5%"),
    ("6. เงินมัดจำเช่าอาคาร 3 เดือน", capex["deposit"], "#8C8275", "3.3%"),
]
capex_bars_html = ""
for idx_c, (lbl, val, col, pct_str) in enumerate(capex_items):
    pct_w = round((val / capex["initial_capex_total"]) * 100.0, 1)
    capex_bars_html += f'''
      <div class="capex-row">
        <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:5px;">
          <span style="font-size:19.5px;font-weight:700;color:var(--ink);">{lbl}</span>
          <span style="font-family:var(--font-mono);font-size:20px;font-weight:800;color:{col};">{fmt_thb(val)} บ. <span style="font-size:15.5px;color:var(--muted);">({pct_str})</span></span>
        </div>
        <div class="capex-track">
          <div class="capex-fill" style="--w:{pct_w}%;background:{col};animation-delay:{0.34 + idx_c*0.075:.2f}s;"></div>
        </div>
      </div>'''

# ---------------------------------------------------------------------------
# FULL 15-SLIDE PROJECTOR-READY AMAN / KINFOLK DECK
# ---------------------------------------------------------------------------
html = f'''<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover"/>
<title>อุ่นใจ เวลเนส เนอร์สซิ่งโฮม ขอนแก่น — Boutique Architectural Deck</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=JetBrains+Mono:wght@600;700&family=Noto+Serif+Thai:wght@600;700;800&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script type="importmap">
{{
  "imports": {{
    "three": "https://esm.sh/three@0.169.0",
    "three/addons/": "https://esm.sh/three@0.169.0/examples/jsm/"
  }}
}}
</script>
<style>
:root {{
  --travertine: #F3EFE6;
  --travertine-deep: #E8E0D2;
  --cream-card: #FAF7F2;
  --forest: #14332B;
  --forest-deep: #0B1F1A;
  --moss: #3A6B57;
  --moss-soft: #E5EDE9;
  --terracotta: #C2593A;
  --terracotta-soft: #F9EAE5;
  --clay-gold: #D9A76A;
  --clay-soft: #FBF3E4;
  --ink: #1C1917;
  --muted: #554E48;
  --hairline: #D4CBBB;
  --font-display: 'Noto Serif Thai', 'Cormorant Garamond', Georgia, serif;
  --font-serif-num: 'Cormorant Garamond', 'Noto Serif Thai', serif;
  --font-body: 'IBM Plex Sans Thai', 'Sarabun', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  /* Opus 5.5 Cinema Motion Token Scale (Zero ease-in · Tactile Spring Overshoot!) */
  --duration-stagger: 55ms;
  --duration-micro: 90ms;
  --duration-quick: 170ms;
  --duration-fast: 280ms;
  --duration-medium: 400ms;
  --duration-slow: 460ms;
  --ease-flow: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-opus-spring: cubic-bezier(0.34, 1.32, 0.64, 1);
  --ease-spring-ui: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-exit-smooth: cubic-bezier(0.32, 0.72, 0, 1);
  --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
  --ease-exit-crisp: cubic-bezier(0.32, 0.72, 0, 1);
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 100%; height: 100%; overflow: hidden;
  background: #0D1614;
  font-family: var(--font-body); color: var(--ink);
  user-select: none; -webkit-font-smoothing: antialiased;
}}
#stage-root {{
  position: fixed; inset: 0; overflow: hidden;
}}
#deck-scale {{
  position: absolute; left: 50%; top: 50%;
  width: 1920px; height: 1080px;
  min-width: 1920px; min-height: 1080px;
  flex-shrink: 0;
  transform-origin: center center;
  perspective: 1600px;
  box-shadow: 0 32px 96px rgba(0,0,0,0.65);
  background: var(--travertine); overflow: hidden;
}}
/* Subtle Opus 5.5 Cinema Viewfinder Crop Marks + Directional Transition Sheen */
#cinema-vf {{
  position: absolute; inset: 14px; z-index: 62; pointer-events: none;
  opacity: 0.52;
}}
#cinema-vf.vf-pulse {{
  animation: vfLockPulse 480ms var(--ease-opus-spring) both;
}}
@keyframes vfLockPulse {{
  0% {{ transform: scale(1.018); opacity: 0.92; }}
  100% {{ transform: scale(1); opacity: 0.52; }}
}}
.vf-corner {{
  position: absolute; width: 20px; height: 20px;
  border-color: rgba(217, 167, 106, 0.78); border-style: solid;
  filter: drop-shadow(0 1px 2px rgba(11, 31, 26, 0.35));
}}
.vf-tl {{ top: 0; left: 0; border-width: 2px 0 0 2px; }}
.vf-tr {{ top: 0; right: 0; border-width: 2px 2px 0 0; }}
.vf-bl {{ bottom: 0; left: 0; border-width: 0 0 2px 2px; }}
.vf-br {{ bottom: 0; right: 0; border-width: 0 2px 2px 0; }}

#slide-wipe-flash {{
  position: absolute; inset: 0; z-index: 61; pointer-events: none;
  opacity: 0;
  background: linear-gradient(102deg, transparent 0%, rgba(217,167,106,0.20) 44%, rgba(194,89,58,0.14) 55%, transparent 100%);
  will-change: transform, opacity;
}}
#slide-wipe-flash.wipe-next {{ animation: lightWipeNext 420ms var(--ease-out-expo) both; }}
#slide-wipe-flash.wipe-prev {{ animation: lightWipePrev 420ms var(--ease-out-expo) both; }}
@keyframes lightWipeNext {{
  0% {{ opacity: 0.95; transform: translate3d(80%, 0, 0); }}
  100% {{ opacity: 0; transform: translate3d(-110%, 0, 0); }}
}}
@keyframes lightWipePrev {{
  0% {{ opacity: 0.95; transform: translate3d(-80%, 0, 0); }}
  100% {{ opacity: 0; transform: translate3d(110%, 0, 0); }}
}}
#paper-grain {{
  position: absolute; inset: 0; pointer-events: none; z-index: 50; opacity: 0.028;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}}

/* Top Presentation Progress Rail (3px Aman Gold -> Terracotta) */
#deck-progress-track {{
  position: absolute; top: 0; left: 0; right: 0; height: 3.5px; z-index: 65;
  background: rgba(20, 51, 43, 0.14); pointer-events: none;
}}
#deck-progress-fill {{
  height: 100%; width: 6.67%;
  background: linear-gradient(90deg, var(--clay-gold) 0%, var(--terracotta) 100%);
  box-shadow: 0 0 10px rgba(217, 167, 106, 0.55);
  transition: width var(--duration-slow) var(--ease-out-expo);
}}

/* Opus 5.5 Cinema Camera Push Slide Transition (Depth Scale + 3D Yaw Recession · Zero ease-in!) */
.slide {{
  position: absolute; inset: 0; width: 1920px; height: 1080px;
  background: var(--travertine);
  padding: 40px 68px 54px 68px;
  display: flex; flex-direction: column;
  opacity: 0; pointer-events: none; visibility: hidden; z-index: 1;
  transform: translate3d(9.5%, 0, 0) scale(1.045);
  filter: brightness(1);
  transition:
    opacity var(--duration-slow) var(--ease-flow),
    transform var(--duration-slow) var(--ease-flow),
    filter var(--duration-medium) var(--ease-exit-smooth),
    visibility 0s linear var(--duration-slow);
  will-change: transform, opacity;
}}
.slide.dir-prev {{
  transform: translate3d(-9.5%, 0, 0) scale(1.045);
  transition: none;
}}
.slide.dir-next {{
  transform: translate3d(9.5%, 0, 0) scale(1.045);
  transition: none;
}}
.slide.slide-exit-next {{
  z-index: 2; visibility: visible; pointer-events: none;
  transform: translate3d(-6.5%, 0, 0) scale(0.925) rotateY(2.4deg);
  opacity: 0; filter: brightness(0.84);
  transition:
    opacity var(--duration-medium) var(--ease-exit-smooth),
    transform var(--duration-medium) var(--ease-exit-smooth),
    filter var(--duration-medium) var(--ease-exit-smooth),
    visibility 0s linear var(--duration-medium);
}}
.slide.slide-exit-prev {{
  z-index: 2; visibility: visible; pointer-events: none;
  transform: translate3d(6.5%, 0, 0) scale(0.925) rotateY(-2.4deg);
  opacity: 0; filter: brightness(0.84);
  transition:
    opacity var(--duration-medium) var(--ease-exit-smooth),
    transform var(--duration-medium) var(--ease-exit-smooth),
    filter var(--duration-medium) var(--ease-exit-smooth),
    visibility 0s linear var(--duration-medium);
}}
.slide.active {{
  z-index: 3;
  opacity: 1; pointer-events: auto; visibility: visible;
  transform: translate3d(0, 0, 0) scale(1) rotateY(0deg);
  filter: brightness(1);
  box-shadow: -24px 0 64px rgba(8, 22, 18, 0.28);
  transition:
    opacity var(--duration-slow) var(--ease-flow),
    transform var(--duration-slow) var(--ease-flow),
    filter var(--duration-slow) var(--ease-flow),
    visibility 0s linear 0s;
}}
.slide.full-bleed {{ padding: 0; }}

/* Panels */
.forest-panel {{
  background: linear-gradient(165deg, var(--forest) 0%, var(--forest-deep) 100%);
  color: var(--travertine);
  padding: 42px 52px 54px 52px;
  display: flex; flex-direction: column; justify-content: space-between;
  position: relative;
}}
.trav-panel {{
  background: var(--travertine);
  padding: 40px 62px 54px 54px;
  display: flex; flex-direction: column;
}}

/* Projector-Sized Editorial Typography */
.mag-kicker {{
  display: inline-flex; align-items: center; gap: 10px;
  font-family: var(--font-mono); font-size: 15px; font-weight: 700;
  letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--terracotta);
}}
.forest-panel .mag-kicker {{ color: var(--clay-gold); }}

h1.mag-h1 {{
  font-family: var(--font-display); font-size: 72px; font-weight: 800;
  line-height: 1.12; letter-spacing: -0.01em;
}}
h2.mag-title {{
  font-family: var(--font-display); font-size: 38px; font-weight: 800;
  line-height: 1.22; color: var(--ink); margin-top: 4px;
}}
.mag-rule {{
  display: flex; align-items: center; gap: 12px; margin: 12px 0 16px 0;
}}
.mag-rule::before {{ content: ''; width: 64px; height: 4px; background: var(--terracotta); }}
.mag-rule::after {{ content: ''; flex: 1; height: 1.5px; background: var(--hairline); }}

.hero-num {{
  font-family: var(--font-serif-num); font-weight: 700; line-height: 0.92;
  letter-spacing: -0.02em; font-variant-numeric: lining-nums;
}}
.terra {{ color: var(--terracotta); font-weight: 700; }}
.forest-txt {{ color: var(--forest); font-weight: 700; }}
.gold-txt {{ color: var(--clay-gold); font-weight: 700; }}

.exhibit-card {{
  background: var(--cream-card); border: 1.5px solid var(--hairline);
  border-radius: 6px; padding: 18px 22px;
  display: flex; flex-direction: column;
  box-shadow: 0 4px 16px rgba(20, 51, 43, 0.04);
  transition: transform var(--duration-fast) var(--ease-flow),
              box-shadow var(--duration-fast) var(--ease-flow),
              border-color var(--duration-quick) var(--ease-flow);
}}
@media (hover: hover) and (pointer: fine) {{
  .exhibit-card.lift-card:hover {{
    transform: translate3d(0, -3px, 0);
    box-shadow: 0 14px 32px rgba(20, 51, 43, 0.12);
    border-color: rgba(20, 51, 43, 0.45);
  }}
}}
.exhibit-head {{
  display: flex; justify-content: space-between; align-items: center;
  border-bottom: 2px solid var(--forest); padding-bottom: 8px; margin-bottom: 12px;
}}
.exhibit-title {{
  display: inline-flex; align-items: center; gap: 10px;
  font-family: var(--font-display); font-size: 22px; font-weight: 800; color: var(--forest);
}}
.exhibit-unit {{ font-family: var(--font-mono); font-size: 14px; font-weight: 700; color: var(--muted); }}

.foot-bar {{
  display: flex; justify-content: space-between; align-items: center;
  border-top: 1.5px solid var(--hairline); padding-top: 8px; margin-top: 12px;
  font-size: 15px; font-weight: 500; color: var(--muted); flex-shrink: 0;
}}
.pg-mark {{
  font-family: var(--font-serif-num); font-size: 22px; font-weight: 800; color: var(--terracotta);
}}

/* Tables (Projector-Grade 19-20px) */
table.mag-table {{ width: 100%; border-collapse: collapse; font-size: 19px; }}
table.mag-table thead th {{
  text-align: left; font-family: var(--font-display); font-weight: 800; font-size: 19px;
  color: var(--forest); border-bottom: 2.5px solid var(--forest); padding: 10px 10px;
}}
table.mag-table tbody td, table.mag-table tbody th {{
  text-align: left; padding: 12px 10px; border-bottom: 1.5px solid var(--hairline); vertical-align: middle; line-height: 1.38;
  transition: background var(--duration-quick) ease;
}}
table.mag-table tbody tr:hover td, table.mag-table tbody tr:hover th {{
  background: rgba(217, 167, 106, 0.11);
}}
table.mag-table tbody tr.aunjai-highlight-row {{
  position: relative; overflow: hidden;
}}
table.mag-table tbody tr.aunjai-highlight-row:hover td,
table.mag-table tbody tr.aunjai-highlight-row:hover th {{
  background: var(--forest);
}}
table.mag-table .num {{ text-align: right; font-family: var(--font-mono); font-weight: 700; }}
table.mag-table .ctr {{ text-align: center; font-family: var(--font-mono); font-weight: 700; }}
.prov-seal {{
  display: inline-flex; align-items: center; justify-content: center;
  padding: 4px 9px; border-radius: 4px; font-family: var(--font-mono);
  font-size: 13.5px; font-weight: 800; margin-right: 8px;
}}

/* Buttons & Tabs */
.tab-bar {{
  display: inline-flex; gap: 6px; background: var(--travertine-deep);
  padding: 5px; border-radius: 6px; flex-shrink: 0; white-space: nowrap;
  border: 1.5px solid var(--hairline);
}}
.tab-btn {{
  display: inline-flex; align-items: center; gap: 7px; white-space: nowrap;
  padding: 9px 15px; border: none; border-radius: 4px; cursor: pointer;
  font-family: var(--font-body); font-size: 16px; font-weight: 700;
  color: var(--muted); background: transparent;
  transition: background var(--duration-quick) ease, color var(--duration-quick) ease,
              transform var(--duration-micro) var(--ease-spring-ui), box-shadow var(--duration-quick) ease;
}}
.tab-btn:active {{ transform: scale(0.97); }}
.tab-btn.active {{ background: var(--forest); color: var(--travertine); box-shadow: 0 3px 10px rgba(20, 51, 43, 0.24); }}
.tab-btn:hover:not(.active) {{ background: rgba(255,255,255,0.82); color: var(--ink); }}
.tab-btn.accent-terra:not(.active) {{ color: var(--terracotta); }}

/* Slide 10 Interactive SVG Click-to-3D Zones & Floating Tooltip */
.svg-jump-zone {{ cursor: pointer; transition: opacity var(--duration-quick) ease, filter var(--duration-quick) ease; }}
.svg-jump-zone:hover {{ filter: drop-shadow(0 0 8px rgba(217,167,106,0.96)); opacity: 0.95; }}
.plan-tab-pane {{ animation: planTabReveal 340ms var(--ease-flow) backwards; }}
@keyframes planTabReveal {{
  0% {{ opacity: 0; transform: scale(0.986) translate3d(0, 10px, 0); clip-path: inset(0 0 12% 0); }}
  100% {{ opacity: 1; transform: scale(1) translate3d(0, 0, 0); clip-path: inset(0 0 0 0); }}
}}
#plan-hover-tip {{
  position: absolute; left: 20px; bottom: 18px; z-index: 30; pointer-events: none;
  display: inline-flex; align-items: center; gap: 10px;
  background: rgba(11, 31, 26, 0.94); color: var(--travertine);
  border: 1.5px solid var(--clay-gold); border-left: 5px solid var(--terracotta);
  border-radius: 6px; padding: 9px 16px; font-size: 15.5px; font-weight: 700;
  box-shadow: 0 12px 28px rgba(0,0,0,0.34);
  opacity: 0; transform: translateY(8px);
  transition: opacity var(--duration-quick) ease, transform var(--duration-quick) var(--ease-out-expo);
}}
#plan-hover-tip.visible {{ opacity: 1; transform: translateY(0); }}

/* Slide 11 Complete 16 Focus Zones (4 Category Tabs + Zero-Scroll 2-Column Compact Grid) */
#zone-cat-bar {{
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px;
  background: rgba(255,255,255,0.06); padding: 4px; border-radius: 6px;
  border: 1px solid rgba(217,167,106,0.28);
}}
.zone-cat-btn {{
  border: none; border-radius: 4px; padding: 6px 4px; cursor: pointer;
  background: transparent; color: #D7D1C5; font-family: var(--font-body);
  font-size: 13px; font-weight: 700; white-space: nowrap;
  transition: background var(--duration-quick) ease, color var(--duration-quick) ease, transform var(--duration-micro) ease;
}}
.zone-cat-btn:active {{ transform: scale(0.96); }}
.zone-cat-btn:hover:not(.active) {{ background: rgba(217,167,106,0.18); color: #FFFFFF; }}
.zone-cat-btn.active {{
  background: var(--clay-gold); color: var(--forest-deep); font-weight: 800;
  box-shadow: 0 2px 8px rgba(0,0,0,0.25);
}}
#zone-grid-16 {{
  flex: 1 1 auto; min-height: 0;
  display: grid; grid-template-columns: 1fr 1fr;
  grid-auto-rows: minmax(0, 1fr); gap: 6px;
  align-content: stretch;
}}
#zone-grid-16.filtered-view {{
  grid-auto-rows: minmax(66px, auto);
  align-content: start;
}}
.zone-focus-btn {{
  display: flex; align-items: center; gap: 8px; width: 100%; height: 100%;
  white-space: normal; justify-content: flex-start; text-align: left;
  background: rgba(255,255,255,0.07); border: 1.5px solid rgba(217,167,106,0.28);
  border-radius: 6px; padding: 6px 9px; color: var(--travertine);
  font-family: var(--font-body); font-size: 13.2px; line-height: 1.24;
  cursor: pointer;
  transition: background var(--duration-quick) ease, border-color var(--duration-quick) ease,
              transform var(--duration-micro) var(--ease-spring-ui), box-shadow var(--duration-quick) ease;
}}
.zone-focus-btn.zone-hidden {{ display: none !important; }}
.zone-focus-btn:active {{ transform: scale(0.97); }}
@media (hover: hover) and (pointer: fine) {{
  .zone-focus-btn:hover {{
    background: rgba(217,167,106,0.18); border-color: var(--clay-gold);
    transform: translate3d(0, -1px, 0);
  }}
}}
.zone-focus-btn.active {{
  background: rgba(194,89,58,0.42); border-color: var(--clay-gold);
  box-shadow: inset 4px 0 0 var(--terracotta), 0 4px 14px rgba(0,0,0,0.26);
}}
.zf-dot {{ width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; }}
.zf-copy {{ display: flex; flex-direction: column; gap: 1px; min-width: 0; }}
.zf-code {{ font-size: 13px; font-weight: 800; color: var(--clay-gold); line-height: 1.18; }}
.zf-sub {{ font-size: 11.8px; color: #E5E0D5; line-height: 1.18; opacity: 0.92; }}
#zone-live-card {{
  background: rgba(255,255,255,0.07); border: 1.5px solid rgba(217,167,106,0.38);
  border-left: 5px solid var(--terracotta); border-radius: 6px;
  padding: 9px 12px; display: flex; flex-direction: column; gap: 4px;
}}
#zone-live-title {{ font-size: 14px; font-weight: 800; color: var(--clay-gold); }}
#zone-live-desc {{ font-size: 13.2px; color: #EFEBE1; line-height: 1.35; }}
#btn-back-slide10 {{
  width: 100%; border: 1.5px solid rgba(217,167,106,0.55); cursor: pointer;
  background: rgba(217,167,106,0.14); color: var(--clay-gold);
  padding: 8px 12px; border-radius: 5px; font-family: var(--font-body);
  font-size: 13.8px; font-weight: 800; display: flex; align-items: center; justify-content: center; gap: 8px;
  transition: background var(--duration-quick) ease, color var(--duration-quick) ease, transform var(--duration-micro) ease;
}}
#btn-back-slide10:hover {{ background: var(--terracotta); color: #FFFFFF; border-color: var(--terracotta); }}
#btn-back-slide10:active {{ transform: scale(0.98); }}
.dark-tabs .tab-btn {{
  color: #E5E0D5; background: rgba(255,255,255,0.09); border: 1px solid rgba(217,167,106,0.28);
}}
.dark-tabs .tab-btn:hover:not(.active) {{
  background: rgba(217,167,106,0.24); color: #FFFFFF;
}}
.dark-tabs .tab-btn.active {{
  background: var(--terracotta); color: #FFFFFF; border-color: var(--clay-gold);
}}

/* Slide 11 Expanded 3D Fullscreen Overlay Mode (Instant grid toggle — zero resize spike) */
#slide-11-grid {{
  width: 100%; height: 100%; display: grid;
  grid-template-columns: minmax(0, 1fr) 540px;
  min-width: 0; min-height: 0; overflow: hidden;
}}
#slide-11-left {{ min-width: 0; min-height: 0; }}
#slide-11-grid.expanded-3d {{
  grid-template-columns: minmax(0, 1fr) 0px !important;
}}
#slide-11-grid.expanded-3d #slide-11-right {{
  display: none !important;
}}
#slide-11-grid.expanded-3d #slide-11-left {{
  padding: 22px 28px 50px 28px !important;
}}

/* Slide 13 Year Scrubber Active State */
.yr-btn {{ padding: 6px 11px; font-size: 15px; color: #CFC7BA; background: rgba(255,255,255,0.08); }}
.yr-btn:hover:not(.active) {{ background: rgba(217,167,106,0.25); color: #FFFFFF; }}
.yr-btn.active {{ background: var(--terracotta); color: #FFFFFF; font-weight: 800; }}

.svg-ico {{ flex-shrink: 0; vertical-align: middle; }}

/* SLIDE 01 FULL-BLEED BACKGROUND WITH FEATHERED BLUR + SHADOW BEHIND LEFT TEXT (RIGHT VILLA 100% SHARP) */
.cover-full-bg {{
  position: absolute; inset: 0; width: 100%; height: 100%;
  object-fit: cover; object-position: right center; z-index: 1;
}}
.cover-blur-left {{
  position: absolute; inset: 0; z-index: 2; pointer-events: none;
  backdrop-filter: blur(18px) saturate(1.06);
  -webkit-backdrop-filter: blur(18px) saturate(1.06);
  mask-image: linear-gradient(94deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.96) 36%, rgba(0,0,0,0.42) 47%, rgba(0,0,0,0) 58%);
  -webkit-mask-image: linear-gradient(94deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.96) 36%, rgba(0,0,0,0.42) 47%, rgba(0,0,0,0) 58%);
}}
.cover-blur-bottom {{
  position: absolute; inset: 0; z-index: 2; pointer-events: none;
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  mask-image: linear-gradient(0deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.88) 18%, rgba(0,0,0,0) 32%);
  -webkit-mask-image: linear-gradient(0deg, rgba(0,0,0,1) 0%, rgba(0,0,0,0.88) 18%, rgba(0,0,0,0) 32%);
}}
.cover-scrim {{
  position: absolute; inset: 0; z-index: 3; pointer-events: none;
  background:
    linear-gradient(94deg, rgba(9,26,22,0.86) 0%, rgba(11,31,26,0.72) 38%, rgba(11,31,26,0.22) 52%, rgba(11,31,26,0.0) 64%),
    linear-gradient(0deg, rgba(9,26,22,0.90) 0%, rgba(9,26,22,0.52) 18%, rgba(9,26,22,0) 36%);
}}
.cover-content {{
  position: relative; z-index: 4; width: 100%; height: 100%;
  padding: 50px 76px 58px 76px;
  display: flex; flex-direction: column; justify-content: space-between;
  color: var(--travertine);
  text-shadow: 0 3px 18px rgba(0,0,0,0.78), 0 1px 4px rgba(0,0,0,0.9);
}}

/* BMC 9-Block Projector Grid + Fixed Inline Flow + Click Lightbox */
.bmc-grid {{
  flex: 1 1 auto; display: grid; gap: 11px; min-height: 0;
  grid-template-columns: repeat(5, 1fr);
  grid-template-rows: 1fr 1fr 0.66fr;
}}
.bmc-cell {{
  background: var(--cream-card); border: 1.5px solid var(--hairline); border-top: 4px solid var(--forest);
  border-radius: 5px; padding: 12px 15px; display: flex; flex-direction: column; gap: 6px;
  cursor: pointer;
  transition: transform 220ms var(--ease-flow), box-shadow 220ms var(--ease-flow), border-color 180ms var(--ease-flow);
}}
.bmc-cell:active {{ transform: scale(0.985); }}
@media (hover: hover) and (pointer: fine) {{
  .bmc-cell:hover {{
    transform: translate3d(0, -3px, 0); box-shadow: 0 12px 28px rgba(20,51,43,0.16);
    border-color: var(--forest);
  }}
}}
.bmc-cell.terra-top {{ border-top-color: var(--terracotta); background: #FFFBF7; }}
.bmc-cell.dark-accent {{ background: var(--forest); color: var(--travertine); border-color: var(--forest); border-top: 4px solid var(--clay-gold); }}
.bmc-head {{
  display: flex; align-items: center; justify-content: space-between; flex-shrink: 0;
  font-family: var(--font-display); font-size: 18px; font-weight: 800; color: var(--forest);
  border-bottom: 1.5px solid var(--hairline); padding-bottom: 5px;
}}
.bmc-cell.terra-top .bmc-head {{ color: var(--terracotta); }}
.bmc-cell.dark-accent .bmc-head {{ color: var(--clay-gold); border-bottom-color: rgba(217,167,106,0.3); }}
.bmc-body {{
  display: block; font-size: 15.6px; line-height: 1.42; overflow: hidden;
}}
.bmc-item {{ margin-bottom: 6px; }}
.bmc-item:last-child {{ margin-bottom: 0; }}

/* BMC Interactive Lightbox Modal, Slide 13 Q&A What-If Modal & Slide 11 QR Modal (Asymmetric Open 260ms / Close 170ms · Zero ease-in!) */
#bmc-modal, #whatif-modal, #qr-modal {{
  position: fixed; inset: 0; z-index: 980; display: flex;
  align-items: center; justify-content: center;
  background: rgba(9, 22, 19, 0.78); backdrop-filter: blur(8px);
  padding: 40px;
  opacity: 0; visibility: hidden; pointer-events: none;
  transition: opacity var(--duration-quick) var(--ease-exit-smooth), visibility 0s linear var(--duration-quick);
}}
#bmc-modal.open, #whatif-modal.open, #qr-modal.open {{
  opacity: 1; visibility: visible; pointer-events: auto;
  transition: opacity var(--duration-fast) var(--ease-flow), visibility 0s linear 0s;
}}
#bmc-modal-card, #whatif-modal-card, #qr-modal-card {{
  width: 960px; max-width: 92vw; max-height: 92dvh; overflow-y: auto; background: var(--cream-card);
  border: 2px solid var(--clay-gold); border-top: 8px solid var(--terracotta);
  border-radius: 8px; padding: 24px 32px; color: var(--ink);
  box-shadow: 0 32px 84px rgba(0,0,0,0.6);
  transform: translate3d(0, 18px, 0) scale(0.96);
  transition: transform var(--duration-quick) var(--ease-exit-smooth), opacity var(--duration-quick) var(--ease-exit-smooth);
}}
#bmc-modal.open #bmc-modal-card, #whatif-modal.open #whatif-modal-card, #qr-modal.open #qr-modal-card {{
  transform: translate3d(0, 0, 0) scale(1);
  transition: transform var(--duration-fast) var(--ease-flow), opacity var(--duration-fast) var(--ease-flow);
}}
#qr-modal-card {{
  width: 960px; max-width: 94vw; max-height: 92dvh; overflow-y: auto;
  border-top: 7px solid var(--forest); padding: 20px 28px;
  background: linear-gradient(180deg, #FCF9F4 0%, #F6F1E7 100%);
}}
.qr-btn-gold {{
  background: linear-gradient(135deg, #D9A76A, #C28A48) !important;
  color: #0B1F1A !important;
  border-color: #E7BE87 !important;
  font-weight: 800 !important;
}}
.qr-btn-gold:hover {{
  filter: brightness(1.08);
}}
.qr-pass-grid {{
  display: grid; grid-template-columns: 306px minmax(0, 1fr); gap: 24px;
  margin-top: 14px; align-items: center;
}}
.qr-pass-left {{
  display: flex; flex-direction: column; align-items: center; gap: 10px;
  background: var(--travertine); border: 1.5px solid var(--hairline);
  border-radius: 12px; padding: 14px 14px 12px 14px;
}}
.qr-viewfinder {{
  position: relative; padding: 8px;
}}
.qr-viewfinder::before, .qr-viewfinder::after {{
  content: ''; position: absolute; width: 20px; height: 20px;
  border-color: var(--clay-gold); border-style: solid; pointer-events: none;
}}
.qr-viewfinder::before {{ top: 0; left: 0; border-width: 3px 0 0 3px; border-top-left-radius: 6px; }}
.qr-viewfinder::after {{ bottom: 0; right: 0; border-width: 0 3px 3px 0; border-bottom-right-radius: 6px; }}
.qr-svg-frame {{
  width: 244px; height: 244px; padding: 9px; background: #FFFFFF;
  border: 2px solid var(--forest); border-radius: 10px;
  box-shadow: 0 12px 30px rgba(20,51,43,0.12);
  display: flex; align-items: center; justify-content: center;
}}
.qr-svg-frame svg {{ width: 100%; height: 100%; display: block; }}
#qr-meta-pill {{
  font-family: var(--font-mono); font-size: 12.2px; font-weight: 800; color: var(--forest);
  background: #FFFFFF; border: 1.5px solid var(--clay-gold); border-radius: 999px;
  padding: 5px 14px; text-align: center; white-space: nowrap; max-width: 100%;
  overflow: hidden; text-overflow: ellipsis;
}}
.qr-mode-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
.qr-mode-btn {{
  padding: 10px 12px; border-radius: 7px; border: 1.5px solid var(--hairline);
  background: #FFFFFF; color: var(--forest); font-family: var(--font-body);
  font-size: 14px; font-weight: 800; cursor: pointer; white-space: nowrap;
  transition: background var(--duration-quick) ease, color var(--duration-quick) ease, border-color var(--duration-quick) ease;
}}
.qr-mode-btn.active {{ background: var(--forest); color: var(--clay-gold); border-color: var(--forest); }}
.qr-chip-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
.qr-chip-btn {{
  padding: 8px 12px; border-radius: 7px; border: 1.5px solid var(--hairline);
  background: #FFFFFF; color: var(--forest); font-family: var(--font-body);
  font-size: 13.5px; font-weight: 700; cursor: pointer; white-space: nowrap; text-align: center;
  transition: background var(--duration-quick) ease, color var(--duration-quick) ease, border-color var(--duration-quick) ease;
}}
.qr-chip-btn.active {{ background: var(--terracotta); color: #FFFFFF; border-color: var(--terracotta); }}
#qr-url-input {{
  flex: 1; min-width: 0; padding: 10px 11px; border-radius: 7px;
  border: 1.5px solid var(--hairline); background: #FFFFFF; color: var(--ink);
  font-family: var(--font-mono); font-size: 11.2px; font-weight: 600;
}}
#qr-url-input:focus {{ outline: none; border-color: var(--forest); box-shadow: 0 0 0 3px rgba(20,51,43,0.14); }}
@media (max-width: 880px) {{
  #qr-modal {{ padding: 14px; }}
  #qr-modal-card {{ padding: 18px 18px; }}
  .qr-pass-grid {{ grid-template-columns: 1fr; gap: 16px; }}
  .qr-svg-frame {{ width: 220px; height: 220px; }}
}}
@media (hover: none), (pointer: coarse) {{
  #presenter-hud {{ display: none !important; }}
  html, body, #stage-root {{ overscroll-behavior: none; touch-action: manipulation; }}
}}
#bmc-modal-card.dark-mode {{
  background: var(--forest); color: var(--travertine);
}}
#bmc-modal-body {{ font-size: 24px; line-height: 1.56; margin-top: 18px; min-height: 220px; }}
#bmc-modal-body .bmc-item {{ margin-bottom: 14px; }}
.bmc-nav-bar {{
  margin-top: 22px; padding-top: 14px; border-top: 1.5px solid var(--hairline);
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
}}
#bmc-modal-card.dark-mode .bmc-nav-bar {{ border-top-color: rgba(217,167,106,0.32); }}
.bmc-step-btn {{
  display: inline-flex; align-items: center; gap: 7px; cursor: pointer;
  background: var(--forest); color: var(--travertine); border: 1.5px solid var(--clay-gold);
  border-radius: 5px; padding: 8px 16px; font-family: var(--font-body); font-size: 16px; font-weight: 700;
  transition: background var(--duration-quick) ease, transform var(--duration-micro) ease;
}}
.bmc-step-btn:hover {{ background: var(--terracotta); color: #FFFFFF; border-color: var(--terracotta); }}
.bmc-step-btn:active {{ transform: scale(0.97); }}
#bmc-modal-card.dark-mode .bmc-step-btn {{ background: rgba(255,255,255,0.12); color: var(--clay-gold); }}
#bmc-modal-card.dark-mode .bmc-step-btn:hover {{ background: var(--terracotta); color: #FFFFFF; }}

/* Slide 13 Q&A What-If Sensitivity Controls */
.wi-slider-row {{ display: flex; flex-direction: column; justify-content: space-between; gap: 6px; margin-bottom: 0; min-height: 76px; }}
.wi-slider-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; font-size: 16px; font-weight: 700; white-space: nowrap; }}
.wi-range {{
  width: 100%; accent-color: var(--terracotta); height: 8px; cursor: pointer;
}}
.wi-kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 16px; }}
.wi-kpi-box {{
  background: var(--travertine); border: 1.5px solid var(--hairline); border-top: 4px solid var(--forest);
  border-radius: 6px; padding: 12px 14px;
}}
.wi-kpi-box.accent {{ background: var(--forest); color: var(--travertine); border-top-color: var(--clay-gold); border-color: var(--forest); }}
.wi-preset-btn {{
  border: 1.5px solid var(--hairline); background: var(--travertine); color: var(--forest);
  border-radius: 999px; padding: 6px 14px; font-family: var(--font-body); font-size: 14.5px; font-weight: 700;
  cursor: pointer;
  transition: background-color var(--duration-quick) var(--ease-flow),
              color var(--duration-quick) var(--ease-flow),
              border-color var(--duration-quick) var(--ease-flow),
              transform var(--duration-micro) var(--ease-flow);
}}
.wi-preset-btn:active {{ transform: scale(0.96); }}
.wi-preset-btn:hover, .wi-preset-btn.active {{
  background: var(--forest); color: var(--clay-gold); border-color: var(--forest);
}}

/* Slide 07 Real-Road Zoomable Satellite Viewport */
.sat-wrap {{
  position: relative; width: 100%; height: 100%; background: #0C1714; overflow: hidden;
}}
#kk-leaflet-map {{
  position: absolute; inset: 0; width: 100%; height: 100%; z-index: 2; background: #0C1714;
}}
#kk-offline-wrap {{
  position: absolute; inset: 0; width: 100%; height: 100%; z-index: 1; overflow: hidden;
}}
#kk-offline-pan {{
  position: relative; width: 100%; height: 100%; transform-origin: center center; transition: transform 0.2s ease;
}}
.sat-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.sat-overlay-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.sat-glass-pop {{
  position: absolute; left: 22px; top: 22px; max-width: 470px; z-index: 600;
  background: rgba(250,247,242,0.96); backdrop-filter: blur(10px);
  border: 2px solid var(--forest); border-left: 6px solid var(--terracotta);
  border-radius: 6px; padding: 14px 18px; box-shadow: 0 12px 32px rgba(0,0,0,0.45);
}}
.sat-controls {{
  position: absolute; right: 22px; top: 22px; z-index: 600;
  display: flex; flex-direction: column; gap: 6px;
}}
.sat-ctrl-btn {{
  width: 44px; height: 44px; border-radius: 6px; border: 1.5px solid var(--clay-gold);
  background: rgba(11,31,26,0.92); color: var(--travertine); cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  font-family: var(--font-mono); font-size: 16px; font-weight: 800;
  box-shadow: 0 6px 18px rgba(0,0,0,0.4); transition: background 0.18s;
}}
.sat-ctrl-btn:hover {{ background: var(--terracotta); }}
.sat-route-bar {{
  position: absolute; left: 22px; right: 22px; bottom: 20px; z-index: 600;
  display: flex; gap: 8px; flex-wrap: wrap;
}}
.sat-route-pill {{
  display: inline-flex; align-items: center; gap: 8px; cursor: pointer;
  background: rgba(11,31,26,0.92); color: var(--travertine);
  border: 1.5px solid rgba(217,167,106,0.55); border-radius: 999px;
  padding: 8px 15px; font-family: var(--font-body); font-size: 15px; font-weight: 700;
  box-shadow: 0 6px 18px rgba(0,0,0,0.4);
  transition: background-color 180ms var(--ease-flow), border-color 180ms var(--ease-flow),
              color 180ms var(--ease-flow), transform 120ms var(--ease-flow);
}}
.sat-route-pill:active {{ transform: scale(0.97); }}
.sat-route-pill:hover, .sat-route-pill.active {{
  background: var(--terracotta); border-color: #FFFFFF; color: #FFFFFF;
}}
.kk-div-pin {{
  display: inline-flex; align-items: center; gap: 8px; white-space: nowrap;
  width: max-content;
  padding: 6px 13px; border-radius: 6px; font-family: var(--font-body);
  font-size: 15px; font-weight: 800; box-shadow: 0 6px 18px rgba(0,0,0,0.62);
  border: 2px solid #FAF7F2;
}}
.leaflet-control-attribution {{ font-size: 11px !important; background: rgba(11,31,26,0.75) !important; color: #CFC7BA !important; }}
.leaflet-control-attribution a {{ color: #D9A76A !important; }}

/* Slide 12 Animated 2D CAPEX Horizontal Bars */
.capex-row {{ display: flex; flex-direction: column; }}
.capex-track {{
  width: 100%; height: 22px; background: var(--travertine-deep);
  border-radius: 4px; overflow: hidden; border: 1px solid var(--hairline);
}}
.capex-fill {{
  height: 100%; width: var(--w); border-radius: 3px;
  transform-origin: left center;
}}
@keyframes barGrowX {{
  0% {{ transform: scaleX(0); }}
  100% {{ transform: scaleX(1); }}
}}
.slide.active .capex-fill {{
  animation: barGrowX 740ms var(--ease-out-expo) backwards;
}}

/* Slide 13 Animated 2D Vertical Grouped Bars */
@keyframes barGrowY {{
  0% {{ transform: scaleY(0); }}
  100% {{ transform: scaleY(1); }}
}}
.slide.active .anim-bar {{
  animation: barGrowY 720ms var(--ease-opus-spring) backwards;
}}
.slide.active .anim-bar-lbl {{
  animation: pbFadeIn 420ms var(--ease-flow) backwards;
}}

/* Slide 15 Editorial Portrait Frame Cards (Role Removed · Taller Balanced Portraits) */
.team-grid {{
  flex: 1 1 auto; display: grid; grid-template-columns: repeat(5, 1fr); gap: 22px; min-height: 0;
}}
.member-v-card {{
  background: var(--cream-card); border: 1.5px solid var(--hairline); border-radius: 7px;
  overflow: hidden; display: flex; flex-direction: column;
  border-bottom: 5px solid var(--terracotta);
  box-shadow: 0 10px 28px rgba(28,25,23,0.06);
  transition: transform var(--duration-fast) var(--ease-flow),
              box-shadow var(--duration-fast) var(--ease-flow),
              border-color var(--duration-quick) var(--ease-flow);
}}
.member-photo-box {{
  position: relative; flex: 1 1 auto; min-height: 0; background: var(--travertine-deep); overflow: hidden;
}}
.member-photo-box img {{
  width: 100%; height: 100%; object-fit: cover; object-position: center 15%; display: block;
  transition: transform 420ms var(--ease-flow);
}}
@media (hover: hover) and (pointer: fine) {{
  .member-v-card:hover {{
    transform: translate3d(0, -4px, 0);
    box-shadow: 0 22px 48px rgba(20, 51, 43, 0.18);
    border-color: var(--clay-gold);
  }}
  .member-v-card:hover .member-photo-box img {{ transform: scale(1.045); }}
}}
.member-stamp {{
  position: absolute; top: 14px; left: 14px;
  background: rgba(20, 51, 43, 0.92); backdrop-filter: blur(6px);
  color: var(--clay-gold); border: 1.5px solid var(--clay-gold);
  font-family: var(--font-serif-num); font-size: 21px; font-weight: 700;
  padding: 4px 12px; border-radius: 4px;
}}
.member-meta-box {{
  padding: 16px 20px 18px 20px; display: flex; flex-direction: column; gap: 4px;
  flex: 0 0 156px; justify-content: center; background: var(--cream-card);
  border-top: 2px solid var(--clay-gold);
}}
.member-nick {{ font-family: var(--font-display); font-size: 33px; font-weight: 800; color: var(--forest); line-height: 1.1; }}
.member-name {{ font-size: 19.5px; font-weight: 700; color: var(--ink); margin-top: 2px; }}
.member-divider {{ height: 1px; background: var(--hairline); margin: 6px 0 4px 0; }}
.member-id {{ font-family: var(--font-mono); font-size: 15px; font-weight: 700; color: var(--terracotta); }}
.member-email {{ font-family: var(--font-mono); font-size: 12.8px; color: var(--muted); word-break: break-all; }}

/* =========================================================================
   OPUS 5.5 EDITORIAL KINETIC + VOX DATA + 3D SPRING MOTION ENGINE
   (Two-Stage Cinema Beat · Always-On by Default · Opt-in ?reduced=1 Only)
========================================================================== */
.count-val {{ font-variant-numeric: lining-nums; display: inline; }}

/* Opus 5.5 Highlighter Marker Wipe (OIAWkkSO4WY 7:37 Style · Dark Ink Readable at t=0!) */
.kw-mark, .kw-mark-terra, .kw-mark-gold, .kw-mark-dark {{
  position: relative; display: inline-block; z-index: 1;
  padding: 0 9px; margin: 0 2px; border-radius: 6px;
}}
.kw-mark::before, .kw-mark-terra::before, .kw-mark-gold::before, .kw-mark-dark::before {{
  content: ''; position: absolute; inset: 3px 0 1px 0; z-index: -1; border-radius: 6px;
  transform-origin: left center; transform: scaleX(0);
}}
.kw-mark::before {{ background: rgba(58, 107, 87, 0.22); }}
.kw-mark-terra::before {{ background: rgba(224, 114, 74, 0.34); }}
.kw-mark-gold::before {{ background: rgba(217, 167, 106, 0.42); }}
.kw-mark-dark::before {{ background: rgba(194, 89, 58, 0.88); }}
@keyframes kwWipeIn {{
  0% {{ transform: scaleX(0); opacity: 0.4; }}
  100% {{ transform: scaleX(1); opacity: 1; }}
}}
.slide.active .kw-mark::before,
.slide.active .kw-mark-terra::before,
.slide.active .kw-mark-gold::before,
.slide.active .kw-mark-dark::before {{
  animation: kwWipeIn 580ms var(--ease-out-expo) 410ms forwards;
}}

/* Vox Documentary Multiplier / KPI Spring Badge (OIAWkkSO4WY 11:20 Style) */
@keyframes voxBadgePop {{
  0% {{ opacity: 0; transform: scale(0.58) rotate(-4deg) translate3d(0, 16px, 0); }}
  100% {{ opacity: 1; transform: scale(1) rotate(0deg) translate3d(0, 0, 0); }}
}}
.vox-badge {{
  display: inline-flex; align-items: center; gap: 6px;
  padding: 3px 11px; border-radius: 5px;
  background: var(--clay-gold); color: var(--forest-deep);
  font-family: var(--font-mono); font-weight: 800; font-size: 0.72em;
  box-shadow: 0 4px 12px rgba(20, 51, 43, 0.22);
}}
.slide.active .vox-badge {{
  animation: voxBadgePop 560ms var(--ease-opus-spring) 520ms backwards;
}}

/* Beat 1 (+160ms Post-Open): Kinetic Headline Reveal + Sweeping Rule */
@keyframes kickerGlide {{
  0% {{ opacity: 0; transform: translate3d(-24px, 0, 0); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0); }}
}}
@keyframes titleBaselineReveal {{
  0% {{ opacity: 0.01; transform: translate3d(0, 34px, 0) scale(0.98); clip-path: inset(-10% -6% 105% -6%); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); clip-path: inset(-28% -6% -24% -6%); }}
}}
.slide.active .mag-kicker {{
  animation: kickerGlide 460ms var(--ease-flow) 150ms backwards;
}}
.slide.active h2.mag-title,
.slide.active h1.mag-h1 {{
  animation: titleBaselineReveal 620ms var(--ease-opus-spring) 185ms backwards;
}}

/* Beat 2 (+290ms Post-Open): Expressive 3D Perspective Spring & Kinetic Primitives */
@keyframes srSpring3D {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(0, 48px, 0) rotateX(10deg) scale(0.92); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateX(0deg) scale(1); }}
}}
@keyframes srRise {{
  0% {{ opacity: 0; transform: translate3d(0, 42px, 0) scale(0.96); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes srLeft {{
  0% {{ opacity: 0; transform: translate3d(-56px, 0, 0) scale(0.97); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes srRight {{
  0% {{ opacity: 0; transform: translate3d(56px, 0, 0) scale(0.97); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes srPop {{
  0% {{ opacity: 0; transform: scale(0.85) translate3d(0, 26px, 0); }}
  100% {{ opacity: 1; transform: scale(1) translate3d(0, 0, 0); }}
}}
@keyframes srCurtain {{
  0% {{ opacity: 0.01; clip-path: inset(100% 0 0 0); transform: scale(1.07); }}
  100% {{ opacity: 1; clip-path: inset(0 0 0 0); transform: scale(1); }}
}}
@keyframes towsTL {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(-40px, -28px, 0) rotateY(8deg) rotateX(-6deg) scale(0.90); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateY(0deg) rotateX(0deg) scale(1); }}
}}
@keyframes towsTR {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(40px, -28px, 0) rotateY(-8deg) rotateX(-6deg) scale(0.90); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateY(0deg) rotateX(0deg) scale(1); }}
}}
@keyframes towsBL {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(-40px, 28px, 0) rotateY(8deg) rotateX(6deg) scale(0.90); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateY(0deg) rotateX(0deg) scale(1); }}
}}
@keyframes towsBR {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(40px, 28px, 0) rotateY(-8deg) rotateX(6deg) scale(0.90); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateY(0deg) rotateX(0deg) scale(1); }}
}}
@keyframes ruleExpandX {{
  0% {{ transform: scaleX(0); opacity: 0.35; }}
  100% {{ transform: scaleX(1); opacity: 1; }}
}}
@keyframes focalGalleryGlide {{
  0% {{ opacity: 0; transform: perspective(1200px) translate3d(52px, 12px, 0) rotateY(-6deg) scale(0.95); }}
  100% {{ opacity: 1; transform: perspective(1200px) translate3d(0, 0, 0) rotateY(0deg) scale(1); }}
}}
.slide.active .focal-pop {{ animation: focalGalleryGlide 600ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 65ms + 290ms)) backwards; }}
.slide.active [data-anim="spring3d"] {{ animation: srSpring3D 640ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 65ms + 290ms)) backwards; }}
.slide.active [data-anim="rise"] {{ animation: srRise 580ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 60ms + 280ms)) backwards; }}
.slide.active [data-anim="left"] {{ animation: srLeft 580ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 60ms + 280ms)) backwards; }}
.slide.active [data-anim="right"] {{ animation: srRight 580ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 60ms + 280ms)) backwards; }}
.slide.active [data-anim="pop"] {{ animation: srPop 560ms var(--ease-opus-spring) var(--d, calc(var(--i, 0) * 60ms + 290ms)) backwards; }}
.slide.active [data-anim="curtain"] {{ animation: srCurtain 720ms var(--ease-out-expo) var(--d, calc(var(--i, 0) * 65ms + 300ms)) backwards; }}
.slide.active [data-anim="tows-tl"] {{ animation: towsTL 650ms var(--ease-opus-spring) var(--d, 290ms) backwards; }}
.slide.active [data-anim="tows-tr"] {{ animation: towsTR 650ms var(--ease-opus-spring) var(--d, 415ms) backwards; }}
.slide.active [data-anim="tows-bl"] {{ animation: towsBL 650ms var(--ease-opus-spring) var(--d, 415ms) backwards; }}
.slide.active [data-anim="tows-br"] {{ animation: towsBR 650ms var(--ease-opus-spring) var(--d, 520ms) backwards; }}
.slide.active .mag-rule::before {{ transform-origin: left center; animation: ruleExpandX 500ms var(--ease-out-expo) 230ms backwards; }}
.slide.active .mag-rule::after {{ transform-origin: left center; animation: ruleExpandX 620ms var(--ease-out-expo) 295ms backwards; }}

/* Slide 11 Dedicated 2D + 3D Synchronized Zone Grid Wave */
.slide[data-slide="11"].active #zone-grid-16 .zone-focus-btn {{
  animation: srPop 460ms var(--ease-opus-spring) var(--zd11, 340ms) backwards;
}}

/* Slide 01 Signature: Opening Curtain Drift + Seal SVG Draw + Gold Shimmer Line */
@keyframes coverCinemaDrift {{
  0% {{ transform: scale(1.12) translate3d(1.5%, 0, 0); }}
  7% {{ transform: scale(1.02) translate3d(0, 0, 0); }}
  100% {{ transform: scale(1.075) translate3d(-1.0%, -0.5%, 0); }}
}}
.slide.active .cover-full-bg {{
  animation: coverCinemaDrift 22s var(--ease-flow) forwards;
  will-change: transform;
}}
@keyframes sealStrokeDraw {{
  0% {{ stroke-dashoffset: 102; opacity: 0.2; }}
  100% {{ stroke-dashoffset: 0; opacity: 1; }}
}}
@keyframes heartPop {{
  0% {{ opacity: 0; transform: scale(0.45); }}
  72% {{ opacity: 1; transform: scale(1.18); }}
  100% {{ opacity: 1; transform: scale(1); }}
}}
.aunjai-seal-svg .seal-ring,
.aunjai-seal-svg .seal-roof,
.aunjai-seal-svg .seal-frame {{ stroke-dasharray: 102; stroke-dashoffset: 102; }}
.aunjai-seal-svg .seal-heart {{ transform-origin: 32px 34px; opacity: 0; }}
.slide.active .aunjai-seal-svg .seal-ring {{ animation: sealStrokeDraw 700ms var(--ease-out-expo) 150ms forwards; }}
.slide.active .aunjai-seal-svg .seal-roof {{ animation: sealStrokeDraw 540ms var(--ease-out-expo) 310ms forwards; }}
.slide.active .aunjai-seal-svg .seal-frame {{ animation: sealStrokeDraw 540ms var(--ease-out-expo) 430ms forwards; }}
.slide.active .aunjai-seal-svg .seal-heart {{ animation: heartPop 480ms var(--ease-opus-spring) 560ms forwards; }}

@keyframes coverBarDraw {{
  0% {{ transform: scaleX(0); opacity: 0.4; }}
  100% {{ transform: scaleX(1); opacity: 1; }}
}}
@keyframes goldBarSheen {{
  0% {{ background-position: -140% 0; }}
  100% {{ background-position: 240% 0; }}
}}
.cover-terra-bar {{
  transform-origin: left center;
  background-image: linear-gradient(105deg, var(--terracotta) 0%, var(--terracotta) 38%, #F4CE95 50%, var(--terracotta) 62%, var(--terracotta) 100%) !important;
  background-size: 240% 100%;
}}
.slide.active .cover-terra-bar {{
  animation: coverBarDraw 620ms var(--ease-out-expo) 210ms backwards, goldBarSheen 3.4s ease-in-out 1.0s infinite;
}}

/* Slide 03 Signature: White Space Row Subtle Warm Gold Sweep */
@keyframes rowHighlightGlow {{
  0%, 100% {{ box-shadow: inset 0 0 0 0 rgba(217, 167, 106, 0); }}
  50% {{ box-shadow: inset 8px 0 0 0 var(--clay-gold); }}
}}
.slide.active .aunjai-highlight-row {{ animation: srPop 580ms var(--ease-opus-spring) 560ms backwards, rowHighlightGlow 3.0s ease-in-out 1.2s infinite; }}

/* Slide 04 Signature: Live Zero-Tech Data Flow Pulse Sequence (Beat 2 Post-Open!) */
@keyframes flowStepPulse {{
  0%, 70%, 100% {{ box-shadow: 0 0 0 0 rgba(194, 89, 58, 0); }}
  18%, 36% {{ box-shadow: 0 10px 26px rgba(20, 51, 43, 0.25), 0 0 0 2.5px rgba(217, 167, 106, 0.72); }}
}}
@keyframes flowArrowBob {{
  0%, 100% {{ transform: translate3d(0, 0, 0); opacity: 0.78; }}
  50% {{ transform: translate3d(0, 5px, 0); opacity: 1; }}
}}
.slide.active .flow-step-1 {{ animation: srSpring3D 580ms var(--ease-opus-spring) 340ms backwards, flowStepPulse 4.0s ease-in-out 1.2s infinite; }}
.slide.active .flow-step-2 {{ animation: srSpring3D 580ms var(--ease-opus-spring) 470ms backwards, flowStepPulse 4.0s ease-in-out 2.5s infinite; }}
.slide.active .flow-step-3 {{ animation: srSpring3D 580ms var(--ease-opus-spring) 590ms backwards, flowStepPulse 4.0s ease-in-out 3.8s infinite; }}
.slide.active .flow-arrow-anim {{ animation: flowArrowBob 1.5s ease-in-out infinite; }}
.photo-zoom-card img {{ transition: transform 420ms var(--ease-flow); }}
@media (hover: hover) and (pointer: fine) {{
  .photo-zoom-card:hover img {{ transform: scale(1.045); }}
}}

/* Slide 07 Signature: Live OSRM Road Dash Flow */
@keyframes roadDashFlow {{
  0% {{ stroke-dashoffset: 52; }}
  100% {{ stroke-dashoffset: 0; }}
}}
.slide.active .road-flow-dash {{ animation: roadDashFlow 2.0s linear infinite; }}

/* Slide 08 Signature: Vertical Research Flow Arrow Bounce + Top Badge Pop */
.slide.active .need-arrow {{ animation: flowArrowBob 1.9s ease-in-out infinite; }}

/* Slide 09 Signature: Explorer Trail Draw-In + Centered SVG Pin Pops + Animated OECD/Kotter Gauges */
@keyframes trailDraw {{
  0% {{ stroke-dashoffset: 102; }}
  100% {{ stroke-dashoffset: 0; }}
}}
@keyframes trailDashMarch {{
  0% {{ stroke-dashoffset: 40; }}
  100% {{ stroke-dashoffset: 0; }}
}}
@keyframes gaugeFillX {{
  0% {{ transform: scaleX(0); }}
  100% {{ transform: scaleX(1); }}
}}
@keyframes breakevenPulse {{
  0%, 100% {{ transform: scaleY(1); box-shadow: 0 0 0 0 rgba(194,89,58,0.55); }}
  50% {{ transform: scaleY(1.2); box-shadow: 0 0 12px 2px rgba(194,89,58,0.8); }}
}}
.trail-halo-path {{ stroke-dasharray: 102; stroke-dashoffset: 102; }}
.slide.active .trail-halo-path {{ animation: trailDraw 980ms var(--ease-out-expo) 260ms forwards; }}
.slide.active .trail-dash-path {{ animation: trailDashMarch 2.2s linear infinite; }}
.trail-pin-g {{
  cursor: pointer;
  transform-box: fill-box; transform-origin: center center;
  transition: opacity var(--duration-quick) var(--ease-flow), filter var(--duration-quick) var(--ease-flow);
}}
.trail-pin-g.active-pin {{ filter: drop-shadow(0 6px 14px rgba(194, 89, 58, 0.36)); }}
.trail-pin-g .pin-ring {{ transition: transform var(--duration-fast) var(--ease-flow); }}
.trail-pin-g.active-pin .pin-ring {{ transform: scale(1.1); }}
@media (hover: hover) and (pointer: fine) {{
  .trail-pin-g:hover {{ filter: drop-shadow(0 6px 14px rgba(194, 89, 58, 0.36)); }}
  .trail-pin-g:hover .pin-ring {{ transform: scale(1.1); }}
}}
#trail-detail-strip {{
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: var(--travertine); border: 1.5px solid var(--hairline); border-left: 5px solid var(--terracotta);
  border-radius: 5px; padding: 6px 14px; margin-top: 2px; font-size: 15.5px; color: var(--ink);
  transition: border-color var(--duration-quick) var(--ease-flow), background-color var(--duration-quick) var(--ease-flow);
}}
.gauge-fill-anim {{ transform-origin: left center; }}
.slide.active .gauge-fill-anim {{ animation: gaugeFillX 760ms var(--ease-out-expo) var(--d, calc(var(--i, 0) * 75ms + 380ms)) backwards; }}
.slide.active .breakeven-marker {{ animation: breakevenPulse 2.0s ease-in-out 1.0s infinite; }}

/* Slide 13 Signature: Payback SVG Stroke Draw-In + Pulsing Ring (Beat 2 Post-Open!) */
@keyframes pbLineDraw {{
  0% {{ stroke-dashoffset: 102; }}
  100% {{ stroke-dashoffset: 0; }}
}}
@keyframes pbHaloPulse {{
  0%, 100% {{ transform: scale(1); opacity: 0.28; }}
  50% {{ transform: scale(1.48); opacity: 0.62; }}
}}
@keyframes pbFadeIn {{
  0% {{ opacity: 0; transform: translate3d(0, 10px, 0); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0); }}
}}
.pb-draw-base {{ stroke-dasharray: 102; stroke-dashoffset: 102; }}
.slide.active .pb-draw-base {{ animation: pbLineDraw 960ms var(--ease-out-expo) 360ms forwards; }}
.slide.active .pb-draw-low {{ animation: pbFadeIn 560ms var(--ease-flow) 520ms backwards; }}
.slide.active .pb-pos-area {{ animation: pbFadeIn 540ms var(--ease-flow) 680ms backwards; }}
.slide.active .pb-callout-group {{ animation: voxBadgePop 560ms var(--ease-opus-spring) 720ms backwards; }}
.slide.active .pb-pulse-ring {{ animation: pbHaloPulse 2.0s ease-in-out 1.1s infinite; }}
#pb-active-ring {{ transition: cx 340ms var(--ease-flow), cy 340ms var(--ease-flow); }}

/* Slide 15 Signature: Upward Architectural Portrait Curtain Reveal (Beat 2 Post-Open!) */
@keyframes portraitCurtain {{
  0% {{ clip-path: inset(100% 0 0 0); transform: scale(1.09); }}
  100% {{ clip-path: inset(0 0 0 0); transform: scale(1); }}
}}
.slide.active .member-v-card .member-photo-box img {{
  animation: portraitCurtain 760ms var(--ease-out-expo) var(--d, calc(var(--i, 0) * 75ms + 340ms)) backwards;
}}
.slide.active .member-v-card .member-stamp {{
  animation: voxBadgePop 520ms var(--ease-opus-spring) calc(var(--d, 340ms) + 260ms) backwards;
}}

/* AUTO-HIDE PRESENTER DOCK (Asymmetric Open 260ms / Close 170ms · Zero ease-in!) */
#presenter-hud {{
  position: fixed; bottom: 8px; left: 50%; z-index: 900;
  transform: translate3d(-50%, 84px, 0); opacity: 0; pointer-events: none;
  display: flex; align-items: center; gap: 6px;
  background: rgba(11, 31, 26, 0.95); backdrop-filter: blur(14px);
  border: 1.5px solid rgba(217,167,106,0.48); border-radius: 999px;
  padding: 5px 14px; color: var(--travertine); box-shadow: 0 14px 36px rgba(0,0,0,0.52);
  transition: transform var(--duration-quick) var(--ease-exit-smooth), opacity var(--duration-quick) var(--ease-exit-smooth);
}}
#presenter-hud.revealed,
#presenter-hud.pinned {{
  transform: translate3d(-50%, 0, 0); opacity: 1; pointer-events: auto;
  transition: transform var(--duration-fast) var(--ease-flow), opacity var(--duration-fast) var(--ease-flow);
}}
.hud-btn {{
  display: inline-flex; align-items: center; gap: 6px; white-space: nowrap;
  background: transparent; border: none; color: var(--travertine); cursor: pointer;
  padding: 5px 11px; border-radius: 999px; font-family: var(--font-body);
  font-size: 13.5px; font-weight: 600;
  transition: background-color var(--duration-quick) var(--ease-flow), transform var(--duration-micro) var(--ease-flow);
}}
@media (hover: hover) and (pointer: fine) {{
  .hud-btn:hover {{ background: rgba(217,167,106,0.22); }}
}}
.hud-btn:active {{ transform: scale(0.96); }}
.hud-div {{ width: 1px; height: 18px; background: rgba(217,167,106,0.3); }}
#hud-slide-title {{
  font-size: 13px; color: #E5DFD3; font-weight: 600; max-width: 240px;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}}

/* Animated Slide Drawer (Asymmetric Open 260ms / Close 170ms · Zero ease-in!) */
#slide-drawer {{
  position: fixed; bottom: 62px; left: 50%; z-index: 950;
  width: 880px; max-width: 92vw; background: rgba(11,31,26,0.97); backdrop-filter: blur(14px);
  border: 1.5px solid var(--clay-gold); border-radius: 10px;
  padding: 16px 18px 14px 18px; display: flex; flex-direction: column; gap: 12px;
  box-shadow: 0 26px 64px rgba(0,0,0,0.68);
  opacity: 0; visibility: hidden; pointer-events: none;
  transform: translate3d(-50%, 16px, 0) scale(0.97);
  transition: opacity var(--duration-quick) var(--ease-exit-smooth),
              transform var(--duration-quick) var(--ease-exit-smooth),
              visibility 0s linear var(--duration-quick);
}}
#slide-drawer.open {{
  opacity: 1; visibility: visible; pointer-events: auto;
  transform: translate3d(-50%, 0, 0) scale(1);
  transition: opacity var(--duration-fast) var(--ease-flow),
              transform var(--duration-fast) var(--ease-flow),
              visibility 0s linear 0s;
}}
#slide-drawer-grid {{
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
}}
.drawer-item {{
  text-align: left; background: rgba(255,255,255,0.06); border: 1px solid rgba(217,167,106,0.22);
  border-radius: 5px; padding: 9px 12px; color: var(--travertine); cursor: pointer;
  font-family: var(--font-body); font-size: 14px;
  transition: background-color var(--duration-quick) var(--ease-flow), border-color var(--duration-quick) var(--ease-flow), transform var(--duration-micro) var(--ease-flow);
}}
.drawer-item:active {{ transform: scale(0.98); }}
@media (hover: hover) and (pointer: fine) {{
  .drawer-item:hover {{ background: rgba(217,167,106,0.22); border-color: var(--clay-gold); transform: translate3d(0, -1px, 0); }}
}}
.drawer-item.current {{ background: var(--terracotta); border-color: var(--clay-gold); color: #FFFFFF; font-weight: 700; }}
.drawer-shortcuts {{
  border-top: 1px solid rgba(217,167,106,0.28); padding-top: 10px;
  display: flex; justify-content: center; gap: 18px; flex-wrap: wrap;
  font-size: 13px; color: #CFC7BA;
}}
.drawer-shortcuts kbd {{
  background: rgba(217,167,106,0.18); color: var(--clay-gold); border: 1px solid rgba(217,167,106,0.45);
  border-radius: 3px; padding: 1px 6px; font-family: var(--font-mono); font-size: 12px; font-weight: 700;
}}

/* Opt-In Reduced Motion ONLY via ?reduced=1 (Never blocked by Windows SPI_GETCLIENTAREAANIMATION=False!) */
html[data-motion="reduced"] *, html[data-motion="reduced"] *::before, html[data-motion="reduced"] *::after {{
  animation: none !important;
}}
html[data-motion="reduced"] .slide,
html[data-motion="reduced"] .slide.dir-prev,
html[data-motion="reduced"] .slide.dir-next,
html[data-motion="reduced"] .slide.slide-exit-next,
html[data-motion="reduced"] .slide.slide-exit-prev,
html[data-motion="reduced"] .slide.active {{
  transform: none !important;
  filter: none !important;
  transition: opacity 200ms ease, visibility 0s linear 200ms !important;
}}
html[data-motion="reduced"] .slide.active {{
  transition: opacity 200ms ease, visibility 0s linear 0s !important;
}}
html[data-motion="reduced"] .kw-mark::before,
html[data-motion="reduced"] .kw-mark-terra::before,
html[data-motion="reduced"] .kw-mark-gold::before,
html[data-motion="reduced"] .kw-mark-dark::before {{ transform: scaleX(1) !important; }}
html[data-motion="reduced"] .aunjai-seal-svg .seal-ring,
html[data-motion="reduced"] .aunjai-seal-svg .seal-roof,
html[data-motion="reduced"] .aunjai-seal-svg .seal-frame,
html[data-motion="reduced"] .trail-halo-path,
html[data-motion="reduced"] .pb-draw-base {{ stroke-dashoffset: 0 !important; }}
html[data-motion="reduced"] .aunjai-seal-svg .seal-heart {{ opacity: 1 !important; }}
html[data-motion="reduced"] .cover-full-bg {{ transform: none !important; }}
</style>
</head>
<body>
<div id="stage-root">
<div id="deck-scale">
<div id="paper-grain"></div>
<div id="slide-wipe-flash" aria-hidden="true"></div>
<div id="cinema-vf" aria-hidden="true"><span class="vf-corner vf-tl"></span><span class="vf-corner vf-tr"></span><span class="vf-corner vf-bl"></span><span class="vf-corner vf-br"></span></div>
<div id="deck-progress-track" aria-hidden="true"><div id="deck-progress-fill"></div></div>

<!-- =====================================================================
     SLIDE 01: COVER (100% Full-Bleed Hero Image + Feathered Blur Behind Text · ZERO BOXES)
====================================================================== -->
<section class="slide full-bleed active" data-slide="01" data-title="หน้าปกและวิสัยทัศน์โครงการ">
  <img src="./assets/images/hero_residence.png" alt="อาคารอุ่นใจ เวลเนส ริมบึงแก่นนคร" class="cover-full-bg"/>
  <div class="cover-blur-left"></div>
  <div class="cover-blur-bottom"></div>
  <div class="cover-scrim"></div>

  <div class="cover-content">
    <!-- Top Header Strip (No Box) -->
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <div style="display:flex;align-items:center;gap:18px;">
        {AUNJAI_SEAL_SVG}
        <div>
          <div style="font-family:var(--font-mono);font-size:17px;font-weight:800;letter-spacing:0.1em;color:var(--clay-gold);">
            HS 001-004 SMART CITIZEN · INVESTMENT PROPOSAL
          </div>
          <div style="font-size:20px;font-weight:600;color:#F3EFE6;margin-top:3px;">
            อาจารย์ผู้สอน: ดร.ภีมากร โดมมงคล · นำเสนอ 15 ธันวาคม 2569
          </div>
        </div>
      </div>
      <div style="text-align:right;background:rgba(11,31,26,0.58);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);padding:9px 16px;border-radius:8px;border:1px solid rgba(217,167,106,0.42);">
        <div style="font-family:var(--font-mono);font-size:18px;font-weight:800;letter-spacing:0.12em;color:var(--clay-gold);">BUENG KAEN NAKHON</div>
        <div style="font-size:19px;font-weight:600;color:#FAF7F2;margin-top:2px;">{icon("map_pin", 20)} เช่ารีโนเวท 2 ชั้น 820 ตร.ม. + สวนบำบัด 250 ตร.ม.</div>
      </div>
    </div>

    <!-- Center Hero Typography (No Box, Floating Over Feathered Blur + Shadow) -->
    <div style="max-width:1040px;">
      <div class="cover-terra-bar" style="width:92px;height:5px;background:var(--terracotta);margin-bottom:22px;box-shadow:0 2px 12px rgba(0,0,0,0.6);"></div>
      <h1 class="mag-h1" data-anim="rise" style="--i:0;color:#FFFFFF;"><span class="kw-mark-dark">อุ่นใจ เวลเนส</span><br/>เนอร์สซิ่งโฮม ขอนแก่น</h1>
      <div data-anim="rise" style="--i:3;font-family:var(--font-serif-num);font-size:42px;font-style:italic;font-weight:700;color:var(--clay-gold);margin-top:8px;">
        AunJai Wellness Residence Khon Kaen
      </div>
      <p data-anim="rise" style="--i:5;font-size:27px;font-weight:500;line-height:1.52;color:#FAF7F2;margin-top:22px;max-width:960px;">
        ที่พักผู้สูงอายุเชิงป้องกัน (Active Senior) ขอบบึงแก่นนคร ดูแล 24 ชม.<br/>
        เทคโนโลยีทั้งหมด<b style="color:var(--clay-gold);">อยู่ฝั่งผู้ดูแล (Zero-Tech)</b> ส่งความอุ่นใจให้ครอบครัวทุกเย็น
      </p>
    </div>

    <!-- Bottom 4 Giant Metrics Strip (No Box, Pure Hairline Divider) -->
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:28px;border-top:2px solid rgba(217,167,106,0.55);padding-top:24px;">
      <div data-anim="pop" style="--i:3;">
        <div class="hero-num gold-txt" style="font-size:84px;"><span class="count-val" data-count="30" data-decimals="0">30</span></div>
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;margin-top:4px;">เตียง + 6 Day-Care</div>
        <div style="font-size:18px;color:#E5DFD3;">เดี่ยว 12 / คู่ 9 ห้อง</div>
      </div>
      <div data-anim="pop" style="--i:4;">
        <div class="hero-num" style="font-size:84px;color:#FFFFFF;"><span class="count-val" data-count="7.755" data-decimals="3">7.755</span></div>
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;margin-top:4px;">ล้านบาท (CAPEX)</div>
        <div style="font-size:18px;color:#E5DFD3;">ทุนผู้ลงทุน 100% · ดอกเบี้ย 0</div>
      </div>
      <div data-anim="pop" style="--i:5;">
        <div class="hero-num" style="font-size:84px;color:#F5957A;"><span class="count-val" data-count="{base['roi_pct']:.2f}" data-decimals="2">{base['roi_pct']:.2f}</span>%</div>
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;margin-top:4px;">ROI เฉลี่ยต่อปี</div>
        <div style="font-size:18px;color:#E5DFD3;">เข้าพักฐานเฉลี่ย 80.6%</div>
      </div>
      <div data-anim="pop" style="--i:6;">
        <div class="hero-num gold-txt" style="font-size:84px;"><span class="count-val" data-count="{base['payback_years']:.2f}" data-decimals="2">{base['payback_years']:.2f}</span></div>
        <div style="font-size:22px;font-weight:800;color:#FFFFFF;margin-top:4px;">ปี (ระยะคืนทุน)</div>
        <div style="font-size:18px;color:#E5DFD3;">จุดคุ้มทุน {be['ebt_occ_pct']:.2f}% (~20 เตียง)</div>
      </div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 02: EXECUTIVE SUMMARY (Zero Dead Whitespace · Large 22.5px Copy)
====================================================================== -->
<section class="slide full-bleed" data-slide="02" data-title="บทสรุปผู้บริหาร">
  <div style="width:100%;height:100%;display:grid;grid-template-columns:540px 1fr;">
    <div class="forest-panel">
      <div>
        <div class="mag-kicker">{icon("layers", 18)} EXECUTIVE THESIS</div>
        <h2 style="font-family:var(--font-display);font-size:44px;color:var(--travertine);line-height:1.2;margin-top:14px;">
          เช่ารีโนเวท 30 เตียง<br/>ขอบบึงแก่นนคร
        </h2>
        <div style="width:60px;height:4px;background:var(--terracotta);margin-top:18px;"></div>
      </div>

      <div style="display:flex;flex-direction:column;gap:30px;">
        <div data-anim="left" style="--i:1;border-left:5px solid var(--terracotta);padding-left:22px;">
          <div style="font-size:16px;letter-spacing:0.08em;color:var(--clay-gold);font-family:var(--font-mono);font-weight:700;">PAYBACK PERIOD</div>
          <div class="hero-num" style="font-size:122px;color:#FFFFFF;margin-top:4px;"><span class="count-val" data-count="3.41" data-decimals="2">3.41</span> <span style="font-size:38px;">ปี</span></div>
          <div style="font-size:20px;color:#E5E0D5;margin-top:6px;">ROI เฉลี่ย <b class="gold-txt">{base['roi_pct']:.2f}%/ปี</b> · เงินสดปี 5 = <b>+4.39 ลบ.</b></div>
        </div>

        <div data-anim="left" style="--i:3;border-left:5px solid var(--clay-gold);padding-left:22px;">
          <div style="font-size:16px;letter-spacing:0.08em;color:var(--clay-gold);font-family:var(--font-mono);font-weight:700;">STRESS TEST (61% OCC)</div>
          <div class="hero-num" style="font-size:74px;color:#F5957A;margin-top:4px;">EBITDA +</div>
          <div style="font-size:20px;color:#E5E0D5;line-height:1.45;margin-top:4px;">เงินสดบวกทุกปี (+325k ถึง +899k บ.) ไม่ขาดสภาพคล่อง</div>
        </div>
      </div>

      <div style="font-size:15.5px;color:#BDB8AC;border-top:1.5px solid rgba(217,167,106,0.3);padding-top:14px;">
        ที่มา: สถิติผู้สูงอายุขอนแก่น (nso.go.th, 2567) &amp; โมเดลการเงิน 5 ปี
      </div>
    </div>

    <div class="trav-panel">
      <div class="mag-kicker">{icon("award", 18)} 5 ประเด็นตัดสินใจลงทุน</div>
      <h2 class="mag-title">คืนทุนไวใน <span class="kw-mark-terra">{base['payback_years']:.2f} ปี</span> พร้อมแผนคุมความเสี่ยงกรณีเข้าพักต่ำชัดเจน</h2>
      <div class="mag-rule"></div>

      <div style="flex:1;display:flex;flex-direction:column;gap:14px;min-height:0;">
        <div class="exhibit-card lift-card focal-pop" style="--i:0;flex:1;flex-direction:row;align-items:center;gap:24px;border-left:6px solid var(--forest);padding:16px 26px;">
          <div class="hero-num terra" style="font-size:62px;min-width:72px;">01</div>
          <div style="flex:1;font-size:23px;line-height:1.44;">
            <b class="forest-txt">เจาะช่องว่างตลาดขอนแก่น:</b> ผู้สูงอายุ <b>395,680 คน</b> แต่ศูนย์เดิมเน้นติดเตียง เราจับ <b>Active Senior</b> ที่ต้องการเพื่อนและกิจกรรมป้องกันเสื่อม
          </div>
        </div>

        <div class="exhibit-card lift-card focal-pop" style="--i:1;flex:1;flex-direction:row;align-items:center;gap:24px;border-left:6px solid var(--forest);padding:16px 26px;">
          <div class="hero-num terra" style="font-size:62px;min-width:72px;">02</div>
          <div style="flex:1;font-size:23px;line-height:1.44;">
            <b class="forest-txt">ทำเลรอบบึงแก่นนคร (4.44 / 5.00):</b> ชนะกังสดาลด้านความสงบและสวนเดิน เช่า <b>85,000 บ./ด.</b> (820 ตร.ม.) ถึง 3 รพ.หลักใน <b>10–25 นาที</b>
          </div>
        </div>

        <div class="exhibit-card lift-card focal-pop" style="--i:2;flex:1;flex-direction:row;align-items:center;gap:24px;border-left:6px solid var(--clay-gold);padding:16px 26px;">
          <div class="hero-num forest-txt" style="font-size:62px;min-width:72px;">03</div>
          <div style="flex:1;font-size:23px;line-height:1.44;">
            <b class="terra">Zero-Tech ฝั่งผู้สูงอายุ:</b> เทคโนโลยีทั้งหมดอยู่ฝั่งผู้ดูแล (แท็บเล็ต + เซนเซอร์ไร้สัมผัส) ส่งสรุปสุขภาพเข้า <b>LINE OA ญาติทุก 18:00 น.</b>
          </div>
        </div>

        <div class="exhibit-card lift-card focal-pop" style="--i:3;flex:1;flex-direction:row;align-items:center;gap:24px;border-left:6px solid var(--forest);padding:16px 26px;">
          <div class="hero-num terra" style="font-size:62px;min-width:72px;">04</div>
          <div style="flex:1;font-size:23px;line-height:1.44;">
            <b class="forest-txt">ผลตอบแทน Base Case แข็งแรง:</b> ทุน <b>7.755 ลบ.</b> (100% Equity) เฉลี่ย <b>29,800 บ./เตียง</b> กำไรเฉลี่ย 1.24 ลบ./ปี (<b class="forest-txt">ROI {base['roi_pct']:.2f}%</b> · คืนทุน <b class="terra">{base['payback_years']:.2f} ปี</b>)
          </div>
        </div>

        <div class="exhibit-card lift-card focal-pop" style="--i:4;flex:1;flex-direction:row;align-items:center;gap:24px;border-left:6px solid var(--terracotta);padding:16px 26px;">
          <div class="hero-num terra" style="font-size:62px;min-width:72px;">05</div>
          <div style="flex:1;font-size:23px;line-height:1.44;">
            <b class="terra">รองรับ Stress Test (61%):</b> EBITDA บวกทุกปี (+325k ถึง +899k บ.) แต่ไม่คืนทุนใน 5 ปี (ขาด 4.48 ลบ.) จึงคุมจุดคุ้มทุนที่ <b>63.61%</b> ด้วย Day-Care
          </div>
        </div>
      </div>

      <div class="foot-bar"><span>บทสรุปความคุ้มค่าโครงการลงทุน · ข้อมูลตรงกับไฟล์ Excel 100%</span><span class="pg-mark">02 / 15</span></div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 03: MARKET & WHITE SPACE (Projector-Sized Table & TAM/SAM/SOM)
====================================================================== -->
<section class="slide full-bleed" data-slide="03" data-title="โอกาสตลาดและคู่แข่งขอนแก่น">
  <div style="width:100%;height:100%;display:grid;grid-template-columns:680px 1fr;">
    <div class="forest-panel">
      <div>
        <div class="mag-kicker">{icon("users", 18)} MARKET OPPORTUNITY · NSO 2567</div>
        <div class="hero-num gold-txt focal-pop" style="font-size:118px;margin-top:12px;">
          <span class="count-val" data-count="395680" data-decimals="0">395,680</span>
        </div>
        <div style="font-family:var(--font-display);font-size:28px;font-weight:800;color:#FFFFFF;margin-top:6px;">
          ประชากรอายุ 60+ ปี จ.ขอนแก่น
        </div>
        <div style="font-size:19px;color:#DDD7CC;margin-top:4px;">ชาย 169,211 (42.8%) · หญิง 226,469 (57.2%) · Top 5 นอก กทม.</div>
      </div>

      <div style="display:flex;flex-direction:column;gap:16px;">
        <div data-anim="left" style="--i:1;background:rgba(255,255,255,0.08);border:1.5px solid rgba(217,167,106,0.45);padding:18px 22px;border-radius:5px;">
          <div style="font-family:var(--font-mono);font-size:15px;color:var(--clay-gold);font-weight:800;">TAM · ขอนแก่นทั้งจังหวัด</div>
          <div style="font-size:23px;font-weight:800;margin-top:4px;">395,680 คน (สังคมสูงอายุสมบูรณ์ &gt;20%)</div>
        </div>
        <div data-anim="left" style="--i:3;background:rgba(194,89,58,0.22);border:1.5px solid var(--terracotta);padding:18px 22px;border-radius:5px;margin-left:24px;">
          <div style="font-family:var(--font-mono);font-size:15px;color:#FCD3C7;font-weight:800;">SAM · เขตเมือง กำลังจ่าย 25k–35k</div>
          <div style="font-size:23px;font-weight:800;margin-top:4px;">~15,000–25,000 คน (บำนาญ / มข.)</div>
        </div>
        <div data-anim="left" style="--i:5;background:var(--clay-gold);color:var(--forest-deep);padding:20px 24px;border-radius:5px;margin-left:48px;">
          <div style="font-family:var(--font-mono);font-size:15px;font-weight:800;">SOM · เป้าหมาย 5 ปี (&lt; 0.2% ตลาดเมือง)</div>
          <div style="font-size:24px;font-weight:800;margin-top:4px;">30 เตียง + 6 Day-Care (~31 ท่าน/วัน)</div>
        </div>
      </div>

      <div style="font-size:18px;color:#E5E0D5;border-top:1.5px solid rgba(217,167,106,0.3);padding-top:14px;">
        จุดสังเกต: ครองส่วนแบ่งตลาดเขตเมืองเพียง <b class="gold-txt">0.2%</b> ก็เต็มเป้าเข้าพัก 88%
      </div>
    </div>

    <div class="trav-panel">
      <div class="mag-kicker">{icon("compass", 18)} COMPETITIVE LANDSCAPE IN KHON KAEN</div>
      <h2 class="mag-title">คู่แข่งขอนแก่นเน้นผู้ป่วยติดเตียง — เปิดช่องว่างชัดเจนให้ <span class="kw-mark-gold">Active Wellness</span></h2>
      <div class="mag-rule"></div>

      <div class="exhibit-card" style="flex:1;justify-content:space-between;gap:14px;">
        <div style="flex:1;display:flex;flex-direction:column;">
          <div class="exhibit-head"><span class="exhibit-title">{icon("chart_bar", 22)} เทียบคู่แข่งจริงในเขตเมืองขอนแก่น</span><span class="exhibit-unit">บาท / เดือน</span></div>
          <table class="mag-table" style="flex:1;">
            <thead>
              <tr><th>ผู้ให้บริการ</th><th class="num">ราคา/เดือน</th><th>กลุ่มเน้นหลัก</th><th>ช่องว่างที่ "อุ่นใจ" แตกต่าง</th></tr>
            </thead>
            <tbody>
              <tr data-anim="left" style="--i:0;">
                <th>{prov_seal("BS", "#E5E0D5", "#1C1917")} บ้านแสนรัก</th>
                <td class="num">15,000+</td>
                <td>ห้องรวม / พึ่งพิง</td>
                <td>เน้นประหยัด ขาดคลับ Active Senior</td>
              </tr>
              <tr data-anim="left" style="--i:1;">
                <th>{prov_seal("LL", "#E5EDE9", "#14332B")} บ้านลลิสา (บึงฯ)</th>
                <td class="num">18k–20k+</td>
                <td>ติดเตียง / พึ่งพิงสูง</td>
                <td>บรรยากาศเชิงการแพทย์ มากกว่าคลับ</td>
              </tr>
              <tr data-anim="left" style="--i:2;">
                <th>{prov_seal("KH", "#FBF3E4", "#92400E")} ขอนแก่นโฮมแคร์</th>
                <td class="num">25k–35k</td>
                <td>ฟื้นฟูหลังผ่าตัด/สโตรก</td>
                <td>ขาดสวนบำบัด &amp; คลาส Day-Care</td>
              </tr>
              <tr data-anim="left" style="--i:3;">
                <th>{prov_seal("FR", "#F9EAE5", "#9A3F25")} ฝากรัก (VIP)</th>
                <td class="num">27k–45k</td>
                <td>รวม 27k / เดี่ยว 45k</td>
                <td>ห้องเดี่ยวสูงกว่าเรท 34k ของเรา</td>
              </tr>
              <tr class="aunjai-highlight-row" style="background:var(--forest);color:var(--travertine);">
                <th style="color:var(--clay-gold);font-size:20px;">{prov_seal("AJ", "#C2593A", "#FFFFFF")} อุ่นใจ เวลเนส</th>
                <td class="num" style="color:var(--clay-gold);font-size:20px;">27k–34k</td>
                <td><b>Active Senior + DC</b></td>
                <td style="color:#E5EDE9;"><b>Wellness 4 ด้าน + รายงาน LINE รายวัน</b></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;">
          <div data-anim="rise" style="--i:7;background:var(--travertine);padding:16px 18px;border-top:4px solid var(--forest);border-radius:4px;">
            <div style="font-size:17px;font-weight:800;color:var(--forest);">White Space ราคา</div>
            <div style="font-size:18.5px;margin-top:4px;line-height:1.4;">คู่ 27k / เดี่ยว 34k คุ้มกว่า VIP เดิม ~25%</div>
          </div>
          <div data-anim="rise" style="--i:9;background:var(--terracotta-soft);padding:16px 18px;border-top:4px solid var(--terracotta);border-radius:4px;">
            <div style="font-size:17px;font-weight:800;color:var(--terracotta);">White Space บริการ</div>
            <div style="font-size:18.5px;margin-top:4px;line-height:1.4;">แยกกลุ่ม Active Senior ไม่อยู่ปนผู้ป่วยติดเตียง</div>
          </div>
          <div data-anim="rise" style="--i:11;background:var(--travertine);padding:16px 18px;border-top:4px solid var(--ink);border-radius:4px;">
            <div style="font-size:17px;font-weight:800;color:var(--ink);">ทดแทน (Substitutes)</div>
            <div style="font-size:18.5px;margin-top:4px;line-height:1.4;">ดูแลที่บ้าน 17k–22k ขาดเพื่อน กายภาพ &amp; UD</div>
          </div>
        </div>
      </div>
      <div class="foot-bar"><span>ที่มา: nso.go.th (2567), baanlalisa.com, baansanraknursinghome.com, khonkaenhomecare.com, udeemeesuk.com</span><span class="pg-mark">03 / 15</span></div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 04: TARGET, WELLNESS & ZERO-TECH (Zero Empty Gap in Flow Box)
====================================================================== -->
<section class="slide" data-slide="04" data-title="กลุ่มเป้าหมาย Wellness และ Zero-Tech">
  <div class="mag-kicker">{icon("heart_pulse", 18)} TARGET PERSONA · WELLNESS 4 DIMENSIONS · CAREGIVER-FIRST TECH</div>
  <h2 class="mag-title">แยกบทบาท <span class="kw-mark">"ผู้ใช้"</span> ออกจาก <span class="kw-mark-terra">"ผู้จ่าย"</span> และออกแบบเทคโนโลยีให้อยู่ฝั่งผู้ดูแลทั้งหมด</h2>
  <div class="mag-rule"></div>

  <div style="flex:1;display:flex;flex-direction:column;gap:18px;min-height:0;">
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px;">
      <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:0;border-top:5px solid var(--forest);padding:18px 22px;justify-content:space-between;">
        <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:8px;">
          <span class="exhibit-title">{icon("users", 22)} ผู้ใช้ &amp; ผู้จ่ายเงิน</span>
          <span class="hero-num terra" style="font-size:40px;">I</span>
        </div>
        <div style="font-size:19.5px;line-height:1.46;display:flex;flex-direction:column;gap:8px;">
          <div><b class="forest-txt">ผู้ใช้ (User):</b> Active Senior 60+ ช่วยตัวเองได้ แต่อยู่บ้านลำพัง เสี่ยงหกล้ม</div>
          <div><b class="forest-txt">ผู้จ่าย (Payer):</b> บำนาญ &amp; ลูกหลาน มข./แพทย์/เจ้าของกิจการ (25k–35k/ด.)</div>
        </div>
      </div>

      <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:1;border-top:5px solid var(--terracotta);padding:18px 22px;justify-content:space-between;">
        <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:8px;">
          <span class="exhibit-title" style="color:var(--terracotta);">{icon("sun", 22)} Wellness 4 มิติ</span>
          <span class="hero-num terra" style="font-size:40px;">II</span>
        </div>
        <div style="font-size:19.5px;line-height:1.46;display:flex;flex-direction:column;gap:6px;">
          <div><b class="terra">กาย:</b> ฝึกทรงตัว-โยคะเก้าอี้ โดยนักกายภาพ</div>
          <div><b class="terra">สมอง &amp; โภชนาการ:</b> เกมฝึกจำ + อาหารเฉพาะโรค 3 มื้อ</div>
          <div><b class="terra">สังคม:</b> คลับกลางวัน Day-Care 6 สิทธิ์</div>
        </div>
      </div>

      <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:2;background:var(--forest);color:var(--travertine);border-color:var(--forest);border-top:5px solid var(--clay-gold);padding:18px 22px;justify-content:space-between;">
        <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:8px;">
          <span class="exhibit-title" style="color:var(--clay-gold);">{icon("tablet", 22)} Caregiver-First Tech</span>
          <span class="hero-num gold-txt" style="font-size:40px;">III</span>
        </div>
        <div style="font-size:19.5px;line-height:1.46;display:flex;flex-direction:column;gap:8px;">
          <div><b class="gold-txt">ผู้สูงอายุ Zero-Tech:</b> ไม่ต้องกดแอป มีแค่สายดึงฉุกเฉิน &amp; เซนเซอร์ไร้สัมผัส</div>
          <div><b class="gold-txt">ผู้ดูแลบันทึกไว:</b> แท็บเล็ตเมนูภาพ &le; 5 นาที ส่ง <b>LINE OA ญาติทุกเย็น</b></div>
        </div>
      </div>
    </div>

    <!-- Bottom Triptych (Zero Whitespace in Right Card!) -->
    <div style="flex:1 1 auto;display:grid;grid-template-columns:1fr 1fr 1.15fr;gap:22px;min-height:0;">
      <div class="photo-zoom-card" data-anim="curtain" style="--i:2;position:relative;border-radius:6px;overflow:hidden;border:1.5px solid var(--hairline);">
        <img src="./assets/images/wellness_activity.png" alt="กิจกรรมกลุ่ม Active Senior" style="width:100%;height:100%;object-fit:cover;"/>
        <div style="position:absolute;bottom:0;left:0;right:0;background:linear-gradient(0deg,rgba(11,31,26,0.95),transparent);color:#FFFFFF;padding:34px 20px 16px 20px;display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:19px;font-weight:700;">{icon("trees", 20)} กิจกรรม Preventive Wellness</span>
          <span style="font-family:var(--font-mono);color:var(--clay-gold);font-size:16px;font-weight:800;">&ge; 5 วัน/สัปดาห์</span>
        </div>
      </div>

      <div class="photo-zoom-card" data-anim="curtain" style="--i:3;position:relative;border-radius:6px;overflow:hidden;border:1.5px solid var(--hairline);">
        <img src="./assets/images/caregiver_tablet.png" alt="ผู้ดูแลใช้แท็บเล็ตแทนผู้สูงอายุ" style="width:100%;height:100%;object-fit:cover;"/>
        <div style="position:absolute;bottom:0;left:0;right:0;background:linear-gradient(0deg,rgba(11,31,26,0.95),transparent);color:#FFFFFF;padding:34px 20px 16px 20px;display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:19px;font-weight:700;">{icon("tablet", 20)} ผู้สูงอายุผ่อนคลาย ไร้ภาระแอป</span>
          <span style="font-family:var(--font-mono);color:var(--clay-gold);font-size:16px;font-weight:800;">บันทึก &le; 5 นาที</span>
        </div>
      </div>

      <!-- Full-Height Zero-Gap Vertical Data Flow Graphic with Live Pulse Sequence -->
      <div class="exhibit-card" style="padding:18px 22px;display:flex;flex-direction:column;gap:12px;">
        <div class="exhibit-head" style="margin-bottom:2px;"><span class="exhibit-title">{icon("message", 22)} เส้นทางส่งข้อมูลสู่ครอบครัว</span><span class="exhibit-unit">ZERO-TECH FLOW</span></div>

        <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
          <div class="flow-step-1" style="flex:1;display:flex;align-items:center;gap:16px;background:var(--moss-soft);border:1.5px solid var(--forest);border-radius:6px;padding:12px 18px;">
            <div style="width:52px;height:52px;border-radius:50%;background:var(--forest);color:var(--clay-gold);display:flex;align-items:center;justify-content:center;flex-shrink:0;">{icon("heart_pulse", 26)}</div>
            <div style="flex:1;">
              <div style="font-size:20px;font-weight:800;color:var(--forest);">01 ผู้สูงอายุ (Zero-Tech 100%)</div>
              <div style="font-size:17.5px;color:var(--ink);">ใช้ชีวิตสบายๆ เฝ้าระวังด้วยเซนเซอร์ไร้สัมผัส</div>
            </div>
          </div>

          <div class="flow-arrow-anim" style="text-align:center;color:var(--terracotta);line-height:0.6;">{icon("arrow_down", 24)}</div>

          <div class="flow-step-2" style="flex:1;display:flex;align-items:center;gap:16px;background:var(--terracotta-soft);border:1.5px solid var(--terracotta);border-radius:6px;padding:12px 18px;">
            <div style="width:52px;height:52px;border-radius:50%;background:var(--terracotta);color:#FFFFFF;display:flex;align-items:center;justify-content:center;flex-shrink:0;">{icon("tablet", 26)}</div>
            <div style="flex:1;">
              <div style="font-size:20px;font-weight:800;color:#9A3F25;">02 Caregiver แท็บเล็ตเมนูภาพ</div>
              <div style="font-size:17.5px;color:var(--ink);">กดบันทึก 1 คลิก &le; 5 นาที/เวร ตัดสมุดจดซ้ำ</div>
            </div>
          </div>

          <div class="flow-arrow-anim" style="text-align:center;color:var(--forest);line-height:0.6;animation-delay:0.8s;">{icon("arrow_down", 24)}</div>

          <div class="flow-step-3" style="flex:1;display:flex;align-items:center;gap:16px;background:var(--forest);color:#FFFFFF;border-radius:6px;padding:12px 18px;border-left:6px solid var(--clay-gold);">
            <div style="width:52px;height:52px;border-radius:50%;background:var(--clay-gold);color:var(--forest-deep);display:flex;align-items:center;justify-content:center;flex-shrink:0;">{icon("message", 26)}</div>
            <div style="flex:1;">
              <div style="font-size:20px;font-weight:800;color:var(--clay-gold);">03 ส่ง LINE OA ครอบครัวอัตโนมัติ</div>
              <div style="font-size:17.5px;color:#F3EFE6;">สรุปค่าสุขภาพ + ภาพกิจกรรมทุกเย็น 18:00 น.</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot-bar"><span>อ้างอิงแนวคิด Wellness 4 ด้าน (HS001004 สัปดาห์ที่ 1 หน้า 65)</span><span class="pg-mark">04 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 05: WEEK 5 STRATEGY (NO 3D · HUGE 2x2 TOWS + ZERO-GAP PESTEL)
====================================================================== -->
<section class="slide full-bleed" data-slide="05" data-title="กลยุทธ์สัปดาห์ที่ 5 และ TOWS Matrix">
  <div style="width:100%;height:100%;display:grid;grid-template-columns:1.30fr 0.70fr;">
    <!-- Left Full-Size 2x2 Bold TOWS Matrix (Zero 3D, Huge Projector Fonts) -->
    <div class="trav-panel" style="padding-right:38px;">
      <div class="mag-kicker">{icon("target", 18)} STRATEGIC FORMULATION · TOWS MATRIX (WEEK 5)</div>
      <h2 class="mag-title">กลยุทธ์ <span class="kw-mark-terra">TOWS 4 ด้าน</span>: เจาะตลาด มข. ด้วย <span class="kw-mark-gold">Day-Care</span> และคุมความเสี่ยงจุดคุ้มทุน</h2>
      <div class="mag-rule"></div>

      <div style="flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:20px;min-height:0;">
        <div class="exhibit-card lift-card" data-anim="tows-tl" style="--i:0;background:#E2EFE8;border:2px solid #2A5B49;border-top:7px solid var(--forest);padding:24px 28px;justify-content:space-between;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <span style="background:var(--forest);color:var(--clay-gold);font-family:var(--font-mono);font-size:22px;font-weight:800;padding:6px 16px;border-radius:4px;">SO · เชิงรุก</span>
            <span style="font-size:17px;font-weight:800;color:var(--forest);">จุดแข็ง + โอกาส</span>
          </div>
          <div style="font-family:var(--font-display);font-size:27px;font-weight:800;color:var(--forest);line-height:1.25;">เจาะกลุ่มบำนาญ &amp; บุคลากร มข.</div>
          <div style="font-size:21px;color:var(--ink);line-height:1.5;">
            ใช้ทำเลสงบและราคา <b>27k–34k</b> ดึง Active Senior พร้อมเปิด <b>Day-Care ทดลอง 1 วัน</b> ก่อนเข้าพักประจำ
          </div>
        </div>

        <div class="exhibit-card lift-card" data-anim="tows-tr" style="--i:1;background:#FCEAE3;border:2px solid #D97A5C;border-top:7px solid var(--terracotta);padding:24px 28px;justify-content:space-between;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <span style="background:var(--terracotta);color:#FFFFFF;font-family:var(--font-mono);font-size:22px;font-weight:800;padding:6px 16px;border-radius:4px;">WO · ปรับปรุง</span>
            <span style="font-size:17px;font-weight:800;color:var(--terracotta);">แก้จุดอ่อน + โอกาส</span>
          </div>
          <div style="font-family:var(--font-display);font-size:27px;font-weight:800;color:var(--terracotta);line-height:1.25;">สร้างความเชื่อมั่นด้วย LINE OA</div>
          <div style="font-size:21px;color:var(--ink);line-height:1.5;">
            ชดเชยการเป็นแบรนด์ใหม่ด้วยความโปร่งใสส่ง <b>รายงานสุขภาพรายวัน</b> + คู่มือภาพ 1 หน้าให้ทีมใช้คล่อง
          </div>
        </div>

        <div class="exhibit-card lift-card" data-anim="tows-bl" style="--i:1;background:#E6F2EC;border:2px solid #4A856D;border-top:7px solid var(--moss);padding:24px 28px;justify-content:space-between;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <span style="background:var(--moss);color:#FFFFFF;font-family:var(--font-mono);font-size:22px;font-weight:800;padding:6px 16px;border-radius:4px;">ST · ป้องกัน</span>
            <span style="font-size:17px;font-weight:800;color:var(--moss);">จุดแข็ง + อุปสรรค</span>
          </div>
          <div style="font-family:var(--font-display);font-size:27px;font-weight:800;color:var(--moss);line-height:1.25;">เลี่ยงสงครามราคาเตียงติดเตียง</div>
          <div style="font-size:21px;color:var(--ink);line-height:1.5;">
            ชูจุดต่าง <b>สวนบำบัด UD + คลับกิจกรรมสังคม</b> ไม่ลงไปตัดราคากับศูนย์ผู้ป่วยเรท 15k–20k
          </div>
        </div>

        <div class="exhibit-card lift-card" data-anim="tows-br" style="--i:2;background:#F9E3E1;border:2px solid #B55449;border-top:7px solid #8B2E24;padding:24px 28px;justify-content:space-between;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <span style="background:#8B2E24;color:#FFFFFF;font-family:var(--font-mono);font-size:22px;font-weight:800;padding:6px 16px;border-radius:4px;">WT · คุมเสี่ยง</span>
            <span style="font-size:17px;font-weight:800;color:#8B2E24;">ลดจุดอ่อน + อุปสรรค</span>
          </div>
          <div style="font-family:var(--font-display);font-size:27px;font-weight:800;color:#8B2E24;line-height:1.25;">คุมจุดคุ้มทุน &amp; ชะลอกะเสริม</div>
          <div style="font-size:21px;color:var(--ink);line-height:1.5;">
            หากเข้าพัก <b>&lt; 65%</b> ให้เร่งอัดโปร <b>Day-Care</b> และชะลอจ้างพนักงานกะเสริมทันที
          </div>
        </div>
      </div>

      <div class="foot-bar"><span>ที่มา: ประยุกต์ CIPD (2025) PESTEL, Porter (1979) Five Forces และ Weihrich (1982) TOWS Matrix</span><span class="pg-mark">05 / 15</span></div>
    </div>

    <!-- Right Full-Bleed Forest Anchor (Zero Empty Middle Space!) -->
    <div class="forest-panel" style="gap:18px;">
      <div>
        <div class="mag-kicker">{icon("compass", 18)} EXTERNAL ENVIRONMENT</div>
        <h3 style="font-family:var(--font-display);font-size:32px;color:#FFFFFF;margin-top:8px;">แรงขับเคลื่อน PESTEL &amp; 5 Forces</h3>
        <div style="height:2px;background:rgba(217,167,106,0.38);margin-top:12px;"></div>
      </div>

      <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:14px;">
        <div data-anim="right" style="--i:2;flex:1;display:flex;align-items:center;gap:14px;background:rgba(255,255,255,0.06);border-left:4px solid var(--clay-gold);padding:14px 18px;border-radius:4px;font-size:19.5px;line-height:1.45;">
          <span class="gold-txt">{icon("users", 26)}</span>
          <div><b class="gold-txt">S สังคม:</b> ครอบครัวเดี่ยวขอนแก่นไม่มีเวลาดูแลกลางวัน แต่ผู้สูงอายุไม่ถนัดกดแอป</div>
        </div>
        <div data-anim="right" style="--i:4;flex:1;display:flex;align-items:center;gap:14px;background:rgba(255,255,255,0.06);border-left:4px solid var(--clay-gold);padding:14px 18px;border-radius:4px;font-size:19.5px;line-height:1.45;">
          <span class="gold-txt">{icon("ruler", 26)}</span>
          <div><b class="gold-txt">L กฎหมาย:</b> กฎกระทรวงฯ 2563 ทางเดิน &ge;90 ซม. / ผู้ดูแล &le;1:5 / รายได้ &gt;1.8M เข้า VAT</div>
        </div>
        <div data-anim="right" style="--i:6;flex:1;display:flex;align-items:center;gap:14px;background:rgba(194,89,58,0.16);border-left:4px solid var(--terracotta);padding:14px 18px;border-radius:4px;font-size:19.5px;line-height:1.45;">
          <span style="color:#F5957A;">{icon("shield", 26)}</span>
          <div><b style="color:#F5A38C;">Substitutes (สูง):</b> จ้างดูแลที่บ้าน 17k–22k/ด. ขาดเพื่อน กายภาพ และความปลอดภัย UD</div>
        </div>
        <div data-anim="right" style="--i:8;flex:1;display:flex;align-items:center;gap:14px;background:rgba(255,255,255,0.06);border-left:4px solid var(--clay-gold);padding:14px 18px;border-radius:4px;font-size:19.5px;line-height:1.45;">
          <span class="gold-txt">{icon("handshake", 26)}</span>
          <div><b class="gold-txt">Staff Supply:</b> ร่วมมือคณะพยาบาล &amp; เทคนิคการแพทย์ มข. ลดความเสี่ยงขาดคน</div>
        </div>
      </div>

      <div data-anim="rise" style="--i:10;background:rgba(194,89,58,0.22);border:2px solid var(--terracotta);padding:18px 22px;border-radius:5px;">
        <div style="display:flex;align-items:center;gap:10px;font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);margin-bottom:8px;">
          {icon("check", 22)} ตรวจ 3 ข้อก่อนเลือก (สัปดาห์ที่ 5)
        </div>
        <div style="font-size:18.5px;color:#FFFFFF;line-height:1.58;">
          1) ทุน <b>7.755M</b> เพียงพอ 100% ไร้หนี้และผู้ค้ำ<br/>
          2) เช่ารีโนเวททำได้จริง เปิดรับได้ใน 90 วัน<br/>
          3) ผู้สูงอายุไม่ต้องรับภาระเทคโนโลยีเลย
        </div>
      </div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 06: BUSINESS MODEL CANVAS (Rubric-Ready 9-Block + Click-to-Zoom Lightbox)
====================================================================== -->
<section class="slide" data-slide="06" data-title="Business Model Canvas (BMC) 9 ช่อง">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="mag-kicker">{icon("layers", 18)} THAI SME BUSINESS MODEL CANVAS (1 PAGE · CLICK ANY BLOCK TO ZOOM)</div>
      <h2 class="mag-title"><span class="kw-mark">BMC 9 ช่อง</span> เชื่อมโยงตรงกับโมเดล <span class="kw-mark-gold">30 เตียง + Day-Care</span> และโครงสร้างภาษี SME ไทย</h2>
    </div>
    <span style="font-family:var(--font-mono);font-size:15px;color:var(--terracotta);font-weight:800;white-space:nowrap;flex-shrink:0;">CAPEX 7.755M · 100% EQUITY · คลิกช่องเพื่อขยาย</span>
  </div>
  <div class="mag-rule"></div>

  <div class="bmc-grid">
    <div class="bmc-cell" data-bmc-order="8" data-anim="pop" data-bmc-title="8. พันธมิตรหลัก (Key Partners)" style="--i:3;grid-column:1;grid-row:1 / span 2;">
      <div class="bmc-head"><span>8. Key Partners</span>{icon("handshake", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="forest-txt">รพ.ส่งต่อฉุกเฉิน 3 แห่ง:</b> รพ.ขอนแก่น (3.5 กม. / 10–15 น.), รพ.กรุงเทพขอนแก่น (5.7 กม.), รพ.ศรีนครินทร์ มข. (7.1 กม.) ทำ MOU ส่งต่อด่วน</div>
        <div class="bmc-item"><b class="forest-txt">สถาบันผลิตบุคลากร:</b> คณะพยาบาล &amp; เทคนิคการแพทย์ มข., วพบ.ขอนแก่น ลดเสี่ยงขาดคน</div>
        <div class="bmc-item"><b class="forest-txt">ซัพพลายเออร์ท้องถิ่น:</b> ตลาดวัตถุดิบปลอดภัย (Credit 15–30 วัน) + ช่างติดตั้งอุปกรณ์ UD</div>
        <div class="bmc-item"><b class="forest-txt">ผู้ร่วมทุน 5 ราย:</b> ระดมทุน 100% Equity ไร้หนี้ธนาคารและผู้ค้ำประกัน</div>
      </div>
    </div>

    <div class="bmc-cell" data-bmc-order="7" data-anim="pop" data-bmc-title="7. กิจกรรมหลัก (Key Activities)" style="--i:1;grid-column:2;grid-row:1;">
      <div class="bmc-head"><span>7. Key Activities</span>{icon("heart_pulse", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="forest-txt">Wellness 4 ด้าน (&ge;5 วัน/สัปดาห์):</b> กายภาพฝึกทรงตัว, เกมฝึกสมอง, อาหารเฉพาะโรค 3 มื้อ+ว่าง</div>
        <div class="bmc-item"><b class="forest-txt">Smart Care 24 ชม.:</b> ผู้ดูแลบันทึกแท็บเล็ต &le;5 นาที/เวร + เฝ้าระวังฉุกเฉิน</div>
        <div class="bmc-item"><b class="forest-txt">Family Loop &amp; QA:</b> ส่ง LINE OA ทุก 18:00 น. + ตรวจมาตรฐานกฎฯ 2563</div>
      </div>
    </div>

    <div class="bmc-cell" data-bmc-order="6" data-anim="pop" data-bmc-title="6. ทรัพยากรหลัก (Key Resources)" style="--i:2;grid-column:2;grid-row:2;">
      <div class="bmc-head"><span>6. Key Resources</span>{icon("building", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="forest-txt">อาคารเช่ารีโนเวท:</b> 2 ชั้น 820 ตร.ม. ที่ดิน 220 ตร.ว. (30 เตียง + สวนบำบัด 250 ตร.ม.)</div>
        <div class="bmc-item"><b class="forest-txt">ทีม 12 ประจำ + พาร์ทไทม์:</b> พยาบาลวิชาชีพ (RN) 2 + Caregiver 7 (&le;1:5) + กายภาพ + แม่ครัว</div>
        <div class="bmc-item"><b class="forest-txt">Tech &amp; ทุน:</b> เซนเซอร์ไร้สัมผัส + แท็บเล็ต + ทุน 7.755 ลบ.</div>
      </div>
    </div>

    <div class="bmc-cell terra-top" data-bmc-order="2" data-anim="pop" data-bmc-title="2. คุณค่าที่ส่งมอบ (Value Propositions)" style="--i:0;grid-column:3;grid-row:1 / span 2;">
      <div class="bmc-head"><span>2. Value Propositions</span>{icon("award", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="terra">ต่อผู้สูงอายุ (Service User):</b><br/>• บ้านพักรีสอร์ตสงบขอบบึงแก่นนคร <b>ไม่อยู่ปะปนผู้ป่วยติดเตียงหนัก</b><br/>• <b>Zero-Tech 100%:</b> ผู้สูงอายุไม่ต้องกดแอปหรือสแกน QR เอง<br/>• <b>UD เต็มรูปแบบ:</b> ทางเดิน 1.80 ม., ทางลาด 1:12, พื้นกันลื่น R10/R11</div>
        <div class="bmc-item"><b class="terra">ต่อผู้จ่ายเงิน (Decision Payer):</b><br/>• อุ่นใจ 24 ชม. เห็นพัฒนาการและภาพถ่ายกิจกรรมจริงผ่าน <b>LINE OA ทุกเย็น</b><br/>• ทดลอง <b>Day-Care 1 วัน</b> ก่อนเข้าพักประจำ · คุ้มค่ากว่าเรท VIP ~25%</div>
      </div>
    </div>

    <div class="bmc-cell" data-bmc-order="4" data-anim="pop" data-bmc-title="4. ความสัมพันธ์ลูกค้า (Customer Relationships)" style="--i:1;grid-column:4;grid-row:1;">
      <div class="bmc-head"><span>4. Relationships</span>{icon("message", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="forest-txt">LINE OA Daily Loop:</b> รายงานสัญญาณชีพ + ภาพกิจกรรม 18:00 น. ทุกวัน</div>
        <div class="bmc-item"><b class="forest-txt">Family Review:</b> ประชุมสรุปผล ADL &amp; สมรรถภาพร่วมกับครอบครัวรายไตรมาส</div>
        <div class="bmc-item"><b class="forest-txt">Trial-to-Stay &amp; Referral:</b> ทดลอง Day-Care 1 วัน / พักสั้น 7 วัน + สิทธิ์แนะนำเครือข่าย มข.</div>
      </div>
    </div>

    <div class="bmc-cell" data-bmc-order="3" data-anim="pop" data-bmc-title="3. ช่องทางการเข้าถึง (Channels)" style="--i:2;grid-column:4;grid-row:2;">
      <div class="bmc-head"><span>3. Channels</span>{icon("megaphone", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="forest-txt">ดิจิทัลเจาะญาติ (30–55 ปี):</b> LINE OA (ตอบ &le;15 น.), FB ขอนแก่น, Google Maps รีวิว</div>
        <div class="bmc-item"><b class="forest-txt">เครือข่ายการแพทย์:</b> คลินิกกายภาพบำบัด &amp; จุดส่งต่อ รพ.ในเมือง</div>
        <div class="bmc-item"><b class="forest-txt">Open House:</b> งานตรวจสมรรถภาพฟรี (คุมไม่พึ่งช่องทางเดียว &gt;60%)</div>
      </div>
    </div>

    <div class="bmc-cell dark-accent" data-bmc-order="1" data-anim="pop" data-bmc-title="1. กลุ่มลูกค้าเป้าหมาย (Customer Segments)" style="--i:3;grid-column:5;grid-row:1 / span 2;">
      <div class="bmc-head"><span>1. Customer Segments</span>{icon("users", 20)}</div>
      <div class="bmc-body">
        <div class="bmc-item"><b class="gold-txt">ผู้ใช้บริการจริง (Service User):</b><br/>ผู้สูงอายุ <b>Active Senior 60+ ปี</b> ในขอนแก่น (ตลาดจังหวัด 395,680 คน) ที่ช่วยตัวเองได้ แต่อยู่บ้านกลางวันลำพัง เสี่ยงหกล้ม ต้องการเพื่อนและกิจกรรมป้องกันเสื่อม</div>
        <div class="bmc-item"><b class="gold-txt">ผู้ตัดสินใจ &amp; จ่ายเงิน (Payer):</b><br/>1) ข้าราชการบำนาญ / อดีตบุคลากร มข.<br/>2) ลูกหลานวัยทำงาน / เจ้าของกิจการ (กำลังจ่าย 25k–35k บ./ด.)<br/>3) ครอบครัวฝากดูแลกลางวัน (Day-Care 12,000 บ./ด.)</div>
      </div>
    </div>

    <div class="bmc-cell" data-bmc-order="9" data-anim="pop" data-bmc-title="9. โครงสร้างต้นทุน (CAPEX & OPEX)" style="--i:4;grid-column:1 / span 2;grid-row:3;display:grid;grid-template-columns:1fr 1fr;gap:14px;">
      <div style="border-right:1.5px solid var(--hairline);padding-right:12px;display:flex;flex-direction:column;">
        <div class="bmc-head" style="margin-bottom:4px;"><span>9. CAPEX 7.755 ลบ.</span>{icon("wallet", 18)}</div>
        <div class="bmc-body" style="font-size:15.2px;">
          <div class="bmc-item">รีโนเวท UD <b>3.69M</b> + เตียง/กายภาพ <b>1.70M</b> + Smart Tech <b>560k</b> + มัดจำ/เปิดศูนย์ <b>605k</b> + ทุนหมุนเวียน <b>1.20M</b></div>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;">
        <div class="bmc-head" style="margin-bottom:4px;"><span>Cash OPEX ปี 1</span>{icon("sliders", 18)}</div>
        <div class="bmc-body" style="font-size:15.2px;">
          <div class="bmc-item">คงที่ <b>401,500 บ./ด.</b> (คน+SSO 257.5k + เช่า 85k + อื่นๆ 59k) + ผันแปร <b>5,000 บ./เตียง</b> + เสื่อม <b>1.19M/ปี</b></div>
        </div>
      </div>
    </div>

    <div class="bmc-cell terra-top" data-bmc-order="5" data-anim="pop" data-bmc-title="5. กระแสรายได้และโครงสร้างภาษี SME" style="--i:4;grid-column:3 / span 3;grid-row:3;display:grid;grid-template-columns:1.18fr 0.82fr;gap:16px;">
      <div style="border-right:1.5px solid var(--hairline);padding-right:14px;display:flex;flex-direction:column;">
        <div class="bmc-head" style="margin-bottom:4px;"><span>5. Revenue Streams</span>{icon("trending", 18)}</div>
        <div class="bmc-body" style="font-size:15.2px;">
          <div class="bmc-item"><b>พักประจำ 30 เตียง (เฉลี่ย 29,800 บ./ด.):</b> เดี่ยว 12 @ 34,000 บ. + คู่ 18 @ 27,000 บ. · <b>Day-Care 6 สิทธิ์ @ 12,000 บ.</b> (รายได้ปี 1 = 7.73M → ปี 3 = <b>9.62M</b> → ปี 5 = 10.16M)</div>
        </div>
      </div>
      <div style="display:flex;flex-direction:column;">
        <div class="bmc-head" style="margin-bottom:4px;"><span>นิติบุคคล &amp; ภาษี SME</span>{icon("shield", 18)}</div>
        <div class="bmc-body" style="font-size:15.2px;">
          <div class="bmc-item"><b>บจก.</b> ทุนชำระ 5M + สำรอง 2.755M (ดอกเบี้ย 0%) · ภาษีขั้นบันได <b>0% / 15% / 20%</b> · ราคาไม่รวม VAT 7%</div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot-bar"><span>ที่มา: โครงสร้าง Thai SME Business Model Canvas (คลิกที่ช่องใดก็ได้เพื่อขยายอ่านคำถาม-ตอบ) · ตรงกับ Excel 100%</span><span class="pg-mark">06 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 07: REAL KHON KAEN ROAD ROUTES + ZOOMABLE SATELLITE MAP
====================================================================== -->
<section class="slide full-bleed" data-slide="07" data-title="แผนที่ดาวเทียมเส้นทางถนนจริงและเลือกทำเล">
  <div style="width:100%;height:100%;display:grid;grid-template-columns:1080px 1fr;">
    <!-- Left Interactive Zoomable Satellite Map (Live Leaflet Esri + Real OSRM Roads + Offline Fallback) -->
    <div class="sat-wrap" id="sat-viewport">
      <div id="kk-leaflet-map" aria-label="แผนที่ดาวเทียมจริงขอนแก่นพร้อมเส้นทางถนนและซูมเข้าออก"></div>
      <div id="kk-offline-wrap">
        <div id="kk-offline-pan">
          <img src="./assets/maps/khon_kaen_satellite_clean.png" class="sat-img" alt="Khon Kaen Real Satellite Imagery"/>
          {svg_offline_sat}
        </div>
      </div>

      <div class="sat-glass-pop">
        <div style="display:flex;align-items:center;gap:8px;font-family:var(--font-display);font-size:20px;font-weight:800;color:var(--forest);">
          {icon("map_pin", 22)} <span id="sat-pop-title">โซน 2: รอบบึงแก่นนคร (เลือกใช้ · 4.44)</span>
        </div>
        <div id="sat-pop-sub" style="font-size:16px;font-weight:500;color:var(--muted);margin-top:4px;">
          เส้นทางตามถนนจริงขอนแก่น (OSRM) · ซูมเข้า-ออกด้วยปุ่ม +/- หรือล้อเมาส์
        </div>
      </div>

      <div class="sat-controls" aria-label="ควบคุมการซูมแผนที่">
        <button type="button" class="sat-ctrl-btn" id="map-zoom-in" title="ซูมเข้า">{icon("plus", 22)}</button>
        <button type="button" class="sat-ctrl-btn" id="map-zoom-out" title="ซูมออก">{icon("minus", 22)}</button>
        <button type="button" class="sat-ctrl-btn" id="map-zoom-reset" title="รีเซ็ตมุมมอง">{icon("refresh", 20)}</button>
      </div>

      <div class="sat-route-bar">
        <button type="button" class="sat-route-pill active" data-route-focus="all">ทุกเส้นทางถนนจริง</button>
        <button type="button" class="sat-route-pill" data-route-focus="z2_to_kkh"><span style="width:12px;height:4px;background:#D9A76A;"></span>รพ.ขอนแก่น ({routes['z2_to_kkh']['distance_km']:.1f} กม.)</button>
        <button type="button" class="sat-route-pill" data-route-focus="z2_to_bkh"><span style="width:12px;height:4px;background:#E88B5A;"></span>รพ.กรุงเทพฯ ({routes['z2_to_bkh']['distance_km']:.1f} กม.)</button>
        <button type="button" class="sat-route-pill" data-route-focus="z2_to_sri"><span style="width:12px;height:4px;background:#FAF7F2;"></span>รพ.ศรีฯ มข. ({routes['z2_to_sri']['distance_km']:.1f} กม.)</button>
      </div>
    </div>

    <!-- Right Editorial Decision Panel (Projector Fonts, Zero Gap) -->
    <div class="trav-panel" style="padding:38px 48px 52px 44px;justify-content:space-between;gap:14px;">
      <div>
        <div class="mag-kicker">{icon("map_pin", 18)} SITE SELECTION · REAL ROADS &amp; ESRI SATELLITE</div>
        <h2 class="mag-title" style="font-size:33px;">เลือก <span class="kw-mark-gold">รอบบึงแก่นนคร</span> — อาคาร 820 ตร.ม. สงบและคุ้มค่าเช่า</h2>
        <div class="mag-rule" style="margin:10px 0 14px 0;"></div>

        <div data-anim="spring3d" style="--i:0;display:flex;align-items:center;justify-content:space-between;background:var(--cream-card);border:1.5px solid var(--hairline);border-left:6px solid var(--terracotta);padding:14px 20px;margin-bottom:14px;border-radius:5px;">
          <div>
            <div style="font-family:var(--font-mono);font-size:14px;color:var(--terracotta);font-weight:800;">WEIGHTED DECISION SCORE · VOX COMPARE</div>
            <div style="font-size:20px;font-weight:800;color:var(--ink);">โซน 2 รอบบึงแก่นนคร ชนะ โซน 1 กังสดาล</div>
          </div>
          <div style="display:flex;align-items:baseline;gap:8px;">
            <div class="hero-num forest-txt" style="font-size:60px;"><span class="count-val" data-count="4.44" data-decimals="2">4.44</span></div>
            <span class="vox-badge">VS 3.40</span>
          </div>
        </div>
      </div>

      <table class="mag-table" style="font-size:18.5px;flex:1;">
        <thead><tr><th>เกณฑ์คัดเลือกทำเล</th><th class="ctr">น้ำหนัก</th><th class="ctr">โซน 1</th><th class="ctr terra">โซน 2 บึงฯ</th></tr></thead>
        <tbody>
          <tr data-anim="right" style="--i:2;"><th>สภาพแวดล้อม Wellness &amp; 2 ชั้น</th><td class="ctr">30%</td><td class="ctr">2.5</td><td class="ctr forest-txt">4.8</td></tr>
          <tr data-anim="right" style="--i:3;"><th>ค่าเช่า &amp; พื้นที่จอด/รับส่ง</th><td class="ctr">25%</td><td class="ctr">2.8</td><td class="ctr forest-txt">4.5</td></tr>
          <tr data-anim="right" style="--i:4;"><th>ระยะเวลาถึง 3 รพ.หลัก (ถนนจริง)</th><td class="ctr">20%</td><td class="ctr"><b>4.9</b></td><td class="ctr">4.0</td></tr>
          <tr data-anim="right" style="--i:5;"><th>ความสะดวกญาติ &amp; Day-Care</th><td class="ctr">15%</td><td class="ctr">3.5</td><td class="ctr forest-txt">4.6</td></tr>
          <tr data-anim="right" style="--i:6;"><th>การเข้าถึงบุคลากรสายสุขภาพ</th><td class="ctr">10%</td><td class="ctr"><b>4.8</b></td><td class="ctr">4.0</td></tr>
          <tr data-anim="pop" style="--i:7;background:var(--moss-soft);"><th style="color:var(--forest);font-size:19.5px;">คะแนนรวมถ่วงน้ำหนัก</th><td class="ctr"><b>100%</b></td><td class="ctr"><b>3.40</b></td><td class="ctr terra" style="font-size:21px;">4.44 (เลือก)</td></tr>
        </tbody>
      </table>

      <div data-anim="rise" style="--i:8;background:var(--forest);color:var(--travertine);padding:18px 22px;border-radius:5px;border-top:4px solid var(--clay-gold);">
        <div style="font-family:var(--font-mono);font-size:14.5px;color:var(--clay-gold);font-weight:800;margin-bottom:10px;">
          {icon("building", 18)} SELECTED PROPERTY · BUENG KAEN NAKHON
        </div>
        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;">
          <div><div style="font-size:14.5px;color:#CFC7BA;">ที่ดิน</div><div style="font-size:23px;font-weight:800;">220 ตร.ว.</div><div style="font-size:14px;color:#CFC7BA;">880 ตร.ม.</div></div>
          <div><div style="font-size:14.5px;color:#CFC7BA;">อาคาร 2 ชั้น</div><div style="font-size:23px;font-weight:800;">820 ตร.ม.</div><div style="font-size:14px;color:#CFC7BA;">430 + 390</div></div>
          <div><div style="font-size:14.5px;color:#CFC7BA;">ห้อง / เตียง</div><div style="font-size:23px;font-weight:800;color:var(--clay-gold);">21 / 30</div><div style="font-size:14px;color:#CFC7BA;">เดี่ยว 12 คู่ 9</div></div>
          <div><div style="font-size:14.5px;color:#CFC7BA;">ค่าเช่า</div><div style="font-size:23px;font-weight:800;color:var(--clay-gold);">85,000 บ.</div><div style="font-size:14px;color:#CFC7BA;">50k–120k/ด.</div></div>
        </div>
      </div>

      <div class="foot-bar" style="margin-top:4px;"><span>ที่มา: Esri World Imagery, เส้นทางถนนจริง OSRM/OSM, nayoo.co, propertyhub.in.th</span><span class="pg-mark">07 / 15</span></div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 08: USER NEEDS ASSESSMENT (NEW 4-COLUMN VERTICAL INFOGRAPHIC)
====================================================================== -->
<section class="slide" data-slide="08" data-title="ความต้องการผู้ใช้เชื่อมบริการและพื้นที่">
  <div class="mag-kicker">{icon("book", 18)} EVIDENCE-BASED USER NEEDS · GRAPHIC TRANSLATION MAP</div>
  <h2 class="mag-title">4 ความต้องการจากงานวิจัยไทย ถูกแปลงตรงสู่ <span class="kw-mark">"บริการ"</span> และ <span class="kw-mark-terra">"พื้นที่อาคาร"</span></h2>
  <div class="mag-rule"></div>

  <div style="flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:22px;min-height:0;">
    <!-- Column 01 -->
    <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:0;padding:0;overflow:hidden;border-top:6px solid var(--forest);justify-content:space-between;">
      <div style="background:var(--forest);color:#FFFFFF;padding:20px 22px;text-align:center;">
        <div style="width:68px;height:68px;margin:0 auto 10px auto;border-radius:50%;background:rgba(217,167,106,0.18);border:2.5px solid var(--clay-gold);color:var(--clay-gold);display:flex;align-items:center;justify-content:center;">
          {icon("shield", 34)}
        </div>
        <div style="font-family:var(--font-mono);font-size:14px;color:var(--clay-gold);font-weight:800;">NEED 01 · ru.ac.th &amp; ThaiJO</div>
        <div style="font-family:var(--font-display);font-size:23px;font-weight:800;margin-top:4px;line-height:1.25;">ป้องกันหกล้ม &amp;<br/>ฉุกเฉิน 24 ชม.</div>
      </div>

      <div style="flex:1;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div class="need-arrow" style="text-align:center;color:var(--terracotta);font-size:15px;font-weight:800;">{icon("arrow_down", 20)} บริการ Wellness / Tech</div>
        <div style="flex:1;background:var(--moss-soft);border-left:5px solid var(--forest);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>คลาสฝึกทรงตัวโดยนักกายภาพ + <b>เซนเซอร์ตรวจล้มเชื่อม Caregiver Dashboard</b></div>
        </div>
        <div class="need-arrow" style="text-align:center;color:var(--forest);font-size:15px;font-weight:800;animation-delay:0.4s;">{icon("arrow_down", 20)} พื้นที่ &amp; สถาปัตยกรรม UD</div>
        <div style="flex:1;background:var(--travertine);border:1.5px solid var(--hairline);border-left:5px solid var(--terracotta);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div><b>ทางลาด 1:12</b> + ลิฟต์โดยสาร + พื้นกันลื่น R10/R11 + <b>ทางเดินกว้าง 1.80 ม.</b></div>
        </div>
      </div>
    </div>

    <!-- Column 02 -->
    <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:1;padding:0;overflow:hidden;border-top:6px solid var(--moss);justify-content:space-between;">
      <div style="background:var(--moss);color:#FFFFFF;padding:20px 22px;text-align:center;">
        <div style="width:68px;height:68px;margin:0 auto 10px auto;border-radius:50%;background:rgba(255,255,255,0.16);border:2.5px solid #FAF7F2;color:#FAF7F2;display:flex;align-items:center;justify-content:center;">
          {icon("sun", 34)}
        </div>
        <div style="font-family:var(--font-mono);font-size:14px;color:#E5EDE9;font-weight:800;">NEED 02 · ThaiJO &amp; Wellness 4</div>
        <div style="font-family:var(--font-display);font-size:23px;font-weight:800;margin-top:4px;line-height:1.25;">สังคมเพื่อนวัยเดียว<br/>ลดภาวะซึมเศร้า</div>
      </div>

      <div style="flex:1;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div class="need-arrow" style="text-align:center;color:var(--terracotta);font-size:15px;font-weight:800;animation-delay:0.2s;">{icon("arrow_down", 20)} บริการ Wellness / Tech</div>
        <div style="flex:1;background:var(--moss-soft);border-left:5px solid var(--moss);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>กิจกรรมกลุ่ม Preventive Longevity รายวัน + เปิด <b>Day-Care Club</b> กลางวัน</div>
        </div>
        <div class="need-arrow" style="text-align:center;color:var(--forest);font-size:15px;font-weight:800;animation-delay:0.6s;">{icon("arrow_down", 20)} พื้นที่ &amp; สถาปัตยกรรม UD</div>
        <div style="flex:1;background:var(--travertine);border:1.5px solid var(--hairline);border-left:5px solid var(--moss);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div><b>โถงกิจกรรมโปร่งแสง 100 ตร.ม.</b> + <b>สวนเดินบำบัด 250 ตร.ม.</b> ม้านั่งทุก 10 ม.</div>
        </div>
      </div>
    </div>

    <!-- Column 03 -->
    <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:2;padding:0;overflow:hidden;border-top:6px solid var(--terracotta);justify-content:space-between;">
      <div style="background:var(--terracotta);color:#FFFFFF;padding:20px 22px;text-align:center;">
        <div style="width:68px;height:68px;margin:0 auto 10px auto;border-radius:50%;background:rgba(255,255,255,0.18);border:2.5px solid #FAF7F2;color:#FAF7F2;display:flex;align-items:center;justify-content:center;">
          {icon("tablet", 34)}
        </div>
        <div style="font-family:var(--font-mono);font-size:14px;color:#FDE2D9;font-weight:800;">NEED 03 · ThaiJO &amp; tu.ac.th</div>
        <div style="font-family:var(--font-display);font-size:23px;font-weight:800;margin-top:4px;line-height:1.25;">ลูกหลานอุ่นใจ<br/>ผู้สูงวัยไม่กดแอป</div>
      </div>

      <div style="flex:1;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div class="need-arrow" style="text-align:center;color:var(--terracotta);font-size:15px;font-weight:800;animation-delay:0.4s;">{icon("arrow_down", 20)} บริการ Wellness / Tech</div>
        <div style="flex:1;background:var(--terracotta-soft);border-left:5px solid var(--terracotta);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>Caregiver กดแท็บเล็ต 1 คลิก ส่งสรุป+ภาพเข้า <b>LINE OA ครอบครัว</b> ทุกเย็น</div>
        </div>
        <div class="need-arrow" style="text-align:center;color:var(--forest);font-size:15px;font-weight:800;animation-delay:0.8s;">{icon("arrow_down", 20)} พื้นที่ &amp; สถาปัตยกรรม UD</div>
        <div style="flex:1;background:var(--travertine);border:1.5px solid var(--hairline);border-left:5px solid var(--terracotta);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>ตั้ง <b>Smart Command Desk</b> จุดกึ่งกลางอาคาร + มุมญาติเยี่ยม &amp; Video Call</div>
        </div>
      </div>
    </div>

    <!-- Column 04 -->
    <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:3;padding:0;overflow:hidden;border-top:6px solid var(--ink);justify-content:space-between;">
      <div style="background:var(--ink);color:#FFFFFF;padding:20px 22px;text-align:center;">
        <div style="width:68px;height:68px;margin:0 auto 10px auto;border-radius:50%;background:rgba(217,167,106,0.18);border:2.5px solid var(--clay-gold);color:var(--clay-gold);display:flex;align-items:center;justify-content:center;">
          {icon("stethoscope", 34)}
        </div>
        <div style="font-family:var(--font-mono);font-size:14px;color:var(--clay-gold);font-weight:800;">NEED 04 · รพ.ศรีฯ &amp; กฎฯ 2563</div>
        <div style="font-family:var(--font-display);font-size:23px;font-weight:800;margin-top:4px;line-height:1.25;">มาตรฐานวิชาชีพ<br/>และโภชนาการ</div>
      </div>

      <div style="flex:1;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div class="need-arrow" style="text-align:center;color:var(--terracotta);font-size:15px;font-weight:800;animation-delay:0.6s;">{icon("arrow_down", 20)} บริการ Wellness / Tech</div>
        <div style="flex:1;background:var(--clay-soft);border-left:5px solid var(--clay-gold);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>พยาบาลวิชาชีพ 2 + Caregiver 7 (<b>&le;1:5</b>) + เมนูเฉพาะโรค 3 มื้อและของว่าง</div>
        </div>
        <div class="need-arrow" style="text-align:center;color:var(--forest);font-size:15px;font-weight:800;animation-delay:1.0s;">{icon("arrow_down", 20)} พื้นที่ &amp; สถาปัตยกรรม UD</div>
        <div style="flex:1;background:var(--travertine);border:1.5px solid var(--hairline);border-left:5px solid var(--ink);border-radius:5px;padding:16px 18px;font-size:20px;line-height:1.45;display:flex;align-items:center;">
          <div>แยก <b>Service Zone 48 ตร.ม.</b> (ครัว/ซักรีด/ขยะ) ด้านหลัง ไม่ตัดผ่านผู้พัก</div>
        </div>
      </div>
    </div>
  </div>

  <div class="foot-bar"><span>ที่มา: TCI-ThaiJO, ม.ธรรมศาสตร์ (tu.ac.th), ม.รามคำแหง (ru.ac.th), กรมกิจการผู้สูงอายุ (dop.go.th)</span><span class="pg-mark">08 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 09: USER JOURNEY (BIG SVG ICONS) + ZERO-GAP KOTTER & OECD
====================================================================== -->
<section class="slide" data-slide="09" data-title="เส้นทางผู้ใช้ Kotter และตัวชี้วัด OECD">
  <div class="mag-kicker">{icon("compass", 18)} END-TO-END USER JOURNEY · KOTTER CHANGE · OECD KPIs</div>
  <h2 class="mag-title">เส้นทาง <span class="kw-mark">5 ขั้น</span> พร้อมแผนลดแรงต้านทีมดูแลและเกณฑ์ <span class="kw-mark-terra">ขยาย / ปรับ / พัก</span> โครงการ</h2>
  <div class="mag-rule"></div>

  <div style="flex:1;display:flex;flex-direction:column;gap:16px;min-height:0;">
    <!-- Top Journey: Winding Explorer Trail SVG + Glowing Traveler Dot + Interactive Pins (NO BOXES!) -->
    <div class="exhibit-card" style="padding:12px 24px 10px 24px;">
      <div class="exhibit-head" style="margin-bottom:4px;"><span class="exhibit-title">{icon("compass", 22)} เส้นทางสำรวจผู้ใช้บริการและครอบครัว (Explorer Trail · คลิก/ชี้ 5 หมุด)</span><span class="exhibit-unit">01 INQUIRY → 05 DAILY REPORT</span></div>
      <svg viewBox="0 0 1720 222" width="100%">
        <defs>
          <path id="explorer-trail-path" d="M 150 88 C 325 88, 335 148, 510 148 C 685 148, 695 88, 860 88 C 1025 88, 1035 148, 1210 148 C 1385 148, 1395 88, 1570 88"/>
          <filter id="travelDotGlow" x="-80%" y="-80%" width="260%" height="260%">
            <feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
        </defs>
        <!-- Soft Trail Halo (Draw-In: real <path> with pathLength="100" so full trail animates 0->100%) + Animated Marching Dashed Path -->
        <path class="trail-halo-path" pathLength="100" d="M 150 88 C 325 88, 335 148, 510 148 C 685 148, 695 88, 860 88 C 1025 88, 1035 148, 1210 148 C 1385 148, 1395 88, 1570 88" fill="none" stroke="#E5DAC6" stroke-width="20" stroke-linecap="round"/>
        <use href="#explorer-trail-path" class="trail-dash-path" fill="none" stroke="#14332B" stroke-width="4" stroke-dasharray="12,8" stroke-linecap="round"/>

        <!-- Live Glowing Explorer Traveler Dot Moving Along Trail 01 -> 05 -->
        <g filter="url(#travelDotGlow)">
          <circle r="11" fill="rgba(194,89,58,0.34)">
            <animateMotion dur="7.5s" repeatCount="indefinite" rotate="auto"><mpath href="#explorer-trail-path"/></animateMotion>
          </circle>
          <circle r="6" fill="#C2593A" stroke="#FAF7F2" stroke-width="2">
            <animateMotion dur="7.5s" repeatCount="indefinite" rotate="auto"><mpath href="#explorer-trail-path"/></animateMotion>
          </circle>
        </g>

        <!-- Directional Arrow Markers along Path -->
        <polygon points="342,112 355,120 340,127" fill="#C2593A"/>
        <polygon points="692,120 705,112 703,128" fill="#C2593A"/>
        <polygon points="1042,112 1055,120 1040,127" fill="#C2593A"/>
        <polygon points="1392,120 1405,112 1403,128" fill="#C2593A"/>

        <!-- Step 01 (Pin Top, Interactive) -->
        <g class="trail-pin-g active-pin" data-trail-step="1" data-anim="pop" style="--i:1;">
          <circle class="pin-ring" cx="150" cy="88" r="40" fill="rgba(20,51,43,0.12)" style="transform-origin:150px 88px;"/>
          <circle cx="150" cy="88" r="32" fill="#14332B" stroke="#D9A76A" stroke-width="3"/>
          {icon_inline_svg("message", 150, 88, 30, "#D9A76A")}
          <circle cx="179" cy="61" r="13" fill="#C2593A" stroke="#FAF7F2" stroke-width="2"/>
          <text x="179" y="66" font-size="12.5" font-weight="800" fill="#FFFFFF" text-anchor="middle">01</text>
          <text x="150" y="152" font-size="21" font-weight="800" fill="#14332B" text-anchor="middle">สอบถาม LINE OA / รพ.</text>
          <text x="150" y="178" font-size="16.5" font-weight="600" fill="#554E48" text-anchor="middle">ตอบกลับใน &le;15 นาที · นัดชม</text>
        </g>

        <!-- Step 02 (Pin Bottom, Interactive) -->
        <g class="trail-pin-g" data-trail-step="2" data-anim="pop" style="--i:3;">
          <text x="510" y="34" font-size="21" font-weight="800" fill="#14332B" text-anchor="middle">เยี่ยมชม &amp; ทดลอง 1 วัน</text>
          <text x="510" y="59" font-size="16.5" font-weight="600" fill="#554E48" text-anchor="middle">ประเมิน ADL + ชิมอาหาร Day-Care</text>
          <circle class="pin-ring" cx="510" cy="148" r="40" fill="rgba(20,51,43,0.12)" style="transform-origin:510px 148px;"/>
          <circle cx="510" cy="148" r="32" fill="#14332B" stroke="#D9A76A" stroke-width="3"/>
          {icon_inline_svg("eye", 510, 148, 30, "#D9A76A")}
          <circle cx="539" cy="121" r="13" fill="#C2593A" stroke="#FAF7F2" stroke-width="2"/>
          <text x="539" y="126" font-size="12.5" font-weight="800" fill="#FFFFFF" text-anchor="middle">02</text>
        </g>

        <!-- Step 03 (Pin Top, Interactive) -->
        <g class="trail-pin-g" data-trail-step="3" data-anim="pop" style="--i:5;">
          <circle class="pin-ring" cx="860" cy="88" r="40" fill="rgba(58,107,87,0.16)" style="transform-origin:860px 88px;"/>
          <circle cx="860" cy="88" r="32" fill="#3A6B57" stroke="#FAF7F2" stroke-width="3"/>
          {icon_inline_svg("home", 860, 88, 30, "#FFFFFF")}
          <circle cx="889" cy="61" r="13" fill="#14332B" stroke="#FAF7F2" stroke-width="2"/>
          <text x="889" y="66" font-size="12.5" font-weight="800" fill="#D9A76A" text-anchor="middle">03</text>
          <text x="860" y="152" font-size="21" font-weight="800" fill="#14332B" text-anchor="middle">ปฐมนิเทศ 7 วันแรก</text>
          <text x="860" y="178" font-size="16.5" font-weight="600" fill="#554E48" text-anchor="middle">เชื่อม LINE ญาติ (ผู้สูงวัย Zero-Tech)</text>
        </g>

        <!-- Step 04 (Pin Bottom, Interactive) -->
        <g class="trail-pin-g" data-trail-step="4" data-anim="pop" style="--i:7;">
          <text x="1210" y="34" font-size="21" font-weight="800" fill="#C2593A" text-anchor="middle">คลาส Wellness &amp; ดูแล 24 ชม.</text>
          <text x="1210" y="59" font-size="16.5" font-weight="600" fill="#554E48" text-anchor="middle">แท็บเล็ต &le;5 นาที + เซนเซอร์ไร้สัมผัส</text>
          <circle class="pin-ring" cx="1210" cy="148" r="40" fill="rgba(194,89,58,0.18)" style="transform-origin:1210px 148px;"/>
          <circle cx="1210" cy="148" r="32" fill="#C2593A" stroke="#FAF7F2" stroke-width="3"/>
          {icon_inline_svg("sun", 1210, 148, 30, "#FFFFFF")}
          <circle cx="1239" cy="121" r="13" fill="#14332B" stroke="#FAF7F2" stroke-width="2"/>
          <text x="1239" y="126" font-size="12.5" font-weight="800" fill="#D9A76A" text-anchor="middle">04</text>
        </g>

        <!-- Step 05 (Pin Top, Interactive) -->
        <g class="trail-pin-g" data-trail-step="5" data-anim="pop" style="--i:9;">
          <circle class="pin-ring" cx="1570" cy="88" r="42" fill="rgba(217,167,106,0.28)" style="transform-origin:1570px 88px;"/>
          <circle cx="1570" cy="88" r="33" fill="#14332B" stroke="#D9A76A" stroke-width="3.5"/>
          {icon_inline_svg("bell", 1570, 88, 30, "#D9A76A")}
          <circle cx="1600" cy="61" r="13" fill="#C2593A" stroke="#FAF7F2" stroke-width="2"/>
          <text x="1600" y="66" font-size="12.5" font-weight="800" fill="#FFFFFF" text-anchor="middle">05</text>
          <text x="1570" y="152" font-size="21" font-weight="800" fill="#9A3F25" text-anchor="middle">รายงานครอบครัว 18:00 น.</text>
          <text x="1570" y="178" font-size="16.5" font-weight="600" fill="#554E48" text-anchor="middle">ส่งภาพ+ผลสุขภาพเข้า LINE OA ทุกเย็น</text>
        </g>
      </svg>
      <div id="trail-detail-strip">
        <span><b class="terra" id="trail-detail-badge">ขั้นที่ 01 · สอบถาม LINE OA / รพ.:</b> <span id="trail-detail-text">ทีมต้อนรับตอบกลับภายใน &le;15 นาที พร้อมส่งโบรชัวร์ราคาโปร่งใสและนัดชมอาคารจริงริมบึงแก่นนคร</span></span>
        <span style="font-family:var(--font-mono);font-size:13.5px;font-weight:800;color:var(--forest);flex-shrink:0;" id="trail-detail-kpi">KPI: ตอบ &le; 15 น.</span>
      </div>
    </div>

    <!-- Bottom Grid: Zero-Gap Kotter + Zero-Gap OECD (Animated Gauges!) -->
    <div style="flex:1 1 auto;display:grid;grid-template-columns:1fr 1fr;gap:22px;min-height:0;">
      <div class="exhibit-card" style="gap:12px;">
        <div class="exhibit-head" style="margin-bottom:2px;"><span class="exhibit-title">{icon("users", 22)} ลดแรงต้านการเปลี่ยนแปลง (Kotter 1996)</span><span class="exhibit-unit">CHANGE PLAN</span></div>
        <div style="flex:1;display:flex;flex-direction:column;gap:12px;">
          <div data-anim="left" style="--i:2;flex:1;display:grid;grid-template-columns:175px 1fr;gap:14px;align-items:center;background:var(--terracotta-soft);padding:14px 18px;border-left:6px solid var(--terracotta);border-radius:4px;">
            <div style="font-family:var(--font-display);font-weight:800;font-size:21px;color:var(--terracotta);">{icon("tablet", 22)} Caregivers</div>
            <div>
              <div style="font-size:19px;line-height:1.4;"><b>ปัญหา:</b> กลัวเพิ่มภาระ → <b>แก้:</b> คู่มือภาพ 1 หน้า + ตัดสมุดจดซ้ำ</div>
              <div style="display:flex;align-items:center;gap:12px;margin-top:8px;">
                <span style="font-size:15.5px;color:var(--terracotta);font-family:var(--font-mono);font-weight:800;">เดิม 15 น.</span>
                <div style="flex:1;height:13px;background:#E8D5CD;border-radius:99px;overflow:hidden;"><div class="gauge-fill-anim" style="--i:1;width:33%;height:100%;background:var(--forest);border-radius:99px;"></div></div>
                <span style="font-size:15.5px;color:var(--forest);font-family:var(--font-mono);font-weight:800;">ใหม่ &le;5 น. (-67%)</span>
              </div>
            </div>
          </div>

          <div data-anim="left" style="--i:4;flex:1;display:grid;grid-template-columns:175px 1fr;gap:14px;align-items:center;background:var(--moss-soft);padding:14px 18px;border-left:6px solid var(--forest);border-radius:4px;">
            <div style="font-family:var(--font-display);font-weight:800;font-size:21px;color:var(--forest);">{icon("heart_pulse", 22)} ผู้สูงอายุ</div>
            <div style="font-size:19px;line-height:1.45;"><b>ปัญหา:</b> ไม่ถนัดแอป → <b>แก้:</b> <b>Zero-Tech 100%</b> ใช้แค่สายดึงฉุกเฉินสีตัดกันสูง &amp; เซนเซอร์ไร้สัมผัส</div>
          </div>

          <div data-anim="left" style="--i:6;flex:1;display:grid;grid-template-columns:175px 1fr;gap:14px;align-items:center;background:var(--travertine);padding:14px 18px;border-left:6px solid var(--ink);border:1.5px solid var(--hairline);border-radius:4px;">
            <div style="font-family:var(--font-display);font-weight:800;font-size:21px;color:var(--ink);">{icon("message", 22)} ครอบครัว</div>
            <div style="font-size:19px;line-height:1.45;"><b>ปัญหา:</b> กังวลช่วงสัปดาห์แรก → <b>แก้:</b> ส่งภาพกิจกรรม + สัญญาณชีพผ่าน LINE OA ตั้งแต่วันแรก</div>
          </div>
        </div>
      </div>

      <div class="exhibit-card" style="gap:12px;">
        <div class="exhibit-head" style="margin-bottom:2px;"><span class="exhibit-title">{icon("chart_bar", 22)} ตัวชี้วัด OECD (2023) &amp; เกณฑ์ตัดสินใจ</span><span class="exhibit-unit">SCALE / ADJUST / PAUSE</span></div>
        <div style="flex:1;display:flex;flex-direction:column;gap:12px;">
          <div style="flex:1.15;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:12px;">
            <div data-anim="pop" style="--i:2;background:var(--travertine);padding:12px 16px;border:1.5px solid var(--hairline);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;justify-content:space-between;font-size:18px;font-weight:800;"><span>Output พร้อมบริการ</span><span class="forest-txt">100%</span></div>
              <div style="height:10px;background:#D6CEC0;border-radius:99px;margin:7px 0;overflow:hidden;"><div class="gauge-fill-anim" style="--i:0;width:100%;height:100%;background:var(--forest);border-radius:99px;"></div></div>
              <div style="font-size:16px;color:var(--muted);">30 เตียง + 6 DC + คลาส &ge;5 วัน</div>
            </div>
            <div data-anim="pop" style="--i:3;background:var(--travertine);padding:12px 16px;border:1.5px solid var(--hairline);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;justify-content:space-between;font-size:18px;font-weight:800;"><span>Outcome เข้าพักปี 3–5</span><span class="forest-txt">83–88%</span></div>
              <div style="height:10px;background:#D6CEC0;border-radius:99px;margin:7px 0;position:relative;">
                <div class="gauge-fill-anim" style="--i:1;width:86%;height:100%;background:var(--forest);border-radius:99px;"></div>
                <div class="breakeven-marker" style="position:absolute;left:63.6%;top:-4px;width:4px;height:18px;background:var(--terracotta);border-radius:2px;"></div>
              </div>
              <div style="font-size:16px;color:var(--terracotta);font-weight:700;">ขีดแดง = จุดคุ้มทุน 63.61%</div>
            </div>
            <div data-anim="pop" style="--i:4;background:var(--travertine);padding:12px 16px;border:1.5px solid var(--hairline);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;justify-content:space-between;font-size:18px;font-weight:800;"><span>ความพึงพอใจญาติ</span><span class="terra">&ge; 90%</span></div>
              <div style="height:10px;background:#E8D5CD;border-radius:99px;margin:7px 0;overflow:hidden;"><div class="gauge-fill-anim" style="--i:2;width:90%;height:100%;background:var(--terracotta);border-radius:99px;"></div></div>
              <div style="font-size:16px;color:var(--muted);">ส่ง LINE รายวัน &le; 5 นาที</div>
            </div>
            <div data-anim="pop" style="--i:5;background:var(--travertine);padding:12px 16px;border:1.5px solid var(--hairline);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;justify-content:space-between;font-size:18px;font-weight:800;"><span>Guardrail ปลอดภัย</span><span class="forest-txt">หกล้ม = 0</span></div>
              <div style="height:10px;background:#D6CEC0;border-radius:99px;margin:7px 0;overflow:hidden;"><div class="gauge-fill-anim" style="--i:3;width:98%;height:100%;background:var(--moss);border-radius:99px;"></div></div>
              <div style="font-size:16px;color:var(--muted);">ผู้ดูแล &le;1:5 · พลาด &le;2%</div>
            </div>
          </div>

          <div style="flex:0.85;display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">
            <div data-anim="rise" style="--i:6;background:var(--moss-soft);padding:14px 16px;border-top:5px solid var(--forest);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;align-items:center;gap:6px;font-weight:800;color:var(--forest);font-size:19px;">{icon("trending", 20)} ขยาย (Scale)</div>
              <div style="font-size:17px;margin-top:5px;line-height:1.4;">เข้าพัก <b>&ge;83%</b> นาน 6 ด. เพิ่ม Day-Care 12 สิทธิ์</div>
            </div>
            <div data-anim="rise" style="--i:7;background:var(--clay-soft);padding:14px 16px;border-top:5px solid var(--clay-gold);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;align-items:center;gap:6px;font-weight:800;color:#855B24;font-size:19px;">{icon("sliders", 20)} ปรับ (Adjust)</div>
              <div style="font-size:17px;margin-top:5px;line-height:1.4;">เข้าพัก <b>60–75%</b> อัดโปร DC 7 วัน &amp; ชะลอกะเสริม</div>
            </div>
            <div data-anim="rise" style="--i:8;background:var(--terracotta-soft);padding:14px 16px;border-top:5px solid var(--terracotta);border-radius:4px;display:flex;flex-direction:column;justify-content:center;">
              <div style="display:flex;align-items:center;gap:6px;font-weight:800;color:var(--terracotta);font-size:19px;">{icon("pause", 20)} พัก (Pause)</div>
              <div style="font-size:17px;margin-top:5px;line-height:1.4;">เข้าพัก <b>&lt;55%</b> เกิน 2 ไตรมาส ระงับลงทุน ทบทวนราคา</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot-bar"><span>ที่มา: ประยุกต์ Kotter (1996) Leading Change, OECD (2023) Results-Based Management (สัปดาห์ที่ 5 หน้า 18–24)</span><span class="pg-mark">09 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 10: 1:1 SYNCED ARCHITECTURAL PLANS (3 FULL-SIZE INTERACTIVE TABS)
====================================================================== -->
<section class="slide full-bleed" data-slide="10" data-title="ผังบริเวณ แปลน 2 ชั้น & Universal Design">
  <div style="width:100%;height:100%;display:grid;grid-template-columns:1fr 560px;">
    <div class="trav-panel" style="padding:36px 36px 50px 64px;">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:12px;">
        <div>
          <div class="mag-kicker">{icon("ruler", 18)} ARCHITECTURAL PLAN · 1:1 SYNCED WITH 3D MODEL (SLIDE 11)</div>
          <h2 class="mag-title" style="font-size:31px;white-space:nowrap;">ผังบริเวณ &amp; <span class="kw-mark-gold">แปลน 2 ชั้น</span> (ตรง 3 มิติ 1:1) · คลิกโซนดู 3D</h2>
        </div>
        <div class="tab-bar">
          <button type="button" class="tab-btn active" data-plan-tab="site">{icon("map_pin", 17)} 1. ผังบริเวณ</button>
          <button type="button" class="tab-btn" data-plan-tab="f1">{icon("layers", 17)} 2. ชั้น 1 (10 เตียง)</button>
          <button type="button" class="tab-btn" data-plan-tab="f2">{icon("home", 17)} 3. ชั้น 2 (20 เตียง)</button>
        </div>
      </div>
      <div class="mag-rule" style="margin:10px 0 12px 0;"></div>

      <div class="exhibit-card" style="flex:1;padding:12px 14px;min-height:0;position:relative;">
        <div id="plan-hover-tip" aria-live="polite">{icon("cube", 17)} <span id="plan-hover-tip-txt">คลิกเพื่อดูมุมกล้อง 3D</span></div>
        <!-- TAB 1: 1:1 SITE PLAN MATCHING SLIDE 11 3D WORLD -->
        <div id="plan-view-site" class="plan-tab-pane" style="flex:1;display:flex;flex-direction:column;">
          <svg viewBox="0 0 1160 680" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">
            <defs>
              <linearGradient id="lakeGradS10" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stop-color="#3A949E"/>
                <stop offset="100%" stop-color="#1B5968"/>
              </linearGradient>
            </defs>

            <!-- Top Legend + Click Hint -->
            <g transform="translate(12, 4)">
              <rect x="0" y="4" width="22" height="9" rx="4" fill="#14332B"/><text x="28" y="13" font-size="14.5" font-weight="800" fill="#14332B">ทางผู้สูงอายุ/ญาติ</text>
              <rect x="174" y="4" width="22" height="9" rx="4" fill="#C2593A"/><text x="202" y="13" font-size="14.5" font-weight="800" fill="#C2593A">ทางลาด UD 1:12</text>
              <line x1="340" y1="9" x2="368" y2="9" stroke="#554E48" stroke-width="4.5" stroke-dasharray="6,3"/><text x="374" y="13" font-size="14.5" font-weight="800" fill="#554E48">ทางบริการทิศเหนือ (G7 แยกขาด)</text>
              <rect x="642" y="0" width="384" height="22" rx="11" fill="#14332B"/>
              <text x="834" y="15" font-size="13.5" font-weight="800" fill="#D9A76A" text-anchor="middle">คลิกที่โซนใดก็ได้บนผัง → เปิดกล้อง 3 มิติจุดนั้นในหน้า 11 ทันที</text>
              <!-- N-E-S-W Compass -->
              <g transform="translate(1058, 11)">
                <circle cx="0" cy="0" r="14" fill="#14332B" stroke="#D9A76A" stroke-width="2"/>
                <polygon points="0,-10 4,2 0,-1 -4,2" fill="#D9A76A"/>
                <text x="19" y="5" font-size="13.5" font-weight="800" fill="#14332B">N (เหนือ)</text>
              </g>
            </g>

            <!-- PERIMETER ROADS (1:1 WITH SLIDE 11: West Ave, North Ave, South Ave, Lakeside Rd) -->
            <rect x="12" y="34" width="1004" height="40" rx="4" fill="#3D4245"/>
            <line x1="88" y1="54" x2="940" y2="54" stroke="#FAF7F2" stroke-width="2.5" stroke-dasharray="14,12"/>
            <text x="255" y="59" font-size="14.5" font-weight="800" fill="#FAF7F2" text-anchor="middle" style="paint-order:stroke;stroke:#3D4245;stroke-width:6px;stroke-linejoin:round;">ถนนด้านเหนือ (North Ave)</text>
            <text x="780" y="59" font-size="14" font-weight="700" fill="#D9A76A" text-anchor="middle" style="paint-order:stroke;stroke:#3D4245;stroke-width:6px;stroke-linejoin:round;">รถส่งอาหาร/ขยะเข้าเฉพาะประตูเหนือ →</text>

            <rect x="12" y="628" width="1004" height="40" rx="4" fill="#3D4245"/>
            <line x1="88" y1="648" x2="940" y2="648" stroke="#FAF7F2" stroke-width="2.5" stroke-dasharray="14,12"/>
            <text x="514" y="653" font-size="14.5" font-weight="800" fill="#FAF7F2" text-anchor="middle" style="paint-order:stroke;stroke:#3D4245;stroke-width:6px;stroke-linejoin:round;">ถนนด้านใต้ (South Ave) · เชื่อมต่อ รพ.ขอนแก่น / รพ.กรุงเทพฯ / รพ.ศรีนครินทร์ (10–25 นาที)</text>

            <rect x="12" y="34" width="60" height="634" rx="4" fill="#3D4245"/>
            <line x1="42" y1="86" x2="42" y2="616" stroke="#FAF7F2" stroke-width="2.5" stroke-dasharray="14,12"/>
            <text x="42" y="352" font-size="16" font-weight="800" fill="#FAF7F2" text-anchor="middle" transform="rotate(-90 42 352)" style="paint-order:stroke;stroke:#3D4245;stroke-width:6px;stroke-linejoin:round;">ถนนหลักฝั่งตะวันตก (West Ave)</text>

            <rect x="956" y="34" width="60" height="634" rx="4" fill="#3D4245"/>
            <line x1="986" y1="86" x2="986" y2="616" stroke="#FAF7F2" stroke-width="2.5" stroke-dasharray="14,12"/>
            <text x="986" y="352" font-size="15.5" font-weight="800" fill="#FAF7F2" text-anchor="middle" transform="rotate(-90 986 352)" style="paint-order:stroke;stroke:#3D4245;stroke-width:6px;stroke-linejoin:round;">ถนนเลียบบึง (Lakeside Rd)</text>

            <!-- Waterfront Promenade + Seawall + Bueng Kaen Nakhon Lake + Wooden Viewing Pier -->
            <g class="svg-jump-zone" data-jump-3d="pier_lake" data-zone-tip="ท่าน้ำไม้ &amp; บึงแก่นนคร (East Waterfront)">
              <rect x="1020" y="34" width="32" height="634" fill="#DFD6C5" stroke="#878075" stroke-width="1.5"/>
              <text x="1036" y="190" font-size="13.5" font-weight="800" fill="#554E48" text-anchor="middle" transform="rotate(-90 1036 190)">ทางเดินริมน้ำ + ราวกั้น</text>
              <rect x="1052" y="34" width="98" height="634" rx="4" fill="url(#lakeGradS10)"/>
              <!-- Wooden Viewing Pier extending into Lake -->
              <rect x="1046" y="324" width="76" height="54" rx="3" fill="#8B5A34" stroke="#FAF7F2" stroke-width="2"/>
              <text x="1084" y="348" font-size="13" font-weight="800" fill="#FAF7F2" text-anchor="middle">ท่าน้ำไม้</text>
              <text x="1084" y="366" font-size="11.5" font-weight="700" fill="#F6E0B5" text-anchor="middle">ชมวิวบึง</text>
              <!-- Floating Lotus accents -->
              <circle cx="1084" cy="286" r="10" fill="#357A4F"/><circle cx="1084" cy="286" r="4" fill="#F2A7B8"/>
              <circle cx="1104" cy="416" r="10" fill="#357A4F"/><circle cx="1104" cy="416" r="4" fill="#F2A7B8"/>
              <text x="1102" y="165" font-size="17" font-weight="800" fill="#FAF7F2" text-anchor="middle" transform="rotate(-90 1102 165)">บึงแก่นนคร</text>
              <text x="1102" y="545" font-size="14" font-weight="700" fill="#D9F0F2" text-anchor="middle" transform="rotate(-90 1102 545)">BUENG KAEN NAKHON</text>
            </g>

            <!-- COMPOUND FENCE BOUNDARY (220 sq.wah / 880 sq.m. Business Model Footprint) -->
            <rect x="82" y="84" width="864" height="534" rx="8" fill="#FAF7F2" stroke="#14332B" stroke-width="4"/>
            <rect x="82" y="84" width="864" height="34" rx="6" fill="#14332B"/>
            <text x="514" y="106" font-size="14.8" font-weight="800" fill="#D9A76A" text-anchor="middle">ขอบเขตรั้วปลอดภัย · ที่ดิน 220 ตร.ว. (880 ตร.ม.) = รอยอาคารชั้น 1 (430) + สวน (250) + จอดรถ (200) · รวม 2 ชั้น 820 ตร.ม.</text>

            <!-- North Back-of-House Service Gate Opening + Dashed Route -->
            <rect x="470" y="72" width="76" height="22" rx="4" fill="#554E48" stroke="#FAF7F2" stroke-width="1.8"/>
            <text x="508" y="87" font-size="12" font-weight="800" fill="#FAF7F2" text-anchor="middle">ประตูบริการ</text>
            <line x1="508" y1="94" x2="508" y2="146" stroke="#554E48" stroke-width="4.5" stroke-dasharray="6,4"/>
            <polygon points="499,138 508,154 517,138" fill="#554E48"/>

            <!-- ZONE A: WEST ENTRANCE, NORTH/SOUTH COVERED PARKING (6 BAYS + BLUE UD), BARRIER GATE & GUARD HOUSE -->
            <g class="svg-jump-zone" data-jump-3d="zone_a" data-zone-tip="โซน A: โรงจอดรถมีหลังคา 6 ช่อง (UD สีฟ้า + รถตู้ศูนย์ + EV) · ไม้กั้นอัตโนมัติ &amp; ป้อม รปภ.">
              <rect x="94" y="128" width="218" height="478" rx="7" fill="#FBF3E4" stroke="#D9A76A" stroke-width="2.2"/>
              <text x="203" y="150" font-size="16.5" font-weight="800" fill="#855B24" text-anchor="middle">โซน A: ทางเข้า &amp; โรงจอดรถ</text>
              <text x="203" y="168" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">หลังคา 2 ฝั่ง 6 คัน · ไม้กั้น + รปภ.</text>

              <!-- North Covered Parking (3 Bays: Shuttle, Staff, EV) + Monument Sign -->
              <rect x="102" y="176" width="200" height="58" rx="5" fill="#E3DAC6" stroke="#73492B" stroke-width="1.8" stroke-dasharray="5,3"/>
              <text x="202" y="196" font-size="12.5" font-weight="800" fill="#14332B" text-anchor="middle">โรงจอดเหนือ (3 ช่อง · เสาหลังเดี่ยว)</text>
              <text x="202" y="216" font-size="11.5" font-weight="700" fill="#554E48" text-anchor="middle">รถตู้ศูนย์อุ่นใจ · พนักงาน · ชาร์จ EV</text>
              <rect x="102" y="240" width="98" height="32" rx="4" fill="#14332B" stroke="#D9A76A" stroke-width="1.6"/>
              <text x="151" y="261" font-size="11.8" font-weight="800" fill="#D9A76A" text-anchor="middle">ป้ายโครงการอุ่นใจ</text>
              <rect x="206" y="240" width="96" height="32" rx="4" fill="#FAF7F2" stroke="#855B24" stroke-width="1.2"/>
              <text x="254" y="260" font-size="11.5" font-weight="700" fill="#554E48" text-anchor="middle">ช่องรถออก ↑</text>

              <!-- West Main Gate Arch + Animated Barrier Gate + Covered Drop-off + UD Ramp 1:12 -->
              <rect x="70" y="282" width="24" height="122" rx="4" fill="#73492B" stroke="#D9A76A" stroke-width="2"/>
              <text x="82" y="343" font-size="11.5" font-weight="800" fill="#FAF7F2" text-anchor="middle" transform="rotate(-90 82 343)">ซุ้มประตูหลัก</text>
              <!-- Barrier Arm Visual Indicator -->
              <line x1="99" y1="364" x2="99" y2="412" stroke="#C83228" stroke-width="5" stroke-dasharray="6,4"/>
              <circle cx="99" cy="414" r="5" fill="#E2B33C" stroke="#14332B" stroke-width="1.4"/>
              <rect x="110" y="282" width="192" height="122" rx="7" fill="#14332B" stroke="#D9A76A" stroke-width="2.2"/>
              <text x="206" y="314" font-size="16" font-weight="800" fill="#D9A76A" text-anchor="middle">จุด Drop-off มีหลังคา</text>
              <text x="206" y="336" font-size="13" fill="#FAF7F2" text-anchor="middle">ไม้กั้นอัตโนมัติ · รถตู้/รถพยาบาล</text>
              <rect x="126" y="352" width="160" height="34" rx="5" fill="#C2593A"/>
              <text x="206" y="374" font-size="14" font-weight="800" fill="#FFFFFF" text-anchor="middle">ทางลาด UD 1:12 →</text>

              <!-- Guard House (South of Gate) + South Covered Parking (Blue UD Bay + Dynamic Visitor Bay + SUV) -->
              <rect x="102" y="418" width="96" height="58" rx="5" fill="#3A6B57" stroke="#14332B" stroke-width="2"/>
              <text x="150" y="444" font-size="13.5" font-weight="800" fill="#FAF7F2" text-anchor="middle">ป้อม รปภ. 24 ชม.</text>
              <text x="150" y="463" font-size="11.5" font-weight="700" fill="#D9A76A" text-anchor="middle">คุมไม้กั้นรับรถ</text>
              <rect x="206" y="418" width="96" height="58" rx="5" fill="#FAF7F2" stroke="#855B24" stroke-width="1.4"/>
              <text x="254" y="442" font-size="12" font-weight="800" fill="#14332B" text-anchor="middle">เลนรถเข้า →</text>
              <text x="254" y="461" font-size="11" font-weight="600" fill="#554E48" text-anchor="middle">ถอยเข้า-ออกซอง</text>

              <rect x="102" y="486" width="200" height="86" rx="5" fill="#E3DAC6" stroke="#73492B" stroke-width="1.8" stroke-dasharray="5,3"/>
              <text x="202" y="505" font-size="12" font-weight="800" fill="#14332B" text-anchor="middle">โรงจอดใต้ (3 ช่อง + ยางห้ามล้อ)</text>
              <rect x="108" y="514" width="110" height="50" rx="4" fill="#FAF7F2" stroke="#855B24" stroke-width="1.3"/>
              <text x="163" y="536" font-size="12" font-weight="800" fill="#554E48" text-anchor="middle">S3 SUV · S2 ญาติ</text>
              <text x="163" y="553" font-size="10.8" font-weight="600" fill="#554E48" text-anchor="middle">(เข้า-ถอยออกจริง)</text>
              <rect x="224" y="514" width="72" height="50" rx="4" fill="#1B5E8A" stroke="#E2B33C" stroke-width="2"/>
              <text x="260" y="536" font-size="12" font-weight="800" fill="#FFFFFF" text-anchor="middle">S1 UD</text>
              <text x="260" y="553" font-size="10.5" font-weight="700" fill="#F6E0B5" text-anchor="middle">รถเข็น 3.8ม.</text>
              <text x="203" y="594" font-size="13" font-weight="800" fill="#9A3F25" text-anchor="middle">ทางเข้าระดับเดียว ไร้ธรณีประตู</text>
            </g>

            <!-- ZONE B: MAIN 2-STORY VILLA (1:1 SCHEMATIC ZONING MATCHING TAB 2 & TAB 3!) -->
            <rect x="326" y="128" width="368" height="478" rx="7" fill="#E5EDE9" stroke="#14332B" stroke-width="3"/>
            <rect x="326" y="128" width="368" height="38" rx="6" fill="#14332B"/>
            <text x="510" y="153" font-size="17" font-weight="800" fill="#FAF7F2" text-anchor="middle">โซน B: อาคาร 2 ชั้น (820 ตร.ม. · 30 เตียง)</text>

            <!-- North Wing Mini-Map: G4 | G7 | G2 -->
            <g class="svg-jump-zone" data-jump-3d="g4_rehab" data-zone-tip="G4 ห้องกายภาพบำบัด (บาร์คู่ + จักรยานปั่น + นักกายภาพ)">
              <rect x="338" y="176" width="108" height="94" rx="5" fill="#FFFFFF" stroke="#14332B" stroke-width="1.8"/>
              <text x="392" y="214" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">G4 กายภาพ</text>
              <text x="392" y="236" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">บาร์คู่/จักรยาน</text>
            </g>
            <g class="svg-jump-zone" data-jump-3d="g7_service" data-zone-tip="G7 ครัว-ซักรีด-ขยะหลังบ้าน &amp; ประตูบริการทิศเหนือ">
              <rect x="454" y="176" width="110" height="94" rx="5" fill="#E8E5DF" stroke="#554E48" stroke-width="2" stroke-dasharray="5,3"/>
              <text x="509" y="212" font-size="14.5" font-weight="800" fill="#1C1917" text-anchor="middle">G7 หลังบ้าน</text>
              <text x="509" y="232" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">ครัว/ซักรีด/ขยะ</text>
              <text x="509" y="252" font-size="11.5" font-weight="800" fill="#C2593A" text-anchor="middle">↑ ประตูทิศเหนือ</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="g2_wellness" data-zone-tip="G2 โถง Wellness &amp; ห้องอาหาร 100 ตร.ม. (4 โต๊ะกลม + บุฟเฟต์)">
              <rect x="572" y="176" width="110" height="248" rx="5" fill="#D4E5DD" stroke="#14332B" stroke-width="2.2"/>
              <text x="627" y="246" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">G2 โถง</text>
              <text x="627" y="268" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">Wellness</text>
              <text x="627" y="290" font-size="13" font-weight="700" fill="#1C1917" text-anchor="middle">100 ตร.ม.</text>
              <text x="627" y="314" font-size="12" font-weight="700" fill="#3A6B57" text-anchor="middle">4 โต๊ะอาหาร</text>
              <text x="627" y="334" font-size="12" font-weight="700" fill="#3A6B57" text-anchor="middle">เปิดรับวิวสวน →</text>
            </g>

            <!-- Center Strip Mini-Map: G1/G3 + Central Lift/Stair Core -->
            <g class="svg-jump-zone" data-jump-3d="g3_desk" data-zone-tip="G1 โถงต้อนรับ &amp; G3 Smart Command Desk 24 ชม.">
              <rect x="338" y="280" width="108" height="144" rx="5" fill="#F9EAE5" stroke="#C2593A" stroke-width="2"/>
              <text x="392" y="328" font-size="14.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G1 ต้อนรับ</text>
              <text x="392" y="352" font-size="14" font-weight="800" fill="#9A3F25" text-anchor="middle">&amp; G3 Smart</text>
              <text x="392" y="374" font-size="13" font-weight="700" fill="#554E48" text-anchor="middle">Desk 24 ชม.</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="lift_focus" data-zone-tip="G8/U5 ลิฟต์กระจก 2 ชั้น &amp; บันได U-Turn (ประตูเปิด-ปิดจริง)">
              <rect x="454" y="280" width="110" height="144" rx="5" fill="#FBF3E4" stroke="#D9A76A" stroke-width="2.6"/>
              <text x="509" y="316" font-size="14.5" font-weight="800" fill="#855B24" text-anchor="middle">G8/U5 แกนกลาง</text>
              <text x="509" y="340" font-size="13.5" font-weight="800" fill="#14332B" text-anchor="middle">ลิฟต์กระจก 2 ชั้น</text>
              <text x="509" y="362" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">+ บันไดหลัก/หนีไฟ</text>
              <text x="509" y="384" font-size="12" font-weight="700" fill="#C2593A" text-anchor="middle">+ ห้องน้ำ UD 2 ห้อง</text>
            </g>

            <!-- South Wing Mini-Map: 7 F1 Rooms + 14 F2 Rooms -->
            <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ปีกห้องพักสงบชั้น 1 (7 ห้อง · 10 เตียง + ห้องน้ำ UD ทุกห้อง)">
              <rect x="338" y="438" width="344" height="154" rx="5" fill="#FFFFFF" stroke="#14332B" stroke-width="2.2"/>
              <text x="510" y="472" font-size="16.5" font-weight="800" fill="#14332B" text-anchor="middle">ปีกห้องพักสงบ (30 เตียง + ห้องน้ำ UD ทุกห้อง)</text>
              <text x="510" y="502" font-size="14.5" font-weight="700" fill="#3A6B57" text-anchor="middle">ชั้น 1: 7 ห้องแถวใต้ (เดี่ยว 4 + คู่ 3 = 10 เตียง)</text>
              <text x="510" y="528" font-size="14.5" font-weight="700" fill="#855B24" text-anchor="middle">ชั้น 2: 14 ห้องปีกเหนือ-ใต้ (เดี่ยว 8 + คู่ 6 = 20 เตียง)</text>
              <rect x="374" y="544" width="272" height="32" rx="4" fill="#F9EAE5"/>
              <text x="510" y="565" font-size="13.5" font-weight="800" fill="#C2593A" text-anchor="middle">กดแท็บ 2 &amp; 3 ดูผังห้องครบทุกเตียง →</text>
            </g>

            <!-- ZONE C: EAST THERAPEUTIC GARDEN (SEPARATE CLICKABLE NE THAI SALA & SE OCTAGONAL LOTUS FOUNTAIN!) -->
            <g>
              <rect x="708" y="128" width="226" height="478" rx="7" fill="#D4E5DD" stroke="#3A6B57" stroke-width="2.5"/>
              <text x="821" y="152" font-size="17" font-weight="800" fill="#14332B" text-anchor="middle">โซน C: สวนบำบัด 250 ตร.ม.</text>

              <!-- Stone Walking Loop 1.80m -->
              <rect x="728" y="168" width="186" height="394" rx="18" fill="none" stroke="#FAF7F2" stroke-width="15"/>
              <rect x="728" y="168" width="186" height="394" rx="18" fill="none" stroke="#3A6B57" stroke-width="1.8" stroke-dasharray="6,4"/>
              <line x1="728" y1="354" x2="914" y2="354" stroke="#FAF7F2" stroke-width="14"/>

              <!-- NE: Thai Teak Sala (Clickable -> sala) -->
              <g class="svg-jump-zone" data-jump-3d="sala" data-zone-tip="โซน C-1: ศาลาไทยโมเดิร์น (NE · ทางลาด UD + ชุดน้ำชา + ผู้สูงอายุ 2 ท่าน)">
                <rect x="752" y="236" width="24" height="30" rx="2" fill="#C2593A"/>
                <text x="764" y="255" font-size="10" font-weight="800" fill="#FFFFFF" text-anchor="middle">UD</text>
                <rect x="776" y="196" width="110" height="110" rx="8" fill="#8B5A34" stroke="#14332B" stroke-width="2.5"/>
                <rect x="790" y="210" width="82" height="82" rx="4" fill="#D9A76A" stroke="#4A2D16" stroke-width="1.8"/>
                <text x="831" y="244" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">ศาลาไทย</text>
                <text x="831" y="264" font-size="12.5" font-weight="700" fill="#14332B" text-anchor="middle">โมเดิร์น (NE)</text>
                <text x="831" y="282" font-size="11.5" font-weight="700" fill="#5A3316" text-anchor="middle">ทางลาด+ชุดน้ำชา</text>
              </g>

              <!-- SE: Octagonal Lotus Fountain Pond (Clickable -> fountain) -->
              <g class="svg-jump-zone" data-jump-3d="fountain" data-zone-tip="โซน C-2: บ่อน้ำพุบัวแปดเหลี่ยม (SE · สายน้ำ 2 ชั้น + กอบัว + ขอบนั่งหิน)">
                <polygon points="802,400 854,400 886,432 886,484 854,516 802,516 770,484 770,432" fill="#8B867D" stroke="#14332B" stroke-width="2.4"/>
                <polygon points="808,412 848,412 874,438 874,478 848,504 808,504 782,478 782,438" fill="#3A949E" stroke="#FAF7F2" stroke-width="1.6"/>
                <circle cx="828" cy="458" r="24" fill="#FAF7F2" stroke="#D9A76A" stroke-width="2.2"/>
                <circle cx="828" cy="458" r="10" fill="#D9A76A"/>
                <text x="828" y="538" font-size="14" font-weight="800" fill="#14332B" text-anchor="middle">บ่อน้ำพุบัวแปดเหลี่ยม (SE)</text>
              </g>

              <!-- Trees & Garden Spec -->
              <circle cx="742" cy="182" r="13" fill="#2D6A4F"/><circle cx="902" cy="182" r="13" fill="#2D6A4F"/>
              <circle cx="742" cy="548" r="13" fill="#2D6A4F"/><circle cx="902" cy="548" r="13" fill="#2D6A4F"/>
              <text x="821" y="592" font-size="13.5" font-weight="800" fill="#14332B" text-anchor="middle">ทางเดินกันลื่น 1.80 ม. · ม้านั่งทุก 10 ม.</text>
            </g>

            <!-- Flow Arrows Connecting Drop-off -> Lobby -> Wellness -> Rear UD Ramp -> Garden -->
            <line x1="296" y1="373" x2="326" y2="373" stroke="#C2593A" stroke-width="6"/><polygon points="321,363 338,373 321,383" fill="#C2593A"/>
            <line x1="686" y1="354" x2="718" y2="354" stroke="#14332B" stroke-width="6"/><polygon points="713,344 730,354 713,364" fill="#14332B"/>
          </svg>
        </div>

        <!-- TAB 2: 1:1 FULL-SIZE FLOOR 1 PLAN (430 sq.m. · 10 Beds · EXACT 3D MATCH) -->
        <div id="plan-view-f1" class="plan-tab-pane" style="flex:1;display:none;flex-direction:column;">
          <svg viewBox="0 0 1160 680" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">
            <rect x="14" y="10" width="1132" height="660" rx="10" fill="#FAF7F2" stroke="#14332B" stroke-width="3.5"/>
            <rect x="14" y="10" width="1132" height="48" rx="8" fill="#14332B"/>
            <text x="530" y="42" font-size="20.5" font-weight="800" fill="#D9A76A" text-anchor="middle">แปลนชั้น 1 (430 ตร.ม. · ตรง 3D 1:1) · G4 กายภาพ | G7 หลังบ้าน | G2 Wellness | G8 ลิฟต์กลาง | 7 ห้อง (10 เตียง)</text>
            <g transform="translate(1092, 34)">
              <circle cx="0" cy="0" r="14" fill="#0B1F1A" stroke="#D9A76A" stroke-width="1.8"/>
              <polygon points="0,-9 4,3 0,0 -4,3" fill="#D9A76A"/>
              <text x="20" y="5" font-size="14" font-weight="800" fill="#FAF7F2">N</text>
            </g>

            <!-- North Back-of-House Service Entrance Banner -->
            <rect x="444" y="62" width="204" height="22" rx="4" fill="#554E48"/>
            <text x="546" y="77" font-size="12.5" font-weight="800" fill="#FAF7F2" text-anchor="middle">↑ ประตูบริการทิศเหนือ (แยกขาด)</text>

            <!-- NORTH ROW: G4 Rehab (NW) | G7 Back-of-House Service (N) | G2 Wellness & Dining (NE/E full height!) -->
            <g class="svg-jump-zone" data-jump-3d="g4_rehab" data-zone-tip="G4 ห้องกายภาพบำบัด (บาร์คู่ฝึกเดิน + นักกายภาพ + จักรยานปั่น)">
              <rect x="34" y="88" width="328" height="142" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.2"/>
              <text x="198" y="122" font-size="20" font-weight="800" fill="#14332B" text-anchor="middle">G4 ห้องกายภาพบำบัด (20 ตร.ม.)</text>
              <text x="198" y="148" font-size="15.5" font-weight="700" fill="#554E48" text-anchor="middle">บาร์คู่ฝึกเดิน + จักรยานปั่น + กระจกเต็มผนัง</text>
              <!-- Mini Parallel Bars Graphic -->
              <rect x="86" y="166" width="132" height="44" rx="4" fill="#B8D8D2" stroke="#14332B" stroke-width="1.5"/>
              <line x1="96" y1="178" x2="208" y2="178" stroke="#14332B" stroke-width="3.5"/>
              <line x1="96" y1="198" x2="208" y2="198" stroke="#14332B" stroke-width="3.5"/>
              <rect x="236" y="166" width="96" height="44" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <text x="284" y="193" font-size="13.5" font-weight="800" fill="#3A6B57" text-anchor="middle">จักรยานปั่น</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="g7_service" data-zone-tip="G7 ครัว-ซักรีด-ขยะหลังบ้าน &amp; ประตูบริการทิศเหนือแยกขาด">
              <rect x="374" y="88" width="320" height="142" rx="6" fill="#E8E5DF" stroke="#554E48" stroke-width="2.4" stroke-dasharray="7,4"/>
              <text x="534" y="120" font-size="19.5" font-weight="800" fill="#1C1917" text-anchor="middle">G7 โซนหลังบ้าน (48 ตร.ม.)</text>
              <line x1="528" y1="132" x2="528" y2="220" stroke="#8C857B" stroke-width="1.8" stroke-dasharray="4,3"/>
              <text x="451" y="156" font-size="15" font-weight="800" fill="#554E48" text-anchor="middle">ซักรีด &amp; คัดแยกขยะ</text>
              <text x="451" y="180" font-size="13.5" font-weight="600" fill="#554E48" text-anchor="middle">เครื่องซัก-อบ + ถัง 3 สี</text>
              <text x="610" y="156" font-size="15" font-weight="800" fill="#14332B" text-anchor="middle">ครัวปรุงอาหาร</text>
              <text x="610" y="180" font-size="13.5" font-weight="600" fill="#554E48" text-anchor="middle">เตา+ฮูด+ตู้เย็น+ไอส์แลนด์</text>
              <rect x="618" y="196" width="68" height="24" rx="4" fill="#C2593A"/>
              <text x="652" y="212" font-size="12" font-weight="800" fill="#FFFFFF" text-anchor="middle">ช่องเสิร์ฟ →</text>
            </g>

            <!-- G2 WELLNESS & DINING HALL (Full East Wing facing East Therapeutic Garden!) -->
            <g class="svg-jump-zone" data-jump-3d="g2_wellness" data-zone-tip="G2 โถง Wellness &amp; ห้องอาหาร 100 ตร.ม. (4 โต๊ะกลม + บุฟเฟต์กาแฟ)">
              <rect x="706" y="88" width="420" height="296" rx="6" fill="#D4E5DD" stroke="#14332B" stroke-width="2.6"/>
              <text x="916" y="122" font-size="21" font-weight="800" fill="#14332B" text-anchor="middle">G2 โถง Wellness &amp; อาหาร (100 ตร.ม.)</text>
              <text x="916" y="146" font-size="15" font-weight="700" fill="#1C1917" text-anchor="middle">รองรับ 30 เตียง + 6 Day-Care · เคาน์เตอร์กาแฟ &amp; บุฟเฟต์</text>
              <rect x="772" y="158" width="288" height="24" rx="4" fill="#8B5A34"/>
              <text x="916" y="175" font-size="13" font-weight="800" fill="#FAF7F2" text-anchor="middle">เคาน์เตอร์บุฟเฟต์ · เครื่องชงกาแฟ · ตู้น้ำดื่ม</text>
              <!-- 4 Exact Round Dining Tables matching Blender (6.8/11.2, 1.4/6.8) -->
              <g fill="#FAF7F2" stroke="#14332B" stroke-width="2.2">
                <circle cx="816" cy="232" r="24"/><circle cx="1008" cy="232" r="24"/>
                <circle cx="816" cy="316" r="24"/><circle cx="1008" cy="316" r="24"/>
              </g>
              <g font-size="12.5" font-weight="800" fill="#14332B" text-anchor="middle">
                <text x="816" y="237">โต๊ะ 1</text><text x="1008" y="237">โต๊ะ 2</text>
                <text x="816" y="321">โต๊ะ 3</text><text x="1008" y="321">โต๊ะ 4</text>
              </g>
              <rect x="1074" y="220" width="48" height="122" rx="4" fill="#14332B"/>
              <text x="1098" y="281" font-size="13" font-weight="800" fill="#D9A76A" text-anchor="middle" transform="rotate(-90 1098 281)">ประตูกระจก → สวน</text>
              <text x="916" y="368" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">เปิดรับแสงธรรมชาติ &amp; เชื่อมทางลาดหลังอาคาร 1:12 สู่สวนบำบัด</text>
            </g>

            <!-- MIDDLE CORE ROW: G1 Reception | G3 Smart Desk | G8 Central Core (WC + Panoramic Lift + Stairs) -->
            <g class="svg-jump-zone" data-jump-3d="g1_lobby" data-zone-tip="G1 โถงต้อนรับ (โซฟาแขก + เคาน์เตอร์ + ทางลาด UD 1:12)">
              <rect x="34" y="242" width="186" height="142" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.2"/>
              <text x="127" y="278" font-size="18.5" font-weight="800" fill="#14332B" text-anchor="middle">G1 โถงต้อนรับ</text>
              <text x="127" y="302" font-size="14.5" font-weight="700" fill="#554E48" text-anchor="middle">30 ตร.ม. · โซฟาแขก</text>
              <rect x="44" y="322" width="166" height="46" rx="5" fill="#C2593A"/>
              <text x="127" y="344" font-size="13.5" font-weight="800" fill="#FFFFFF" text-anchor="middle">← ทางลาด UD 1:12</text>
              <text x="127" y="362" font-size="12" font-weight="700" fill="#FAF7F2" text-anchor="middle">เชื่อมจุด Drop-off</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="g3_desk" data-zone-tip="G3 Smart Command Desk 24 ชม. (จอชีพจรคู่ + รถเข็นยา)">
              <rect x="230" y="242" width="174" height="142" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.6"/>
              <text x="317" y="282" font-size="18.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G3 Smart Desk</text>
              <text x="317" y="308" font-size="14.5" font-weight="700" fill="#554E48" text-anchor="middle">จุดพยาบาล 24 ชม.</text>
              <text x="317" y="334" font-size="13.5" font-weight="700" fill="#9A3F25" text-anchor="middle">จอชีพจรคู่ + รถเข็นยา</text>
              <text x="317" y="360" font-size="13" font-weight="700" fill="#554E48" text-anchor="middle">มองเห็นโถงครบทุกห้อง</text>
            </g>

            <!-- EXACT CENTER CORE (1:1 WITH BLENDER): WC Behind Lift + Panoramic Lift + U-Turn Stairs -->
            <g class="svg-jump-zone" data-jump-3d="g8_wc" data-zone-tip="G8-WC ห้องน้ำส่วนกลาง UD 2 ห้อง (พื้นกันลื่น R10/R11 + ราวจับ)">
              <rect x="416" y="242" width="278" height="50" rx="5" fill="#DFEFEA" stroke="#3A6B57" stroke-width="2"/>
              <text x="555" y="272" font-size="13.5" font-weight="800" fill="#14332B" text-anchor="middle">G8-WC ห้องน้ำกลาง UD 2 ห้อง (R10/R11)</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="lift_focus" data-zone-tip="G8/U5 ลิฟต์กระจก 2 ชั้น &amp; บันไดหนีไฟ U-Turn (ประตูเปิด-ปิด + รถเข็น)">
              <rect x="416" y="298" width="150" height="86" rx="5" fill="#FBF3E4" stroke="#D9A76A" stroke-width="3"/>
              <text x="491" y="328" font-size="16.5" font-weight="800" fill="#855B24" text-anchor="middle">G8 ลิฟต์กลาง</text>
              <text x="491" y="350" font-size="13.5" font-weight="800" fill="#14332B" text-anchor="middle">1.6×1.6 ม. · กระจก</text>
              <text x="491" y="372" font-size="13" font-weight="800" fill="#C2593A" text-anchor="middle">▼ ประตูเปิดลงโถง</text>

              <rect x="574" y="298" width="120" height="86" rx="5" fill="#F2ECE0" stroke="#855B24" stroke-width="2.2"/>
              <text x="634" y="326" font-size="15.5" font-weight="800" fill="#554E48" text-anchor="middle">บันไดหลัก</text>
              <text x="634" y="346" font-size="13" font-weight="700" fill="#554E48" text-anchor="middle">หนีไฟ U-Turn</text>
              <line x1="590" y1="360" x2="678" y2="360" stroke="#855B24" stroke-width="2"/>
              <line x1="590" y1="368" x2="678" y2="368" stroke="#855B24" stroke-width="2"/>
              <line x1="590" y1="376" x2="678" y2="376" stroke="#855B24" stroke-width="2"/>
            </g>

            <!-- MAIN 1.80m UD CORRIDOR -->
            <rect x="34" y="396" width="1092" height="54" rx="6" fill="#FFFFFF" stroke="#C2593A" stroke-width="2.6" stroke-dasharray="10,5"/>
            <circle cx="116" cy="423" r="21" fill="#F9EAE5" stroke="#C2593A" stroke-width="2" stroke-dasharray="4,3"/>
            <text x="116" y="428" font-size="12" font-weight="800" fill="#C2593A" text-anchor="middle">Ø1.5ม.</text>
            <circle cx="491" cy="423" r="21" fill="#FBF3E4" stroke="#D9A76A" stroke-width="2.2" stroke-dasharray="4,3"/>
            <text x="491" y="428" font-size="12" font-weight="800" fill="#855B24" text-anchor="middle">Ø1.5ม.</text>
            <circle cx="1044" cy="423" r="21" fill="#F9EAE5" stroke="#C2593A" stroke-width="2" stroke-dasharray="4,3"/>
            <text x="1044" y="428" font-size="12" font-weight="800" fill="#C2593A" text-anchor="middle">Ø1.5ม.</text>
            <text x="772" y="429" font-size="18.5" font-weight="800" fill="#C2593A" text-anchor="middle">โถงทางเดินหลัก 1.80 ม. · รถเข็นสวนได้ 2 คัน + ราวจับ</text>
            <text x="296" y="429" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">เข้าลิฟต์ไร้ขั้นบันได</text>

            <!-- SOUTH WING: 1 UNIFIED ROW OF 7 SPACIOUS BEDROOMS (4 SINGLE + 3 TWIN = 10 BEDS, 1:1 WITH BLENDER!) -->
            <g transform="translate(34, 464)">
              <!-- Bay 0: G5-1 Single -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · 7 ห้องแถวใต้ (เดี่ยว 4 + คู่ 3 = 10 เตียง)">
                <rect x="0" y="0" width="149" height="168" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.2"/>
                <rect x="6" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="37" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="26" y="82" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.8"/>
                <rect x="26" y="82" width="22" height="48" rx="2" fill="#3A6B57"/>
                <text x="74" y="70" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">G5-1 เดี่ยว</text>
                <text x="74" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>
              </g>
              <!-- Bay 1: G5-2 Single (Featured Room Close-Up!) -->
              <g class="svg-jump-zone" data-jump-3d="room_closeup" data-zone-tip="G5-2 ห้องนอนตัวอย่าง (Close-Up: เตียงไม้สัก ทีวี แอร์ ตู้เย็น &amp; ห้องน้ำ UD)">
                <rect x="157" y="0" width="149" height="168" rx="6" fill="#E5EDE9" stroke="#C2593A" stroke-width="2.8"/>
                <rect x="163" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="194" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="183" y="82" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.8"/>
                <rect x="183" y="82" width="22" height="48" rx="2" fill="#C2593A"/>
                <text x="231" y="70" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G5-2 ตัวอย่าง</text>
                <text x="231" y="156" font-size="12.5" font-weight="800" fill="#C2593A" text-anchor="middle">คลิกดู Close-Up</text>
              </g>
              <!-- Bay 2: G5-3 Single -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · 7 ห้องแถวใต้ (เดี่ยว 4 + คู่ 3 = 10 เตียง)">
                <rect x="314" y="0" width="149" height="168" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.2"/>
                <rect x="320" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="351" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="340" y="82" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.8"/>
                <rect x="340" y="82" width="22" height="48" rx="2" fill="#3A6B57"/>
                <text x="388" y="70" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">G5-3 เดี่ยว</text>
                <text x="388" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>
              </g>
              <!-- Bay 3: G5-4 Single -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · 7 ห้องแถวใต้ (เดี่ยว 4 + คู่ 3 = 10 เตียง)">
                <rect x="471" y="0" width="149" height="168" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.2"/>
                <rect x="477" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="508" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="497" y="82" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.8"/>
                <rect x="497" y="82" width="22" height="48" rx="2" fill="#C2593A"/>
                <text x="545" y="70" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">G5-4 เดี่ยว</text>
                <text x="545" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>
              </g>
              <!-- Bay 4: G6-1 Twin -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · ห้องคู่ G6 (ห่าง 1.2 ม. · 26 ตร.ม. + ห้องน้ำ UD)">
                <rect x="628" y="0" width="149" height="168" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.2"/>
                <rect x="634" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="665" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="642" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
                <rect x="718" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.6"/>
                <text x="702" y="70" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G6-1 คู่ (2)</text>
                <text x="702" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>
              </g>
              <!-- Bay 5: G6-2 Twin -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · ห้องคู่ G6 (ห่าง 1.2 ม. · 26 ตร.ม. + ห้องน้ำ UD)">
                <rect x="785" y="0" width="149" height="168" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.2"/>
                <rect x="791" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="822" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="799" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
                <rect x="875" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.6"/>
                <text x="859" y="70" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G6-2 คู่ (2)</text>
                <text x="859" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>
              </g>
              <!-- Bay 6: G6-3 Twin -->
              <g class="svg-jump-zone" data-jump-3d="f1_rooms" data-zone-tip="ห้องพักชั้น 1 · ห้องคู่ G6 (ห่าง 1.2 ม. · 26 ตร.ม. + ห้องน้ำ UD)">
                <rect x="942" y="0" width="150" height="168" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.2"/>
                <rect x="948" y="6" width="62" height="44" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.4"/>
                <text x="979" y="33" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
                <rect x="956" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
                <rect x="1032" y="80" width="44" height="50" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.6"/>
                <text x="1017" y="70" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">G6-3 คู่ (2)</text>
                <text x="1017" y="156" font-size="12.5" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>
              </g>
            </g>
            <text x="580" y="656" font-size="15" font-weight="800" fill="#14332B" text-anchor="middle">รวมชั้น 1 = 7 ห้องนอนเรียงแถวทิศใต้ (เดี่ยว 4 + คู่ 3 = 10 เตียง) · ทุกห้องมีทีวี แอร์ ตู้เย็น ผ้าม่าน &amp; ห้องน้ำ UD ในตัว</text>
          </svg>
        </div>

        <!-- TAB 3: 1:1 FULL-SIZE FLOOR 2 PLAN (390 sq.m. · 14 Rooms / 20 Beds · EXACT 3D MATCH) -->
        <div id="plan-view-f2" class="plan-tab-pane" style="flex:1;display:none;flex-direction:column;">
          <svg viewBox="0 0 1160 680" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">
            <rect x="14" y="10" width="1132" height="660" rx="10" fill="#FAF7F2" stroke="#14332B" stroke-width="3.5"/>
            <rect x="14" y="10" width="1132" height="48" rx="8" fill="#3A6B57"/>
            <text x="530" y="42" font-size="20.5" font-weight="800" fill="#FAF7F2" text-anchor="middle">แปลนชั้น 2 (390 ตร.ม. · ตรง 3D 1:1) · ปีกเหนือ 7 ห้อง + แกนกลางลิฟต์-บันได + ปีกใต้ 7 ห้อง (20 เตียง)</text>
            <g transform="translate(1092, 34)">
              <circle cx="0" cy="0" r="14" fill="#14332B" stroke="#D9A76A" stroke-width="1.8"/>
              <polygon points="0,-9 4,3 0,0 -4,3" fill="#D9A76A"/>
              <text x="20" y="5" font-size="14" font-weight="800" fill="#FAF7F2">N</text>
            </g>

            <!-- NORTH WING: 1 UNIFIED ROW OF 7 BEDROOMS (U1-1..4 SINGLE + U2-1..3 TWIN = 10 BEDS) -->
            <g transform="translate(34, 72)" class="svg-jump-zone" data-jump-3d="f2_rooms" data-zone-tip="ห้องพักชั้น 2 ปีกเหนือ (7 ห้อง · 10 เตียง + ห้องน้ำ UD ทุกห้อง)">
              <rect x="0"   y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="6"   y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="37" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="26"  y="16" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="74"  y="86" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-1 เดี่ยว</text>
              <text x="112" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง</text>

              <rect x="157" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="163" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="194" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="183" y="16" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="231" y="86" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-2 เดี่ยว</text>
              <text x="269" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง</text>

              <rect x="314" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="320" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="351" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="340" y="16" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="388" y="86" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-3 เดี่ยว</text>
              <text x="426" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง</text>

              <rect x="471" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="477" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="508" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="497" y="16" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="545" y="86" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-4 เดี่ยว</text>
              <text x="583" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง</text>

              <rect x="628" y="0" width="149" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="634" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="665" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="642" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="718" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="702" y="88" font-size="16" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-1 คู่ (2)</text>
              <text x="740" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">26 ตร.ม.</text>

              <rect x="785" y="0" width="149" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="791" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="822" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="799" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="875" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="859" y="88" font-size="16" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-2 คู่ (2)</text>
              <text x="897" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">26 ตร.ม.</text>

              <rect x="942" y="0" width="150" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="948" y="112" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="979" y="138" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="956" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="1032" y="14" width="44" height="52" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="1017" y="88" font-size="16" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-3 คู่ (2)</text>
              <text x="1055" y="138" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">26 ตร.ม.</text>
            </g>

            <!-- North Corridor Strip (1.80m UD) -->
            <rect x="34" y="244" width="1092" height="36" rx="5" fill="#FFFFFF" stroke="#14332B" stroke-width="2" stroke-dasharray="8,5"/>
            <text x="580" y="268" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">โถงทางเดินปีกเหนือ 1.80 ม. · ราวจับ 2 ฝั่ง + ไฟนำทางกลางคืน (Night Path Lighting)</text>

            <!-- CENTER ATRIUM STRIP (1:1 WITH BLENDER F2: West U3 | Center U5 Lift+Stairs | East U4 Reading Lounge) -->
            <g class="svg-jump-zone" data-jump-3d="u3_f2_desk" data-zone-tip="U3 Care Desk ชั้น 2 &amp; ห้องผ้าสะอาด (จอติดตาม 2 จอ คุมครบ 14 ห้อง)">
              <rect x="34" y="290" width="320" height="114" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.5"/>
              <text x="194" y="330" font-size="19.5" font-weight="800" fill="#9A3F25" text-anchor="middle">U3 Care Desk ชั้น 2 (ฝั่งตะวันตก)</text>
              <text x="194" y="358" font-size="15.5" font-weight="700" fill="#554E48" text-anchor="middle">+ ห้องผ้าสะอาด (18 ตร.ม.) · จอติดตาม 2 จอ</text>
              <text x="194" y="384" font-size="13.5" font-weight="700" fill="#9A3F25" text-anchor="middle">มองเห็นโถงปีกเหนือ-ใต้ครบทั้ง 14 ห้อง</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="lift_focus" data-zone-tip="U5 ลิฟต์กลาง 2 ชั้น &amp; โถงบันได (ประตูสเตนเลส + LED บอกชั้น + รถเข็น)">
              <rect x="378" y="290" width="184" height="114" rx="6" fill="#FBF3E4" stroke="#D9A76A" stroke-width="3"/>
              <text x="470" y="324" font-size="18" font-weight="800" fill="#855B24" text-anchor="middle">U5 ลิฟต์กลาง 2 ชั้น</text>
              <text x="470" y="350" font-size="14.5" font-weight="800" fill="#14332B" text-anchor="middle">ประตูเลื่อน + LED บอกชั้น</text>
              <text x="470" y="378" font-size="14" font-weight="800" fill="#C2593A" text-anchor="middle">▼ เปิดสู่โถงใต้ (Ø2.4 ม.)</text>

              <rect x="572" y="290" width="150" height="114" rx="6" fill="#F2ECE0" stroke="#855B24" stroke-width="2.4"/>
              <text x="647" y="326" font-size="17" font-weight="800" fill="#554E48" text-anchor="middle">โถงบันได</text>
              <text x="647" y="350" font-size="14" font-weight="700" fill="#554E48" text-anchor="middle">ราวกระจกนิรภัย</text>
              <text x="647" y="374" font-size="13.5" font-weight="700" fill="#855B24" text-anchor="middle">เชื่อมชั้น 1 ↔ ชั้น 2</text>
            </g>

            <g class="svg-jump-zone" data-jump-3d="u4_f2_lounge" data-zone-tip="U4 มุมหนังสือ ฝึกสมอง &amp; มุมชงชาชั้น 2 (ฝั่งตะวันออก วิวสวน-บึงแก่นนคร)">
              <rect x="746" y="290" width="380" height="114" rx="6" fill="#D4E5DD" stroke="#14332B" stroke-width="2.5"/>
              <text x="936" y="330" font-size="19.5" font-weight="800" fill="#14332B" text-anchor="middle">U4 มุมหนังสือ ฝึกสมอง &amp; มุมชงชา</text>
              <text x="936" y="358" font-size="15.5" font-weight="700" fill="#1C1917" text-anchor="middle">ฝั่งตะวันออก (18 ตร.ม.) · เก้าอี้อ่านหนังสือ 4 ตัว</text>
              <text x="936" y="384" font-size="14" font-weight="800" fill="#3A6B57" text-anchor="middle">ระเบียงรับลม &amp; วิวสวนบำบัด-บึงแก่นนคร →</text>
            </g>

            <!-- South Corridor Strip (Main Lift Frontage 1.80m UD) -->
            <rect x="34" y="414" width="1092" height="44" rx="5" fill="#FFFFFF" stroke="#C2593A" stroke-width="2.4" stroke-dasharray="10,5"/>
            <circle cx="470" cy="436" r="18" fill="#FBF3E4" stroke="#D9A76A" stroke-width="2"/>
            <text x="470" y="440" font-size="11" font-weight="800" fill="#855B24" text-anchor="middle">Ø2.4ม.</text>
            <text x="790" y="442" font-size="17" font-weight="800" fill="#C2593A" text-anchor="middle">โถงทางเดินปีกใต้ 1.80 ม. · ระยะเดินถึงทุกห้อง &le; 18 ม.</text>
            <text x="240" y="442" font-size="15.5" font-weight="800" fill="#14332B" text-anchor="middle">ลานกลับรถเข็นหน้าลิฟต์</text>

            <!-- SOUTH WING: 1 UNIFIED ROW OF 7 BEDROOMS (U1-5..8 SINGLE + U2-4..6 TWIN = 10 BEDS) -->
            <g transform="translate(34, 468)" class="svg-jump-zone" data-jump-3d="f2_rooms" data-zone-tip="ห้องพักชั้น 2 ปีกใต้ (7 ห้อง · 10 เตียง · รวมชั้น 2 = 14 ห้อง 20 เตียง)">
              <rect x="0"   y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="6"   y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="37" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="26"  y="86" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="74"  y="72" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-5 เดี่ยว</text>
              <text x="74"  y="152" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>

              <rect x="157" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="163" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="194" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="183" y="86" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="231" y="72" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-6 เดี่ยว</text>
              <text x="231" y="152" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>

              <rect x="314" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="320" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="351" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="340" y="86" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="388" y="72" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-7 เดี่ยว</text>
              <text x="388" y="152" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>

              <rect x="471" y="0" width="149" height="162" rx="6" fill="#E5EDE9" stroke="#14332B" stroke-width="2.1"/>
              <rect x="477" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="508" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="497" y="86" width="96" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.6"/>
              <text x="545" y="72" font-size="16" font-weight="800" fill="#14332B" text-anchor="middle">U1-8 เดี่ยว</text>
              <text x="545" y="152" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">1 เตียง · 20 ตร.ม.</text>

              <rect x="628" y="0" width="149" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="634" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="665" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="642" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="718" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="702" y="68" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-4 คู่ (2)</text>
              <text x="702" y="151" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>

              <rect x="785" y="0" width="149" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="791" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="822" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="799" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="875" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="859" y="68" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-5 คู่ (2)</text>
              <text x="859" y="151" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>

              <rect x="942" y="0" width="150" height="162" rx="6" fill="#F9EAE5" stroke="#C2593A" stroke-width="2.1"/>
              <rect x="948" y="6" width="62" height="42" rx="3" fill="#CFE2DF" stroke="#3A6B57" stroke-width="1.3"/><text x="979" y="32" font-size="11.5" font-weight="800" fill="#14332B" text-anchor="middle">ห้องน้ำ UD</text>
              <rect x="956" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#3A6B57" stroke-width="1.5"/>
              <rect x="1032" y="78" width="44" height="48" rx="4" fill="#FAF7F2" stroke="#C2593A" stroke-width="1.5"/>
              <text x="1017" y="68" font-size="15.5" font-weight="800" fill="#9A3F25" text-anchor="middle">U2-6 คู่ (2)</text>
              <text x="1017" y="151" font-size="12" font-weight="700" fill="#554E48" text-anchor="middle">ห่าง 1.2ม. · 26 ตร.ม.</text>
            </g>
            <text x="580" y="655" font-size="15" font-weight="800" fill="#3A6B57" text-anchor="middle">รวมชั้น 2 = 14 ห้องนอน (เดี่ยว 8 + คู่ 6 = 20 เตียง) · รวมทั้งอาคาร 21 ห้อง (30 เตียง + 6 Day-Care) ตรงตามแบบ 3D 100%</text>
          </svg>
        </div>
      </div>

      <div class="foot-bar" style="margin-top:10px;"><span>ที่มา: กฎกระทรวงกำหนดมาตรฐานด้านสถานที่ ความปลอดภัย และการให้บริการฯ พ.ศ. 2563 (dop.go.th) · ผัง 2D ตรงกับ 3D หน้า 11 แบบ 1:1</span><span class="pg-mark">10 / 15</span></div>
    </div>

    <!-- Right Deep Forest Anchor: Universal Design 5 Specs (Projector-Sized, Zero Gap) -->
    <div class="forest-panel" style="gap:14px;">
      <div>
        <div class="mag-kicker">{icon("wheelchair", 18)} UNIVERSAL DESIGN SPEC</div>
        <h3 style="font-family:var(--font-display);font-size:30px;color:#FFFFFF;margin-top:8px;">ออกแบบเกินเกณฑ์กฎหมาย พ.ศ. 2563 ทั้ง 5 ข้อ</h3>
        <div style="height:2px;background:rgba(217,167,106,0.35);margin-top:12px;"></div>
      </div>

      <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:10px;">
        <div data-anim="right" style="--i:1;border-bottom:1.5px solid rgba(217,167,106,0.22);padding-bottom:12px;">
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);">1. ทางเข้าระดับเดียว &amp; ทางลาด 1:12</div>
          <div style="font-size:18px;color:#E5E0D5;margin-top:4px;">ไร้ธรณีประตูตั้งแต่จุด Drop-off ถึงศาลาไทยในสวนบำบัด</div>
        </div>
        <div data-anim="right" style="--i:2;border-bottom:1.5px solid rgba(217,167,106,0.22);padding-bottom:12px;">
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);">2. ทางเดิน 1.80 ม. &amp; ลิฟต์กลางอาคาร</div>
          <div style="font-size:18px;color:#E5E0D5;margin-top:4px;">กฎหมายกำหนด &ge;0.90 ม. เราขยายให้รถเข็นสวนได้ 2 คัน + ลานหน้าลิฟต์ Ø2.4 ม.</div>
        </div>
        <div data-anim="right" style="--i:3;border-bottom:1.5px solid rgba(217,167,106,0.22);padding-bottom:12px;">
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);">3. ห้องน้ำ UD ในตัวทุกห้อง + กลาง 2 ห้อง</div>
          <div style="font-size:18px;color:#E5E0D5;margin-top:4px;">พื้นกันลื่น R10/R11 ประตูบานเลื่อน &ge;0.90 ม. ราวจับคู่ &amp; สายดึงฉุกเฉิน</div>
        </div>
        <div data-anim="right" style="--i:4;border-bottom:1.5px solid rgba(217,167,106,0.22);padding-bottom:12px;">
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);">4. แยกโซนบริการ G7 ประตูเหนือเด็ดขาด</div>
          <div style="font-size:18px;color:#E5E0D5;margin-top:4px;">ส่งวัตถุดิบ ซักรีด และขยะทางทิศเหนือ ไม่ตัดผ่านทางเดินผู้สูงอายุ</div>
        </div>
        <div data-anim="right" style="--i:5;">
          <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:var(--clay-gold);">5. ป้ายสีตัดกันสูง &amp; ไฟนำทางกลางคืน</div>
          <div style="font-size:18px;color:#E5E0D5;margin-top:4px;">ป้าย LED บอกชั้นลิฟต์ชัด พร้อมระยะห่างเตียงคู่ 1.20 ม.</div>
        </div>
      </div>

      <button type="button" id="btn-jump-3d" style="width:100%;border:none;cursor:pointer;background:var(--terracotta);color:#FFFFFF;padding:14px 16px;border-radius:5px;font-family:var(--font-body);font-size:15.5px;font-weight:800;display:flex;align-items:center;justify-content:center;gap:8px;white-space:nowrap;">
        {icon("cube", 18)} เปิดโมเดล 3 มิติ ดูครบ 30 เตียงในหน้า 11 {icon("arrow_right", 16)}
      </button>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 11: LIVING 3D KHON KAEN ARCHITECTURAL WORLD (1:1 SYNCED WITH SLIDE 10)
====================================================================== -->
<section class="slide full-bleed" data-slide="11" data-title="โมเดล 3 มิติเมืองขอนแก่นที่มีชีวิต">
  <div id="slide-11-grid">
    <!-- Left Living 3D WebGL Stage -->
    <div id="slide-11-left" class="trav-panel" style="padding:36px 32px 52px 64px;">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:8px;">
        <div style="min-width:0;">
          <div class="mag-kicker">{icon("cube", 18)} LIVING 3D KHON KAEN WORLD · 34 NPCS · 6 FAUNA · UD PARKING</div>
          <h2 class="mag-title" style="font-size:23.5px;white-space:nowrap;">โมเดล <span class="kw-mark-gold">3 มิติเมืองขอนแก่น</span> (ตรงหน้า 10 · 1:1)</h2>
        </div>
        <div class="tab-bar" data-anim="right" style="--i:0;flex-wrap:nowrap;gap:4px;padding:4px;flex-shrink:0;">
          <button type="button" class="tab-btn active" id="btn-3d-day" style="font-size:12.5px;padding:6px 7px;">{icon("sun", 13)} กลางวัน</button>
          <button type="button" class="tab-btn" id="btn-3d-sunset" style="font-size:12.5px;padding:6px 7px;">{icon("sunset", 13)} ยามเย็น</button>
          <button type="button" class="tab-btn" id="btn-3d-night" style="font-size:12.5px;padding:6px 7px;">{icon("moon", 13)} กลางคืน</button>
          <button type="button" class="tab-btn" id="btn-3d-pins" style="font-size:12px;padding:6px 7px;">{icon("map_pin", 13)} ป้ายโซน 3D</button>
          <button type="button" class="tab-btn active" id="btn-3d-quality" style="font-size:12px;padding:6px 7px;">{icon("gauge", 13)} คมชัดสูง</button>
          <button type="button" class="tab-btn accent-terra" id="btn-3d-expand" style="font-size:12.5px;padding:6px 8px;">{icon("maximize", 13)} เต็มจอ</button>
          <button type="button" class="tab-btn qr-btn-gold" id="btn-3d-qr" title="เปิด QR Code ให้นักศึกษาสแกนดูอาคาร 3 มิติบนมือถือ" style="font-size:12.5px;padding:6px 9px;">{icon("qr", 14)} QR มือถือ</button>
        </div>
      </div>
      <div class="mag-rule" style="margin:10px 0 12px 0;"></div>

      <div class="exhibit-card" data-anim="curtain" style="--i:1;flex:1;padding:10px;position:relative;overflow:hidden;background:#102520;min-height:0;">
        <div id="sculta-3d-wrap" style="position:relative;flex:1 1 0;min-height:0;width:100%;overflow:hidden;border-radius:4px;">
          <canvas id="sculta-3d-canvas" style="position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab;"></canvas>
          <img id="sculta-3d-fallback" src="./assets/3d/aunjai_building_iso.png" alt="Sculta 3D Building Isometric" style="display:none;width:100%;height:100%;object-fit:contain;"/>
          <div style="position:absolute;top:12px;left:12px;background:rgba(11,31,26,0.9);color:var(--clay-gold);border:1.5px solid var(--clay-gold);padding:8px 16px;border-radius:5px;font-size:14.5px;font-weight:700;display:flex;align-items:center;gap:8px;pointer-events:none;">
            {icon("cube", 17)} <span id="sculta-mode-label">กำลังโหลดเมือง 3 มิติขอนแก่น · ลากซ้ายหมุน / ลากขวาแพน / สกรอลล์ซูม</span>
          </div>
          <div id="sculta-fps-badge" style="position:absolute;top:12px;right:12px;background:rgba(11,31,26,0.84);color:#9EE0BE;border:1px solid rgba(158,224,190,0.45);padding:5px 11px;border-radius:4px;font-family:var(--font-mono);font-size:12.5px;font-weight:700;pointer-events:none;">
            60 FPS · Instanced
          </div>
          <div style="position:absolute;bottom:12px;right:12px;background:rgba(11,31,26,0.82);color:#FAF7F2;border:1px solid rgba(217,167,106,0.45);padding:6px 12px;border-radius:4px;font-size:13.5px;font-weight:600;pointer-events:none;">
            ซ้าย: หมุน 360° · ขวา/Shift: แพนอิสระ · ล้อเมาส์: ซูมใกล้-ไกล
          </div>
        </div>

        <div class="dark-tabs" style="display:flex;justify-content:center;flex-wrap:wrap;gap:8px;padding-top:10px;">
          <button type="button" class="tab-btn active" data-3d-view="exterior" style="font-size:14.5px;padding:8px 13px;">{icon("building", 16)} ภาพรวมเมือง &amp; อาคาร</button>
          <button type="button" class="tab-btn" data-3d-view="f2" style="font-size:14.5px;padding:8px 13px;">{icon("layers", 16)} เปิดหลังคาชั้น 2 (20 เตียง)</button>
          <button type="button" class="tab-btn" data-3d-view="f1" style="font-size:14.5px;padding:8px 13px;">{icon("heart_pulse", 16)} ผ่าดูชั้น 1 (10 เตียง + G7)</button>
          <button type="button" class="tab-btn" data-3d-view="garden" style="font-size:14.5px;padding:8px 13px;">{icon("trees", 16)} สวนบำบัด ศาลา น้ำพุ &amp; บึง</button>
        </div>
      </div>

      <div class="foot-bar" style="margin-top:8px;"><span>โมเดล Blender PBR (40 โหนด + โรงจอดรถ UD + ไฟกลางคืน 8 โซน) · 34 NPCs ทำงานจริง &amp; 6 กลุ่มสัตว์บำบัด · สแกน QR ดูบนมือถือได้</span><span class="pg-mark">11 / 15</span></div>
    </div>

    <!-- Right Deep Forest Interactive Zone Focus Panel (COMPLETE 16 SYNCED ZONES · 4 TABS · ZERO SCROLL) -->
    <div id="slide-11-right" class="forest-panel" style="gap:9px;padding:24px 26px 38px 26px;">
      <div data-anim="right" style="--i:1;">
        <div class="mag-kicker">{icon("layers", 17)} ZONE FOCUS · 16 ZONES (1:1 SLIDE 10)</div>
        <h3 style="font-family:var(--font-display);font-size:24px;color:#FFFFFF;margin-top:4px;">คลิกโฟกัสครบทั้ง 16 โซน หรือหมุนอิสระ</h3>
        <div id="zone-cat-bar" style="margin-top:8px;" role="tablist" aria-label="หมวดโซน 3 มิติ">
          <button type="button" class="zone-cat-btn active" data-zone-cat="all">ทั้งหมด (16)</button>
          <button type="button" class="zone-cat-btn" data-zone-cat="ext">ภายนอก (4)</button>
          <button type="button" class="zone-cat-btn" data-zone-cat="f1">ชั้น 1 (8)</button>
          <button type="button" class="zone-cat-btn" data-zone-cat="f2">ชั้น 2 (4)</button>
        </div>
      </div>

      <div id="zone-grid-16">
        <!-- 4 EXTERIOR & GARDEN ZONES -->
        <button type="button" class="zone-focus-btn" data-zone-focus="zone_a" data-cat="ext">
          <span class="zf-dot" style="background:#D9A76A;"></span>
          <span class="zf-copy"><span class="zf-code">โซน A · ประตู &amp; รปภ.</span><span class="zf-sub">ซุ้มทางเข้า ป้อม รปภ. ป้ายอุ่นใจ</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="sala" data-cat="ext">
          <span class="zf-dot" style="background:#B87846;"></span>
          <span class="zf-copy"><span class="zf-code">โซน C-1 · ศาลาไทย NE</span><span class="zf-sub">ทางลาด UD ชุดน้ำชา 2 ผู้สูงวัย</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="fountain" data-cat="ext">
          <span class="zf-dot" style="background:#4BB2C2;"></span>
          <span class="zf-copy"><span class="zf-code">โซน C-2 · น้ำพุบัว SE</span><span class="zf-sub">บ่อแปดเหลี่ยม สายน้ำ 2 ชั้น</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="pier_lake" data-cat="ext">
          <span class="zf-dot" style="background:#3A949E;"></span>
          <span class="zf-copy"><span class="zf-code">ท่าน้ำไม้ &amp; บึงแก่นนคร</span><span class="zf-sub">ทางเดินริมน้ำ ท่าน้ำชมวิว</span></span>
        </button>

        <!-- 8 FLOOR 1 ZONES -->
        <button type="button" class="zone-focus-btn" data-zone-focus="g1_lobby" data-cat="f1">
          <span class="zf-dot" style="background:#5DA385;"></span>
          <span class="zf-copy"><span class="zf-code">G1 โถงต้อนรับ &amp; ทางลาด</span><span class="zf-sub">โซฟาแขก ทางลาด UD 1:12</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="g3_desk" data-cat="f1">
          <span class="zf-dot" style="background:#C2593A;"></span>
          <span class="zf-copy"><span class="zf-code">G3 Smart Desk 24 ชม.</span><span class="zf-sub">จอชีพจรคู่ รถเข็นยา กลางโถง</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="g4_rehab" data-cat="f1">
          <span class="zf-dot" style="background:#6CC4A1;"></span>
          <span class="zf-copy"><span class="zf-code">G4 ห้องกายภาพบำบัด</span><span class="zf-sub">บาร์คู่ จักรยานปั่น นักกายภาพ</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="g7_service" data-cat="f1">
          <span class="zf-dot" style="background:#9A8C78;"></span>
          <span class="zf-copy"><span class="zf-code">G7 ครัว-ซักรีดหลังบ้าน</span><span class="zf-sub">แยกประตูบริการทิศเหนือขาด</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="g8_wc" data-cat="f1">
          <span class="zf-dot" style="background:#4FB6A8;"></span>
          <span class="zf-copy"><span class="zf-code">G8-WC ห้องน้ำกลาง UD</span><span class="zf-sub">2 ห้องหลังลิฟต์ กันลื่น R10/R11</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="g2_wellness" data-cat="f1">
          <span class="zf-dot" style="background:#3A6B57;"></span>
          <span class="zf-copy"><span class="zf-code">G2 โถง Wellness 100 ตร.ม.</span><span class="zf-sub">4 โต๊ะอาหาร บุฟเฟต์กาแฟ</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="room_closeup" data-cat="f1">
          <span class="zf-dot" style="background:#E2A96B;"></span>
          <span class="zf-copy"><span class="zf-code">G5-2 ห้องนอน Close-Up</span><span class="zf-sub">เตียง ทีวี แอร์ ตู้เย็น ห้องน้ำ UD</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="f1_rooms" data-cat="f1">
          <span class="zf-dot" style="background:#FAF7F2;"></span>
          <span class="zf-copy"><span class="zf-code">ชั้น 1 · 7 ห้อง (10 เตียง)</span><span class="zf-sub">เดี่ยว 4 + คู่ 3 แถวทิศใต้</span></span>
        </button>

        <!-- 4 FLOOR 2 & CORE ZONES -->
        <button type="button" class="zone-focus-btn" data-zone-focus="lift_focus" data-cat="f2">
          <span class="zf-dot" style="background:#68C4B4;"></span>
          <span class="zf-copy"><span class="zf-code">G8/U5 ลิฟต์ 2 ชั้น &amp; บันได</span><span class="zf-sub">ประตูเปิด-ปิด LED รถเข็นขึ้นลง</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="u3_f2_desk" data-cat="f2">
          <span class="zf-dot" style="background:#D97A5C;"></span>
          <span class="zf-copy"><span class="zf-code">U3 Care Desk ชั้น 2</span><span class="zf-sub">เคาน์เตอร์พยาบาล + ห้องผ้าสะอาด</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="u4_f2_lounge" data-cat="f2">
          <span class="zf-dot" style="background:#74B596;"></span>
          <span class="zf-copy"><span class="zf-code">U4 มุมหนังสือ &amp; ชงชา</span><span class="zf-sub">เก้าอี้ 4 ตัว รับวิวสวน-บึง</span></span>
        </button>
        <button type="button" class="zone-focus-btn" data-zone-focus="f2_rooms" data-cat="f2">
          <span class="zf-dot" style="background:#D9A76A;"></span>
          <span class="zf-copy"><span class="zf-code">ชั้น 2 · 14 ห้อง (20 เตียง)</span><span class="zf-sub">เดี่ยว 8 + คู่ 6 ปีกเหนือ-ใต้</span></span>
        </button>
      </div>

      <div id="zone-live-card" data-anim="rise" style="--i:5;">
        <div id="zone-live-title">ภาพรวมเมืองขอนแก่น &amp; อาคาร 2 ชั้น (30 เตียง)</div>
        <div id="zone-live-desc">คลิกเลือกได้ครบทั้ง 16 โซนด้านบน หรือลากซ้ายหมุน 360° / ลากขวาแพน / สกรอลล์ซูมอิสระ</div>
      </div>

      <button type="button" id="btn-back-slide10" data-anim="rise" style="--i:6;">
        {icon("chevron_left", 16)} กลับแปลน 2 มิติ หน้า 10 <span id="back-s10-tab-lbl">(ผังบริเวณ)</span>
      </button>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 12: CAPEX (CLEAN ANIMATED 2D BARS, NO 3D) & ZERO-GAP OPEX
====================================================================== -->
<section class="slide" data-slide="12" data-title="เงินลงทุน CAPEX 2D และ OPEX">
  <div class="mag-kicker">{icon("wallet", 18)} CAPITAL EXPENDITURE &amp; OPERATING CASH EXPENSES</div>
  <h2 class="mag-title">แยกเงินลงทุนเริ่มต้น <span class="kw-mark-terra">7.755 ลบ.</span> ออกจากค่าใช้จ่ายคงที่ <span class="kw-mark-gold">401,500 บ./ด.</span></h2>
  <div class="mag-rule"></div>

  <div style="flex:1;display:grid;grid-template-columns:1.06fr 0.94fr;gap:24px;min-height:0;">
    <!-- Left: Clean Animated 2D Horizontal Bar Graphic (Zero 3D, Zero Whitespace) -->
    <div class="exhibit-card" style="justify-content:space-between;gap:14px;">
      <div class="exhibit-head" style="margin-bottom:4px;">
        <span class="exhibit-title">{icon("chart_bar", 22)} โครงสร้าง CAPEX (<span class="terra count-val" data-count="7755000" data-decimals="0">7,755,000</span> บาท)</span>
        <span class="exhibit-unit">100% EQUITY</span>
      </div>

      <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:12px;">
        {capex_bars_html}
      </div>

      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;border-top:2.5px solid var(--forest);padding-top:14px;">
        <div data-anim="pop" style="--i:5;background:var(--moss-soft);padding:12px 14px;border-radius:4px;">
          <div style="font-size:15px;font-weight:700;color:var(--muted);">ค่าเสื่อมราคา (5 ปี)</div>
          <div style="font-size:23px;font-weight:800;color:var(--forest);font-family:var(--font-mono);margin-top:2px;">1.19 ลบ./ปี</div>
          <div style="font-size:14.5px;color:var(--muted);">จากสินทรัพย์ 5.95 ลบ.</div>
        </div>
        <div data-anim="pop" style="--i:6;background:var(--travertine);padding:12px 14px;border-radius:4px;border:1px solid var(--hairline);">
          <div style="font-size:15px;font-weight:700;color:var(--muted);">ดอกเบี้ยเงินกู้</div>
          <div style="font-size:23px;font-weight:800;color:var(--ink);font-family:var(--font-mono);margin-top:2px;">0 บาท/ปี</div>
          <div style="font-size:14.5px;color:var(--muted);">ทุนผู้ลงทุน 100%</div>
        </div>
        <div data-anim="pop" style="--i:7;background:var(--terracotta-soft);padding:12px 14px;border-radius:4px;">
          <div style="font-size:15px;font-weight:700;color:var(--muted);">ภาษีนิติบุคคล SME</div>
          <div style="font-size:23px;font-weight:800;color:var(--terracotta);font-family:var(--font-mono);margin-top:2px;">0 / 15 / 20%</div>
          <div style="font-size:14.5px;color:var(--muted);">ทุนชำระ 5M · &le;30M</div>
        </div>
      </div>
    </div>

    <!-- Right: Zero-Gap OPEX Table + Expanded Formula Demo -->
    <div style="display:flex;flex-direction:column;gap:18px;min-height:0;">
      <div class="exhibit-card" data-anim="right" style="--i:2;flex:1.18;justify-content:space-between;">
        <div class="exhibit-head" style="margin-bottom:6px;"><span class="exhibit-title">{icon("sliders", 22)} รายจ่ายดำเนินงานเงินสด (OPEX ปี 1)</span><span class="exhibit-unit">KHON KAEN RATES</span></div>
        <table class="mag-table" style="flex:1;font-size:19.5px;">
          <thead><tr><th>รายการค่าใช้จ่าย</th><th class="num">บาท/เดือน</th><th class="num">บาท/ปี</th></tr></thead>
          <tbody>
            <tr><th>{icon("users", 20)} บุคลากร 12 ประจำ + พาร์ทไทม์ + SSO</th><td class="num">257,500</td><td class="num">3,090,000</td></tr>
            <tr><th>{icon("building", 20)} ค่าเช่าอาคาร 820 ตร.ม. (บึงแก่นนคร)</th><td class="num">85,000</td><td class="num">1,020,000</td></tr>
            <tr><th>{icon("wallet", 20)} น้ำไฟฐาน, บำรุงรักษา, ตลาด, บัญชี</th><td class="num">59,000</td><td class="num">708,000</td></tr>
            <tr style="background:var(--moss-soft);"><th style="color:var(--forest);">รวมค่าใช้จ่ายคงที่ (Fixed Cash OPEX)</th><td class="num forest-txt">401,500</td><td class="num forest-txt">4,818,000</td></tr>
            <tr style="background:var(--travertine);"><th>{icon("utensils", 20)} ต้นทุนผันแปร (อาหาร+ของใช้)</th><td class="num" colspan="2">5,000 บ./เตียง · DC 2,200 บ.</td></tr>
          </tbody>
        </table>
      </div>

      <div data-anim="rise" style="--i:5;flex:0.82;background:var(--forest);color:var(--travertine);padding:22px 26px;border-radius:5px;border-top:5px solid var(--clay-gold);display:flex;flex-direction:column;justify-content:space-between;">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid rgba(217,167,106,0.35);padding-bottom:10px;">
          <span style="font-family:var(--font-display);font-size:21.5px;font-weight:800;color:var(--clay-gold);">{icon("chart_bar", 22)} ทวนสูตรสาธิตตามโจทย์ (30 เตียง × 25,000 × 12)</span>
          <span style="font-family:var(--font-mono);font-size:15px;font-weight:800;color:#FAF7F2;">80% vs 65%</span>
        </div>
        <div style="font-size:20px;line-height:1.68;display:flex;flex-direction:column;justify-content:space-evenly;flex:1;">
          <div>• กรณี <b class="gold-txt">80%</b>: 30 × 0.80 × 25,000 × 12 = <b class="gold-txt">{fmt_thb(demo['rev_80pct'])} บ./ปี</b></div>
          <div>• ลดเหลือ <b style="color:#F5A38C;">65%</b>: 30 × 0.65 × 25,000 × 12 = <b style="color:#F5A38C;">{fmt_thb(demo['rev_65pct'])} บ./ปี</b> (หาย 1.35 ลบ.)</div>
          <div>• จุดคุ้มทุนโครงการจริง (29,800 บ.): เงินสด <b>{be['ebitda_occ_pct']:.2f}%</b> · กำไรสุทธิ <b class="gold-txt">{be['ebt_occ_pct']:.2f}%</b></div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot-bar"><span>ที่มา: careerjet.co.th, kku.ac.th, carematepro.com, sw19.co.th, rd.go.th, sso.go.th · สูตรตรงกับ Excel</span><span class="pg-mark">12 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 13: 5-YR FINANCIALS (ANIMATED 2D BAR CHART + FULL-HEIGHT PAYBACK)
====================================================================== -->
<section class="slide" data-slide="13" data-title="ผลประกอบการ 5 ปีและตัวเลขวิ่ง">
  <div class="mag-kicker">{icon("trending", 18)} 5-YEAR PROJECTION · BASE VS LOW-OCCUPANCY STRESS TEST</div>
  <h2 class="mag-title">กรณีฐาน (80.6%) คืนทุนใน <span class="kw-mark-gold">{base['payback_years']:.2f} ปี</span> (<span class="kw-mark-terra">ROI {base['roi_pct']:.2f}%</span>) · เข้าพักต่ำ (61%) เงินสดยังบวก</h2>
  <div class="mag-rule"></div>

  <div style="flex:1;display:flex;flex-direction:column;gap:16px;min-height:0;">
    <!-- Top Contrast Banners -->
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;">
      <div data-anim="left" style="--i:0;background:var(--forest);color:#FFFFFF;border-radius:6px;padding:14px 24px;display:flex;justify-content:space-between;align-items:center;border-left:6px solid var(--clay-gold);">
        <div>
          <div style="font-family:var(--font-mono);font-size:15px;color:var(--clay-gold);font-weight:800;">BASE CASE · 68% → 88% (เฉลี่ย 80.6%)</div>
          <div style="font-size:19.5px;margin-top:4px;">กำไรสุทธิเฉลี่ย <b><span class="count-val" data-count="1238321" data-decimals="0">1,238,321</span> บ./ปี</b> · เงินสดปี 5 = <b class="gold-txt">+<span class="count-val" data-count="4386604" data-decimals="0">4,386,604</span></b></div>
        </div>
        <div style="text-align:right;flex-shrink:0;margin-left:14px;">
          <div class="hero-num gold-txt" style="font-size:52px;">ROI <span class="count-val" data-count="{base['roi_pct']:.2f}" data-decimals="2">{base['roi_pct']:.2f}</span>%</div>
          <div style="font-size:17.5px;color:#FAF7F2;font-weight:800;">คืนทุน <span class="count-val" data-count="{base['payback_years']:.2f}" data-decimals="2">{base['payback_years']:.2f}</span> ปี</div>
        </div>
      </div>

      <div data-anim="right" style="--i:2;background:var(--terracotta-soft);border:2px solid var(--terracotta);border-left:6px solid var(--terracotta);border-radius:6px;padding:14px 24px;display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div style="font-family:var(--font-mono);font-size:15px;color:var(--terracotta);font-weight:800;">LOW-OCCUPANCY · 55% → 65% (เฉลี่ย 61.0%)</div>
          <div style="font-size:19.5px;color:var(--ink);margin-top:4px;">EBITDA บวกทุกปี (<b>+325k ถึง +899k</b>) · กำไรเฉลี่ย <b>{fmt_thb(low['avg_net_profit'])} บ.</b></div>
        </div>
        <div style="text-align:right;flex-shrink:0;margin-left:14px;">
          <div class="hero-num terra" style="font-size:52px;">ROI <span class="count-val" data-count="{low['roi_pct']:.2f}" data-decimals="2">{low['roi_pct']:.2f}</span>%</div>
          <div style="font-size:17.5px;color:#9A3F25;font-weight:800;">ขาดอีก <span class="count-val" data-count="4479688" data-decimals="0">4,479,688</span> บ.</div>
        </div>
      </div>
    </div>

    <!-- Bottom Dual 2D Animated Charts (Zero 3D, Zero Whitespace!) -->
    <div style="flex:1 1 auto;display:grid;grid-template-columns:1fr 1fr;gap:22px;min-height:0;">
      <div class="exhibit-card" data-anim="spring3d" style="--i:2;padding:16px 20px;gap:8px;">
        <div class="exhibit-head" style="margin-bottom:2px;">
          <span class="exhibit-title">{icon("chart_bar", 22)} รายได้ Cash OPEX และกำไรสุทธิ (ปี 1–5)</span>
          <span class="exhibit-unit">ล้านบาท (BASE)</span>
        </div>
        <div style="flex:1;min-height:0;display:flex;align-items:center;">
          {svg_5yr_bar}
        </div>
      </div>

      <div class="exhibit-card" data-anim="spring3d" style="--i:3;padding:16px 20px;gap:8px;">
        <div class="exhibit-head" style="margin-bottom:2px;">
          <span class="exhibit-title">{icon("trending", 22)} กระแสเงินสดสุทธิสะสม &amp; ตัวเลขวิ่งรายปี</span>
          <div style="display:flex;align-items:center;gap:6px;">
            <button type="button" class="tab-btn" id="btn-open-whatif" style="padding:6px 12px;font-size:14.5px;background:var(--forest);color:var(--clay-gold);">
              {icon("sliders", 15)} จำลอง Q&amp;A (What-If)
            </button>
            <button type="button" class="tab-btn" id="btn-play-odometer" style="padding:6px 12px;font-size:14.5px;background:var(--terracotta-soft);color:var(--terracotta);">
              {icon("refresh", 15)} วิ่งตัวเลข 0–5
            </button>
          </div>
        </div>
        <div style="flex:1;min-height:0;display:flex;align-items:center;">{svg_payback}</div>
        <div style="background:var(--forest);color:var(--travertine);border-radius:5px;padding:12px 16px;display:grid;grid-template-columns:230px 1fr 1fr;gap:12px;align-items:center;border-top:3.5px solid var(--clay-gold);">
          <div style="display:flex;gap:5px;align-items:center;white-space:nowrap;">
            <button type="button" class="yr-btn tab-btn" data-yr="0">0</button>
            <button type="button" class="yr-btn tab-btn" data-yr="1">1</button>
            <button type="button" class="yr-btn tab-btn" data-yr="2">2</button>
            <button type="button" class="yr-btn tab-btn" data-yr="3">3</button>
            <button type="button" class="yr-btn tab-btn" data-yr="4">4</button>
            <button type="button" class="yr-btn tab-btn active" data-yr="5">5</button>
          </div>
          <div style="border-left:1.5px solid rgba(217,167,106,0.35);padding-left:12px;">
            <div style="font-size:14px;color:var(--clay-gold);font-weight:700;">เงินสดสะสมฐาน (<span id="odo-yr-label">ปี 5</span>)</div>
            <div id="odo-base-cf" style="font-family:var(--font-mono);font-size:23px;font-weight:800;color:#FFFFFF;">+4,386,604 บ.</div>
          </div>
          <div style="border-left:1.5px solid rgba(217,167,106,0.35);padding-left:12px;">
            <div style="font-size:14px;color:#F5A38C;font-weight:700;">เงินสดสะสมเข้าพักต่ำ (61%)</div>
            <div id="odo-low-cf" style="font-family:var(--font-mono);font-size:23px;font-weight:800;color:#F5A38C;">-4,479,688 บ.</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="foot-bar"><span>ใช้หลักคำนวณเดียวกัน 100% ทั้ง 2 กรณี (ผ่านการตรวจ {fin["meta"]["formula_cells_audited"]} เซลล์สูตรใน KhonKaen_Wellness_Financial_Model.xlsx)</span><span class="pg-mark">13 / 15</span></div>
</section>

<!-- =====================================================================
     SLIDE 14: 1-PAGE EXECUTIVE INFOGRAPHIC (ZERO WHITESPACE · LARGE TEXT)
====================================================================== -->
<section class="slide full-bleed" data-slide="14" data-title="อินโฟกราฟิกสรุปโครงการ 1 หน้า">
  <div style="width:100%;height:100%;display:flex;flex-direction:column;">
    <div style="background:var(--forest);color:var(--travertine);padding:34px 68px 26px 68px;border-bottom:5px solid var(--terracotta);">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;">
        <div>
          <div class="mag-kicker" style="color:var(--clay-gold);">{icon("award", 18)} ONE-PAGE EXECUTIVE INFOGRAPHIC</div>
          <h2 style="font-family:var(--font-display);font-size:40px;color:#FFFFFF;margin-top:4px;">สรุป 1 หน้า: <span class="kw-mark-dark">อุ่นใจ เวลเนส เนอร์สซิ่งโฮม ขอนแก่น</span> · ทุน 7.755 ล้านบาท</h2>
        </div>
        <span style="font-family:var(--font-mono);font-size:16px;font-weight:800;color:var(--clay-gold);">AUNJAI KHON KAEN</span>
      </div>

      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:18px;border-top:1.5px solid rgba(217,167,106,0.35);padding-top:16px;">
        <div data-anim="pop" style="--i:0;">
          <div style="font-family:var(--font-mono);font-size:14.5px;color:var(--clay-gold);font-weight:700;">CAPACITY &amp; LOCATION</div>
          <div class="hero-num" style="font-size:66px;color:#FFFFFF;margin-top:2px;"><span class="count-val" data-count="30" data-decimals="0">30</span> เตียง + 6 DC</div>
          <div style="font-size:17px;color:#E5E0D5;">รอบบึงแก่นนคร · 2 ชั้น 820 ตร.ม.</div>
        </div>
        <div data-anim="pop" style="--i:2;">
          <div style="font-family:var(--font-mono);font-size:14.5px;color:var(--clay-gold);font-weight:700;">INITIAL CAPEX</div>
          <div class="hero-num" style="font-size:66px;color:#FFFFFF;margin-top:2px;"><span class="count-val" data-count="7.755" data-decimals="3">7.755</span> ลบ.</div>
          <div style="font-size:17px;color:#E5E0D5;">ทุนผู้ลงทุน 100% · ดอกเบี้ย 0</div>
        </div>
        <div data-anim="pop" style="--i:4;">
          <div style="font-family:var(--font-mono);font-size:14.5px;color:var(--clay-gold);font-weight:700;">BASE CASE ROI</div>
          <div class="hero-num" style="font-size:66px;color:#F5957A;margin-top:2px;"><span class="count-val" data-count="{base['roi_pct']:.2f}" data-decimals="2">{base['roi_pct']:.2f}</span>%</div>
          <div style="font-size:17px;color:#E5E0D5;">กำไรเฉลี่ย 1.24 ลบ./ปี (80.6%)</div>
        </div>
        <div data-anim="pop" style="--i:6;">
          <div style="font-family:var(--font-mono);font-size:14.5px;color:var(--clay-gold);font-weight:700;">PAYBACK &amp; BREAKEVEN</div>
          <div class="hero-num gold-txt" style="font-size:66px;margin-top:2px;"><span class="count-val" data-count="{base['payback_years']:.2f}" data-decimals="2">{base['payback_years']:.2f}</span> ปี</div>
          <div style="font-size:17px;color:#E5E0D5;">จุดคุ้มทุน {be['ebt_occ_pct']:.2f}% (~20 เตียง)</div>
        </div>
      </div>
    </div>

    <!-- Bottom 3 Full-Height Zero-Gap Columns -->
    <div style="flex:1;padding:22px 68px 54px 68px;display:flex;flex-direction:column;gap:14px;min-height:0;">
      <div style="flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:22px;min-height:0;">
        <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:1;justify-content:space-between;gap:12px;">
          <div class="exhibit-head" style="margin-bottom:0;"><span class="exhibit-title">{icon("map_pin", 22)} 1. ตลาดเป้าหมายและทำเล</span></div>
          <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:10px;font-size:19.5px;">
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">ผู้ใช้หลัก</b><span>Active Senior 60+ (395,680 คน)</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">ผู้จ่ายเงิน</b><span>บำนาญ &amp; ลูกหลาน มข. (27k–34k)</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">ทำเลเลือก</b><span>รอบบึงแก่นนคร (<b>4.44</b> vs 3.40)</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;padding:6px 0;"><b class="forest-txt">ส่งต่อ รพ.</b><span>3 รพ.หลักใน <b>10–25 นาที</b></span></div>
          </div>
          <div style="background:var(--moss-soft);padding:12px 16px;border-left:5px solid var(--forest);border-radius:4px;font-size:18px;font-weight:800;color:var(--forest);">
            เดี่ยว 12 (34k) + คู่ 9 (27k) · เช่า 85,000 บ./ด.
          </div>
        </div>

        <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:2;justify-content:space-between;gap:12px;">
          <div class="exhibit-head" style="margin-bottom:0;"><span class="exhibit-title">{icon("heart_pulse", 22)} 2. จุดเด่น Wellness &amp; พื้นที่</span></div>
          <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:10px;font-size:19.5px;">
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">Wellness 4</b><span>กาย-สมอง-อาหาร-สังคม + DC</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">Zero-Tech</b><span>ผู้สูงอายุไม่ต้องกดแอปเลย</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding:6px 0;"><b class="forest-txt">Caregiver</b><span>แท็บเล็ต &le;5 น. → LINE 18:00 น.</span></div>
            <div style="flex:1;display:flex;justify-content:space-between;align-items:center;padding:6px 0;"><b class="forest-txt">พื้นที่ UD</b><span>ทางเดิน 1.80 ม. · เตียง 1.20 ม.</span></div>
          </div>
          <div style="background:var(--clay-soft);padding:12px 16px;border-left:5px solid var(--clay-gold);border-radius:4px;font-size:18px;font-weight:800;color:#855B24;">
            บุคลากร 12 ประจำ + พาร์ทไทม์ (RN 2 + CG 7 · &le;1:5)
          </div>
        </div>

        <div class="exhibit-card lift-card" data-anim="spring3d" style="--i:3;justify-content:space-between;gap:12px;border-top:5px solid var(--terracotta);">
          <div class="exhibit-head" style="margin-bottom:0;border-bottom-color:var(--terracotta);"><span class="exhibit-title" style="color:var(--terracotta);">{icon("chart_bar", 22)} 3. ความคุ้มค่า &amp; ความเสี่ยง</span></div>
          <table class="mag-table" style="flex:1;font-size:19.5px;">
            <thead><tr><th>ตัวชี้วัด 5 ปี</th><th class="num">Base (80.6%)</th><th class="num">Low (61%)</th></tr></thead>
            <tbody>
              <tr><th>รายได้รวม 5 ปี</th><td class="num">46.40 ลบ.</td><td class="num">34.59 ลบ.</td></tr>
              <tr><th>EBITDA 5 ปี</th><td class="num forest-txt">+12.97 ลบ.</td><td class="num">+3.28 ลบ.</td></tr>
              <tr><th>ROI เฉลี่ย/ปี</th><td class="num forest-txt">{base['roi_pct']:.2f}%</td><td class="num terra">{low['roi_pct']:.2f}%</td></tr>
              <tr><th>คืนทุน 5 ปี</th><td class="num forest-txt">{base['payback_years']:.2f} ปี</td><td class="num terra">ขาด 4.48 ลบ.</td></tr>
            </tbody>
          </table>
          <div style="background:var(--terracotta-soft);padding:12px 16px;border-left:5px solid var(--terracotta);border-radius:4px;font-size:18px;font-weight:800;color:var(--terracotta);">
            หากเข้าพัก &lt; 65% เร่งอัดโปร Day-Care &amp; รพ. ทันที
          </div>
        </div>
      </div>

      <div class="foot-bar" style="margin-top:0;"><span>ทุกตัวเลขตรวจสอบได้ตรงกัน 100% กับไฟล์ Excel และเอกสารแผนธุรกิจทั้งชุด</span><span class="pg-mark">14 / 15</span></div>
    </div>
  </div>
</section>

<!-- =====================================================================
     SLIDE 15: TEAM MEMBERS (5 Pixel-Aligned Editorial Portrait Cards)
====================================================================== -->
<section class="slide" data-slide="15" data-title="คณะผู้จัดทำ 5 คนและแหล่งอ้างอิง">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="mag-kicker">{icon("users", 18)} PROJECT TEAM ROSTER · HS 001-004 SMART CITIZEN</div>
      <h2 class="mag-title">คณะผู้จัดทำ (5 คน) · <span class="kw-mark-gold">อุ่นใจ เวลเนส เนอร์สซิ่งโฮม ขอนแก่น</span></h2>
    </div>
    <div style="font-family:var(--font-serif-num);font-size:26px;font-style:italic;color:var(--terracotta);font-weight:700;">Presentation · 15 Dec 2569</div>
  </div>
  <div class="mag-rule"></div>

  <div class="team-grid">
    <article class="member-v-card" data-anim="spring3d" style="--i:0;">
      <div class="member-photo-box">
        <img src="./assets/team/11_kim.jpg" alt="11 คิม นายธนชาติ แสงแสน"/>
        <span class="member-stamp">01 / #11</span>
      </div>
      <div class="member-meta-box">
        <div class="member-nick">คิม</div>
        <div class="member-name">นายธนชาติ แสงแสน</div>
        <div class="member-divider"></div>
        <div class="member-id">693080053-6</div>
        <div class="member-email">thanachat.s@kkumail.com</div>
      </div>
    </article>

    <article class="member-v-card" data-anim="spring3d" style="--i:1;">
      <div class="member-photo-box">
        <img src="./assets/team/20_hi.jpg" alt="20 ฮาย นายรามณรงค์ชัย จันต๊ะภา"/>
        <span class="member-stamp">02 / #20</span>
      </div>
      <div class="member-meta-box">
        <div class="member-nick">ฮาย</div>
        <div class="member-name">นายรามณรงค์ชัย จันต๊ะภา</div>
        <div class="member-divider"></div>
        <div class="member-id">693080062-5</div>
        <div class="member-email">ramnarongchai.c@kkumail.com</div>
      </div>
    </article>

    <article class="member-v-card" data-anim="spring3d" style="--i:2;">
      <div class="member-photo-box">
        <img src="./assets/team/24_boat.jpg" alt="24 โบ้ท นายสิทธิเทพ สุธี"/>
        <span class="member-stamp">03 / #24</span>
      </div>
      <div class="member-meta-box">
        <div class="member-nick">โบ้ท</div>
        <div class="member-name">นายสิทธิเทพ สุธี</div>
        <div class="member-divider"></div>
        <div class="member-id">693080067-5</div>
        <div class="member-email">sitthithap.s@kkumail.com</div>
      </div>
    </article>

    <article class="member-v-card" data-anim="spring3d" style="--i:3;">
      <div class="member-photo-box">
        <img src="./assets/team/32_phum.jpg" alt="32 ภูมิ นายกิติภูมิ ชุ่มใจ"/>
        <span class="member-stamp">04 / #32</span>
      </div>
      <div class="member-meta-box">
        <div class="member-nick">ภูมิ</div>
        <div class="member-name">นายกิติภูมิ ชุ่มใจ</div>
        <div class="member-divider"></div>
        <div class="member-id">693080364-9</div>
        <div class="member-email">kitiphum.c@kkumail.com</div>
      </div>
    </article>

    <article class="member-v-card" data-anim="spring3d" style="--i:4;">
      <div class="member-photo-box">
        <img src="./assets/team/44_fah.jpg" alt="44 ฟ้า นางสาวศุมินท์ตา บำรุง"/>
        <span class="member-stamp">05 / #44</span>
      </div>
      <div class="member-meta-box">
        <div class="member-nick">ฟ้า</div>
        <div class="member-name">นางสาวศุมินท์ตา บำรุง</div>
        <div class="member-divider"></div>
        <div class="member-id">693080376-2</div>
        <div class="member-email">suminta.b@kkumail.com</div>
      </div>
    </article>
  </div>

  <div class="foot-bar" style="margin-top:12px;">
    <span>แหล่งอ้างอิงหลัก: NSO (2567) · กฎกระทรวงฯ 2563 · TCI-ThaiJO / TU / RU · Esri / OSRM · nayoo.co · rd.go.th · CIPD (2025) · Kotter (1996) · OECD (2023)</span>
    <span class="pg-mark">15 / 15</span>
  </div>
</section>

</div>
</div>

<!-- BMC Click-to-Zoom Lightbox Modal with 9-Block Prev/Next Stepper -->
<div id="bmc-modal" role="dialog" aria-label="รายละเอียด Business Model Canvas">
  <div id="bmc-modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--hairline);padding-bottom:14px;gap:12px;">
      <div id="bmc-modal-title" style="font-family:var(--font-display);font-size:29px;font-weight:800;color:var(--forest);"></div>
      <button type="button" id="bmc-modal-close" style="background:var(--terracotta);color:#FFFFFF;border:none;border-radius:5px;padding:8px 18px;font-size:16px;font-weight:800;cursor:pointer;flex-shrink:0;">ปิด (Esc)</button>
    </div>
    <div id="bmc-modal-body"></div>
    <div class="bmc-nav-bar">
      <button type="button" class="bmc-step-btn" id="bmc-prev">{icon("chevron_left", 16)} ช่องก่อนหน้า</button>
      <span id="bmc-step-badge" style="font-family:var(--font-mono);font-size:16px;font-weight:800;color:var(--terracotta);">ช่องที่ 1 / 9 · ใช้ปุ่ม ← / → ไล่ตรวจครบทุกช่อง</span>
      <button type="button" class="bmc-step-btn" id="bmc-next">ช่องถัดไป {icon("chevron_right", 16)}</button>
    </div>
  </div>
</div>

<!-- Slide 13 Q&A What-If Sensitivity Modal (Exact 5-Year Excel + Thai SME Tax Engine) -->
<div id="whatif-modal" role="dialog" aria-label="จำลองคำถาม-ตอบความไวทางการเงิน">
  <div id="whatif-modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid var(--hairline);padding-bottom:12px;gap:12px;">
      <div>
        <div style="font-family:var(--font-mono);font-size:13px;font-weight:800;color:var(--terracotta);letter-spacing:0.06em;">LIVE Q&amp;A SENSITIVITY SIMULATOR · EXACT EXCEL + THAI SME TAX (0/15/20%)</div>
        <div style="font-family:var(--font-display);font-size:27px;font-weight:800;color:var(--forest);margin-top:2px;">จำลองอัตราเข้าพักและค่าบริการ (ช่วงตอบคำถามกรรมการ)</div>
      </div>
      <button type="button" id="whatif-modal-close" style="background:var(--terracotta);color:#FFFFFF;border:none;border-radius:5px;padding:8px 18px;font-size:16px;font-weight:800;cursor:pointer;">ปิด (Esc)</button>
    </div>

    <div style="display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 16px 0;">
      <button type="button" class="wi-preset-btn active" data-wi-preset="base">กรณีฐาน Excel (80.6% · 29,800 บ.)</button>
      <button type="button" class="wi-preset-btn" data-wi-preset="low">กรณีเข้าพักต่ำ (61.0% · 29,800 บ.)</button>
      <button type="button" class="wi-preset-btn" data-wi-preset="q70">ทดสอบเข้าพัก 70% (29,800 บ.)</button>
      <button type="button" class="wi-preset-btn" data-wi-preset="demo">สาธิตโจทย์ (80% · 25,000 บ. · ไม่มี DC)</button>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;background:var(--travertine);border:1.5px solid var(--hairline);border-radius:6px;padding:14px 18px;align-items:stretch;">
      <div class="wi-slider-row">
        <div class="wi-slider-head"><span>อัตราเข้าพักเฉลี่ย</span><span class="terra" id="wi-occ-val" style="font-family:var(--font-mono);">80.6%</span></div>
        <input type="range" class="wi-range" id="wi-occ" min="50" max="95" step="0.2" value="80.6"/>
        <div style="font-size:13px;color:var(--muted);">เทียบเท่า <b id="wi-beds-val">24.2</b> / 30 เตียง</div>
      </div>
      <div class="wi-slider-row">
        <div class="wi-slider-head"><span>ค่าบริการ/เตียง</span><span class="forest-txt" id="wi-fee-val" style="font-family:var(--font-mono);">29,800 บ.</span></div>
        <input type="range" class="wi-range" id="wi-fee" min="22000" max="38000" step="200" value="29800"/>
        <div style="font-size:13px;color:var(--muted);">เดี่ยว 34k / คู่ 27k เฉลี่ย 29,800 บ.</div>
      </div>
      <div class="wi-slider-row">
        <div class="wi-slider-head"><span>Day-Care (12k/ด.)</span><span class="forest-txt" id="wi-dc-val" style="font-family:var(--font-mono);">4.4 / 6 คน</span></div>
        <input type="range" class="wi-range" id="wi-dc" min="0" max="6" step="0.2" value="4.4"/>
        <div style="font-size:13px;color:var(--muted);">ต้นทุนผันแปร 2,200 บ./คน/ด.</div>
      </div>
    </div>

    <div class="wi-kpi-grid">
      <div class="wi-kpi-box accent">
        <div style="font-family:var(--font-mono);font-size:12.5px;color:var(--clay-gold);font-weight:700;">ROI เฉลี่ยต่อปี</div>
        <div id="wi-out-roi" class="hero-num gold-txt" style="font-size:40px;margin-top:4px;white-space:nowrap;">15.97%</div>
        <div style="font-size:13px;color:#E5DFD3;margin-top:2px;">ฐานทุน 7.755 ลบ.</div>
      </div>
      <div class="wi-kpi-box">
        <div style="font-family:var(--font-mono);font-size:12.5px;color:var(--muted);font-weight:700;">ระยะคืนทุน (PAYBACK)</div>
        <div id="wi-out-pb" class="hero-num forest-txt" style="font-size:38px;margin-top:4px;white-space:nowrap;">3.41 ปี</div>
        <div id="wi-out-pb-sub" style="font-size:13px;color:var(--muted);margin-top:2px;">คืนทุนครบใน 5 ปี</div>
      </div>
      <div class="wi-kpi-box">
        <div style="font-family:var(--font-mono);font-size:12.5px;color:var(--muted);font-weight:700;">กำไรสุทธิเฉลี่ย/ปี</div>
        <div id="wi-out-np" class="hero-num forest-txt" style="font-size:34px;margin-top:8px;white-space:nowrap;">1,238,321</div>
        <div id="wi-out-tax" style="font-size:13px;color:var(--muted);margin-top:4px;">ภาษี SME 5 ปี: 827,930 บ.</div>
      </div>
      <div class="wi-kpi-box">
        <div style="font-family:var(--font-mono);font-size:12.5px;color:var(--muted);font-weight:700;">กระแสเงินสดสะสมปี 5</div>
        <div id="wi-out-cf" class="hero-num forest-txt" style="font-size:34px;margin-top:8px;white-space:nowrap;">+4,386,604</div>
        <div id="wi-out-ebitda" style="font-size:13px;color:var(--muted);margin-top:4px;">EBITDA ปี 1: +1.61M</div>
      </div>
    </div>

    <div style="margin-top:12px;font-size:13.5px;color:var(--muted);display:flex;justify-content:space-between;align-items:center;gap:24px;border-top:1px solid var(--hairline);padding-top:10px;">
      <span style="min-width:0;line-height:1.4;">สมมติฐานคงเดิม 100%: CAPEX 7.755 ลบ. · ค่าเสื่อม 1.19 ลบ./ปี · ดอกเบี้ย 0 · เงินเฟ้อต้นทุน +2.5%/ปี · ค่าเช่า +5% ปี 4–5 · ภาษี SME 0/15/20%</span>
      <span style="font-weight:800;color:var(--forest);white-space:nowrap;flex-shrink:0;background:var(--travertine);padding:4px 10px;border-radius:999px;border:1px solid var(--hairline);">ไม่แก้ตัวเลขหลักบนสไลด์</span>
    </div>
  </div>
</div>

<!-- Slide 11 Mobile 3D QR Code Modal (Boutique Architectural Exhibit Pass · 100% Offline ISO 18004) -->
<div id="qr-modal" role="dialog" aria-label="สแกน QR Code เข้าชมอาคาร 3 มิติบนมือถือ">
  <div id="qr-modal-card">
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid var(--hairline);padding-bottom:14px;gap:12px;">
      <div style="min-width:0;">
        <div style="font-family:var(--font-mono);font-size:12px;font-weight:800;color:var(--terracotta);letter-spacing:0.08em;">{icon("smartphone", 14)} AUNJAI SPATIAL PASS · 16 FOCUS ZONES · 34 NPCS · OFFLINE QR ENGINE</div>
        <div style="font-family:var(--font-display);font-size:26px;font-weight:800;color:var(--forest);margin-top:2px;line-height:1.2;">สแกน QR Code เข้าชมอาคาร 3 มิติบนมือถือและแท็บเล็ต</div>
      </div>
      <button type="button" id="qr-modal-close" style="background:var(--terracotta);color:#FFFFFF;border:none;border-radius:6px;padding:8px 16px;font-size:15px;font-weight:800;cursor:pointer;flex-shrink:0;">ปิด (Esc)</button>
    </div>

    <div class="qr-pass-grid">
      <!-- Left: Framed Architectural Exhibit QR Pass -->
      <div class="qr-pass-left">
        <div class="qr-viewfinder">
          <div id="qr-svg-box" class="qr-svg-frame" aria-label="QR Code สำหรับมือถือ"></div>
        </div>
        <div id="qr-meta-pill">GitHub Pages · ภาพรวมอาคาร</div>
        <div style="font-size:12.5px;color:var(--muted);text-align:center;line-height:1.4;">
          รองรับกล้อง iPhone / Android ทุกเครื่อง · ใช้ได้ทั้ง 4G/5G และ Wi-Fi
        </div>
      </div>

      <!-- Right: Clean 3-Step Controls (Zero Wrapping, Wide URL Input) -->
      <div style="display:flex;flex-direction:column;gap:14px;min-width:0;">
        <div>
          <div style="font-size:13.5px;font-weight:800;color:var(--forest);margin-bottom:6px;">1. เลือกแหล่งลิงก์สำหรับสแกน</div>
          <div class="qr-mode-row">
            <button type="button" class="qr-mode-btn active" id="qr-tab-public" data-qr-mode="public">GitHub Pages · 4G/5G</button>
            <button type="button" class="qr-mode-btn" id="qr-tab-lan" data-qr-mode="lan">LAN ห้องเรียน · Wi-Fi</button>
          </div>
        </div>

        <div>
          <div style="font-size:13.5px;font-weight:800;color:var(--forest);margin-bottom:6px;">2. มุมมองเริ่มต้นเมื่อสแกนเปิด (Deep-Link)</div>
          <div class="qr-chip-grid">
            <button type="button" class="qr-chip-btn active" data-qr-query="">ภาพรวมอาคาร (กลางวัน)</button>
            <button type="button" class="qr-chip-btn" data-qr-query="mood=night">เปิดไฟกลางคืน</button>
            <button type="button" class="qr-chip-btn" data-qr-query="view=f1&amp;mood=night">ผ่าดูชั้น 1 + ไฟกลางคืน</button>
            <button type="button" class="qr-chip-btn" data-qr-query="zone=lift_focus">ลิฟต์กระจก 2 ชั้น</button>
          </div>
        </div>

        <div>
          <div style="font-size:13.5px;font-weight:800;color:var(--forest);margin-bottom:6px;">3. ลิงก์ปลายทาง (บันทึกอัตโนมัติในเบราว์เซอร์)</div>
          <div style="display:flex;gap:8px;align-items:center;">
            <input type="text" id="qr-url-input" spellcheck="false" autocomplete="off" aria-label="URL ปลายทางสำหรับ QR Code"/>
            <button type="button" id="qr-btn-apply" style="background:var(--forest);color:var(--clay-gold);border:none;border-radius:7px;padding:10px 14px;font-family:var(--font-body);font-size:13.5px;font-weight:800;cursor:pointer;white-space:nowrap;">อัปเดต QR</button>
          </div>
          <div style="display:flex;gap:8px;margin-top:9px;align-items:center;flex-wrap:wrap;">
            <button type="button" id="qr-btn-copy" style="display:inline-flex;align-items:center;gap:6px;background:#FFFFFF;color:var(--forest);border:1.5px solid var(--forest);border-radius:7px;padding:7px 14px;font-family:var(--font-body);font-size:13.5px;font-weight:800;cursor:pointer;">{icon("copy", 14)} คัดลอกลิงก์</button>
            <a id="qr-open-link" href="./aunjai_mobile_3d.html" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;gap:6px;background:var(--terracotta);color:#FFFFFF;text-decoration:none;border-radius:7px;padding:7px 14px;font-size:13.5px;font-weight:800;">เปิดหน้ามือถือ 3D →</a>
            <span id="qr-status-msg" style="font-size:13px;font-weight:700;color:var(--moss);"></span>
          </div>
        </div>

        <div style="background:var(--travertine);border:1px solid var(--hairline);border-left:4px solid var(--clay-gold);border-radius:7px;padding:10px 14px;font-size:13.5px;line-height:1.48;color:var(--ink);">
          <b style="color:var(--forest);">คู่มือสำรวจบนมือถือ / แท็บเล็ต:</b> สแกน QR → <b>1 นิ้วหมุน 360°</b> · <b>2 นิ้วซูม/แพน</b> · แตะ <b>Focus Zones (16 จุด)</b> เพื่อชมห้องพัก โรงจอดรถ UD เชฟครัว คลาส Wellness และฝูงสัตว์บำบัด
        </div>
      </div>
    </div>
  </div>
</div>

<!-- Non-blocking Auto-Hide Presenter Dock & Animated Slide Drawer -->
<div id="slide-drawer" role="dialog" aria-label="เลือกสไลด์">
  <div id="slide-drawer-grid"></div>
  <div class="drawer-shortcuts">
    <span><kbd>←</kbd> <kbd>→</kbd> เปลี่ยนสไลด์</span>
    <span><kbd>R</kbd> เล่นอนิเมชันหน้านี้ซ้ำ</span>
    <span><kbd>G</kbd> เปิด/ปิดสารบัญ</span>
    <span><kbd>F</kbd> เต็มจอ</span>
    <span><kbd>M</kbd> ปักหมุดแถบควบคุม</span>
    <span><kbd>Esc</kbd> ปิดหน้าต่าง</span>
  </div>
</div>
<nav id="presenter-hud" aria-label="ควบคุมสไลด์">
  <button type="button" class="hud-btn" id="btn-prev">{icon("chevron_left", 16)} ก่อนหน้า</button>
  <div class="hud-div"></div>
  <button type="button" class="hud-btn" id="btn-drawer" title="เปิดสารบัญสไลด์ (G)">
    <span id="hud-counter" style="font-family:var(--font-mono);font-weight:800;color:var(--clay-gold);">01 / 15</span>
    <span id="hud-slide-title">หน้าปกและวิสัยทัศน์โครงการ</span>
  </button>
  <div class="hud-div"></div>
  <button type="button" class="hud-btn" id="btn-next">ถัดไป {icon("chevron_right", 16)}</button>
  <div class="hud-div"></div>
  <button type="button" class="hud-btn" id="btn-replay" title="เล่นอนิเมชันหน้านี้ซ้ำ (R)">{icon("refresh", 15)} เล่นซ้ำ</button>
  <button type="button" class="hud-btn" id="btn-fullscreen" title="เต็มหน้าจอ (F)">{icon("maximize", 15)}</button>
</nav>

<script id="glb-base64" type="text/plain">{glb_b64}</script>
<script>{qr_encoder_js}</script>

<script>
const slides = Array.from(document.querySelectorAll('.slide'));
const drawer = document.getElementById('slide-drawer');
const drawerGrid = document.getElementById('slide-drawer-grid');
const hudEl = document.getElementById('presenter-hud');
const progressFill = document.getElementById('deck-progress-fill');
const hudSlideTitle = document.getElementById('hud-slide-title');
let currentIdx = 0;
let kkMap = null;

const stageRoot = document.getElementById('stage-root');
function getStageScale() {{
  const rect = stageRoot ? stageRoot.getBoundingClientRect() : {{ width: window.innerWidth, height: window.innerHeight }};
  const vw = Math.min(rect.width || window.innerWidth, window.innerWidth, document.documentElement.clientWidth || window.innerWidth);
  const vh = Math.min(rect.height || window.innerHeight, window.innerHeight, document.documentElement.clientHeight || window.innerHeight);
  return Math.min(vw / 1920, vh / 1080);
}}
function fitStage() {{
  const el = document.getElementById('deck-scale');
  if (!el) return;
  const rect = stageRoot ? stageRoot.getBoundingClientRect() : {{ width: window.innerWidth, height: window.innerHeight }};
  const scale = getStageScale();
  el.style.transform = `translate(-50%, -50%) scale(${{scale}})`;
  el.dataset.scale = `${{scale.toFixed(4)}}@${{Math.round(rect.width)}}x${{Math.round(rect.height)}}`;
  if (typeof kkMap !== 'undefined' && kkMap && slides[currentIdx]?.dataset.slide === '07') kkMap.invalidateSize(true);
}}
window.addEventListener('resize', fitStage);
window.addEventListener('load', fitStage);
window.addEventListener('orientationchange', () => {{ fitStage(); setTimeout(fitStage, 80); setTimeout(fitStage, 260); }});
if (window.visualViewport) window.visualViewport.addEventListener('resize', fitStage);
if (typeof ResizeObserver !== 'undefined' && stageRoot) new ResizeObserver(fitStage).observe(stageRoot);
fitStage();
requestAnimationFrame(fitStage);
setTimeout(fitStage, 120);
setTimeout(fitStage, 500);

/* Non-blocking auto-hide HUD reveal via bottom-edge mousemove */
let hudHideTimer = null;
let hudPointerInside = false;
hudEl.addEventListener('mouseenter', () => {{
  hudPointerInside = true;
  if (hudHideTimer) clearTimeout(hudHideTimer);
  hudEl.classList.add('revealed');
}});
hudEl.addEventListener('mouseleave', () => {{
  hudPointerInside = false;
  if (!drawer.classList.contains('open')) {{
    hudHideTimer = setTimeout(() => hudEl.classList.remove('revealed'), 320);
  }}
}});
window.addEventListener('mousemove', (e) => {{
  if (window.matchMedia('(hover: none), (pointer: coarse)').matches) return;
  const nearBottom = (window.innerHeight - e.clientY) <= 34;
  if (nearBottom) {{
    if (hudHideTimer) clearTimeout(hudHideTimer);
    hudEl.classList.add('revealed');
  }} else if (!hudPointerInside && !drawer.classList.contains('open')) {{
    if (hudEl.classList.contains('revealed')) {{
      if (hudHideTimer) clearTimeout(hudHideTimer);
      hudHideTimer = setTimeout(() => {{
        if (!hudPointerInside && !drawer.classList.contains('open')) hudEl.classList.remove('revealed');
      }}, 360);
    }}
  }}
}});

/* Always-On Full Motion by Default (Opt-in ?reduced=1 only — never blocked by Windows Animation Effects=Off!) */
const prefersReducedMotion = () => /(?:^|[?&])reduced=1(?:&|$)/i.test(window.location.search || '');
if (prefersReducedMotion()) document.documentElement.dataset.motion = 'reduced';

/* Opus 5.5 Two-Stage Organic Shrinking Wave (+285ms Post-Open so every card lands clearly in view!) */
(function initOrganicStaggerDelays() {{
  document.querySelectorAll('[data-anim], .focal-pop, .gauge-fill-anim').forEach((el) => {{
    const raw = getComputedStyle(el).getPropertyValue('--i').trim() || el.style.getPropertyValue('--i').trim() || '0';
    const idx = Math.max(0, parseFloat(raw) || 0);
    // Two-stage shrinking curve: 285ms -> 416ms -> 510ms -> 576ms -> 624ms -> 657ms -> 681ms (capped ~730ms)
    const ms = Math.round(285 + 455 * (1 - Math.exp(-0.34 * idx)));
    el.style.setProperty('--d', `${{ms}}ms`);
  }});
  document.querySelectorAll('#zone-grid-16 .zone-focus-btn').forEach((btn, idx) => {{
    const ms = Math.round(330 + 350 * (1 - Math.exp(-0.22 * idx)));
    btn.style.setProperty('--zd11', `${{ms}}ms`);
  }});
}})();

const cinemaVfEl = document.getElementById('cinema-vf');
const wipeFlashEl = document.getElementById('slide-wipe-flash');
function triggerCinemaTransitionFX(goingBack) {{
  if (prefersReducedMotion()) return;
  if (cinemaVfEl) {{
    cinemaVfEl.classList.remove('vf-pulse');
    void cinemaVfEl.offsetWidth;
    cinemaVfEl.classList.add('vf-pulse');
  }}
  if (wipeFlashEl) {{
    wipeFlashEl.classList.remove('wipe-next', 'wipe-prev');
    void wipeFlashEl.offsetWidth;
    wipeFlashEl.classList.add(goingBack ? 'wipe-prev' : 'wipe-next');
  }}
}}

function animateCountElement(el, fromZero = false) {{
  const target = parseFloat(el.dataset.count);
  const decimals = parseInt(el.dataset.decimals || '0', 10);
  const fmtVal = (v) => decimals === 0 ? Math.round(v).toLocaleString('en-US') : v.toLocaleString('en-US', {{ minimumFractionDigits: decimals, maximumFractionDigits: decimals }});
  if (el._rafId) cancelAnimationFrame(el._rafId);
  if (prefersReducedMotion()) {{
    el.textContent = fmtVal(target);
    el._rafId = 0;
    return;
  }}
  const startVal = fromZero ? 0 : target * 0.42;
  const dur = fromZero ? 860 : 760;
  const start = performance.now();
  function step(now) {{
    const t = Math.min((now - start) / dur, 1);
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = fmtVal(startVal + (target - startVal) * eased);
    if (t < 1) el._rafId = requestAnimationFrame(step);
    else {{ el.textContent = fmtVal(target); el._rafId = 0; }}
  }}
  el._rafId = requestAnimationFrame(step);
}}

let slideCounterTimer = null;
function runSlideCounters(slideEl, fromZero = false, delayMs = 0) {{
  if (slideCounterTimer) {{ clearTimeout(slideCounterTimer); slideCounterTimer = null; }}
  if (delayMs > 0 && !prefersReducedMotion()) {{
    slideCounterTimer = setTimeout(() => {{
      slideEl.querySelectorAll('.count-val').forEach(el => animateCountElement(el, fromZero));
      slideCounterTimer = null;
    }}, delayMs);
  }} else {{
    slideEl.querySelectorAll('.count-val').forEach(el => animateCountElement(el, fromZero));
  }}
}}

function replaySlideMotion(slideEl) {{
  if (!slideEl) return;
  triggerCinemaTransitionFX(false);
  slideEl.classList.remove('active');
  void slideEl.offsetWidth;
  slideEl.classList.add('active');
  runSlideCounters(slideEl, true, 220);
  if (slideEl.dataset.slide === '11' && window.__play3DEstablishingSweep) window.__play3DEstablishingSweep(true);
  if (slideEl.dataset.slide === '13' && window.__playOdometer) window.__playOdometer();
}}

let slideExitCleanupTimer = null;
function goToSlide(idx, skipPersist = false) {{
  const nextIdx = (idx + slides.length) % slides.length;
  const prevSlide = slides[currentIdx];
  const nextSlide = slides[nextIdx];
  if (prevSlide === nextSlide && nextSlide.classList.contains('active')) return;
  const goingBack = (nextIdx < currentIdx && !(currentIdx === slides.length - 1 && nextIdx === 0))
                 || (currentIdx === 0 && nextIdx === slides.length - 1);

  if (slideExitCleanupTimer) {{
    clearTimeout(slideExitCleanupTimer);
    slideExitCleanupTimer = null;
  }}

  // Interrupt cleanly: clear stale exit/direction classes from all other slides immediately
  slides.forEach((s) => {{
    if (s !== prevSlide && s !== nextSlide) {{
      s.classList.remove('active', 'slide-exit-next', 'slide-exit-prev', 'dir-prev', 'dir-next');
    }}
  }});

  if (prevSlide && prevSlide !== nextSlide) {{
    prevSlide.classList.remove('active', 'dir-prev', 'dir-next', 'slide-exit-next', 'slide-exit-prev');
    prevSlide.classList.add(goingBack ? 'slide-exit-prev' : 'slide-exit-next');
  }}

  nextSlide.classList.remove('slide-exit-next', 'slide-exit-prev', 'dir-prev', 'dir-next');
  nextSlide.classList.add(goingBack ? 'dir-prev' : 'dir-next');
  void nextSlide.offsetWidth;
  nextSlide.classList.remove('dir-prev', 'dir-next');
  nextSlide.classList.add('active');
  triggerCinemaTransitionFX(goingBack);

  slideExitCleanupTimer = setTimeout(() => {{
    slides.forEach((s) => {{
      if (s !== slides[currentIdx]) s.classList.remove('slide-exit-next', 'slide-exit-prev', 'dir-prev', 'dir-next');
    }});
    slideExitCleanupTimer = null;
  }}, 460);

  currentIdx = nextIdx;
  const numStr = String(currentIdx + 1).padStart(2, '0');
  document.getElementById('hud-counter').textContent = `${{numStr}} / ${{slides.length}}`;
  if (hudSlideTitle) hudSlideTitle.textContent = nextSlide.dataset.title || '';
  if (progressFill) progressFill.style.width = `${{((currentIdx + 1) / slides.length) * 100}}%`;
  document.querySelectorAll('.drawer-item').forEach((d, i) => d.classList.toggle('current', i === currentIdx));

  if (!skipPersist) {{
    try {{ localStorage.setItem('aunjai_last_slide', String(currentIdx)); }} catch (err) {{}}
  }}

  runSlideCounters(nextSlide, true, 240);
  if (nextSlide.dataset.slide === '07' && window.__ensureLeafletMap) window.__ensureLeafletMap();
  const isSlide11 = nextSlide.dataset.slide === '11';
  if (isSlide11 && window.__ensureSculta3D) window.__ensureSculta3D();
  if (window.__setSculta3DActive) window.__setSculta3DActive(isSlide11);
  if (isSlide11 && window.__play3DEstablishingSweep) window.__play3DEstablishingSweep(false);
  if (nextSlide.dataset.slide === '13' && window.__playOdometer) window.__playOdometer();
}}

slides.forEach((s, i) => {{
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'drawer-item' + (i === 0 ? ' current' : '');
  btn.textContent = `${{String(i+1).padStart(2,'0')}}. ${{s.dataset.title || ''}}`;
  btn.addEventListener('click', () => {{ goToSlide(i); drawer.classList.remove('open'); }});
  drawerGrid.appendChild(btn);
}});

document.getElementById('btn-prev').addEventListener('click', () => goToSlide(currentIdx - 1));
document.getElementById('btn-next').addEventListener('click', () => goToSlide(currentIdx + 1));
document.getElementById('btn-drawer').addEventListener('click', () => drawer.classList.toggle('open'));
document.getElementById('btn-replay').addEventListener('click', () => replaySlideMotion(slides[currentIdx]));
document.getElementById('btn-fullscreen').addEventListener('click', () => {{
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
  else document.exitFullscreen?.();
}});
const jump3dBtn = document.getElementById('btn-jump-3d');
if (jump3dBtn) jump3dBtn.addEventListener('click', () => goToSlide(10));

/* Slide 06 BMC Block Lightbox + 9-Block Prev/Next Stepper */
const bmcModal = document.getElementById('bmc-modal');
const bmcModalCard = document.getElementById('bmc-modal-card');
const bmcModalTitle = document.getElementById('bmc-modal-title');
const bmcModalBody = document.getElementById('bmc-modal-body');
const bmcStepBadge = document.getElementById('bmc-step-badge');
const bmcCellsOrdered = Array.from(document.querySelectorAll('.bmc-cell'))
  .sort((a, b) => parseInt(a.getAttribute('data-bmc-order') || '99', 10) - parseInt(b.getAttribute('data-bmc-order') || '99', 10));
let bmcCurIdx = 0;

function openBmcModalByIndex(idx) {{
  bmcCurIdx = (idx + bmcCellsOrdered.length) % bmcCellsOrdered.length;
  const cell = bmcCellsOrdered[bmcCurIdx];
  if (!cell) return;
  bmcModalTitle.textContent = cell.dataset.bmcTitle || 'รายละเอียด BMC';
  const bodies = Array.from(cell.querySelectorAll('.bmc-body'));
  const heads = Array.from(cell.querySelectorAll('.bmc-head span'));
  if (bodies.length > 1) {{
    bmcModalBody.innerHTML = bodies.map((b, i) => `<div style="margin-bottom:16px;"><div style="font-weight:800;font-size:23px;color:var(--terracotta);margin-bottom:6px;">${{heads[i]?.textContent || ''}}</div>${{b.innerHTML}}</div>`).join('');
  }} else {{
    bmcModalBody.innerHTML = bodies[0]?.innerHTML || '';
  }}
  const isDark = cell.classList.contains('dark-accent');
  bmcModalCard.classList.toggle('dark-mode', isDark);
  bmcModalTitle.style.color = isDark ? 'var(--clay-gold)' : 'var(--forest)';
  if (bmcStepBadge) bmcStepBadge.textContent = `ช่องที่ ${{bmcCurIdx + 1}} / ${{bmcCellsOrdered.length}} · ใช้ปุ่ม ← / → ไล่ตรวจครบทุกช่อง`;
  bmcModal.classList.add('open');
}}
bmcCellsOrdered.forEach((cell, idx) => cell.addEventListener('click', () => openBmcModalByIndex(idx)));
document.getElementById('bmc-prev').addEventListener('click', () => openBmcModalByIndex(bmcCurIdx - 1));
document.getElementById('bmc-next').addEventListener('click', () => openBmcModalByIndex(bmcCurIdx + 1));
document.getElementById('bmc-modal-close').addEventListener('click', () => bmcModal.classList.remove('open'));
bmcModal.addEventListener('click', (e) => {{ if (e.target === bmcModal) bmcModal.classList.remove('open'); }});

/* Slide 09 Interactive Explorer Trail Pins (01-05) */
const TRAIL_DETAILS = {{
  '1': ['ขั้นที่ 01 · สอบถาม LINE OA / รพ.:', 'ทีมต้อนรับตอบกลับภายใน ≤15 นาที พร้อมส่งโบรชัวร์ราคาโปร่งใสและนัดชมอาคารจริงริมบึงแก่นนคร', 'KPI: ตอบ ≤ 15 น.'],
  '2': ['ขั้นที่ 02 · เยี่ยมชม & ทดลอง 1 วัน:', 'ประเมินความสามารถ ADL ทดลองคลาส Wellness และชิมอาหาร Day-Care ก่อนตัดสินใจพักประจำ', 'KPI: Trial-to-Stay'],
  '3': ['ขั้นที่ 03 · ปฐมนิเทศ 7 วันแรก:', 'เชื่อม LINE OA ครอบครัวตั้งแต่วันแรก ผู้สูงอายุไม่ต้องใช้แอป (Zero-Tech 100%) ลดความกังวลสัปดาห์แรก', 'KPI: Zero-Tech 100%'],
  '4': ['ขั้นที่ 04 · คลาส Wellness & ดูแล 24 ชม.:', 'Caregiver ใช้แท็บเล็ตเมนูภาพบันทึก ≤5 นาที/เวร (ลดจาก 15 น.) + เซนเซอร์ไร้สัมผัสเฝ้าระวังหกล้ม', 'KPI: หกล้ม = 0 · ≤5 น.'],
  '5': ['ขั้นที่ 05 · รายงานครอบครัว 18:00 น.:', 'ส่งภาพกิจกรรม สัญญาณชีพ และบันทึกโภชนาการเข้า LINE OA อัตโนมัติทุกเย็น สร้างความพึงพอใจ ≥90%', 'KPI: ญาติพอใจ ≥ 90%']
}};
const trailBadgeEl = document.getElementById('trail-detail-badge');
const trailTextEl = document.getElementById('trail-detail-text');
const trailKpiEl = document.getElementById('trail-detail-kpi');
function selectTrailStep(step) {{
  const d = TRAIL_DETAILS[step];
  if (!d) return;
  document.querySelectorAll('.trail-pin-g').forEach(p => p.classList.toggle('active-pin', p.getAttribute('data-trail-step') === step));
  if (trailBadgeEl) trailBadgeEl.textContent = d[0];
  if (trailTextEl) trailTextEl.textContent = d[1];
  if (trailKpiEl) trailKpiEl.textContent = d[2];
}}
document.querySelectorAll('.trail-pin-g').forEach(pin => {{
  const st = pin.getAttribute('data-trail-step');
  pin.addEventListener('mouseenter', () => selectTrailStep(st));
  pin.addEventListener('click', () => selectTrailStep(st));
}});

/* Slide 13 Q&A What-If Sensitivity Modal (Exact 5-Yr Excel + Thai SME Tax) */
const whatifModal = document.getElementById('whatif-modal');
const wiOcc = document.getElementById('wi-occ');
const wiFee = document.getElementById('wi-fee');
const wiDc = document.getElementById('wi-dc');
let wiActivePreset = 'base';
const BASE_OCC_RAMP = [0.68, 0.78, 0.83, 0.86, 0.88];
const BASE_DC_RAMP  = [0.50, 0.67, 0.83, 0.83, 0.83];
const LOW_OCC_RAMP  = [0.55, 0.58, 0.62, 0.65, 0.65];
const LOW_DC_RAMP   = [0.33, 0.33, 0.50, 0.50, 0.50];

function thaiSmeTax(ebt) {{
  if (ebt <= 300000) return 0;
  if (ebt <= 3000000) return (ebt - 300000) * 0.15;
  return (2700000 * 0.15) + (ebt - 3000000) * 0.20;
}}

function computeWhatIf() {{
  const avgOccPct = parseFloat(wiOcc.value);
  const fee = parseFloat(wiFee.value);
  const avgDc = parseFloat(wiDc.value);
  document.getElementById('wi-occ-val').textContent = `${{avgOccPct.toFixed(1)}}%`;
  document.getElementById('wi-beds-val').textContent = (30 * avgOccPct / 100).toFixed(1);
  document.getElementById('wi-fee-val').textContent = `${{Math.round(fee).toLocaleString('en-US')}} บ.`;
  document.getElementById('wi-dc-val').textContent = `${{avgDc.toFixed(1)}} / 6 คน`;

  let occArr, dcArr;
  if (wiActivePreset === 'base') {{
    occArr = BASE_OCC_RAMP.slice();
    dcArr = BASE_DC_RAMP.slice();
  }} else if (wiActivePreset === 'low') {{
    occArr = LOW_OCC_RAMP.slice();
    dcArr = LOW_DC_RAMP.slice();
  }} else if (wiActivePreset === 'demo') {{
    occArr = [0.80, 0.80, 0.80, 0.80, 0.80];
    dcArr = [0, 0, 0, 0, 0];
  }} else {{
    const scaleOcc = (avgOccPct / 100) / 0.806;
    const scaleDc = (avgDc / 6) / 0.732;
    occArr = BASE_OCC_RAMP.map(v => Math.min(1.0, Math.max(0.0, v * scaleOcc)));
    dcArr = BASE_DC_RAMP.map(v => Math.min(1.0, Math.max(0.0, v * scaleDc)));
  }}

  const CAPEX = 7755000;
  const DEPR = 1190000;
  let cumCF = -CAPEX;
  let totalNP = 0, totalTax = 0, paybackYrs = null, y1Ebitda = 0;

  for (let i = 0; i < 5; i++) {{
    const inf = Math.pow(1.025, i);
    const careRev = 30 * occArr[i] * fee * 12;
    const dcRev = 6 * dcArr[i] * 12000 * 12;
    const totalRev = careRev + dcRev;
    const staff = 3090000 * inf;
    const rent = i < 3 ? 1020000 : 1071000;
    const otherFix = 708000 * inf;
    const varCost = ((30 * occArr[i] * 5000) + (6 * dcArr[i] * 2200)) * 12 * inf;
    const opCash = totalRev - (staff + rent + otherFix + varCost);
    if (i === 0) y1Ebitda = opCash;
    const ebt = opCash - DEPR;
    const tax = thaiSmeTax(ebt);
    const np = ebt - tax;
    const ncf = np + DEPR;
    const prevCum = cumCF;
    cumCF += ncf;
    if (paybackYrs === null && prevCum < 0 && cumCF >= 0 && ncf > 0) {{
      paybackYrs = i + (-prevCum / ncf);
    }}
    totalNP += np;
    totalTax += tax;
  }}

  const avgNP = totalNP / 5;
  const roiPct = (avgNP / CAPEX) * 100;
  const roiEl = document.getElementById('wi-out-roi');
  roiEl.textContent = `${{roiPct.toFixed(2)}}%`;
  roiEl.style.color = roiPct >= 0 ? 'var(--clay-gold)' : '#F5957A';

  const pbEl = document.getElementById('wi-out-pb');
  const pbSub = document.getElementById('wi-out-pb-sub');
  if (paybackYrs !== null) {{
    pbEl.textContent = `${{paybackYrs.toFixed(2)}} ปี`;
    pbEl.style.color = 'var(--forest)';
    pbSub.textContent = 'คืนทุนครบภายใน 5 ปี';
  }} else {{
    pbEl.textContent = '> 5 ปี';
    pbEl.style.color = 'var(--terracotta)';
    pbSub.textContent = `ยังขาด ${{Math.round(Math.abs(cumCF)).toLocaleString('en-US')}} บ.`;
  }}

  const npEl = document.getElementById('wi-out-np');
  npEl.textContent = `${{avgNP >= 0 ? '' : '-'}}${{Math.round(Math.abs(avgNP)).toLocaleString('en-US')}}`;
  npEl.style.color = avgNP >= 0 ? 'var(--forest)' : 'var(--terracotta)';
  document.getElementById('wi-out-tax').textContent = `ภาษี SME 5 ปี: ${{Math.round(totalTax).toLocaleString('en-US')}} บ.`;

  const cfEl = document.getElementById('wi-out-cf');
  cfEl.textContent = `${{cumCF >= 0 ? '+' : '-'}}${{Math.round(Math.abs(cumCF)).toLocaleString('en-US')}}`;
  cfEl.style.color = cumCF >= 0 ? 'var(--forest)' : 'var(--terracotta)';
  document.getElementById('wi-out-ebitda').textContent = `EBITDA ปี 1: ${{y1Ebitda >= 0 ? '+' : ''}}${{(y1Ebitda / 1e6).toFixed(2)}}M`;
}}

document.querySelectorAll('[data-wi-preset]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const p = btn.getAttribute('data-wi-preset');
    wiActivePreset = p;
    document.querySelectorAll('[data-wi-preset]').forEach(b => b.classList.toggle('active', b === btn));
    if (p === 'base') {{ wiOcc.value = '80.6'; wiFee.value = '29800'; wiDc.value = '4.4'; }}
    else if (p === 'low') {{ wiOcc.value = '61.0'; wiFee.value = '29800'; wiDc.value = '2.6'; }}
    else if (p === 'q70') {{ wiActivePreset = 'custom'; wiOcc.value = '70.0'; wiFee.value = '29800'; wiDc.value = '3.6'; }}
    else if (p === 'demo') {{ wiOcc.value = '80.0'; wiFee.value = '25000'; wiDc.value = '0'; }}
    computeWhatIf();
  }});
}});
[wiOcc, wiFee, wiDc].forEach(inp => inp.addEventListener('input', () => {{
  wiActivePreset = 'custom';
  document.querySelectorAll('[data-wi-preset]').forEach(b => b.classList.remove('active'));
  computeWhatIf();
}}));
const btnOpenWhatIf = document.getElementById('btn-open-whatif');
if (btnOpenWhatIf) btnOpenWhatIf.addEventListener('click', () => {{ computeWhatIf(); whatifModal.classList.add('open'); }});
document.getElementById('whatif-modal-close').addEventListener('click', () => whatifModal.classList.remove('open'));
whatifModal.addEventListener('click', (e) => {{ if (e.target === whatifModal) whatifModal.classList.remove('open'); }});

/* Slide 11 Mobile 3D QR Modal (Offline ISO 18004 SVG Generator + Dual Mode GitHub Pages / LAN) */
const qrModal = document.getElementById('qr-modal');
const qrSvgBox = document.getElementById('qr-svg-box');
const qrUrlInput = document.getElementById('qr-url-input');
const qrMetaPill = document.getElementById('qr-meta-pill');
const qrOpenLink = document.getElementById('qr-open-link');
const qrStatusMsg = document.getElementById('qr-status-msg');
const QR_DEFAULT_LAN = 'http://10.63.55.219:8765/aunjai_mobile_3d.html';
const QR_FALLBACK_PUBLIC = 'https://nonhine.github.io/aunjai-wellness-3d/aunjai_mobile_3d.html';
const isHostedPublic = /^https?:$/i.test(window.location.protocol) && !/^(localhost|127\\.0\\.0\\.1|0\\.0\\.0\\.0)$/i.test(window.location.hostname);

function getSavedPublicBase() {{
  if (isHostedPublic) {{
    try {{ return new URL('aunjai_mobile_3d.html', window.location.href).href; }} catch (e) {{}}
  }}
  try {{
    const s = localStorage.getItem('aunjai_qr_public_url');
    if (s && s.trim()) return s.trim();
  }} catch (e) {{}}
  return QR_FALLBACK_PUBLIC;
}}

function getSavedLanBase() {{
  try {{
    const s = localStorage.getItem('aunjai_qr_lan_url');
    if (s && s.trim()) return s.trim();
  }} catch (e) {{}}
  return QR_DEFAULT_LAN;
}}

let qrActiveMode = 'public';
let qrActiveQuery = '';
const QR_QUERY_LABELS = {{
  '': 'ภาพรวมอาคาร (กลางวัน)',
  'mood=night': 'เปิดไฟกลางคืน',
  'view=f1&mood=night': 'ผ่าดูชั้น 1 + ไฟกลางคืน',
  'zone=lift_focus': 'ลิฟต์กระจก 2 ชั้น',
}};

function stripQuery(u) {{
  const idx = u.indexOf('?');
  return idx >= 0 ? u.slice(0, idx) : u;
}}

function renderQrFromUrl(fullUrl) {{
  const cleanUrl = (fullUrl || '').trim() || QR_DEFAULT_LAN;
  qrUrlInput.value = cleanUrl;
  if (qrOpenLink) qrOpenLink.href = cleanUrl;
  const modeLbl = qrActiveMode === 'public' ? 'GitHub Pages' : 'LAN ห้องเรียน';
  const qLbl = QR_QUERY_LABELS[qrActiveQuery] || 'ลิงก์กำหนดเอง';
  if (qrMetaPill) qrMetaPill.textContent = `${{modeLbl}} · ${{qLbl}}`;
  try {{
    if (window.AunjaiQR && window.AunjaiQR.renderQrSvg) {{
      qrSvgBox.innerHTML = window.AunjaiQR.renderQrSvg(cleanUrl, '#14332B', '#FFFFFF', 4);
      if (qrStatusMsg && qrStatusMsg.dataset.err === '1') {{ qrStatusMsg.textContent = ''; qrStatusMsg.dataset.err = '0'; }}
    }}
  }} catch (err) {{
    qrSvgBox.innerHTML = '<div style="padding:20px;text-align:center;color:var(--terracotta);font-weight:700;">URL ยาวเกินขีดจำกัด QR รุ่น 10 (≤ 210 ตัวอักษร)</div>';
    if (qrStatusMsg) {{ qrStatusMsg.textContent = 'กรุณาย่อ URL ให้สั้นลง'; qrStatusMsg.dataset.err = '1'; }}
  }}
}}

function refreshQrModal() {{
  document.querySelectorAll('[data-qr-mode]').forEach(b => b.classList.toggle('active', b.getAttribute('data-qr-mode') === qrActiveMode));
  document.querySelectorAll('[data-qr-query]').forEach(b => b.classList.toggle('active', b.getAttribute('data-qr-query') === qrActiveQuery));
  const base = qrActiveMode === 'public' ? getSavedPublicBase() : getSavedLanBase();
  const full = qrActiveQuery ? `${{stripQuery(base)}}?${{qrActiveQuery}}` : stripQuery(base);
  renderQrFromUrl(full);
}}

const btn3dQr = document.getElementById('btn-3d-qr');
if (btn3dQr) btn3dQr.addEventListener('click', () => {{
  refreshQrModal();
  qrModal.classList.add('open');
}});
document.getElementById('qr-modal-close').addEventListener('click', () => qrModal.classList.remove('open'));
qrModal.addEventListener('click', (e) => {{ if (e.target === qrModal) qrModal.classList.remove('open'); }});

document.querySelectorAll('[data-qr-mode]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    qrActiveMode = btn.getAttribute('data-qr-mode') || 'lan';
    if (qrStatusMsg) qrStatusMsg.textContent = '';
    refreshQrModal();
  }});
}});

document.querySelectorAll('[data-qr-query]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    qrActiveQuery = btn.getAttribute('data-qr-query') || '';
    if (qrStatusMsg) qrStatusMsg.textContent = '';
    refreshQrModal();
  }});
}});

function applyEditedQrUrl() {{
  const val = (qrUrlInput.value || '').trim();
  if (!val) return;
  const base = stripQuery(val);
  try {{
    localStorage.setItem(qrActiveMode === 'public' ? 'aunjai_qr_public_url' : 'aunjai_qr_lan_url', base);
  }} catch (e) {{}}
  renderQrFromUrl(val);
  if (qrStatusMsg) {{
    qrStatusMsg.textContent = 'อัปเดตและบันทึก QR แล้ว ✓';
    qrStatusMsg.dataset.err = '0';
  }}
}}
document.getElementById('qr-btn-apply').addEventListener('click', applyEditedQrUrl);
qrUrlInput.addEventListener('keydown', (e) => {{ if (e.key === 'Enter') {{ e.preventDefault(); applyEditedQrUrl(); }} }});
document.getElementById('qr-btn-copy').addEventListener('click', () => {{
  const txt = qrUrlInput.value.trim();
  if (!txt) return;
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(txt).then(() => {{
      if (qrStatusMsg) qrStatusMsg.textContent = 'คัดลอกลิงก์แล้ว ✓';
    }}).catch(() => {{
      qrUrlInput.select(); document.execCommand('copy');
      if (qrStatusMsg) qrStatusMsg.textContent = 'คัดลอกลิงก์แล้ว ✓';
    }});
  }} else {{
    qrUrlInput.select(); document.execCommand('copy');
    if (qrStatusMsg) qrStatusMsg.textContent = 'คัดลอกลิงก์แล้ว ✓';
  }}
}});

/* Global Keyboard Shortcuts (Respects Open Modals & Input Focus) */
window.addEventListener('keydown', (e) => {{
  const bmcOpen = bmcModal.classList.contains('open');
  const wiOpen = whatifModal.classList.contains('open');
  const qrOpen = qrModal.classList.contains('open');
  if (e.key === 'Escape') {{
    bmcModal.classList.remove('open');
    whatifModal.classList.remove('open');
    qrModal.classList.remove('open');
    drawer.classList.remove('open');
    return;
  }}
  if (document.activeElement && ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
  if (bmcOpen) {{
    if (e.key === 'ArrowRight') {{ e.preventDefault(); openBmcModalByIndex(bmcCurIdx + 1); }}
    else if (e.key === 'ArrowLeft') {{ e.preventDefault(); openBmcModalByIndex(bmcCurIdx - 1); }}
    return;
  }}
  if (wiOpen || qrOpen) return;
  if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{ e.preventDefault(); goToSlide(currentIdx + 1); }}
  else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); goToSlide(currentIdx - 1); }}
  else if (e.key === 'Home') goToSlide(0);
  else if (e.key === 'End') goToSlide(slides.length - 1);
  else if (e.key.toLowerCase() === 'r') replaySlideMotion(slides[currentIdx]);
  else if (e.key.toLowerCase() === 'g') drawer.classList.toggle('open');
  else if (e.key.toLowerCase() === 'f') document.getElementById('btn-fullscreen').click();
  else if (e.key.toLowerCase() === 'm') hudEl.classList.toggle('pinned');
}});

/* Zero-Button Touch Swipe Navigation for Phones & Tablets
   - Swipes anywhere (including dark letterbox margins) turn slides cleanly
   - Swipes inside open Slide 06 BMC Lightbox step through the 9 BMC blocks
   - On Slide 07 Leaflet Map & Slide 11 3D Canvas, center drags pan/rotate normally
     while outer 44px left/right edge swipes or header swipes still turn slides */
(function initDeckTouchSwipe() {{
  const deckEl = document.getElementById('deck-scale');
  const reducedMotion = prefersReducedMotion();
  let sx = 0, sy = 0, tracking = false, swipeTarget = 'deck', movedHoriz = false;

  function applySwipeOffset(px) {{
    if (reducedMotion || !deckEl || swipeTarget !== 'deck') return;
    const scale = getStageScale();
    if (px === 0) {{
      deckEl.style.transition = 'transform 180ms cubic-bezier(0.22, 1, 0.36, 1)';
      deckEl.style.transform = `translate(-50%, -50%) scale(${{scale}})`;
      setTimeout(() => {{ if (deckEl) deckEl.style.transition = ''; }}, 190);
    }} else {{
      deckEl.style.transition = 'none';
      deckEl.style.transform = `translate(calc(-50% + ${{px}}px), -50%) scale(${{scale}})`;
    }}
  }}

  window.addEventListener('touchstart', (e) => {{
    if (e.touches.length !== 1) {{ tracking = false; applySwipeOffset(0); return; }}
    if (whatifModal.classList.contains('open') || qrModal.classList.contains('open') || drawer.classList.contains('open')) {{
      tracking = false; return;
    }}
    const touch = e.touches[0];
    const tEl = e.target;
    if (tEl && tEl.closest('input, textarea, select')) {{ tracking = false; return; }}
    if (bmcModal.classList.contains('open')) {{
      swipeTarget = 'bmc';
      sx = touch.clientX; sy = touch.clientY; tracking = true; movedHoriz = false;
      return;
    }}
    const inInteractiveStage = tEl && (tEl.closest('#sculta-3d-wrap') || tEl.closest('#kk-leaflet-map'));
    const nearEdge = touch.clientX <= 44 || touch.clientX >= (window.innerWidth - 44);
    if (inInteractiveStage && !nearEdge) {{ tracking = false; return; }}
    swipeTarget = 'deck';
    sx = touch.clientX; sy = touch.clientY; tracking = true; movedHoriz = false;
  }}, {{ passive: true }});

  window.addEventListener('touchmove', (e) => {{
    if (!tracking || e.touches.length !== 1 || swipeTarget !== 'deck') return;
    const dx = e.touches[0].clientX - sx;
    const dy = e.touches[0].clientY - sy;
    if (!movedHoriz && Math.abs(dx) > 16 && Math.abs(dx) > Math.abs(dy) * 1.2) movedHoriz = true;
    if (movedHoriz) {{
      const damped = Math.max(-64, Math.min(64, dx * 0.28));
      applySwipeOffset(damped);
    }}
  }}, {{ passive: true }});

  window.addEventListener('touchend', (e) => {{
    if (!tracking || !e.changedTouches.length) return;
    tracking = false;
    const dx = e.changedTouches[0].clientX - sx;
    const dy = e.changedTouches[0].clientY - sy;
    applySwipeOffset(0);
    if (Math.abs(dx) >= 45 && Math.abs(dx) > Math.abs(dy) * 1.25) {{
      if (swipeTarget === 'bmc') {{
        openBmcModalByIndex(bmcCurIdx + (dx < 0 ? 1 : -1));
      }} else {{
        if (dx < 0) goToSlide(currentIdx + 1);
        else goToSlide(currentIdx - 1);
      }}
    }}
  }}, {{ passive: true }});

  window.addEventListener('touchcancel', () => {{
    if (!tracking) return;
    tracking = false;
    applySwipeOffset(0);
  }}, {{ passive: true }});
}})();

/* -------------------------------------------------------------------------
   SLIDE 07: LIVE LEAFLET ESRI SATELLITE + REAL OSRM KHON KAEN ROADS + ZOOM/PAN
   (With automatic Offline High-Res Satellite Zoom Fallback)
-------------------------------------------------------------------------- */
const MAP_INFO = {map_info_json};
const KK_ROADS = {roads_json};
let kkRouteLayers = {{}};
let offlineZoom = 1.0;

function updateSatPop(title, sub) {{
  document.getElementById('sat-pop-title').textContent = title;
  document.getElementById('sat-pop-sub').textContent = sub;
}}

document.querySelectorAll('.map-pin').forEach(pin => {{
  const selectPin = () => {{
    const item = MAP_INFO[pin.dataset.mapId];
    if (!item) return;
    updateSatPop(item.label, `${{item.sub}} · พิกัด (${{item.lat}}, ${{item.lon}})`);
  }};
  pin.addEventListener('click', selectPin);
  pin.addEventListener('keydown', (e) => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); selectPin(); }} }});
}});

function refreshLeafletSize() {{
  if (!kkMap) return;
  kkMap.invalidateSize(true);
  setTimeout(() => {{ if (kkMap) kkMap.invalidateSize(true); }}, 140);
  setTimeout(() => {{ if (kkMap) kkMap.invalidateSize(true); }}, 380);
  setTimeout(() => {{ if (kkMap) kkMap.invalidateSize(true); }}, 640);
}}

window.__ensureLeafletMap = function() {{
  if (kkMap) {{
    refreshLeafletSize();
    return;
  }}
  if (typeof L === 'undefined') {{
    document.getElementById('kk-leaflet-map').style.display = 'none';
    return;
  }}
  try {{
    kkMap = L.map('kk-leaflet-map', {{
      center: [16.4405, 102.8305],
      zoom: 13.4,
      zoomSnap: 0.25,
      zoomControl: false,
      scrollWheelZoom: true,
      doubleClickZoom: true
    }});
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
      maxZoom: 19,
      attribution: 'Esri World Imagery · OSRM Khon Kaen Roads'
    }}).addTo(kkMap);

    // Zone Circles
    const z1 = MAP_INFO.zone1_kangsdan;
    const z2 = MAP_INFO.zone2_selected;
    L.circle([z1.lat, z1.lon], {{ radius: 420, color: '#C2593A', weight: 2.5, dashArray: '8,5', fillColor: '#C2593A', fillOpacity: 0.16 }}).addTo(kkMap);
    L.circle([z2.lat, z2.lon], {{ radius: 480, color: '#D9A76A', weight: 3.2, fillColor: '#14332B', fillOpacity: 0.22 }}).addTo(kkMap);

    // Draw Real Khon Kaen Road Polylines
    Object.entries(KK_ROADS).forEach(([key, r]) => {{
      if (key === 'z1_to_sri') return;
      const outline = L.polyline(r.latlngs, {{ color: '#0B1F1A', weight: 8, opacity: 0.85 }}).addTo(kkMap);
      const line = L.polyline(r.latlngs, {{ color: r.color, weight: 4.5, opacity: 0.96 }}).addTo(kkMap);
      line.on('click', () => updateSatPop(r.label, `ระยะทางตามถนนจริง ${{r.distance_km}} กม. (ประมาณ ${{Math.round(r.duration_min_osrm)}}–${{Math.round(r.duration_min_osrm)+8}} นาที)`));
      kkRouteLayers[key] = {{ outline, line, bounds: line.getBounds(), data: r }};
    }});

    // Crisp DivIcon Markers
    const pinDefs = [
      {{ id: 'zone2_selected', bg: '#14332B', fg: '#D9A76A', badge: 'Z2', txt: 'โซน 2: บึงแก่นนคร (เลือก 4.44)' }},
      {{ id: 'zone1_kangsdan', bg: '#C2593A', fg: '#FFFFFF', badge: 'Z1', txt: 'โซน 1: กังสดาล-มข. (3.40)' }},
      {{ id: 'khonkaen_hosp', bg: '#FAF7F2', fg: '#1C1917', badge: '+', txt: 'รพ.ขอนแก่น (3.5 กม.)' }},
      {{ id: 'bangkok_hosp', bg: '#FAF7F2', fg: '#1C1917', badge: '+', txt: 'รพ.กรุงเทพฯ (5.7 กม.)' }},
      {{ id: 'kku_srinagarind', bg: '#FAF7F2', fg: '#1C1917', badge: '+', txt: 'รพ.ศรีนครินทร์ (7.1 กม.)' }},
    ];
    pinDefs.forEach(p => {{
      const info = MAP_INFO[p.id];
      const badgeBg = p.badge === '+' ? '#C2593A' : (p.badge === 'Z2' ? '#D9A76A' : '#0B1F1A');
      const badgeFg = p.badge === 'Z2' ? '#0B1F1A' : '#FFFFFF';
      const iconHtml = `<div class="kk-div-pin" style="background:${{p.bg}};color:${{p.fg}};"><span style="display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:${{badgeBg}};color:${{badgeFg}};font-size:13px;font-weight:800;">${{p.badge}}</span><span>${{p.txt}}</span></div>`;
      const marker = L.marker([info.lat, info.lon], {{
        icon: L.divIcon({{ className: '', html: iconHtml, iconSize: null, iconAnchor: [16, 16] }})
      }}).addTo(kkMap);
      marker.on('click', () => {{
        updateSatPop(info.label, `${{info.sub}} · พิกัดดาวเทียมจริง (${{info.lat}}, ${{info.lon}})`);
        kkMap.flyTo([info.lat, info.lon], 15.2, {{ duration: 0.7 }});
      }});
    }});

    refreshLeafletSize();
  }} catch (e) {{
    console.warn('Leaflet fallback to offline zoomable satellite:', e);
    document.getElementById('kk-leaflet-map').style.display = 'none';
  }}
}};

document.getElementById('map-zoom-in').addEventListener('click', () => {{
  if (kkMap) kkMap.zoomIn(1);
  else {{ offlineZoom = Math.min(offlineZoom + 0.35, 3.0); document.getElementById('kk-offline-pan').style.transform = `scale(${{offlineZoom}})`; }}
}});
document.getElementById('map-zoom-out').addEventListener('click', () => {{
  if (kkMap) kkMap.zoomOut(1);
  else {{ offlineZoom = Math.max(offlineZoom - 0.35, 1.0); document.getElementById('kk-offline-pan').style.transform = `scale(${{offlineZoom}})`; }}
}});
document.getElementById('map-zoom-reset').addEventListener('click', () => {{
  document.querySelectorAll('[data-route-focus]').forEach(b => b.classList.toggle('active', b.dataset.routeFocus === 'all'));
  if (kkMap) {{
    kkMap.flyTo([16.4405, 102.8305], 13.4, {{ duration: 0.65 }});
    Object.values(kkRouteLayers).forEach(o => {{ o.line.setStyle({{ opacity: 0.96, weight: 4.5 }}); o.outline.setStyle({{ opacity: 0.85 }}); }});
  }} else {{
    offlineZoom = 1.0; document.getElementById('kk-offline-pan').style.transform = 'scale(1)';
  }}
  updateSatPop('โซน 2: รอบบึงแก่นนคร (เลือกใช้ · 4.44)', 'เส้นทางตามถนนจริงขอนแก่น (OSRM) · ซูมเข้า-ออกด้วยปุ่ม +/- หรือล้อเมาส์');
}});

document.querySelectorAll('[data-route-focus]').forEach(btn => {{
  btn.addEventListener('click', () => {{
    const key = btn.dataset.routeFocus;
    document.querySelectorAll('[data-route-focus]').forEach(b => b.classList.toggle('active', b === btn));
    if (!kkMap) return;
    kkMap.invalidateSize(true);
    if (key === 'all') {{
      kkMap.flyTo([16.4405, 102.8305], 13.4, {{ duration: 0.65 }});
      Object.values(kkRouteLayers).forEach(o => {{ o.line.setStyle({{ opacity: 0.96, weight: 4.5 }}); o.outline.setStyle({{ opacity: 0.85 }}); }});
      updateSatPop('ทุกเส้นทางส่งต่อ รพ. หลัก (ถนนจริงขอนแก่น)', 'รพ.ขอนแก่น 3.5 กม. · รพ.กรุงเทพฯ 5.7 กม. · รพ.ศรีนครินทร์ 7.1 กม.');
    }} else if (kkRouteLayers[key]) {{
      Object.entries(kkRouteLayers).forEach(([k, o]) => {{
        const active = k === key;
        o.line.setStyle({{ opacity: active ? 1.0 : 0.25, weight: active ? 6 : 3 }});
        o.outline.setStyle({{ opacity: active ? 0.9 : 0.2 }});
      }});
      const r = kkRouteLayers[key].data;
      kkMap.flyToBounds(kkRouteLayers[key].bounds.pad(0.22), {{ duration: 0.7 }});
      updateSatPop(r.label, `ระยะทางตามถนนจริง ${{r.distance_km}} กม. (ถึงโรงพยาบาลใน ~${{Math.round(r.duration_min_osrm)+4}}–${{Math.round(r.duration_min_osrm)+10}} นาที)`);
    }}
  }});
}});

/* -------------------------------------------------------------------------
   SLIDE 10: 3 FULL-SIZE ARCHITECTURAL TABS + FLOATING TOOLTIP + BACK MEMORY
-------------------------------------------------------------------------- */
const S10_TAB_LABELS = {{ site: '(ผังบริเวณ)', f1: '(แปลนชั้น 1)', f2: '(แปลนชั้น 2)' }};
window.__lastSlide10Tab = 'site';

function switchSlide10Tab(mode) {{
  window.__lastSlide10Tab = mode;
  document.querySelectorAll('[data-plan-tab]').forEach(b => b.classList.toggle('active', b.getAttribute('data-plan-tab') === mode));
  ['site', 'f1', 'f2'].forEach(k => {{
    const el = document.getElementById('plan-view-' + k);
    if (!el) return;
    if (k === mode) {{
      el.style.display = 'flex';
      el.classList.remove('plan-tab-pane');
      void el.offsetWidth;
      el.classList.add('plan-tab-pane');
    }} else {{
      el.style.display = 'none';
    }}
  }});
  const backLbl = document.getElementById('back-s10-tab-lbl');
  if (backLbl) backLbl.textContent = S10_TAB_LABELS[mode] || '(ผังบริเวณ)';
}}

document.querySelectorAll('[data-plan-tab]').forEach(btn => {{
  btn.addEventListener('click', () => switchSlide10Tab(btn.getAttribute('data-plan-tab')));
}});

const planHoverTip = document.getElementById('plan-hover-tip');
const planHoverTipTxt = document.getElementById('plan-hover-tip-txt');

/* Slide 10 Interactive SVG Zones -> Tooltip on Hover + Jump Directly to Matching 3D Focus on Slide 11 */
document.querySelectorAll('.svg-jump-zone[data-jump-3d]').forEach(el => {{
  el.addEventListener('mouseenter', () => {{
    const tip = el.getAttribute('data-zone-tip') || 'ดูมุมกล้อง 3 มิติจุดนี้ในหน้า 11';
    if (planHoverTipTxt) planHoverTipTxt.textContent = `${{tip}} — คลิกเปิด 3D →`;
    if (planHoverTip) planHoverTip.classList.add('visible');
  }});
  el.addEventListener('mouseleave', () => {{
    if (planHoverTip) planHoverTip.classList.remove('visible');
  }});
  el.addEventListener('click', () => {{
    const zKey = el.getAttribute('data-jump-3d');
    if (!zKey) return;
    if (planHoverTip) planHoverTip.classList.remove('visible');
    window.__pending3DZone = zKey;
    document.querySelectorAll('[data-zone-focus]').forEach(b => b.classList.toggle('active', b.getAttribute('data-zone-focus') === zKey));
    goToSlide(10);
    if (window.__focusSculta3DZone) {{
      window.__focusSculta3DZone(zKey);
      window.__pending3DZone = null;
    }}
  }});
}});

const btnBackS10 = document.getElementById('btn-back-slide10');
if (btnBackS10) {{
  btnBackS10.addEventListener('click', () => {{
    switchSlide10Tab(window.__lastSlide10Tab || 'site');
    goToSlide(9);
  }});
}}

/* -------------------------------------------------------------------------
   SLIDE 13: PAYBACK ODOMETER SCRUBBER
-------------------------------------------------------------------------- */
const SCRUB = {scrubber_json};
let odoTimer = null;
let curBaseNum = 4386604;
let curLowNum = -4479688;

function animateTextMoney(el, fromVal, toVal, dur = 460) {{
  if (el._moneyRaf) cancelAnimationFrame(el._moneyRaf);
  const fmt = (v) => `${{v > 0 ? '+' : ''}}${{Math.round(v).toLocaleString('en-US')}} บ.`;
  if (prefersReducedMotion()) {{
    el.textContent = fmt(toVal);
    el._moneyRaf = 0;
    return;
  }}
  const start = performance.now();
  function frame(now) {{
    const t = Math.min((now - start) / dur, 1);
    const e = 1 - Math.pow(1 - t, 3);
    el.textContent = fmt(fromVal + (toVal - fromVal) * e);
    if (t < 1) el._moneyRaf = requestAnimationFrame(frame);
    else {{ el.textContent = fmt(toVal); el._moneyRaf = 0; }}
  }}
  el._moneyRaf = requestAnimationFrame(frame);
}}

function setOdometerYear(yr) {{
  const row = SCRUB[yr];
  if (!row) return;
  document.querySelectorAll('.yr-btn').forEach(b => b.classList.toggle('active', parseInt(b.dataset.yr, 10) === yr));
  document.getElementById('odo-yr-label').textContent = `ปี ${{yr}}`;
  animateTextMoney(document.getElementById('odo-base-cf'), curBaseNum, row.base_cf);
  animateTextMoney(document.getElementById('odo-low-cf'), curLowNum, row.low_cf);
  curBaseNum = row.base_cf;
  curLowNum = row.low_cf;
  const dot = document.querySelector(`.pb-dot[data-yr="${{yr}}"]`);
  const ring = document.getElementById('pb-active-ring');
  if (dot && ring) {{
    ring.setAttribute('cx', dot.getAttribute('cx'));
    ring.setAttribute('cy', dot.getAttribute('cy'));
  }}
}}

document.querySelectorAll('.yr-btn').forEach(b => {{
  b.addEventListener('click', () => {{
    if (odoTimer) clearInterval(odoTimer);
    setOdometerYear(parseInt(b.dataset.yr, 10));
  }});
}});

window.__playOdometer = function() {{
  if (odoTimer) clearInterval(odoTimer);
  if (prefersReducedMotion()) {{
    setOdometerYear(5);
    return;
  }}
  let y = 0;
  setOdometerYear(0);
  odoTimer = setInterval(() => {{
    y++;
    if (y > 5) {{ clearInterval(odoTimer); return; }}
    setOdometerYear(y);
  }}, 540);
}};
document.getElementById('btn-play-odometer').addEventListener('click', window.__playOdometer);

/* Always start cleanly on Slide 01 (Cover) unless an explicit #slide-XX URL hash is provided */
(function restoreInitialSlide() {{
  const h = window.location.hash || '';
  const m = h.match(/slide-([0-9]+)/i);
  if (m) {{
    const target = Math.max(0, Math.min(slides.length - 1, parseInt(m[1], 10) - 1));
    goToSlide(target, true);
    return;
  }}
  runSlideCounters(slides[0], false);
}})();
</script>

<!-- =========================================================================
     SLIDE 11: LIVING 3D KHON KAEN ARCHITECTURAL WORLD
     (Sky Dome, Clouds, Day/Sunset Toggle, Bueng Kaen Nakhon Lake, 3D City,
      Animated Cars, Walking Seniors/Caregivers, Dog, Flapping Birds,
      100% Free Orbit/Pan/Zoom + Fullscreen Expand)
========================================================================== -->
<script type="module">
/* === AUNJAI_3D_MODULE_START === */
import * as THREE from 'three';
import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';
import {{ GLTFLoader }} from 'three/addons/loaders/GLTFLoader.js';
import {{ RoomEnvironment }} from 'three/addons/environments/RoomEnvironment.js';
import {{ EffectComposer }} from 'three/addons/postprocessing/EffectComposer.js';
import {{ RenderPass }} from 'three/addons/postprocessing/RenderPass.js';
import {{ UnrealBloomPass }} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {{ OutputPass }} from 'three/addons/postprocessing/OutputPass.js';

{living_world_js}

const IS_MOBILE_3D = !!window.__MOBILE_3D_APP;
const prefersReducedMotion3D = () => /(?:^|[?&])reduced=1(?:&|$)/i.test(window.location.search || '');
let scultaInit = false;
let scultaActive = true;
let scultaTickFn = null;
let scultaRafId = 0;
let scultaClock = null;

function stepSpringVec3(cur, vel, target, smoothTime, dt) {{
  const omega = 2.0 / Math.max(0.05, smoothTime);
  const x = omega * dt;
  const exp = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x);
  const dx = cur.x - target.x, dy = cur.y - target.y, dz = cur.z - target.z;
  const tx = (vel.x + omega * dx) * dt;
  const ty = (vel.y + omega * dy) * dt;
  const tz = (vel.z + omega * dz) * dt;
  vel.x = (vel.x - omega * tx) * exp;
  vel.y = (vel.y - omega * ty) * exp;
  vel.z = (vel.z - omega * tz) * exp;
  cur.x = target.x + (dx + tx) * exp;
  cur.y = target.y + (dy + ty) * exp;
  cur.z = target.z + (dz + tz) * exp;
}}

function is3DViewportActive() {{
  if (IS_MOBILE_3D) return !document.hidden;
  return typeof slides !== 'undefined' && slides[currentIdx]?.dataset.slide === '11';
}}

window.__setSculta3DActive = function(active) {{
  scultaActive = !!active;
  if (!scultaActive && scultaRafId) {{
    cancelAnimationFrame(scultaRafId);
    scultaRafId = 0;
  }} else if (scultaActive && scultaTickFn && !scultaRafId) {{
    if (scultaClock) scultaClock.getDelta();
    scultaRafId = requestAnimationFrame(scultaTickFn);
  }}
}};

window.__ensureSculta3D = async function() {{
  if (scultaInit) {{
    if (window.__pending3DZone && window.__focusSculta3DZone) {{
      window.__focusSculta3DZone(window.__pending3DZone);
      window.__pending3DZone = null;
    }}
    return;
  }}
  scultaInit = true;
  const canvas = document.getElementById('sculta-3d-canvas');
  const wrap = document.getElementById('sculta-3d-wrap');
  const statusEl = document.getElementById('sculta-mode-label');
  const fpsBadge = document.getElementById('sculta-fps-badge');

  try {{
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: false, powerPreference: 'high-performance' }});
    let ultraMode = !IS_MOBILE_3D;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, ultraMode ? 1.5 : 1.25));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = IS_MOBILE_3D ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 0.96;
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0xd8ecf7, 0.0028);

    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.26;

    const camera = new THREE.PerspectiveCamera(38, 16 / 10, 0.3, 420);
    camera.position.set(-52, 30, 48);

    // Selective Sunset/Night UnrealBloomPass Pipeline (Zero Haze in Daytime · Auto-Fallback on Low FPS / Reduced Motion)
    let composer = null;
    let bloomPass = null;
    let bloomAllowed = !prefersReducedMotion3D();
    try {{
      const initW = Math.max(64, Math.floor(wrap.clientWidth || 1280));
      const initH = Math.max(64, Math.floor(wrap.clientHeight || 720));
      composer = new EffectComposer(renderer);
      composer.setPixelRatio(renderer.getPixelRatio());
      composer.setSize(initW, initH);
      composer.addPass(new RenderPass(scene, camera));
      bloomPass = new UnrealBloomPass(new THREE.Vector2(initW, initH), 0.32, 0.50, 0.88);
      composer.addPass(bloomPass);
      composer.addPass(new OutputPass());
    }} catch (bloomErr) {{
      console.warn('Bloom pipeline fallback to direct WebGL render:', bloomErr);
      composer = null;
      bloomPass = null;
      bloomAllowed = false;
    }}

    function resize3D() {{
      const w = Math.floor(wrap.clientWidth || 0);
      const h = Math.floor(wrap.clientHeight || 0);
      if (w < 64 || h < 64) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
      if (composer) {{
        composer.setPixelRatio(renderer.getPixelRatio());
        composer.setSize(w, h);
      }}
      if (bloomPass) bloomPass.setSize(w, h);
    }}
    resize3D();
    const wrapObserver = new ResizeObserver(() => resize3D());
    wrapObserver.observe(wrap);
    window.addEventListener('resize', resize3D);

    const controls = new OrbitControls(camera, canvas);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.enablePan = true;
    controls.enableZoom = true;
    controls.enableRotate = true;
    controls.screenSpacePanning = true;
    controls.touches = {{ ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_PAN }};
    controls.maxPolarAngle = Math.PI * 0.488;
    controls.minDistance = 6;
    controls.maxDistance = 145;
    controls.target.set(0, 3.2, 0);

    let camAnimating = false;
    let camSmoothTime = 0.28;
    const targetCam = new THREE.Vector3(-52, 30, 48);
    const targetLook = new THREE.Vector3(0, 3.2, 0);
    const camVel = new THREE.Vector3();
    const lookVel = new THREE.Vector3();
    controls.addEventListener('start', () => {{
      camAnimating = false;
      camVel.set(0, 0, 0);
      lookVel.set(0, 0, 0);
      canvas.style.cursor = 'grabbing';
    }});
    controls.addEventListener('end', () => {{
      canvas.style.cursor = 'grab';
    }});

    // ---------------- PROCEDURAL TEXTURES: SOFT GLOW SPRITE & AUNJAI BRAND SIGNS ----------------
    function createRadialGlowTexture() {{
      const c = document.createElement('canvas');
      c.width = 128; c.height = 128;
      const ctx = c.getContext('2d');
      const grad = ctx.createRadialGradient(64, 64, 2, 64, 64, 64);
      grad.addColorStop(0.0, 'rgba(255, 240, 196, 1.0)');
      grad.addColorStop(0.28, 'rgba(255, 200, 110, 0.65)');
      grad.addColorStop(0.65, 'rgba(255, 165, 70, 0.16)');
      grad.addColorStop(1.0, 'rgba(255, 150, 50, 0.0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 128, 128);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }}
    const glowTex = createRadialGlowTexture();

    function createAunjaiSignTexture(title, sub, wide = true) {{
      const c = document.createElement('canvas');
      c.width = wide ? 1024 : 512;
      c.height = wide ? 280 : 200;
      const ctx = c.getContext('2d');
      const W = c.width, H = c.height;

      // Deep emerald architectural backing
      const bg = ctx.createLinearGradient(0, 0, W, H);
      bg.addColorStop(0, '#0F2A23');
      bg.addColorStop(0.55, '#14332B');
      bg.addColorStop(1, '#1A4036');
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, W, H);

      // Brushed gold border frame
      ctx.strokeStyle = '#D9A76A';
      ctx.lineWidth = wide ? 10 : 7;
      ctx.strokeRect(10, 10, W - 20, H - 20);
      ctx.strokeStyle = 'rgba(246, 224, 181, 0.45)';
      ctx.lineWidth = 2;
      ctx.strokeRect(22, 22, W - 44, H - 44);

      // Minimalist Gold Lotus-Roof Seal Emblem
      const ex = wide ? 128 : 88;
      const ey = H * 0.5;
      const er = wide ? 66 : 44;
      ctx.beginPath();
      ctx.arc(ex, ey, er, 0, Math.PI * 2);
      ctx.fillStyle = '#0B1F1A';
      ctx.fill();
      ctx.lineWidth = wide ? 5 : 3.5;
      ctx.strokeStyle = '#D9A76A';
      ctx.stroke();

      // House roof inside seal
      ctx.beginPath();
      ctx.moveTo(ex - er * 0.52, ey + er * 0.02);
      ctx.lineTo(ex, ey - er * 0.46);
      ctx.lineTo(ex + er * 0.52, ey + er * 0.02);
      ctx.strokeStyle = '#FAF7F2';
      ctx.lineWidth = wide ? 5 : 3.5;
      ctx.stroke();

      // Warm terracotta heart/lotus
      ctx.beginPath();
      ctx.arc(ex, ey + er * 0.16, er * 0.18, 0, Math.PI * 2);
      ctx.fillStyle = '#E0704E';
      ctx.fill();

      // Crisp Typography
      ctx.fillStyle = '#FFF4DE';
      ctx.textBaseline = 'middle';
      ctx.font = `800 ${{wide ? 54 : 30}}px "Noto Serif Thai", "IBM Plex Sans Thai", sans-serif`;
      const tx = wide ? 228 : 154;
      ctx.fillText(title, tx, H * 0.41);

      ctx.fillStyle = '#D9A76A';
      ctx.font = `700 ${{wide ? 27 : 15}}px "IBM Plex Sans Thai", sans-serif`;
      ctx.fillText(sub, tx, H * 0.69);

      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 4;
      return tex;
    }}

    const signMainTex = createAunjaiSignTexture('อุ่นใจ เวลเนส เนอร์สซิ่งโฮม', 'AUNJAI WELLNESS RESIDENCE · KHON KAEN', true);
    const signCompactTex = createAunjaiSignTexture('อุ่นใจ เวลเนส', 'SECURITY & RECEPTION', false);
    const signMats = [];
    function addLogoPlaque(x, y, z, w, h, rotY, tex) {{
      const mat = new THREE.MeshStandardMaterial({{
        map: tex,
        emissiveMap: tex,
        emissive: new THREE.Color(0xffdfa8),
        emissiveIntensity: 0.16,
        roughness: 0.35,
        metalness: 0.25
      }});
      signMats.push(mat);
      const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
      mesh.position.set(x, y, z);
      mesh.rotation.y = rotY;
      scene.add(mesh);
      return mesh;
    }}
    // 1. Monument Sign Wall (Expanded North of West Gate: x=-27.68, z=-7.40)
    addLogoPlaque(-27.93, 1.18, -7.40, 3.60, 1.04, -Math.PI / 2, signMainTex);
    addLogoPlaque(-27.43, 1.18, -7.40, 3.60, 1.04,  Math.PI / 2, signMainTex);
    // 2. Villa Front Portico Fascia Sign (x=-17.40)
    addLogoPlaque(-17.44, 3.78, 0.0, 5.40, 0.96, -Math.PI / 2, signMainTex);
    // 3. Entrance Gate Arch Header + Guard House Plaque
    addLogoPlaque(-27.95, 3.85, 0.0, 4.80, 0.82, -Math.PI / 2, signMainTex);
    addLogoPlaque(-26.79, 0.68, 6.80, 1.75, 0.60, -Math.PI / 2, signCompactTex);

    // ---------------- SKY DOME SHADER (Day / Sunset / Starry Night) ----------------
    const skyUniforms = {{
      topColor: {{ value: new THREE.Color(0x4b92d4) }},
      midColor: {{ value: new THREE.Color(0xa9d6f5) }},
      bottomColor: {{ value: new THREE.Color(0xf6ead6) }},
      uSunDir: {{ value: new THREE.Vector3(0.55, 0.65, 0.45).normalize() }},
      uSunColor: {{ value: new THREE.Color(0xfff1cc) }},
      uSunStrength: {{ value: 0.28 }},
      uStarStrength: {{ value: 0.0 }},
      uTime: {{ value: 0.0 }},
    }};
    const skyMat = new THREE.ShaderMaterial({{
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: skyUniforms,
      vertexShader: `varying vec3 vDir; void main() {{ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }}`,
      fragmentShader: `uniform vec3 topColor; uniform vec3 midColor; uniform vec3 bottomColor;
        uniform vec3 uSunDir; uniform vec3 uSunColor; uniform float uSunStrength; uniform float uStarStrength; uniform float uTime;
        varying vec3 vDir;
        float hash31(vec3 p) {{ p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }}
        void main() {{
          vec3 d = normalize(vDir);
          float h = clamp(d.y, 0.0, 1.0);
          vec3 col = mix(bottomColor, midColor, smoothstep(0.0, 0.24, h));
          col = mix(col, topColor, smoothstep(0.24, 0.85, h));
          float sunAmt = max(dot(d, normalize(uSunDir)), 0.0);
          col += uSunColor * (pow(sunAmt, 16.0) * uSunStrength + pow(sunAmt, 120.0) * uSunStrength * 1.4);
          if (uStarStrength > 0.01 && h > 0.08) {{
            vec3 cell = floor(d * 170.0);
            float rnd = hash31(cell);
            if (rnd > 0.992) {{
              float tw = 0.55 + 0.45 * sin(uTime * 2.8 + rnd * 90.0);
              col += vec3(0.92, 0.95, 1.0) * smoothstep(0.08, 0.25, h) * uStarStrength * tw;
            }}
          }}
          gl_FragColor = vec4(col, 1.0);
        }}`
    }});
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(225, 28, 16), skyMat));

    // ---------------- BOUTIQUE ARCHVIZ LIGHTING (Crisp 2048px Shadows, Zero White-Out Wash!) ----------------
    const hemiLight = new THREE.HemisphereLight(0xd4e8ff, 0x455248, 0.46);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xfff3de, 2.15);
    sunLight.position.set(34, 42, 26);
    sunLight.castShadow = true;
    const initShadowSz = ultraMode ? 1536 : 1024;
    sunLight.shadow.mapSize.set(initShadowSz, initShadowSz);
    sunLight.shadow.camera.near = 6;
    sunLight.shadow.camera.far = 145;
    const dShadow = 36;
    sunLight.shadow.camera.left = -dShadow; sunLight.shadow.camera.right = dShadow;
    sunLight.shadow.camera.top = dShadow; sunLight.shadow.camera.bottom = -dShadow;
    sunLight.shadow.bias = -0.0003;
    sunLight.shadow.normalBias = 0.022;
    scene.add(sunLight);

    // Subtle cool counter-fill so shadow sides keep rich depth without washing out highlights
    const rimFillLight = new THREE.DirectionalLight(0xcbe2ff, 0.34);
    rimFillLight.position.set(-32, 24, -26);
    scene.add(rimFillLight);

    // ---------------- 8 ZONED ARCHITECTURAL INTERIOR NIGHT LIGHTS (Zero Extra Shadow Passes!) ----------------
    const interiorLightSpecs = [
      // Floor 1 (y = 2.95..3.10) — Warm Boutique 2800K-3000K + Clean 4200K Kitchen/Rehab
      {{ floor: 1, x: -7.8, y: 3.05, z: -1.0, color: 0xffcc7e, dist: 22, decay: 1.15, day: 0.08, sunset: 2.2, night: 4.4 }}, // G1 Lobby & G3 Smart Desk
      {{ floor: 1, x:  9.2, y: 3.05, z: -4.4, color: 0xffc673, dist: 24, decay: 1.15, day: 0.08, sunset: 2.6, night: 5.0 }}, // G2 Wellness Dining Hall
      {{ floor: 1, x: -4.2, y: 3.05, z: -8.5, color: 0xfff0d8, dist: 20, decay: 1.15, day: 0.06, sunset: 1.8, night: 3.8 }}, // G4 Rehab & G7 Kitchen
      {{ floor: 1, x: -7.2, y: 2.90, z:  8.2, color: 0xffbe68, dist: 20, decay: 1.15, day: 0.06, sunset: 2.0, night: 4.0 }}, // F1 South Bedrooms (West)
      {{ floor: 1, x:  7.2, y: 2.90, z:  8.2, color: 0xffbe68, dist: 20, decay: 1.15, day: 0.06, sunset: 2.0, night: 4.0 }}, // F1 South Bedrooms (East)
      // Floor 2 (y = 6.75..6.90) — Atrium + North & South Quiet Wings
      {{ floor: 2, x: -0.2, y: 6.85, z:  0.0, color: 0xffcc80, dist: 24, decay: 1.15, day: 0.08, sunset: 2.2, night: 4.4 }}, // U3 Care Desk, Lift & U4 Lounge
      {{ floor: 2, x:  0.0, y: 6.80, z: -8.2, color: 0xffc270, dist: 24, decay: 1.15, day: 0.06, sunset: 2.0, night: 4.0 }}, // F2 North Wing (7 rooms)
      {{ floor: 2, x:  0.0, y: 6.80, z:  8.2, color: 0xffc270, dist: 24, decay: 1.15, day: 0.06, sunset: 2.0, night: 4.0 }}, // F2 South Wing (7 rooms)
    ];
    const interiorLights = interiorLightSpecs.map(sp => {{
      const pt = new THREE.PointLight(sp.color, sp.day, sp.dist, sp.decay);
      pt.position.set(sp.x, sp.y, sp.z);
      pt.castShadow = false;
      pt.userData = sp;
      scene.add(pt);
      return pt;
    }});

    // Warm Ambient Interior Halo Sprites for Exterior Glass & Night Showcase
    const interiorHaloMats = [];
    const interiorHaloSprites = [];
    [
      {{ floor: 1, pos: [ 9.0, 2.5, -4.2], scale: 8.5 }},
      {{ floor: 1, pos: [-8.2, 2.5, -1.0], scale: 7.2 }},
      {{ floor: 2, pos: [10.6, 6.2,  0.0], scale: 6.2 }},
      {{ floor: 2, pos: [-10.8,6.2,  0.0], scale: 6.0 }},
    ].forEach(h => {{
      const hm = new THREE.SpriteMaterial({{
        map: glowTex, color: 0xffca78, transparent: true, opacity: 0.0,
        blending: THREE.AdditiveBlending, depthWrite: false
      }});
      const hs = new THREE.Sprite(hm);
      hs.position.set(...h.pos);
      hs.scale.set(h.scale, h.scale * 0.65, 1);
      hs.visible = false;
      hs.userData = {{ floor: h.floor }};
      scene.add(hs);
      interiorHaloMats.push(hm);
      interiorHaloSprites.push(hs);
    }});

    const porticoLight = new THREE.PointLight(0xffcf87, 0.14, 34, 1.35);
    porticoLight.position.set(-22.0, 3.8, -2.5);
    scene.add(porticoLight);

    const gardenLight = new THREE.PointLight(0x88e6d8, 0.14, 34, 1.35);
    gardenLight.position.set(21.2, 3.0, 2.5);
    scene.add(gardenLight);

    // ---------------- GROUND (Strictly West of Expanded Lake Seawall x <= +45.0!) ----------------
    const groundLand = new THREE.Mesh(
      new THREE.PlaneGeometry(240, 240),
      new THREE.MeshStandardMaterial({{ color: 0x6f966a, roughness: 0.92 }})
    );
    groundLand.rotation.x = -Math.PI / 2;
    groundLand.position.set(-75.0, -0.14, 0);
    groundLand.receiveShadow = true;
    scene.add(groundLand);

    const lakeBed = new THREE.Mesh(
      new THREE.PlaneGeometry(140, 240),
      new THREE.MeshStandardMaterial({{ color: 0x132b2f, roughness: 0.95 }})
    );
    lakeBed.rotation.x = -Math.PI / 2;
    lakeBed.position.set(115.0, -0.85, 0);
    scene.add(lakeBed);

    // ---------------- BUENG KAEN NAKHON WATERFRONT PROMENADE, SEAWALL, PIER & SHADER LAKE ----------------
    const prom = new THREE.Mesh(
      new THREE.BoxGeometry(6.5, 0.20, 210),
      new THREE.MeshStandardMaterial({{ color: 0xdfd6c5, roughness: 0.85 }})
    );
    prom.position.set(41.75, -0.04, 0);
    prom.receiveShadow = true;
    scene.add(prom);

    const seawallMat = new THREE.MeshStandardMaterial({{ color: 0x878075, roughness: 0.88 }});
    const seawall = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.85, 210), seawallMat);
    seawall.position.set(45.02, -0.26, 0);
    seawall.receiveShadow = true;
    scene.add(seawall);

    const railMetal = new THREE.MeshStandardMaterial({{ color: 0x26322f, roughness: 0.5, metalness: 0.4 }});
    const railWood = new THREE.MeshStandardMaterial({{ color: 0x73492b, roughness: 0.55 }});
    const railTopN = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.08, 100), railWood);
    railTopN.position.set(44.80, 0.88, -52.2); scene.add(railTopN);
    const railTopS = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.08, 100), railWood);
    railTopS.position.set(44.80, 0.88,  52.2); scene.add(railTopS);

    const postCoords = [];
    for (let pz = -100; pz <= 100; pz += 4.0) {{
      if (Math.abs(pz) < 2.3) continue;
      postCoords.push([44.80, 0.44, pz]);
    }}
    const postInst = new THREE.InstancedMesh(new THREE.BoxGeometry(0.08, 0.88, 0.08), railMetal, postCoords.length);
    const dummy = new THREE.Object3D();
    postCoords.forEach((p, i) => {{ dummy.position.set(...p); dummy.rotation.set(0,0,0); dummy.scale.set(1,1,1); dummy.updateMatrix(); postInst.setMatrixAt(i, dummy.matrix); }});
    postInst.instanceMatrix.needsUpdate = true;
    scene.add(postInst);

    // Wooden Viewing Pier extending into Bueng Kaen Nakhon (x = 45.0..54.4)
    const pierDeck = new THREE.Mesh(new THREE.BoxGeometry(9.4, 0.16, 4.4), railWood);
    pierDeck.position.set(49.7, 0.12, 0); pierDeck.castShadow = true; pierDeck.receiveShadow = true; scene.add(pierDeck);
    for (const px of [46.7, 49.7, 53.3]) {{
      for (const pz of [-1.95, 1.95]) {{
        const pil = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.35, 8), railMetal);
        pil.position.set(px, -0.45, pz); scene.add(pil);
      }}
    }}
    const pierRailL = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.08, 0.08), railWood);
    pierRailL.position.set(49.7, 0.88, -2.12); scene.add(pierRailL);
    const pierRailR = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.08, 0.08), railWood);
    pierRailR.position.set(49.7, 0.88,  2.12); scene.add(pierRailR);
    [-14, -6.0, 6.0, 14].forEach(bz => {{
      const bSeat = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.12, 1.8), railWood);
      bSeat.position.set(43.3, 0.48, bz); bSeat.castShadow = true; scene.add(bSeat);
    }});

    // Animated GLSL Shader Lake (Bueng Kaen Nakhon: x = 45.0..165)
    const waterUniforms = {{
      uTime: {{ value: 0.0 }},
      uShallowColor: {{ value: new THREE.Color(0x3a949e) }},
      uDeepColor: {{ value: new THREE.Color(0x1b5968) }},
      uSkyColor: {{ value: new THREE.Color(0x9bd2f2) }},
      uSunDir: {{ value: new THREE.Vector3(0.55, 0.65, 0.45).normalize() }},
      uSunColor: {{ value: new THREE.Color(0xfff5d8) }},
      uShoreX: {{ value: 45.0 }},
    }};
    const lakeShaderMat = new THREE.ShaderMaterial({{
      uniforms: waterUniforms,
      vertexShader: `varying vec3 vWPos; void main() {{ vec4 wp = modelMatrix * vec4(position, 1.0); vWPos = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }}`,
      fragmentShader: `uniform float uTime; uniform vec3 uShallowColor; uniform vec3 uDeepColor;
        uniform vec3 uSkyColor; uniform vec3 uSunDir; uniform vec3 uSunColor; uniform float uShoreX;
        varying vec3 vWPos;
        void main() {{
          vec2 p = vWPos.xz;
          float ph1 = dot(p, vec2(0.46, 0.27)) + uTime * 1.15;
          float ph2 = dot(p, vec2(-0.29, 0.58)) - uTime * 0.92;
          float ph3 = dot(p, vec2(0.21, -0.44)) + uTime * 1.48;
          float nx = cos(ph1) * 0.032 - cos(ph2) * 0.024 + cos(ph3) * 0.018;
          float nz = sin(ph1) * 0.026 + cos(ph2) * 0.030 - cos(ph3) * 0.020;
          vec3 N = normalize(vec3(nx, 1.0, nz));
          vec3 V = normalize(cameraPosition - vWPos);
          float fresnel = pow(1.0 - clamp(dot(N, V), 0.0, 1.0), 3.2);
          float shoreDist = clamp((vWPos.x - uShoreX) / 22.0, 0.0, 1.0);
          vec3 waterCol = mix(uShallowColor, uDeepColor, shoreDist);
          waterCol = mix(waterCol, uSkyColor, clamp(fresnel * 0.62, 0.0, 0.70));
          vec3 H = normalize(normalize(uSunDir) + V);
          float spec = pow(max(dot(N, H), 0.0), 48.0);
          waterCol += uSunColor * spec * 0.55;
          float foamZone = 1.0 - smoothstep(0.0, 1.25, abs(vWPos.x - uShoreX - 0.35 + sin(p.y * 0.55 + uTime * 1.4) * 0.25));
          waterCol = mix(waterCol, vec3(0.88, 0.96, 0.98), foamZone * 0.42);
          gl_FragColor = vec4(waterCol, 1.0);
        }}`
    }});
    const lake = new THREE.Mesh(new THREE.PlaneGeometry(124, 210, 1, 1), lakeShaderMat);
    lake.rotation.x = -Math.PI / 2;
    lake.position.set(107.0, -0.10, 0);
    scene.add(lake);

    const lotusCoords = [
      [46.9, -4.8], [48.1, -5.6], [49.0, -4.1], [50.7, -5.2], [52.3, -3.9], [53.7, -4.7],
      [47.3,  4.4], [48.6,  5.3], [50.0,  3.8], [51.5,  5.0], [52.9,  4.2], [54.6,  5.6],
      [46.7, -11.5], [48.0, -12.4], [47.0, 11.2], [48.3, 12.2]
    ];
    const lotusPadInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.45, 0.45, 0.03, 10), new THREE.MeshStandardMaterial({{ color: 0x357a4f, roughness: 0.75 }}), lotusCoords.length);
    const lotusFlowerInst = new THREE.InstancedMesh(new THREE.ConeGeometry(0.15, 0.22, 6), new THREE.MeshStandardMaterial({{ color: 0xf2a7b8, roughness: 0.5 }}), lotusCoords.length);
    lotusCoords.forEach((lc, i) => {{
      dummy.position.set(lc[0], -0.08, lc[1]); dummy.rotation.set(0, i * 0.7, 0); dummy.scale.set(0.85 + (i % 3) * 0.2, 1, 0.85 + (i % 3) * 0.2); dummy.updateMatrix();
      lotusPadInst.setMatrixAt(i, dummy.matrix);
      dummy.position.set(lc[0] + 0.08, 0.02, lc[1] - 0.05); dummy.rotation.set(Math.PI, 0, 0); dummy.scale.set(1,1,1); dummy.updateMatrix();
      lotusFlowerInst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(lotusPadInst);
    scene.add(lotusFlowerInst);

    // ---------------- CONNECTED KHON KAEN ROADS FRAMING EXPANDED 56x34m COMPOUND ----------------
    const roadMat = new THREE.MeshStandardMaterial({{ color: 0x373c3f, roughness: 0.88 }});
    const addRoad = (w, d, x, z) => {{
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, d), roadMat);
      m.position.set(x, -0.09, z);
      m.receiveShadow = true;
      scene.add(m);
    }};
    addRoad(10.0, 210, -36.5, 0);        // West Avenue (x: -41.5..-31.5)
    addRoad(8.0,  210,  34.5, 0);        // Lakeside Road (x: +30.5..+38.5)
    addRoad(62.0, 9.0,  -0.5, -25.5);    // North Ave Central (x: -31.5..+30.5)
    addRoad(68.5, 9.0, -75.75, -25.5);   // North Ave West (x: -110..-41.5)
    addRoad(62.0, 9.0,  -0.5,  25.5);    // South Ave Central (x: -31.5..+30.5)
    addRoad(68.5, 9.0, -75.75,  25.5);   // South Ave West (x: -110..-41.5)

    const rGateApron = new THREE.Mesh(new THREE.BoxGeometry(4.0, 0.084, 9.4), roadMat);
    rGateApron.position.set(-29.55, -0.088, 0); rGateApron.receiveShadow = true; scene.add(rGateApron);

    const walkMat = new THREE.MeshStandardMaterial({{ color: 0xd8d0c0, roughness: 0.85 }});
    const addWalk = (w, d, x, z) => {{
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.14, d), walkMat);
      m.position.set(x, -0.05, z); m.receiveShadow = true; scene.add(m);
    }};
    addWalk(62.0, 4.0, -0.5, -19.0);
    addWalk(62.0, 4.0, -0.5,  19.0);
    addWalk(3.5, 12.4, -29.75, -10.8);
    addWalk(3.5, 12.4, -29.75,  10.8);
    addWalk(2.5, 34.0,  29.25,  0.0);

    const dashMats = [];
    for (let z = -96; z <= 96; z += 7.5) {{
      if (Math.abs(z + 25.5) < 7.0 || Math.abs(z - 25.5) < 7.0) continue;
      dashMats.push([-36.5, z, 0]);
      dashMats.push([ 34.5, z, 0]);
    }}
    for (let x = -102; x <= 25; x += 7.5) {{
      if (Math.abs(x + 36.5) < 7.5 || x > 28.5) continue;
      dashMats.push([x, -25.5, Math.PI / 2]);
      dashMats.push([x,  25.5, Math.PI / 2]);
    }}
    const dashColorMat = new THREE.MeshBasicMaterial({{ color: 0xf7f2e4 }});
    const dashInst = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.26, 3.2), dashColorMat, dashMats.length);
    dashMats.forEach((dm, i) => {{
      dummy.position.set(dm[0], -0.047, dm[1]);
      dummy.rotation.set(-Math.PI / 2, 0, dm[2]);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      dashInst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(dashInst);

    const zebraTransforms = [];
    function pushZebra(cx, cz, horiz) {{
      for (let s = -3.0; s <= 3.0; s += 1.2) {{
        zebraTransforms.push([
          horiz ? cx : cx + s,
          horiz ? cz + s : cz,
          horiz ? 2.4 : 0.62,
          horiz ? 0.62 : 2.4
        ]);
      }}
    }}
    [[-36.5, -25.5], [-36.5, 25.5]].forEach(([ix, iz]) => {{
      pushZebra(ix, iz - 6.0, false); pushZebra(ix, iz + 6.0, false);
      pushZebra(ix - 6.4, iz, true);  pushZebra(ix + 6.4, iz, true);
    }});
    [[34.5, -25.5], [34.5, 25.5]].forEach(([ix, iz]) => {{
      pushZebra(ix, iz - 6.0, false); pushZebra(ix, iz + 6.0, false);
      pushZebra(ix - 5.4, iz, true);
    }});
    const zebraInst = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), dashColorMat, zebraTransforms.length);
    zebraTransforms.forEach((zb, i) => {{
      dummy.position.set(zb[0], -0.046, zb[1]);
      dummy.rotation.set(-Math.PI / 2, 0, 0);
      dummy.scale.set(zb[2], zb[3], 1);
      dummy.updateMatrix();
      zebraInst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(zebraInst);

    // ---------------- INSTANCED LAND-ONLY KHON KAEN NEIGHBORHOOD (Shifted cleanly outside expanded roads!) ----------------
    const cityWallPalette = [0xe8dfd0, 0xd8cdb9, 0xcdc4b6, 0xc4ccc4, 0xdcc6b2];
    const cityRoofPalette = [0x6e4738, 0x3a5449, 0x5c534a];
    const cityWinMat = new THREE.MeshStandardMaterial({{ color: 0x7a9aa8, emissive: 0xffb357, emissiveIntensity: 0.0, roughness: 0.2, metalness: 0.2 }});

    const cityLayout = [
      [-52, -8, 12, 8.6, 13],  [-53, 10, 13, 11.0, 13], [-52, 43, 13, 8.2, 12],
      [-70, -43, 14, 14, 14],  [-72, -2, 16, 18.0, 16], [-70, 45, 14, 11.5, 14],
      [-52, -44, 13, 13, 12],  [-14, -43, 13, 9.6, 11], [6, -44, 15, 12.2, 11],
      [21, -58, 12, 8.5, 11],  [-12, 43, 14, 9.0, 11],  [8, 44, 12, 11.2, 11],
      [21, 58, 12, 8.2, 11],   [-88, 8, 16, 22, 16],    [-88, -45, 15, 15, 14],
      [-88, 46, 15, 14, 14]
    ];
    const cityBoxGeo = new THREE.BoxGeometry(1, 1, 1);
    const cityBodyInst = new THREE.InstancedMesh(cityBoxGeo, new THREE.MeshStandardMaterial({{ color: 0xffffff, roughness: 0.82 }}), cityLayout.length);
    const cityRoofInst = new THREE.InstancedMesh(cityBoxGeo, new THREE.MeshStandardMaterial({{ color: 0xffffff, roughness: 0.72 }}), cityLayout.length);
    const cityCanopyInst = new THREE.InstancedMesh(cityBoxGeo, new THREE.MeshStandardMaterial({{ color: 0xffffff, roughness: 0.72 }}), cityLayout.length);
    const cityAcInst = new THREE.InstancedMesh(cityBoxGeo, new THREE.MeshStandardMaterial({{ color: 0xbcc2c4, roughness: 0.6 }}), cityLayout.length);
    cityBodyInst.receiveShadow = true;

    const cityWinItems = [];
    const tmpCol = new THREE.Color();
    cityLayout.forEach(([bx, bz, bw, bh, bd], idx) => {{
      dummy.rotation.set(0, 0, 0);
      dummy.position.set(bx, -0.1 + bh * 0.5, bz); dummy.scale.set(bw, bh, bd); dummy.updateMatrix();
      cityBodyInst.setMatrixAt(idx, dummy.matrix);
      cityBodyInst.setColorAt(idx, tmpCol.setHex(cityWallPalette[idx % cityWallPalette.length]));

      dummy.position.set(bx, -0.1 + bh + 0.21, bz); dummy.scale.set(bw + 0.55, 0.42, bd + 0.55); dummy.updateMatrix();
      cityRoofInst.setMatrixAt(idx, dummy.matrix);
      cityRoofInst.setColorAt(idx, tmpCol.setHex(cityRoofPalette[idx % cityRoofPalette.length]));

      dummy.position.set(bx, -0.1 + 3.1, bz); dummy.scale.set(bw + 0.8, 0.18, bd + 0.8); dummy.updateMatrix();
      cityCanopyInst.setMatrixAt(idx, dummy.matrix);
      cityCanopyInst.setColorAt(idx, tmpCol.setHex(cityRoofPalette[(idx + 1) % cityRoofPalette.length]));

      dummy.position.set(bx + bw * 0.2, -0.1 + bh + 0.8, bz); dummy.scale.set(1.4, 0.8, 1.4); dummy.updateMatrix();
      cityAcInst.setMatrixAt(idx, dummy.matrix);

      const floors = Math.max(1, Math.floor((bh - 1.5) / 3.2));
      for (let f = 0; f < floors; f++) {{
        const wy = 1.9 + f * 3.1 - 0.1;
        cityWinItems.push([bx, wy, bz, bw + 0.10, 0.88, bd * 0.72]);
        cityWinItems.push([bx, wy, bz, bw * 0.72, 0.88, bd + 0.10]);
      }}
    }});
    cityBodyInst.instanceMatrix.needsUpdate = true; if (cityBodyInst.instanceColor) cityBodyInst.instanceColor.needsUpdate = true;
    cityRoofInst.instanceMatrix.needsUpdate = true; if (cityRoofInst.instanceColor) cityRoofInst.instanceColor.needsUpdate = true;
    cityCanopyInst.instanceMatrix.needsUpdate = true; if (cityCanopyInst.instanceColor) cityCanopyInst.instanceColor.needsUpdate = true;
    cityAcInst.instanceMatrix.needsUpdate = true;
    scene.add(cityBodyInst); scene.add(cityRoofInst); scene.add(cityCanopyInst); scene.add(cityAcInst);
    [cityBodyInst, cityRoofInst, cityCanopyInst, cityAcInst].forEach(im => {{ im.updateMatrix(); im.matrixAutoUpdate = false; }});

    const cityWinInst = new THREE.InstancedMesh(cityBoxGeo, cityWinMat, cityWinItems.length);
    cityWinItems.forEach((wi, i) => {{
      dummy.position.set(wi[0], wi[1], wi[2]); dummy.rotation.set(0,0,0); dummy.scale.set(wi[3], wi[4], wi[5]); dummy.updateMatrix();
      cityWinInst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(cityWinInst);

    // ---------------- INSTANCED TREES & ILLUMINATED LAMP POSTS + HALO SPRITES ----------------
    const treeCoords = [
      [-29.2, -14.6], [-29.2, 14.6], [26.2, -14.2], [26.2, 14.2],
      [29.2, -13.0], [29.2, 13.0],
      [40.2, -32], [40.2, -12], [40.2, 12], [40.2, 32],
      [-43.5, -14], [-43.5, 4], [-43.5, 16], [4, -32.5], [18, -32.5], [4, 32.5], [18, 32.5]
    ];
    const treeTrunkInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.18, 0.28, 2.1, 7), new THREE.MeshStandardMaterial({{ color: 0x6b4f35, roughness: 0.9 }}), treeCoords.length);
    const treeLeafMat = new THREE.MeshStandardMaterial({{ color: 0x357853, roughness: 0.82 }});
    const treeLeaf1Inst = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1.45, 1), treeLeafMat, treeCoords.length);
    const treeLeaf2Inst = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1.02, 1), treeLeafMat, treeCoords.length);
    treeTrunkInst.castShadow = true;
    treeLeaf1Inst.castShadow = true;
    treeCoords.forEach((tc, i) => {{
      const sc = 0.92 + (i % 3) * 0.16;
      dummy.rotation.set(0, i * 0.8, 0);
      dummy.position.set(tc[0], -0.1 + 1.05 * sc, tc[1]); dummy.scale.set(sc, sc, sc); dummy.updateMatrix();
      treeTrunkInst.setMatrixAt(i, dummy.matrix);
      dummy.position.set(tc[0], -0.1 + 2.65 * sc, tc[1]); dummy.scale.set(sc, sc, sc); dummy.updateMatrix();
      treeLeaf1Inst.setMatrixAt(i, dummy.matrix);
      dummy.position.set(tc[0] + 0.55 * sc, -0.1 + 3.35 * sc, tc[1] + 0.3 * sc); dummy.scale.set(sc, sc, sc); dummy.updateMatrix();
      treeLeaf2Inst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(treeTrunkInst);
    scene.add(treeLeaf1Inst);
    scene.add(treeLeaf2Inst);
    [treeTrunkInst, treeLeaf1Inst, treeLeaf2Inst].forEach(im => {{ im.updateMatrix(); im.matrixAutoUpdate = false; }});

    const lampCoords = [
      // Compound Garden & Courtyard Lanterns
      [-26.5, -14.0], [-26.5, 14.0], [16.5, -14.5], [16.5, 14.5], [26.4, -14.5], [26.4, 14.5],
      // Waterfront Promenade & Street Lamps
      [40.8, -20], [40.8, -6.5], [40.8, 6.5], [40.8, 20],
      [-31.2, -17], [-31.2, 17], [-8, -19.2], [12, -19.2], [-8, 19.2], [12, 19.2],
      // Pier Corner Lanterns
      [53.8, -2.0], [53.8, 2.0]
    ];
    const lampPoleInst = new THREE.InstancedMesh(
      new THREE.CylinderGeometry(0.07, 0.09, 3.8, 6),
      new THREE.MeshStandardMaterial({{ color: 0x1d2b27, metalness: 0.5 }}),
      lampCoords.length
    );
    const sharedLampBulbMat = new THREE.MeshStandardMaterial({{ color: 0xfff0c8, emissive: 0xffb347, emissiveIntensity: 0.25 }});
    const lampBulbInst = new THREE.InstancedMesh(new THREE.SphereGeometry(0.24, 10, 8), sharedLampBulbMat, lampCoords.length);
    const lanternHalos = [];
    const lanternHaloSprites = [];
    lampCoords.forEach((lp, i) => {{
      const isPier = lp[0] > 45;
      const baseH = isPier ? 0.12 : -0.05;
      const h = isPier ? 1.45 : 3.8;
      dummy.rotation.set(0, 0, 0);
      dummy.position.set(lp[0], baseH + h * 0.5, lp[1]); dummy.scale.set(1, h / 3.8, 1); dummy.updateMatrix();
      lampPoleInst.setMatrixAt(i, dummy.matrix);
      const gy = baseH + h + 0.12;
      dummy.position.set(lp[0], gy, lp[1]); dummy.scale.set(1, 1, 1); dummy.updateMatrix();
      lampBulbInst.setMatrixAt(i, dummy.matrix);

      const spMat = new THREE.SpriteMaterial({{
        map: glowTex, color: 0xffca7a, transparent: true, opacity: 0.0,
        blending: THREE.AdditiveBlending, depthWrite: false
      }});
      const sp = new THREE.Sprite(spMat);
      sp.position.set(lp[0], gy, lp[1]);
      sp.scale.set(3.4, 3.4, 1);
      sp.visible = false;
      scene.add(sp);
      lanternHalos.push(spMat);
      lanternHaloSprites.push(sp);
    }});
    scene.add(lampPoleInst);
    scene.add(lampBulbInst);
    [lampPoleInst, lampBulbInst].forEach(im => {{ im.updateMatrix(); im.matrixAutoUpdate = false; }});

    // ---------------- INSTANCED HIGH-ALTITUDE CLOUDS (18 puffs -> 1 draw call!) ----------------
    const clouds = [];
    const cloudMat = new THREE.MeshStandardMaterial({{ color: 0xffffff, roughness: 0.95, transparent: true, opacity: 0.88 }});
    const cloudInst = new THREE.InstancedMesh(new THREE.SphereGeometry(2.8, 8, 8), cloudMat, 18);
    for (let i = 0; i < 6; i++) {{
      clouds.push({{
        x: -75 + i * 32, y: 50 + (i % 3) * 6, z: -60 + (i % 4) * 38,
        speed: 0.42 + (i % 3) * 0.16
      }});
    }}
    scene.add(cloudInst);

    // ---------------- FULL LIVING WORLD: 34 WORKING NPCS + DYNAMIC PARKING/BARRIER + 6 FAUNA GROUPS ----------------
    const carHeadMat = new THREE.MeshStandardMaterial({{ color: 0xfff8dc, emissive: 0xffdf8e, emissiveIntensity: 0.3 }});
    const carTailMat = new THREE.MeshStandardMaterial({{ color: 0xaa2222, emissive: 0xff3322, emissiveIntensity: 0.35 }});
    const carHeadHalos = [];
    const carHeadHaloSprites = [];
    const livingWorld = createAunjaiLivingWorld({{
      THREE, scene, glowTex, dummy, carHeadMat, carTailMat, carHeadHalos, carHeadHaloSprites
    }});
    const {{ elevPairGrp, elevCaregiver, staffF2Desk }} = livingWorld;
    window.__aunjaiLivingStats = livingWorld.stats;

    // ---------------- DYNAMIC ELEVATOR LED FLOOR DISPLAYS (F1 & F2) ----------------
    const liftLedCanvas = document.createElement('canvas');
    liftLedCanvas.width = 256; liftLedCanvas.height = 96;
    const liftLedCtx = liftLedCanvas.getContext('2d');
    const liftLedTex = new THREE.CanvasTexture(liftLedCanvas);
    liftLedTex.colorSpace = THREE.SRGBColorSpace;
    let lastLiftLedKey = '';
    function updateLiftLED(text, colorHex) {{
      const key = text + colorHex;
      if (key === lastLiftLedKey) return;
      lastLiftLedKey = key;
      liftLedCtx.fillStyle = '#0B1614';
      liftLedCtx.fillRect(0, 0, 256, 96);
      liftLedCtx.strokeStyle = '#D9A76A';
      liftLedCtx.lineWidth = 5;
      liftLedCtx.strokeRect(4, 4, 248, 88);
      liftLedCtx.fillStyle = colorHex;
      liftLedCtx.font = '800 50px "JetBrains Mono", monospace';
      liftLedCtx.textAlign = 'center';
      liftLedCtx.textBaseline = 'middle';
      liftLedCtx.fillText(text, 128, 51);
      liftLedTex.needsUpdate = true;
    }}
    updateLiftLED('1 ●', '#9EE0BE');
    const liftLedMat = new THREE.MeshBasicMaterial({{ map: liftLedTex }});
    const ledF1Mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.32), liftLedMat);
    ledF1Mesh.position.set(0.0, 0.35 + 2.52, 1.50);
    scene.add(ledF1Mesh);
    const ledF2Mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.32), liftLedMat);
    ledF2Mesh.position.set(0.0, 4.20 + 2.52, 1.50);
    scene.add(ledF2Mesh);

    // ---------------- UPGRADED FOUNTAIN SHADER + 64 MULTI-ARC WATER JETS + POND LOTUSES + SALA LANTERN ----------------
    const fx = 21.2, fz = 6.2;
    const fountainPondUniforms = {{ uTime: {{ value: 0.0 }} }};
    const fountainPondMat = new THREE.ShaderMaterial({{
      uniforms: fountainPondUniforms,
      transparent: true,
      vertexShader: `varying vec2 vUv; void main() {{ vUv = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }}`,
      fragmentShader: `uniform float uTime; varying vec2 vUv;
        void main() {{
          float r = length(vUv);
          float w1 = 0.5 + 0.5 * sin(r * 26.0 - uTime * 5.6);
          float w2 = 0.5 + 0.5 * sin(r * 14.0 - uTime * 3.4 + 1.5);
          vec3 baseCol = mix(vec3(0.18, 0.66, 0.76), vec3(0.32, 0.80, 0.86), 1.0 - smoothstep(0.0, 1.0, r));
          vec3 col = mix(baseCol, vec3(0.84, 0.98, 1.0), (w1 * 0.35 + w2 * 0.22) * (1.0 - smoothstep(0.25, 1.0, r)));
          gl_FragColor = vec4(col, 0.86);
        }}`
    }});
    const fountainPondDisc = new THREE.Mesh(new THREE.CircleGeometry(2.24, 24), fountainPondMat);
    fountainPondDisc.rotation.x = -Math.PI / 2;
    fountainPondDisc.position.set(fx, 0.445, fz);
    scene.add(fountainPondDisc);

    // 64 Instanced Graceful 2-Tier Parabolic Fountain Droplets (1 Draw Call, NO stiff cylinder plume!)
    const dropCount = 64;
    const dropMat = new THREE.MeshStandardMaterial({{ color: 0xebfcff, emissive: 0x7ae8f8, emissiveIntensity: 0.72, roughness: 0.05, transparent: true, opacity: 0.90 }});
    const dropInst = new THREE.InstancedMesh(new THREE.SphereGeometry(0.072, 6, 6), dropMat, dropCount);
    const fountainDrops = [];
    for (let i = 0; i < dropCount; i++) {{
      const tier = i < 20 ? 0 : (i < 42 ? 1 : 2);
      const countInTier = tier === 0 ? 20 : 22;
      const idxInTier = tier === 0 ? i : (tier === 1 ? i - 20 : i - 42);
      fountainDrops.push({{
        tier,
        angle: (idxInTier / countInTier) * Math.PI * 2 + tier * 0.35,
        phase: (idxInTier % 5) / 5.0
      }});
    }}
    scene.add(dropInst);

    // 6 Floating Miniature Lotus Pads & Pink Blossoms inside the Octagonal Fountain Basin!
    const pondLotusAngles = [0.3, 1.35, 2.4, 3.45, 4.5, 5.55];
    const pondPadInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.24, 0.24, 0.025, 10), new THREE.MeshStandardMaterial({{ color: 0x357a4f, roughness: 0.7 }}), pondLotusAngles.length);
    const pondFlwInst = new THREE.InstancedMesh(new THREE.ConeGeometry(0.09, 0.14, 6), new THREE.MeshStandardMaterial({{ color: 0xf4a8bc, roughness: 0.45 }}), pondLotusAngles.length);
    pondLotusAngles.forEach((ang, i) => {{
      const r = 1.62 + (i % 2) * 0.24;
      const lx = fx + Math.cos(ang) * r;
      const lz = fz + Math.sin(ang) * r;
      dummy.position.set(lx, 0.46, lz); dummy.rotation.set(0, ang, 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix();
      pondPadInst.setMatrixAt(i, dummy.matrix);
      dummy.position.set(lx + 0.03, 0.52, lz - 0.02); dummy.rotation.set(Math.PI, 0, 0); dummy.updateMatrix();
      pondFlwInst.setMatrixAt(i, dummy.matrix);
    }});
    scene.add(pondPadInst);
    scene.add(pondFlwInst);

    // Fountain Underwater Glow Halo & Sala Warm Hanging Lantern Halo (illuminated in Sunset/Night!)
    const fountainGlowMat = new THREE.SpriteMaterial({{
      map: glowTex, color: 0x56e4f2, transparent: true, opacity: 0.18,
      blending: THREE.AdditiveBlending, depthWrite: false
    }});
    const fountainGlowSprite = new THREE.Sprite(fountainGlowMat);
    fountainGlowSprite.position.set(fx, 0.85, fz);
    fountainGlowSprite.scale.set(5.4, 3.6, 1);
    scene.add(fountainGlowSprite);

    const salaLanternHaloMat = new THREE.SpriteMaterial({{
      map: glowTex, color: 0xffce7a, transparent: true, opacity: 0.15,
      blending: THREE.AdditiveBlending, depthWrite: false
    }});
    const salaLanternHalo = new THREE.Sprite(salaLanternHaloMat);
    salaLanternHalo.position.set(21.2, 2.74, -6.8);
    salaLanternHalo.scale.set(3.8, 3.8, 1);
    scene.add(salaLanternHalo);

    const rippleMat1 = new THREE.MeshBasicMaterial({{ color: 0xe6fbff, transparent: true, opacity: 0.65, side: THREE.DoubleSide }});
    const rippleMat2 = new THREE.MeshBasicMaterial({{ color: 0xe6fbff, transparent: true, opacity: 0.55, side: THREE.DoubleSide }});
    const ripple1 = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.56, 24), rippleMat1);
    ripple1.rotation.x = -Math.PI / 2; ripple1.position.set(fx, 0.458, fz); scene.add(ripple1);
    const ripple2 = new THREE.Mesh(new THREE.RingGeometry(0.45, 0.56, 24), rippleMat2);
    ripple2.rotation.x = -Math.PI / 2; ripple2.position.set(fx, 0.458, fz); scene.add(ripple2);

    // ---------------- LAYER-AWARE 3D ZONE PINS WITH LEADER STEMS (ZERO OVERLAP · OFF BY DEFAULT) ----------------
    const zonePinsGroup = new THREE.Group();
    zonePinsGroup.visible = false;
    const pinsByMode = {{
      exterior: new THREE.Group(),
      f1: new THREE.Group(),
      f2: new THREE.Group(),
      lift_cut: new THREE.Group()
    }};
    Object.values(pinsByMode).forEach(g => {{ g.visible = false; zonePinsGroup.add(g); }});
    const pinStemMat = new THREE.MeshBasicMaterial({{ color: 0xd9a76a }});
    const pinDotGeo = new THREE.SphereGeometry(0.11, 8, 6);

    function makePinMarker(text, x, y, z, anchorY, bgHex = '#14332B', isExterior = false) {{
      const holder = new THREE.Group();
      const c = document.createElement('canvas');
      c.width = 560; c.height = 104;
      const ctx = c.getContext('2d');
      ctx.fillStyle = bgHex;
      ctx.beginPath();
      ctx.roundRect(6, 6, 548, 92, 20);
      ctx.fill();
      ctx.strokeStyle = '#F0C584';
      ctx.lineWidth = 5;
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(36, 52, 10, 0, Math.PI * 2);
      ctx.fillStyle = '#F2C67E';
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.font = '800 35px "IBM Plex Sans Thai", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, 294, 53);
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({{ map: tex, transparent: true, depthTest: false }}));
      sp.position.set(x, y, z);
      sp.scale.set(isExterior ? 5.6 : 5.0, isExterior ? 1.04 : 0.93, 1);
      sp.renderOrder = 999;
      holder.add(sp);

      // Sleek vertical leader stem + floor anchor dot pointing to exact zone!
      const stemH = Math.max(0.4, (y - 0.36) - anchorY);
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, stemH, 6), pinStemMat);
      stem.position.set(x, anchorY + stemH * 0.5, z);
      holder.add(stem);
      const dot = new THREE.Mesh(pinDotGeo, pinStemMat);
      dot.position.set(x, anchorY + 0.06, z);
      holder.add(dot);
      return holder;
    }}

    // 1. FLOOR 1 ONLY PINS (Clean Floor 1 height y=2.6..3.1, zero overlap!)
    [
      ['G1 โถงต้อนรับ',              -11.2, 2.75,  0.9, 0.40, '#14332B'],
      ['G3 Smart Desk 24 ชม.',        -4.9, 2.75,  0.4, 0.40, '#A8472A'],
      ['G4 ห้องกายภาพ (บาร์คู่)',      -9.6, 2.75, -8.8, 0.40, '#14332B'],
      ['G7 หลังบ้าน · ประตูเหนือ',     -0.3, 2.80, -9.6, 0.40, '#45413C'],
      ['G8-WC ห้องน้ำกลาง UD',          0.5, 2.55, -3.7, 0.40, '#245F55'],
      ['G8 ลิฟต์ & บันได',              1.4, 3.15,  1.2, 0.40, '#855B24'],
      ['G2 โถง Wellness 100 ตร.ม.',     9.6, 2.75, -4.6, 0.40, '#1E4D3D'],
      ['ชั้น 1: 7 ห้อง (10 เตียง)',     0.0, 2.65, 10.2, 0.40, '#14332B'],
    ].forEach(([lbl, px, py, pz, ay, bg]) => pinsByMode.f1.add(makePinMarker(lbl, px, py, pz, ay, bg, false)));

    // 2. FLOOR 2 ONLY PINS (Clean Floor 2 height y=6.5..6.9!)
    [
      ['U3 Care Desk ชั้น 2 + ห้องผ้า', -11.4, 6.60,  0.0, 4.25, '#A8472A'],
      ['U5 ลิฟต์กลาง & โถงบันได',         1.4, 6.85,  0.2, 4.25, '#855B24'],
      ['U4 มุมหนังสือ & มุมชงชา',        10.8, 6.60,  0.0, 4.25, '#1E4D3D'],
      ['ปีกเหนือชั้น 2: 7 ห้อง (10 เตียง)', 0.0, 6.60, -8.8, 4.25, '#2A5947'],
      ['ปีกใต้ชั้น 2: 7 ห้อง (10 เตียง)',   0.0, 6.60,  8.8, 4.25, '#2A5947'],
    ].forEach(([lbl, px, py, pz, ay, bg]) => pinsByMode.f2.add(makePinMarker(lbl, px, py, pz, ay, bg, false)));

    // 3. LIFT FOCUS (2-Story X-Ray Core Only!)
    [
      ['G8 ประตูลิฟต์ชั้น 1',           -2.9, 2.35,  1.6, 0.40, '#14332B'],
      ['U5 ประตูลิฟต์ชั้น 2',           -2.9, 6.25,  1.6, 4.25, '#855B24'],
      ['บันไดหลัก / หนีไฟ U-Turn',       4.9, 3.65,  0.2, 0.40, '#4A4640'],
    ].forEach(([lbl, px, py, pz, ay, bg]) => pinsByMode.lift_cut.add(makePinMarker(lbl, px, py, pz, ay, bg, false)));

    // 4. EXTERIOR & GARDEN LANDMARKS ONLY!
    [
      ['โซน A · ประตู / ป้อม รปภ.',     -24.8, 5.20,  1.5, 0.15, '#14332B'],
      ['โซน B · อาคาร 2 ชั้น (30 เตียง)', 0.0,13.40,  0.0, 9.80, '#14332B'],
      ['ประตูบริการทิศเหนือ (G7)',       -0.3, 3.30,-16.6, 0.15, '#45413C'],
      ['ศาลาไทยโมเดิร์น + ทางลาด UD',    21.2, 6.30, -6.8, 3.40, '#73492B'],
      ['บ่อน้ำพุบัวแปดเหลี่ยม (SE)',     21.2, 3.70,  6.2, 1.80, '#1B5968'],
      ['ท่าน้ำไม้ & บึงแก่นนคร',         49.5, 2.90,  0.0, 0.20, '#1B5968'],
    ].forEach(([lbl, px, py, pz, ay, bg]) => pinsByMode.exterior.add(makePinMarker(lbl, px, py, pz, ay, bg, true)));

    scene.add(zonePinsGroup);

    function syncZonePinsForLayer(mode) {{
      const bucket = (mode === 'f1') ? 'f1' : (mode === 'f2') ? 'f2' : (mode === 'lift_cut') ? 'lift_cut' : 'exterior';
      Object.entries(pinsByMode).forEach(([k, grp]) => {{ grp.visible = (k === bucket); }});
    }}

    function setPinsVisible(on) {{
      zonePinsGroup.visible = !!on;
      if (btnPins) btnPins.classList.toggle('active', zonePinsGroup.visible);
    }}
    window.__setSculta3DPins = setPinsVisible;

    const btnPins = document.getElementById('btn-3d-pins');
    if (btnPins) {{
      btnPins.addEventListener('click', () => setPinsVisible(!zonePinsGroup.visible));
    }}

    // (6 Sculpted Fauna Groups: 2 Dogs, 2 Cats, 8 Koi, 5 Ducks, 10 Butterflies, Soaring & Perched Birds managed by livingWorld!)

    // ---------------- 3 ATMOSPHERE MODES (DAY / SUNSET GOLDEN HOUR / NIGHT) + QUALITY TOGGLE ----------------
    const btnDay = document.getElementById('btn-3d-day');
    const btnSunset = document.getElementById('btn-3d-sunset');
    const btnNight = document.getElementById('btn-3d-night');
    const btnQuality = document.getElementById('btn-3d-quality');
    const villaWinMats = [];
    const villaLampMats = [];
    const villaKitchenLampMats = [];
    const fountainLedMats = [];
    let currentMood = 'day';
    let activeLayerMode = 'exterior';

    function syncInteriorNightLights() {{
      const isCutF1 = (activeLayerMode === 'f1');
      const isCutaway = (activeLayerMode === 'f1' || activeLayerMode === 'f2' || activeLayerMode === 'lift_cut');
      const mult = (currentMood === 'night' && isCutaway) ? 1.22 : 1.0;
      interiorLights.forEach(pt => {{
        const sp = pt.userData;
        const baseI = currentMood === 'night' ? sp.night : (currentMood === 'sunset' ? sp.sunset : sp.day);
        pt.intensity = (isCutF1 && sp.floor === 2) ? 0.0 : baseI * mult;
      }});
      const haloOp = currentMood === 'night' ? (isCutaway ? 0.16 : 0.42) : (currentMood === 'sunset' ? 0.22 : 0.0);
      interiorHaloSprites.forEach((hs, idx) => {{
        const show = haloOp > 0.01 && !(isCutF1 && hs.userData.floor === 2);
        hs.visible = show;
        interiorHaloMats[idx].opacity = show ? haloOp : 0.0;
      }});
      if (currentMood === 'night') {{
        hemiLight.intensity = isCutaway ? 0.56 : 0.36;
        scene.environmentIntensity = isCutaway ? 0.24 : 0.18;
      }}
    }}

    function setMood(mood) {{
      currentMood = mood;
      btnDay.classList.toggle('active', mood === 'day');
      btnSunset.classList.toggle('active', mood === 'sunset');
      btnNight.classList.toggle('active', mood === 'night');
      if (mood === 'sunset') {{
        skyUniforms.topColor.value.setHex(0x1f2d52);
        skyUniforms.midColor.value.setHex(0xc96c49);
        skyUniforms.bottomColor.value.setHex(0xffc978);
        skyUniforms.uSunDir.value.set(-0.75, 0.25, 0.55).normalize();
        skyUniforms.uSunColor.value.setHex(0xffb454);
        skyUniforms.uSunStrength.value = 0.72;
        skyUniforms.uStarStrength.value = 0.15;
        scene.fog.color.setHex(0xe5a474);
        sunLight.color.setHex(0xff9b54); sunLight.intensity = 1.75; sunLight.position.set(-38, 18, 22);
        hemiLight.color.setHex(0xffc899); hemiLight.groundColor.setHex(0x283532); hemiLight.intensity = 0.48;
        rimFillLight.intensity = 0.22;
        porticoLight.intensity = 2.6; gardenLight.intensity = 2.2;
        scene.environmentIntensity = 0.25;
        cityWinMat.emissiveIntensity = 1.15;
        sharedLampBulbMat.emissiveIntensity = 1.9;
        lanternHaloSprites.forEach(s => s.visible = true);
        lanternHalos.forEach(m => m.opacity = 0.58);
        carHeadMat.emissiveIntensity = 2.2; carTailMat.emissiveIntensity = 1.9;
        carHeadHaloSprites.forEach(s => s.visible = true);
        carHeadHalos.forEach(m => m.opacity = 0.52);
        signMats.forEach(m => m.emissiveIntensity = 0.95);
        villaWinMats.forEach(m => m.emissiveIntensity = 1.48);
        villaLampMats.forEach(m => m.emissiveIntensity = 2.6);
        villaKitchenLampMats.forEach(m => m.emissiveIntensity = 2.2);
        fountainLedMats.forEach(m => m.emissiveIntensity = 1.8);
        fountainGlowMat.opacity = 0.52;
        salaLanternHaloMat.opacity = 0.62;
        waterUniforms.uShallowColor.value.setHex(0x366a78);
        waterUniforms.uDeepColor.value.setHex(0x1e3c54);
        waterUniforms.uSkyColor.value.setHex(0xd47d5a);
        waterUniforms.uSunDir.value.copy(skyUniforms.uSunDir.value);
        waterUniforms.uSunColor.value.setHex(0xffb35c);
        if (bloomPass) {{ bloomPass.strength = 0.30; bloomPass.radius = 0.48; bloomPass.threshold = 0.88; }}
      }} else if (mood === 'night') {{
        skyUniforms.topColor.value.setHex(0x07101f);
        skyUniforms.midColor.value.setHex(0x122640);
        skyUniforms.bottomColor.value.setHex(0x243b57);
        skyUniforms.uSunDir.value.set(0.45, 0.55, -0.55).normalize();
        skyUniforms.uSunColor.value.setHex(0xb8d4ff);
        skyUniforms.uSunStrength.value = 0.25;
        skyUniforms.uStarStrength.value = 1.0;
        scene.fog.color.setHex(0x122236);
        sunLight.color.setHex(0x9ab8e8); sunLight.intensity = 0.72; sunLight.position.set(30, 42, -28);
        hemiLight.color.setHex(0x6385b3); hemiLight.groundColor.setHex(0x1d2926); hemiLight.intensity = 0.36;
        rimFillLight.intensity = 0.18;
        porticoLight.intensity = 4.2; gardenLight.intensity = 3.6;
        scene.environmentIntensity = 0.18;
        cityWinMat.emissiveIntensity = 1.75;
        sharedLampBulbMat.emissiveIntensity = 2.8;
        lanternHaloSprites.forEach(s => s.visible = true);
        lanternHalos.forEach(m => m.opacity = 0.85);
        carHeadMat.emissiveIntensity = 3.4; carTailMat.emissiveIntensity = 2.8;
        carHeadHaloSprites.forEach(s => s.visible = true);
        carHeadHalos.forEach(m => m.opacity = 0.82);
        signMats.forEach(m => m.emissiveIntensity = 1.42);
        villaWinMats.forEach(m => m.emissiveIntensity = 2.45);
        villaLampMats.forEach(m => m.emissiveIntensity = 3.9);
        villaKitchenLampMats.forEach(m => m.emissiveIntensity = 3.5);
        fountainLedMats.forEach(m => m.emissiveIntensity = 3.2);
        fountainGlowMat.opacity = 0.85;
        salaLanternHaloMat.opacity = 0.90;
        waterUniforms.uShallowColor.value.setHex(0x164154);
        waterUniforms.uDeepColor.value.setHex(0x0a1e2e);
        waterUniforms.uSkyColor.value.setHex(0x1a3352);
        waterUniforms.uSunDir.value.copy(skyUniforms.uSunDir.value);
        waterUniforms.uSunColor.value.setHex(0xcbe2ff);
        if (bloomPass) {{ bloomPass.strength = 0.42; bloomPass.radius = 0.56; bloomPass.threshold = 0.86; }}
      }} else {{
        skyUniforms.topColor.value.setHex(0x4b92d4);
        skyUniforms.midColor.value.setHex(0xa9d6f5);
        skyUniforms.bottomColor.value.setHex(0xf6ead6);
        skyUniforms.uSunDir.value.set(0.55, 0.65, 0.45).normalize();
        skyUniforms.uSunColor.value.setHex(0xfff1cc);
        skyUniforms.uSunStrength.value = 0.28;
        skyUniforms.uStarStrength.value = 0.0;
        scene.fog.color.setHex(0xd8ecf7);
        sunLight.color.setHex(0xfff3de); sunLight.intensity = 2.15; sunLight.position.set(34, 42, 26);
        hemiLight.color.setHex(0xd4e8ff); hemiLight.groundColor.setHex(0x455248); hemiLight.intensity = 0.46;
        rimFillLight.intensity = 0.34;
        porticoLight.intensity = 0.14; gardenLight.intensity = 0.14;
        scene.environmentIntensity = 0.26;
        cityWinMat.emissiveIntensity = 0.0;
        sharedLampBulbMat.emissiveIntensity = 0.25;
        lanternHaloSprites.forEach(s => s.visible = false);
        lanternHalos.forEach(m => m.opacity = 0.0);
        carHeadMat.emissiveIntensity = 0.3; carTailMat.emissiveIntensity = 0.35;
        carHeadHaloSprites.forEach(s => s.visible = false);
        carHeadHalos.forEach(m => m.opacity = 0.0);
        signMats.forEach(m => m.emissiveIntensity = 0.16);
        villaWinMats.forEach(m => m.emissiveIntensity = 0.04);
        villaLampMats.forEach(m => m.emissiveIntensity = 0.45);
        villaKitchenLampMats.forEach(m => m.emissiveIntensity = 0.35);
        fountainLedMats.forEach(m => m.emissiveIntensity = 0.55);
        fountainGlowMat.opacity = 0.16;
        salaLanternHaloMat.opacity = 0.14;
        waterUniforms.uShallowColor.value.setHex(0x3a949e);
        waterUniforms.uDeepColor.value.setHex(0x1b5968);
        waterUniforms.uSkyColor.value.setHex(0x9bd2f2);
        waterUniforms.uSunDir.value.copy(skyUniforms.uSunDir.value);
        waterUniforms.uSunColor.value.setHex(0xfff5d8);
      }}
      syncInteriorNightLights();
    }}
    window.__setSculta3DMood = setMood;
    btnDay.addEventListener('click', () => setMood('day'));
    btnSunset.addEventListener('click', () => setMood('sunset'));
    btnNight.addEventListener('click', () => setMood('night'));

    const allEdgeLines = [];
    const edgeLineMat = new THREE.LineBasicMaterial({{ color: 0x162420, transparent: true, opacity: 0.25 }});

    if (btnQuality) {{
      btnQuality.classList.toggle('active', ultraMode);
      btnQuality.addEventListener('click', () => {{
        ultraMode = !ultraMode;
        btnQuality.classList.toggle('active', ultraMode);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, ultraMode ? 1.5 : (IS_MOBILE_3D ? 1.15 : 1.0)));
        const sm = ultraMode ? 1536 : 1024;
        sunLight.shadow.mapSize.set(sm, sm);
        if (sunLight.shadow.map) {{ sunLight.shadow.map.dispose(); sunLight.shadow.map = null; }}
        allEdgeLines.forEach(l => {{ l.visible = ultraMode; }});
        if (IS_MOBILE_3D) btnQuality.textContent = ultraMode ? 'HD' : '60fps';
        else btnQuality.innerHTML = ultraMode ? '{icon("gauge", 14)} คมชัดสูง' : '{icon("gauge", 14)} 60fps';
        resize3D();
      }});
    }}

    const btnExpand = document.getElementById('btn-3d-expand');
    const grid11 = document.getElementById('slide-11-grid');
    if (btnExpand && grid11) {{
      btnExpand.addEventListener('click', () => {{
        const exp = grid11.classList.toggle('expanded-3d');
        btnExpand.classList.toggle('active', exp);
        btnExpand.innerHTML = exp ? '{icon("minimize", 14)} ย่อกลับ' : '{icon("maximize", 14)} เต็มจอ';
        requestAnimationFrame(() => resize3D());
      }});
    }}

    // ---------------- LOAD UPGRADED HYBRID SCULTA + BLENDER PBR GLB ----------------
    const b64 = document.getElementById('glb-base64').textContent.trim();
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);

    const loader = new GLTFLoader();
    loader.parse(bytes.buffer, '', (gltf) => {{
      const root = gltf.scene;
      scene.add(root);

      const parts = {{
        roof: [], f2: [staffF2Desk, ledF2Mesh], f1Walls: [], f2Walls: [],
        f1CutHide: [], f2CutHide: [], f1Interior: [], f2Interior: [],
        f2SlabMeshes: []
      }};
      let liftCabObj = null;
      let doorF1L = null, doorF1R = null, doorF2L = null, doorF2R = null;
      let currentLayer = 'exterior';
      const seenMats = new Set();
      const shadowSilhouettes = [
        'roof', 'f1_walls', 'f2_walls', 'f1_partitions', 'f2_partitions',
        'f1_front_canopy', 'f1_teak_cols', 'f1_stairs',
        'garden_sala', 'fountain_pond', 'ext_gate_upgrade', 'ext_parking', 'lift_shaft'
      ];
      const edgeInclude = [
        'roof', 'f1_walls', 'f2_walls', 'f1_partitions', 'f2_partitions',
        'garden_sala', 'fountain_pond', 'f1_stairs', 'ext_parking'
      ];
      const dynamicNodes = ['lift_cab_moving', 'lift_door_', 'lift_shaft_f2', 'roof', 'f2_', 'f1_walls', 'f2_walls', 'f1_partitions', 'f2_partitions'];
      parts.f2.forEach(o => {{ if (o && o.userData) o.userData.baseY = o.position.y; }});
      root.traverse((obj) => {{
        const n = (obj.name || '').toLowerCase();
        if (n === 'lift_cab_moving') liftCabObj = obj;
        else if (n === 'lift_door_f1_l') doorF1L = obj;
        else if (n === 'lift_door_f1_r') doorF1R = obj;
        else if (n === 'lift_door_f2_l') {{ doorF2L = obj; obj.userData.baseY = obj.position.y; parts.f2.push(obj); }}
        else if (n === 'lift_door_f2_r') {{ doorF2R = obj; obj.userData.baseY = obj.position.y; parts.f2.push(obj); }}
        else if (n === 'lift_shaft_f2') {{ obj.userData.baseY = obj.position.y; parts.f2.push(obj); }}
        if (!obj.isMesh) return;
        const pName = (obj.parent?.name || '').toLowerCase();
        const key = n + ' ' + pName;
        obj.userData.baseY = obj.position.y;
        obj.castShadow = shadowSilhouettes.some(k => key.includes(k));
        obj.receiveShadow = true;
        if (!dynamicNodes.some(k => key.includes(k))) {{
          obj.updateMatrix();
          obj.matrixAutoUpdate = false;
        }}
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        let isGlassMat = false;
        mats.forEach(m => {{
          if (!m) return;
          const mn = (m.name || '').toLowerCase();
          if (mn.includes('glass') || mn.includes('water') || mn.includes('sheer')) isGlassMat = true;
          if (seenMats.has(m)) return;
          seenMats.add(m);
          if (mn.includes('villa_window_glass')) {{
            m.emissive = new THREE.Color(0xffbe63);
            m.emissiveIntensity = 0.04;
            villaWinMats.push(m);
          }} else if (mn.includes('soffit_light') || mn.includes('lamp_glow')) {{
            m.emissive = new THREE.Color(0xffca6e);
            m.emissiveIntensity = 0.45;
            villaLampMats.push(m);
          }} else if (mn.includes('kitchen_light')) {{
            m.emissive = new THREE.Color(0xfff4df);
            m.emissiveIntensity = 0.35;
            villaKitchenLampMats.push(m);
          }} else if (mn.includes('fountain_led')) {{
            m.emissive = new THREE.Color(0x40e8f5);
            m.emissiveIntensity = 0.55;
            fountainLedMats.push(m);
          }}
        }});

        // Selective Architectural Contour Edges (Only on major structures -> cuts draw calls by ~45%!)
        if (!isGlassMat && edgeInclude.some(k => key.includes(k))) {{
          const eGeo = new THREE.EdgesGeometry(obj.geometry, 35);
          const eLine = new THREE.LineSegments(eGeo, edgeLineMat);
          eLine.visible = ultraMode;
          obj.add(eLine);
          allEdgeLines.push(eLine);
        }}

        if (key.includes('roof')) parts.roof.push(obj);
        else if (key.includes('f2_')) {{
          parts.f2.push(obj);
          if (key.includes('f2_slab')) {{
            obj.material = Array.isArray(obj.material) ? obj.material.map(m => m.clone()) : obj.material.clone();
            parts.f2SlabMeshes.push(obj);
          }}
          if (key.includes('f2_walls') || key.includes('f2_partitions')) parts.f2Walls.push(obj);
          if (key.includes('f2_window_glow') || key.includes('f2_window_trim') || key.includes('f2_glass_frames') || key.includes('f2_ceiling_lights')) parts.f2CutHide.push(obj);
          if (key.includes('f2_furn_beds')) parts.f2Interior.push(obj);
        }} else if (key.includes('f1_walls') || key.includes('f1_partitions')) {{
          parts.f1Walls.push(obj);
        }} else if (key.includes('f1_front_canopy') || key.includes('f1_window_glow') || key.includes('f1_window_trim') || key.includes('f1_glass_frames') || key.includes('f1_ceiling_lights')) {{
          parts.f1CutHide.push(obj);
        }} else if (key.includes('f1_furn_')) {{
          parts.f1Interior.push(obj);
        }}
      }});

      const f2WallSet = new Set(parts.f2Walls);
      const f2InteriorSet = new Set(parts.f2Interior);
      const f2CutHideSet = new Set(parts.f2CutHide);

      function flyCamera(camArr, lookArr, smoothTime = 0.28) {{
        targetCam.set(...camArr);
        targetLook.set(...lookArr);
        camSmoothTime = smoothTime;
        if (prefersReducedMotion3D()) {{
          camera.position.copy(targetCam);
          controls.target.copy(targetLook);
          camVel.set(0, 0, 0);
          lookVel.set(0, 0, 0);
          camAnimating = false;
          controls.update();
          return;
        }}
        camAnimating = true;
      }}

      window.__play3DEstablishingSweep = function(force = false) {{
        if (prefersReducedMotion3D()) return;
        if (window.__pending3DZone && !force) return;
        if (!force && currentLayer !== 'exterior') return;
        camera.position.set(-64, 38, 60);
        controls.target.set(1.5, 2.2, -1.0);
        camVel.set(0, 0, 0);
        lookVel.set(0, 0, 0);
        controls.update();
        flyCamera([-52, 30, 48], [0, 3.2, 0], 0.44);
      }};

      const cutAnim = {{
        roofLift: 0, roofTarget: 0,
        f2Lift: 0, f2Target: 0,
        f1Cut: 0, f1CutTarget: 0,
        f2Cut: 0, f2CutTarget: 0,
        xray: 0, xrayTarget: 0,
        dirty: true
      }};

      function applyCutawayFrame(dt, immediate = false) {{
        if (!cutAnim.dirty && !immediate) return;
        const k = (immediate || prefersReducedMotion3D()) ? 1.0 : (1.0 - Math.exp(-9.5 * dt));
        cutAnim.roofLift += (cutAnim.roofTarget - cutAnim.roofLift) * k;
        cutAnim.f2Lift += (cutAnim.f2Target - cutAnim.f2Lift) * k;
        cutAnim.f1Cut += (cutAnim.f1CutTarget - cutAnim.f1Cut) * k;
        cutAnim.f2Cut += (cutAnim.f2CutTarget - cutAnim.f2Cut) * k;
        cutAnim.xray += (cutAnim.xrayTarget - cutAnim.xray) * k;

        const done =
          Math.abs(cutAnim.roofTarget - cutAnim.roofLift) < 0.002 &&
          Math.abs(cutAnim.f2Target - cutAnim.f2Lift) < 0.002 &&
          Math.abs(cutAnim.f1CutTarget - cutAnim.f1Cut) < 0.002 &&
          Math.abs(cutAnim.f2CutTarget - cutAnim.f2Cut) < 0.002 &&
          Math.abs(cutAnim.xrayTarget - cutAnim.xray) < 0.002;
        if (done) {{
          cutAnim.roofLift = cutAnim.roofTarget;
          cutAnim.f2Lift = cutAnim.f2Target;
          cutAnim.f1Cut = cutAnim.f1CutTarget;
          cutAnim.f2Cut = cutAnim.f2CutTarget;
          cutAnim.xray = cutAnim.xrayTarget;
          cutAnim.dirty = false;
        }}

        const roofLiftY = (cutAnim.roofLift * cutAnim.roofLift) * 4.4;
        const roofVisible = cutAnim.roofLift < 0.94;
        parts.roof.forEach(m => {{
          m.visible = roofVisible;
          m.position.y = (m.userData.baseY || 0) + roofLiftY;
        }});

        const f2LiftY = (cutAnim.f2Lift * cutAnim.f2Lift) * 3.8;
        const f2Visible = cutAnim.f2Lift < 0.94;
        const cutF1 = (currentLayer === 'f1');
        const cutF2 = (currentLayer === 'f2');
        const cutLift = (currentLayer === 'lift_cut');

        parts.f2.forEach(m => {{
          if (f2WallSet.has(m)) return;
          m.position.y = (m.userData.baseY || 0) + f2LiftY;
          if (f2InteriorSet.has(m)) m.visible = f2Visible && !cutLift;
          else if (f2CutHideSet.has(m)) m.visible = f2Visible && !cutF2 && !cutLift;
          else m.visible = f2Visible;
        }});

        parts.f1Interior.forEach(m => m.visible = true);
        parts.f1CutHide.forEach(m => m.visible = (!cutF1 && !cutLift));

        parts.f2SlabMeshes.forEach(m => {{
          const ms = Array.isArray(m.material) ? m.material : [m.material];
          const xrayOn = cutAnim.xray > 0.02;
          ms.forEach(mat => {{
            const nextOp = 1.0 - 0.76 * cutAnim.xray;
            const changedTrans = mat.transparent !== xrayOn;
            mat.transparent = xrayOn;
            mat.opacity = nextOp;
            mat.depthWrite = !xrayOn;
            if (changedTrans) mat.needsUpdate = true;
          }});
        }});

        const s1 = 1.0 - 0.64 * cutAnim.f1Cut;
        parts.f1Walls.forEach(m => {{
          m.scale.y = s1;
          m.position.y = (m.userData.baseY || 0) + 0.35 * (1.0 - s1);
        }});
        const s2 = 1.0 - 0.64 * cutAnim.f2Cut;
        parts.f2Walls.forEach(m => {{
          m.visible = f2Visible;
          m.scale.y = s2;
          m.position.y = (m.userData.baseY || 0) + 4.20 * (1.0 - s2) + f2LiftY;
        }});
      }}

      function setLayerState(mode, immediate = false) {{
        currentLayer = mode;
        activeLayerMode = mode;
        syncZonePinsForLayer(mode);
        syncInteriorNightLights();
        livingWorld.setLayer(mode);
        cutAnim.roofTarget = (mode === 'exterior' || mode === 'garden') ? 0 : 1;
        cutAnim.f2Target = (mode === 'f1') ? 1 : 0;
        cutAnim.f1CutTarget = (mode === 'f1' || mode === 'lift_cut') ? 1 : 0;
        cutAnim.f2CutTarget = (mode === 'f2' || mode === 'lift_cut') ? 1 : 0;
        cutAnim.xrayTarget = (mode === 'lift_cut') ? 1 : 0;
        cutAnim.dirty = true;
        if (immediate || prefersReducedMotion3D()) applyCutawayFrame(0.016, true);
      }}

      function applyView(mode) {{
        document.querySelectorAll('[data-3d-view]').forEach(b => b.classList.toggle('active', b.getAttribute('data-3d-view') === mode));
        document.querySelectorAll('[data-zone-focus]').forEach(b => b.classList.remove('active'));
        setLayerState(mode);
        if (mode === 'exterior') {{
          flyCamera([-52, 30, 48], [0, 3.2, 0]);
          if (statusEl) statusEl.textContent = 'ภาพรวมวิลล่า 1:1 ตรงแปลนหน้า 10 · 34 NPCs ทำงานจริง · 6 กลุ่มสัตว์บำบัด · โรงจอดรถ UD & ไม้กั้นอัตโนมัติ';
        }} else if (mode === 'f2') {{
          flyCamera([-20, 42, 26], [0.0, 4.4, 0.2]);
          if (statusEl) statusEl.textContent = 'เปิดหลังคาชั้น 2 (ไร้กันสาดลอย): 14 ห้อง (20 เตียง+ห้องน้ำ UD) U3 Care Desk + U4 มุมหนังสือ + U5 ลิฟต์';
        }} else if (mode === 'f1') {{
          flyCamera([-18, 42, 28], [0.0, 1.0, 1.8]);
          if (statusEl) statusEl.textContent = 'ผ่าดูชั้น 1 (ไร้กันสาดลอย): 7 ห้อง (10 เตียง) + ครัวหลังบ้าน G7 + กายภาพ G4 + ห้องน้ำกลาง UD 2 ห้อง';
        }} else if (mode === 'garden') {{
          flyCamera([52, 18, 24], [24.5, 1.4, 0.0]);
          if (statusEl) statusEl.textContent = 'สวนบำบัด ศาลาไทย UD (NE) บ่อน้ำพุบัว 2 ชั้น (SE) ท่าน้ำไม้ & บึงแก่นนคร';
        }}
        if (window.__on3DViewApplied) window.__on3DViewApplied(mode);
      }}
      window.__applySculta3DView = applyView;

      const ZONE_PRESETS = {{
        zone_a:       {{ cat: 'ext', layer: 'exterior', cam: [-44.5, 13.5, 18.0], look: [-21.0, 2.0,  1.2], title: 'โซน A · โรงจอดรถ UD, ไม้กั้นอัตโนมัติ & ป้อม รปภ.', label: 'โซน A: โรงจอดรถมีหลังคา 2 ฝั่ง (ช่อง UD สีฟ้า + รถตู้ศูนย์ + EV) · ไม้กั้นยกเปิดอัตโนมัติ · รปภ. วันทยหัตถ์ & รถญาติเข้า-ถอยออกซอง S2 จริง' }},
        sala:         {{ cat: 'ext', layer: 'garden',   cam: [ 31.5,  8.2,-14.5], look: [ 21.2, 1.8, -6.8], title: 'โซน C-1 · ศาลาไทยโมเดิร์น (NE)',                  label: 'โซน C-1 ศาลาไทย (NE): ทางลาด UD + ชุดน้ำชา · ผู้สูงอายุสนทนา + คอร์กี้กระดิกหาง + แมวส้มบนม้านั่ง + นกสวนเกาะหลังคา' }},
        fountain:     {{ cat: 'ext', layer: 'garden',   cam: [ 29.8,  7.2, 13.2], look: [ 21.2, 1.1,  6.2], title: 'โซน C-2 · บ่อน้ำพุบัว & ฝูงปลาคาร์ป 8 ตัว',       label: 'โซน C-2 บ่อน้ำพุบัวแปดเหลี่ยม (SE): ฝูงปลาคาร์ป 8 ตัวว่ายวนใต้สายน้ำพาราโบลา + แมววิเชียรมาศและผู้สูงอายุนั่งชมปลา + ผีเสื้อ 10 ตัว' }},
        pier_lake:    {{ cat: 'ext', layer: 'garden',   cam: [ 62.0, 14.2, 17.5], look: [ 47.0, 1.0,  0.0], title: 'ท่าน้ำไม้, ฝูงเป็ด 5 ตัว & บึงแก่นนคร',             label: 'ฝั่งตะวันออก: ท่าน้ำไม้ยื่นลงบึงแก่นนคร ฝูงแม่เป็ดและลูกเป็ด 5 ตัวว่ายน้ำพร้อมวงคลื่น & ทางเดินออกกำลังกายริมบึง' }},
        g1_lobby:     {{ cat: 'f1',  layer: 'f1',       cam: [-21.8, 12.2,  9.8], look: [-11.2, 1.1,  0.8], title: 'G1 โถงต้อนรับ & เช็กอินครอบครัว',                   label: 'G1 โถงต้อนรับ 30 ตร.ม.: พนักงานต้อนรับโบกมือเช็กอินญาติที่ลงจากรถซอง S2 + แขกสนทนาที่โซฟา เชื่อมทางลาด UD 1:12' }},
        g3_desk:      {{ cat: 'f1',  layer: 'f1',       cam: [-10.5, 11.2,  9.2], look: [ -4.9, 1.1,  0.4], title: 'G3 Smart Command Desk 24 ชม.',                    label: 'G3 Smart Command Desk กลางอาคาร: พยาบาลและผู้ดูแลรับส่งเวรพร้อมแท็บเล็ตเรืองแสง ≤5 น. & จอชีพจรคู่' }},
        g4_rehab:     {{ cat: 'f1',  layer: 'f1',       cam: [-16.2, 11.4,-17.2], look: [ -9.6, 1.1, -8.8], title: 'G4 ห้องกายภาพบำบัด (20 ตร.ม.)',                    label: 'G4 ห้องกายภาพ: นักกายภาพกำกับผู้สูงอายุฝึกเดินบาร์คู่ + ผู้สูงอายุปั่นจักรยานกายภาพแบบเอนหลัง & กระจกเต็มผนัง' }},
        g7_service:   {{ cat: 'f1',  layer: 'f1',       cam: [ -2.8, 13.4,-22.5], look: [ -0.3, 1.1, -11.2],title: 'G7 เชฟครัว-ซักรีด & รถส่งวัตถุดิบเหนือ',            label: 'G7 หลังบ้าน 48 ตร.ม.: เชฟหมวกขาวทำครัวส่งผ่านช่องเสิร์ฟ G7→G2 + แม่บ้านเดินออกประตูเหนือรับลังจากรถส่งของ (แยกขาด)' }},
        g8_wc:        {{ cat: 'f1',  layer: 'f1',       cam: [ -5.8, 10.6,-10.8], look: [  0.5, 1.0, -3.7], title: 'G8-WC ห้องน้ำส่วนกลาง UD 2 ห้อง',                  label: 'G8-WC หลังลิฟต์กลาง: ห้องน้ำ UD 2 ห้อง พื้นกันลื่น R10/R11 ราวจับคู่ & ระยะกลับรถเข็น' }},
        g2_wellness:  {{ cat: 'f1',  layer: 'f1',       cam: [ 20.5, 16.5,-13.5], look: [  9.4, 1.2, -4.4], title: 'G2 คลาส Wellness & ห้องอาหาร 100 ตร.ม.',           label: 'G2 โถงกิจกรรม: ครูนำคลาสยืดเหยียดพร้อมผู้สูงอายุ 4 ท่านยกแขนพร้อมจังหวะ + พนักงานถือถาดเสิร์ฟจากครัวไปศาลาสวน' }},
        room_closeup: {{ cat: 'f1',  layer: 'f1',       cam: [ -6.8,  9.8, 15.2], look: [ -7.4, 1.0, 10.0], title: 'G5-2 ห้องนอนตัวอย่าง & พยาบาลเยี่ยมห้อง',          label: 'G5-2 Close-Up: พยาบาลถือ Smart Tablet ตรวจสัญญาณชีพคู่ผู้สูงอายุที่นั่งอ่านหนังสือ พร้อมเตียง ทีวี แอร์ & ห้องน้ำ UD' }},
        f1_rooms:     {{ cat: 'f1',  layer: 'f1',       cam: [-12.0, 26.0, 28.0], look: [  0.0, 1.0,  8.0], title: 'ห้องพักชั้น 1 · 7 ห้องแถวใต้ (10 เตียง)',           label: 'ห้องพักชั้น 1 แถวทิศใต้: เดี่ยว 4 + คู่ 3 (10 เตียง) มีผู้พักอาศัยและพยาบาลเยี่ยมตรวจครบ + ห้องน้ำ UD ทุกห้อง' }},
        lift_focus:   {{ cat: 'f2',  layer: 'lift_cut', cam: [ -7.6, 10.4, 13.6], look: [  0.8, 3.1,  0.2], title: 'G8/U5 ลิฟต์กระจก 2 ชั้น & บันได U-Turn',           label: 'G8/U5 แกนกลาง X-Ray: ประตูลิฟต์สเตนเลสเลื่อนเปิด-ปิดจริง + LED บอกชั้น + รถเข็นและผู้ดูแลขึ้นลง F1↔F2' }},
        u3_f2_desk:   {{ cat: 'f2',  layer: 'f2',       cam: [-21.5, 14.2,  7.8], look: [-11.4, 4.7,  0.0], title: 'U3 Care Desk ชั้น 2 & ห้องผ้าสะอาด',               label: 'U3 ฝั่งตะวันตกชั้น 2 (18 ตร.ม.): พยาบาลประจำจอคู่ + ผู้ดูแลถือแท็บเล็ตเดินตรวจเยี่ยมรอบโถงชั้น 2' }},
        u4_f2_lounge: {{ cat: 'f2',  layer: 'f2',       cam: [ 21.5, 14.2,  7.8], look: [ 10.8, 4.7,  0.0], title: 'U4 มุมหนังสือ ฝึกสมอง & ชงชา (ชั้น 2)',            label: 'U4 ฝั่งตะวันออกชั้น 2 (18 ตร.ม.): ผู้สูงอายุ 2 ท่านนั่งอ่านหนังสือ-จิบชารอบโคมไฟอุ่น พร้อมวิวสวนและบึง' }},
        f2_rooms:     {{ cat: 'f2',  layer: 'f2',       cam: [-16.0, 36.0, 24.0], look: [  0.0, 4.4,  0.0], title: 'ห้องพักชั้น 2 · 14 ห้อง (20 เตียง)',               label: 'ชั้น 2 (390 ตร.ม.): เดี่ยว 8 + คู่ 6 (20 เตียง) มีพยาบาลเยี่ยมตรวจห้อง U1-2 + ผู้สูงอายุเดินออกกำลังกายตามราวจับ' }}
      }};
      const ZONE_ALIASES = {{
        wellness: 'g2_wellness', desk: 'g3_desk', sala_fountain: 'sala',
        service_rehab: 'g7_service', garden: 'pier_lake'
      }};

      const liveTitleEl = document.getElementById('zone-live-title');
      const liveDescEl = document.getElementById('zone-live-desc');
      const zoneGrid16 = document.getElementById('zone-grid-16');

      function setZoneCategory(cat) {{
        document.querySelectorAll('.zone-cat-btn').forEach(b => b.classList.toggle('active', b.getAttribute('data-zone-cat') === cat));
        if (zoneGrid16) zoneGrid16.classList.toggle('filtered-view', cat !== 'all');
        document.querySelectorAll('[data-zone-focus]').forEach(btn => {{
          const match = (cat === 'all') || (btn.getAttribute('data-cat') === cat);
          btn.classList.toggle('zone-hidden', !match);
        }});
      }}
      document.querySelectorAll('.zone-cat-btn').forEach(btn => {{
        btn.addEventListener('click', () => setZoneCategory(btn.getAttribute('data-zone-cat')));
      }});

      function applyZoneFocus(rawKey) {{
        const zoneKey = ZONE_ALIASES[rawKey] || rawKey;
        const cfg = ZONE_PRESETS[zoneKey];
        if (!cfg) return;
        const activeCatBtn = document.querySelector('.zone-cat-btn.active');
        const activeCat = activeCatBtn ? activeCatBtn.getAttribute('data-zone-cat') : 'all';
        if (activeCat !== 'all' && activeCat !== cfg.cat) setZoneCategory(cfg.cat);
        const tabKey = cfg.layer === 'lift_cut' ? 'f2' : cfg.layer;
        document.querySelectorAll('[data-3d-view]').forEach(b => b.classList.toggle('active', b.getAttribute('data-3d-view') === tabKey));
        document.querySelectorAll('[data-zone-focus]').forEach(b => b.classList.toggle('active', b.getAttribute('data-zone-focus') === zoneKey));
        setLayerState(cfg.layer);
        flyCamera(cfg.cam, cfg.look);
        if (statusEl) statusEl.textContent = cfg.label;
        if (liveTitleEl) liveTitleEl.textContent = cfg.title;
        if (liveDescEl) liveDescEl.textContent = cfg.label;
        if (window.__on3DZoneApplied) window.__on3DZoneApplied(zoneKey, cfg);
      }}
      window.__focusSculta3DZone = applyZoneFocus;
      window.__ZONE_PRESETS = ZONE_PRESETS;

      document.querySelectorAll('[data-3d-view]').forEach(btn => btn.addEventListener('click', () => {{
        const m = btn.getAttribute('data-3d-view');
        applyView(m);
        const vMap = {{
          exterior: ['ภาพรวมเมืองขอนแก่น & อาคาร 2 ชั้น (30 เตียง)', 'โรงจอดรถ UD มีหลังคา · ไม้กั้นอัตโนมัติ · 34 NPCs ทำงานจริง & 6 กลุ่มสัตว์บำบัดริมบึงแก่นนคร'],
          f2: ['เปิดหลังคาชั้น 2 (14 ห้อง · 20 เตียง)', 'U3 Care Desk + ห้องผ้าสะอาด (ตะวันตก), ลิฟต์กลาง U5 และ U4 มุมหนังสือ-ชงชา (ตะวันออก)'],
          f1: ['ผ่าดูชั้น 1 (7 ห้อง · 10 เตียง + G7 + G4 + WC)', 'ผ่าตัดคลีนไร้กันสาดลอย เห็นครบทุกห้องนอน โถง Wellness 100 ตร.ม. ครัวหลังบ้าน และกายภาพ'],
          garden: ['สวนบำบัด 250 ตร.ม. ศาลาไทย น้ำพุบัว & บึงแก่นนคร', 'ทางเดินวนกันลื่น 1.80 ม. ศาลาไทย NE บ่อน้ำพุบัว 2 ชั้น SE ท่าน้ำไม้ และริมบึง']
        }};
        if (vMap[m] && liveTitleEl && liveDescEl) {{ liveTitleEl.textContent = vMap[m][0]; liveDescEl.textContent = vMap[m][1]; }}
      }}));
      document.querySelectorAll('[data-zone-focus]').forEach(btn => btn.addEventListener('click', () => applyZoneFocus(btn.getAttribute('data-zone-focus'))));
      const qs = new URLSearchParams(window.location.search);
      const qMood = qs.get('mood');
      const qView = qs.get('view');
      const qZone = qs.get('zone');
      const qPins = qs.get('pins');
      if (qMood && ['day', 'sunset', 'night'].includes(qMood)) setMood(qMood);
      if (qPins === '1' || qPins === 'true') setPinsVisible(true);

      if (window.__pending3DZone && (ZONE_PRESETS[window.__pending3DZone] || ZONE_ALIASES[window.__pending3DZone])) {{
        applyZoneFocus(window.__pending3DZone);
        window.__pending3DZone = null;
      }} else if (qZone && (ZONE_PRESETS[qZone] || ZONE_ALIASES[qZone])) {{
        applyZoneFocus(qZone);
      }} else if (qView && ['exterior', 'f2', 'f1', 'garden'].includes(qView)) {{
        applyView(qView);
      }} else {{
        setLayerState('exterior', true);
        applyView('exterior');
        if (!prefersReducedMotion3D()) window.__play3DEstablishingSweep(true);
      }}
      if (window.__on3DReady) window.__on3DReady();

      scultaClock = new THREE.Clock();
      let fpsFrames = 0;
      let fpsAccum = 0;
      let lastFps = 60;
      let lowFpsStreak = 0;

      const sm = (u) => {{ const c = Math.max(0, Math.min(1, u)); return c * c * (3 - 2 * c); }};
      const lp = (a, b, u) => a + (b - a) * u;

      scultaTickFn = function tick() {{
        if (!scultaActive) {{ scultaRafId = 0; return; }}
        scultaRafId = requestAnimationFrame(scultaTickFn);
        if (!is3DViewportActive()) {{
          scultaActive = false; scultaRafId = 0; return;
        }}
        const dt = Math.min(scultaClock.getDelta(), 0.05);
        const t = scultaClock.elapsedTime;
        skyUniforms.uTime.value = t;
        waterUniforms.uTime.value = t;
        fountainPondUniforms.uTime.value = t;

        const bloomActive = !!composer && bloomAllowed && !prefersReducedMotion3D() && (currentMood === 'sunset' || currentMood === 'night');

        fpsFrames++;
        fpsAccum += dt;
        if (fpsAccum >= 0.5) {{
          lastFps = Math.round(fpsFrames / fpsAccum);
          if (bloomActive) {{
            if (lastFps < 10) {{
              lowFpsStreak++;
              if (lowFpsStreak >= 5) bloomAllowed = false;
            }} else {{
              lowFpsStreak = 0;
            }}
          }}
          const dc = renderer.info.render.calls;
          if (fpsBadge) fpsBadge.textContent = IS_MOBILE_3D ? `${{lastFps}} FPS` : `${{lastFps}} FPS · ${{dc}} draws`;
          window.__aunjai3DStats = {{
            fps: lastFps, calls: dc, triangles: renderer.info.render.triangles,
            ultraMode, currentLayer, currentMood,
            springCamera: true, camAnimating, cutawayDirty: cutAnim.dirty,
            bloomActive, bloomAllowed
          }};
          fpsFrames = 0; fpsAccum = 0;
        }}

        if (camAnimating) {{
          stepSpringVec3(camera.position, camVel, targetCam, camSmoothTime, dt);
          stepSpringVec3(controls.target, lookVel, targetLook, camSmoothTime, dt);
          if (camera.position.distanceTo(targetCam) < 0.08 && controls.target.distanceTo(targetLook) < 0.08 && camVel.lengthSq() < 0.05) {{
            camera.position.copy(targetCam);
            controls.target.copy(targetLook);
            camVel.set(0, 0, 0);
            lookVel.set(0, 0, 0);
            camAnimating = false;
          }}
        }}

        applyCutawayFrame(dt, false);

        let ci = 0;
        clouds.forEach(c => {{
          c.x += c.speed * dt;
          if (c.x > 110) c.x = -110;
          for (let j = 0; j < 3; j++) {{
            dummy.position.set(c.x + j * 2.5 - 2.5, c.y + (j % 2) * 0.7, c.z + (j % 2 - 0.5) * 1.1);
            dummy.rotation.set(0, 0, 0);
            dummy.scale.set(1.4, 0.72, 1.0);
            dummy.updateMatrix();
            cloudInst.setMatrixAt(ci++, dummy.matrix);
          }}
        }});
        cloudInst.instanceMatrix.needsUpdate = true;

        // Update Full Living World: 34 Working NPCs + Parking/Barrier Gate + Delivery Truck + 6 Fauna Groups!
        livingWorld.update(t, dt);

        // ---------------- 24-SECOND SYNCHRONIZED ELEVATOR + SLIDING DOORS + LED + WHEELCHAIR PAIR ----------------
        let ly = 0.0, dF1 = 0.0, dF2 = 0.0;
        let px = 0.0, py = 0.35, pz = 2.55, pyaw = 0.0, pMoving = false;
        let ledTxt = '1 ●', ledCol = '#9EE0BE';

        if (currentLayer === 'f1') {{
          // Floor-1 Cutaway Mode: keep cab strictly on Floor 1 (never floats in sky above hidden F2!)
          const f1p = t % 10.0;
          ly = 0.0; dF2 = 0.0; ledTxt = '1 ●'; ledCol = '#9EE0BE';
          if (f1p < 2.2) {{
            const u = sm(f1p / 2.2);
            px = lp(-4.6, 0.0, u); pz = lp(2.65, 2.55, u); py = 0.35; pyaw = Math.PI / 2; pMoving = true;
            dF1 = sm((f1p - 1.0) / 1.0);
          }} else if (f1p < 4.2) {{
            const u = sm((f1p - 2.2) / 2.0);
            px = 0.0; pz = lp(2.55, -0.18, u); py = 0.35; pyaw = Math.PI; pMoving = true;
            dF1 = 1.0;
          }} else if (f1p < 5.6) {{
            px = 0.0; pz = -0.18; py = 0.35; pyaw = lp(Math.PI, 0.0, sm((f1p - 4.2) / 1.0));
            dF1 = f1p < 4.9 ? 1.0 - sm((f1p - 4.2) / 0.7) : sm((f1p - 4.9) / 0.7);
          }} else if (f1p < 7.6) {{
            const u = sm((f1p - 5.6) / 2.0);
            px = 0.0; pz = lp(-0.18, 2.55, u); py = 0.35; pyaw = 0.0; pMoving = true;
            dF1 = 1.0;
          }} else {{
            const u = sm((f1p - 7.6) / 2.4);
            px = lp(0.0, -4.6, u); pz = lp(2.55, 2.65, u); py = 0.35; pyaw = -Math.PI / 2; pMoving = true;
            dF1 = 1.0 - sm((f1p - 7.6) / 0.9);
          }}
        }} else {{
          // Full 24-Second 2-Story Cycle (Exterior, F2, Lift Focus X-Ray, Garden)
          const ph = t % 24.0;
          if (ph < 1.8) {{
            const u = sm(ph / 1.8);
            ly = 0.0; dF1 = sm((ph - 0.5) / 1.0); dF2 = 0.0;
            px = lp(-4.6, 0.0, u); py = 0.35; pz = lp(2.65, 2.55, u); pyaw = Math.PI / 2; pMoving = true;
            ledTxt = '1 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 3.2) {{
            const u = sm((ph - 1.8) / 1.4);
            ly = 0.0; dF1 = 1.0; dF2 = 0.0;
            px = 0.0; py = 0.35; pz = lp(2.55, -0.18, u); pyaw = Math.PI; pMoving = true;
            ledTxt = '1 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 4.0) {{
            ly = 0.0; dF1 = 1.0 - sm((ph - 3.3) / 0.7); dF2 = 0.0;
            px = 0.0; py = 0.35; pz = -0.18; pyaw = lp(Math.PI, 0.0, sm((ph - 3.2) / 0.7));
            ledTxt = '1 ▲'; ledCol = '#F6C973';
          }} else if (ph < 8.0) {{
            const u = sm((ph - 4.0) / 4.0);
            ly = 3.85 * u; dF1 = 0.0; dF2 = 0.0;
            px = 0.0; py = 0.35 + ly; pz = -0.18; pyaw = 0.0;
            ledTxt = '▲ 1→2'; ledCol = '#72E8E1';
          }} else if (ph < 9.0) {{
            ly = 3.85; dF1 = 0.0; dF2 = sm((ph - 8.0) / 1.0);
            px = 0.0; py = 4.20; pz = -0.18; pyaw = 0.0;
            ledTxt = '2 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 10.6) {{
            const u = sm((ph - 9.0) / 1.6);
            ly = 3.85; dF1 = 0.0; dF2 = 1.0;
            px = 0.0; py = 4.20; pz = lp(-0.18, 2.55, u); pyaw = 0.0; pMoving = true;
            ledTxt = '2 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 12.6) {{
            const u = sm((ph - 10.6) / 2.0);
            ly = 3.85; dF1 = 0.0; dF2 = 1.0 - sm((ph - 10.7) / 0.9);
            px = lp(0.0, 5.4, u); py = 4.20; pz = 2.55; pyaw = Math.PI / 2; pMoving = true;
            ledTxt = '2 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 14.8) {{
            const u = sm((ph - 12.6) / 2.2);
            ly = 3.85; dF1 = 0.0; dF2 = sm((ph - 13.8) / 1.0);
            px = lp(5.4, 0.0, u); py = 4.20; pz = 2.55; pyaw = -Math.PI / 2; pMoving = true;
            ledTxt = '2 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 16.2) {{
            const u = sm((ph - 14.8) / 1.4);
            ly = 3.85; dF1 = 0.0; dF2 = 1.0;
            px = 0.0; py = 4.20; pz = lp(2.55, -0.18, u); pyaw = Math.PI; pMoving = true;
            ledTxt = '2 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 17.0) {{
            ly = 3.85; dF1 = 0.0; dF2 = 1.0 - sm((ph - 16.3) / 0.7);
            px = 0.0; py = 4.20; pz = -0.18; pyaw = lp(Math.PI, 0.0, sm((ph - 16.2) / 0.7));
            ledTxt = '2 ▼'; ledCol = '#F6C973';
          }} else if (ph < 20.5) {{
            const u = sm((ph - 17.0) / 3.5);
            ly = 3.85 * (1.0 - u); dF1 = 0.0; dF2 = 0.0;
            px = 0.0; py = 0.35 + ly; pz = -0.18; pyaw = 0.0;
            ledTxt = '▼ 2→1'; ledCol = '#72E8E1';
          }} else if (ph < 21.4) {{
            ly = 0.0; dF1 = sm((ph - 20.5) / 0.9); dF2 = 0.0;
            px = 0.0; py = 0.35; pz = -0.18; pyaw = 0.0;
            ledTxt = '1 ●'; ledCol = '#9EE0BE';
          }} else if (ph < 22.6) {{
            const u = sm((ph - 21.4) / 1.2);
            ly = 0.0; dF1 = 1.0; dF2 = 0.0;
            px = 0.0; py = 0.35; pz = lp(-0.18, 2.55, u); pyaw = 0.0; pMoving = true;
            ledTxt = '1 ●'; ledCol = '#9EE0BE';
          }} else {{
            const u = sm((ph - 22.6) / 1.4);
            ly = 0.0; dF1 = 1.0 - sm((ph - 22.7) / 0.9); dF2 = 0.0;
            px = lp(0.0, -4.6, u); py = 0.35; pz = lp(2.55, 2.65, u); pyaw = -Math.PI / 2; pMoving = true;
            ledTxt = '1 ●'; ledCol = '#9EE0BE';
          }}
        }}

        if (liftCabObj) liftCabObj.position.y = ly;
        if (doorF1L) doorF1L.position.x = -0.64 * dF1;
        if (doorF1R) doorF1R.position.x =  0.64 * dF1;
        if (doorF2L) doorF2L.position.x = -0.64 * dF2;
        if (doorF2R) doorF2R.position.x =  0.64 * dF2;
        updateLiftLED(ledTxt, ledCol);

        elevPairGrp.position.set(px, py, pz);
        elevPairGrp.rotation.y = pyaw;
        const cgSwing = pMoving ? Math.sin(t * 6.0) * 0.38 : 0.0;
        elevCaregiver.userData.legL.rotation.x = cgSwing;
        elevCaregiver.userData.legR.rotation.x = -cgSwing;

        window.__aunjaiLiftState = {{ ly: Number(ly.toFixed(2)), dF1: Number(dF1.toFixed(2)), dF2: Number(dF2.toFixed(2)), led: ledTxt, pairY: Number(py.toFixed(2)), pairZ: Number(pz.toFixed(2)) }};

        // Update 64 Instanced Multi-Tier Parabolic Fountain Droplets in 1 Draw Call
        for (let i = 0; i < dropCount; i++) {{
          const fd = fountainDrops[i];
          const p = (t * 0.95 + fd.phase) % 1.0;
          let rad, arcY, sc;
          if (fd.tier === 0) {{
            // Crown spray: Golden Lotus Bud (y=2.52) -> Tier 2 Lotus Bowl (r=0.62, y=1.80)
            rad = 0.06 + 0.56 * p;
            arcY = 2.52 + 0.55 * Math.sin(p * Math.PI) - p * 0.72;
            sc = 0.85;
          }} else if (fd.tier === 1) {{
            // Mid cascade: Tier 2 Rim (r=0.66, y=1.78) -> Tier 1 Lotus Bowl (r=1.08, y=1.08)
            rad = 0.66 + 0.44 * p;
            arcY = 1.78 + 0.24 * Math.sin(p * Math.PI) - p * 0.70;
            sc = 0.95;
          }} else {{
            // Outer cascade: Tier 1 Rim (r=1.08, y=1.08) -> Recessed Basin Pool (r=1.92, y=0.45)
            rad = 1.08 + 0.84 * p;
            arcY = 1.08 + 0.26 * Math.sin(p * Math.PI) - p * 0.63;
            sc = 1.05;
          }}
          dummy.position.set(fx + Math.cos(fd.angle) * rad, Math.max(0.45, arcY), fz + Math.sin(fd.angle) * rad);
          dummy.rotation.set(0, 0, 0);
          dummy.scale.set(sc, sc * 1.25, sc);
          dummy.updateMatrix();
          dropInst.setMatrixAt(i, dummy.matrix);
        }}
        dropInst.instanceMatrix.needsUpdate = true;

        const r1s = 0.6 + ((t * 0.65) % 1.0) * 3.1;
        ripple1.scale.set(r1s, r1s, 1);
        rippleMat1.opacity = 0.70 * (1.0 - ((t * 0.65) % 1.0));
        const r2s = 0.6 + (((t * 0.65) + 0.5) % 1.0) * 3.1;
        ripple2.scale.set(r2s, r2s, 1);
        rippleMat2.opacity = 0.58 * (1.0 - (((t * 0.65) + 0.5) % 1.0));

        controls.update();
        if (bloomActive) composer.render();
        else renderer.render(scene, camera);
      }};
      if (is3DViewportActive()) {{
        scultaActive = true;
        scultaRafId = requestAnimationFrame(scultaTickFn);
      }}
      if (IS_MOBILE_3D) {{
        document.addEventListener('visibilitychange', () => {{
          window.__setSculta3DActive(!document.hidden);
        }});
      }}
    }}, (err) => {{
      console.error('GLB parse failed:', err);
      canvas.style.display = 'none';
      const fb = document.getElementById('sculta-3d-fallback');
      if (fb) fb.style.display = 'block';
    }});
  }} catch (e) {{
    console.error('WebGL fallback:', e);
    canvas.style.display = 'none';
    const fb = document.getElementById('sculta-3d-fallback');
    if (fb) fb.style.display = 'block';
    if (statusEl) statusEl.textContent = 'แสดงภาพ Sculta 3D Isometric (โหมดสำรอง)';
  }}
}};
if (!IS_MOBILE_3D && typeof slides !== 'undefined' && slides[currentIdx]?.dataset.slide === '11') {{
  window.__ensureSculta3D();
}}
/* === AUNJAI_3D_MODULE_END === */
</script>
</body>
</html>
'''

OUT_HTML.write_text(html, encoding="utf-8")
print(f"Generated Projector-Ready Living-3D presentation: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")

from build_mobile_3d import build_mobile_3d
build_mobile_3d()
