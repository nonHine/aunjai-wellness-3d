import base64
from pathlib import Path

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
DECK_HTML = ROOT / "aunjai_presentation.html"
GLB_PATH = ROOT / "assets" / "3d" / "aunjai_building.glb"
OUT_MOBILE = ROOT / "aunjai_mobile_3d.html"

START_MARK = "/* === AUNJAI_3D_MODULE_START === */"
END_MARK = "/* === AUNJAI_3D_MODULE_END === */"

SVG_ICONS = {
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "sunset": '<path d="M12 10V2"/><path d="m4.93 10.93 1.41 1.41"/><path d="M2 18h2"/><path d="M20 18h2"/><path d="m19.07 10.93-1.41 1.41"/><path d="M22 22H2"/><path d="M16 18a4 4 0 0 0-8 0"/>',
    "moon": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "building": '<path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 9h1"/><path d="M14 9h1"/><path d="M9 13h1"/><path d="M14 13h1"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "heart_pulse": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "trees": '<path d="M10 10v.2A3 3 0 0 1 8.9 16H5a3 3 0 0 1-1-5.8V10a3 3 0 0 1 6 0Z"/><path d="M7 16v6"/><path d="M13 19v3"/><path d="M12 19h8.3a1 1 0 0 0 .7-1.7L18 14h.3a1 1 0 0 0 .7-1.7L16 9h.2a1 1 0 0 0 .8-1.7L13 3l-1.4 1.5"/>',
    "map_pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "refresh": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    "chevron_left": '<polyline points="15 18 9 12 15 6"/>',
    "chevron_right": '<polyline points="9 18 15 12 9 6"/>',
    "chevron_up": '<polyline points="18 15 12 9 6 15"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
}

def ico(name: str, size: int = 15) -> str:
    return f'<svg class="svg-ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SVG_ICONS[name]}</svg>'

ZONE_ITEMS = [
    ("zone_a",       "ext", "#D9A76A", "โซน A · ประตู & รปภ.",       "ซุ้มทางเข้า ป้อม รปภ. ป้ายอุ่นใจ"),
    ("sala",         "ext", "#B87846", "โซน C-1 · ศาลาไทย NE",        "ทางลาด UD ชุดน้ำชา 2 ผู้สูงวัย"),
    ("fountain",     "ext", "#4BB2C2", "โซน C-2 · น้ำพุบัว SE",       "บ่อแปดเหลี่ยม สายน้ำ 2 ชั้น"),
    ("pier_lake",    "ext", "#3A949E", "ท่าน้ำไม้ & บึงแก่นนคร",       "ทางเดินริมน้ำ ท่าน้ำชมวิว"),
    ("g1_lobby",     "f1",  "#5DA385", "G1 โถงต้อนรับ & ทางลาด",     "โซฟาแขก ทางลาด UD 1:12"),
    ("g3_desk",      "f1",  "#C2593A", "G3 Smart Desk 24 ชม.",       "จอชีพจรคู่ รถเข็นยา กลางโถง"),
    ("g4_rehab",     "f1",  "#6CC4A1", "G4 ห้องกายภาพบำบัด",         "บาร์คู่ จักรยานปั่น นักกายภาพ"),
    ("g7_service",   "f1",  "#9A8C78", "G7 ครัว-ซักรีดหลังบ้าน",      "แยกประตูบริการทิศเหนือขาด"),
    ("g8_wc",        "f1",  "#4FB6A8", "G8-WC ห้องน้ำกลาง UD",        "2 ห้องหลังลิฟต์ กันลื่น R10/R11"),
    ("g2_wellness",  "f1",  "#3A6B57", "G2 โถง Wellness 100 ตร.ม.",   "4 โต๊ะอาหาร บุฟเฟต์กาแฟ"),
    ("room_closeup", "f1",  "#E2A96B", "G5-2 ห้องนอน Close-Up",      "เตียง ทีวี แอร์ ตู้เย็น ห้องน้ำ UD"),
    ("f1_rooms",     "f1",  "#D9A76A", "ห้องพักชั้น 1 · 10 เตียง",     "7 ห้องแถวใต้ เดี่ยว 4 + คู่ 3"),
    ("lift_focus",   "f2",  "#E6B86E", "G8/U5 ลิฟต์กระจก 2 ชั้น",     "ประตูเปิด-ปิดจริง + LED + รถเข็น"),
    ("u3_f2_desk",   "f2",  "#C2593A", "U3 Care Desk ชั้น 2",         "เคาน์เตอร์ + ห้องผ้าสะอาด 18 ตร.ม."),
    ("u4_f2_lounge", "f2",  "#4C8B72", "U4 มุมหนังสือ & ชงชา",         "ฝั่งตะวันออก วิวสวน & บึง"),
    ("f2_rooms",     "f2",  "#82B89B", "ห้องพักชั้น 2 · 20 เตียง",     "14 ห้อง ปีกเหนือ-ใต้ (เดี่ยว 8 คู่ 6)"),
]


def build_mobile_3d() -> Path:
    deck_text = DECK_HTML.read_text(encoding="utf-8")
    i0 = deck_text.find(START_MARK)
    i1 = deck_text.find(END_MARK)
    if i0 < 0 or i1 < 0:
        raise RuntimeError("Could not find AUNJAI_3D_MODULE markers in aunjai_presentation.html")
    shared_3d_module = deck_text[i0 : i1 + len(END_MARK)]
    glb_b64 = base64.b64encode(GLB_PATH.read_bytes()).decode("ascii")

    zone_buttons_html = "\n".join(
        f'      <button type="button" class="m-zone-btn" data-zone-focus="{key}" data-cat="{cat}">'
        f'<span class="mz-dot" style="background:{dot};"></span>'
        f'<span class="mz-copy"><span class="mz-code">{title}</span><span class="mz-sub">{sub}</span></span>'
        f'</button>'
        for key, cat, dot, title, sub in ZONE_ITEMS
    )

    html = f'''<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover"/>
<meta name="theme-color" content="#0B1F1A"/>
<meta name="apple-mobile-web-app-capable" content="yes"/>
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"/>
<title>อุ่นใจ เวลเนส 3D — Mobile Interactive Explorer</title>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Thai:wght@400;500;600;700&family=JetBrains+Mono:wght@600;700&family=Noto+Serif+Thai:wght@700;800&display=swap" rel="stylesheet"/>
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
  --cream: #FAF7F2;
  --forest: #14332B;
  --forest-deep: #0B1F1A;
  --moss: #3A6B57;
  --terracotta: #C2593A;
  --clay-gold: #D9A76A;
  --ink: #1C1917;
  --font-display: 'Noto Serif Thai', Georgia, serif;
  --font-body: 'IBM Plex Sans Thai', 'Sarabun', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --dur-micro: 80ms;
  --dur-quick: 150ms;
  --dur-fast: 250ms;
  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-exit: cubic-bezier(0.4, 0, 1, 1);
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }}
html, body {{
  width: 100%; height: 100%; height: 100dvh; overflow: hidden;
  background: var(--forest-deep); color: var(--travertine);
  font-family: var(--font-body);
  overscroll-behavior: none;
}}
.svg-ico {{ flex-shrink: 0; vertical-align: -0.14em; }}

/* Full-Viewport WebGL Stage */
#sculta-3d-wrap {{
  position: fixed; inset: 0; width: 100%; height: 100%;
  background: #0F231E; overflow: hidden;
}}
#sculta-3d-canvas {{
  position: absolute; inset: 0; width: 100%; height: 100%; display: block;
  touch-action: none; -webkit-user-select: none; user-select: none;
  cursor: grab;
}}
#sculta-3d-fallback {{
  display: none; position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain;
}}

/* Splash Progress Loading Overlay */
#mobile-splash {{
  position: fixed; inset: 0; z-index: 900;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px;
  padding: 28px;
  background: radial-gradient(circle at 50% 35%, #183E34 0%, #0B1F1A 82%);
  transition: opacity var(--dur-fast) var(--ease-out), visibility 0s linear var(--dur-fast);
}}
#mobile-splash.hidden {{
  opacity: 0; visibility: hidden; pointer-events: none;
}}
.splash-bar {{
  width: min(260px, 72vw); height: 6px; border-radius: 999px; overflow: hidden;
  background: rgba(217,167,106,0.2); border: 1px solid rgba(217,167,106,0.35);
}}
.splash-fill {{
  width: 68%; height: 100%; border-radius: 999px;
  background: linear-gradient(90deg, var(--terracotta), var(--clay-gold), #FFF1CF);
  animation: splashLoad 1.2s var(--ease-out) infinite alternate;
}}
@keyframes splashLoad {{
  0% {{ transform: translateX(-35%); }}
  100% {{ transform: translateX(48%); }}
}}

/* Top Floating Glass HUD (Safe-Area Aware) */
#top-hud {{
  position: fixed; top: 0; left: 0; right: 0; z-index: 40;
  padding: max(10px, env(safe-area-inset-top)) 10px 8px 10px;
  display: flex; flex-direction: column; gap: 7px;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(8,22,19,0.82) 0%, rgba(8,22,19,0.42) 72%, rgba(8,22,19,0) 100%);
}}
.hud-row {{
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  pointer-events: auto;
}}
.brand-pill {{
  display: inline-flex; align-items: center; gap: 6px; min-width: 0; flex-shrink: 1; overflow: hidden;
  background: rgba(11,31,26,0.88); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1.5px solid rgba(217,167,106,0.52); border-radius: 999px;
  padding: 4px 9px 4px 6px; box-shadow: 0 6px 18px rgba(0,0,0,0.35);
}}
.brand-title {{
  font-family: var(--font-display); font-size: 13.5px; font-weight: 800; color: #FFFFFF;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
#sculta-fps-badge {{
  font-family: var(--font-mono); font-size: 10px; font-weight: 700; color: #9EE0BE;
  background: rgba(158,224,190,0.12); border: 1px solid rgba(158,224,190,0.35);
  border-radius: 999px; padding: 2px 6px; white-space: nowrap; flex-shrink: 0;
}}
.mood-strip {{
  display: flex; align-items: center; gap: 3px; flex-shrink: 0;
  background: rgba(11,31,26,0.88); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(217,167,106,0.4); border-radius: 999px; padding: 3px;
}}
.m-pill {{
  display: inline-flex; align-items: center; justify-content: center; gap: 3px;
  min-height: 32px; padding: 4px 8px; border-radius: 999px; border: 1px solid transparent;
  background: transparent; color: #E5DFD3; font-family: var(--font-body);
  font-size: 11.5px; font-weight: 700; white-space: nowrap; cursor: pointer;
  transition: background var(--dur-quick) ease, color var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
.m-pill:active {{ transform: scale(0.95); }}
.m-pill.active {{
  background: var(--clay-gold); color: var(--forest-deep); border-color: #F2CE96; font-weight: 800;
}}

.scroll-bar {{
  display: flex; align-items: center; gap: 6px; overflow-x: auto; overflow-y: hidden;
  -webkit-overflow-scrolling: touch; scrollbar-width: none;
  padding: 1px 0;
}}
.scroll-bar::-webkit-scrollbar {{ display: none; }}
.m-chip {{
  display: inline-flex; align-items: center; gap: 5px; flex-shrink: 0;
  min-height: 36px; padding: 6px 11px; border-radius: 999px;
  background: rgba(11,31,26,0.86); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  border: 1.2px solid rgba(217,167,106,0.38); color: #F3EFE6;
  font-family: var(--font-body); font-size: 12.5px; font-weight: 700; white-space: nowrap; cursor: pointer;
  transition: background var(--dur-quick) ease, border-color var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
.m-chip:active {{ transform: scale(0.96); }}
.m-chip.active {{
  background: var(--terracotta); color: #FFFFFF; border-color: var(--clay-gold);
}}
.m-chip.util-active {{
  background: #235346; color: var(--clay-gold); border-color: var(--clay-gold);
}}

/* Gesture Hint Pill (Auto-fades after first touch) */
#gesture-hint {{
  position: fixed; left: 50%; top: 108px; transform: translateX(-50%); z-index: 30;
  background: rgba(11,31,26,0.78); backdrop-filter: blur(8px);
  border: 1px solid rgba(217,167,106,0.42); border-radius: 999px;
  padding: 5px 13px; font-size: 11.5px; font-weight: 600; color: #F3EFE6;
  white-space: nowrap; pointer-events: none;
  transition: opacity 0.4s ease;
}}
#gesture-hint.faded {{ opacity: 0; }}

/* Bottom Collapsible Focus Zone Thumb Sheet (Aman / Kinfolk Luxury Glass) */
#mobile-sheet {{
  position: fixed; left: 0; right: 0; bottom: 0; z-index: 50;
  background: rgba(11, 31, 26, 0.94); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
  border-top: 2px solid var(--clay-gold);
  border-radius: 18px 18px 0 0;
  padding: 8px 12px max(12px, env(safe-area-inset-bottom)) 12px;
  box-shadow: 0 -16px 42px rgba(0,0,0,0.58);
  display: flex; flex-direction: column; gap: 9px;
  max-height: 76dvh;
  transition: transform var(--dur-fast) var(--ease-out);
}}
.sheet-handle {{
  width: 42px; height: 4px; border-radius: 999px; background: rgba(217,167,106,0.55);
  margin: 0 auto 2px auto; cursor: pointer;
}}
.zone-summary {{
  display: flex; flex-direction: column; gap: 2px; padding: 0 2px;
}}
#zone-live-title {{
  font-family: var(--font-display); font-size: 15.5px; font-weight: 800; color: var(--clay-gold);
  line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
#zone-live-desc {{
  font-size: 12.2px; color: #E5DFD3; line-height: 1.38;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}

/* Stepper & Expand Bar (44px+ Thumb Targets) */
.dock-actions {{
  display: grid; grid-template-columns: 46px 1fr 46px; gap: 8px; align-items: center;
}}
.step-btn {{
  height: 44px; border-radius: 10px; border: 1.5px solid rgba(217,167,106,0.45);
  background: rgba(255,255,255,0.08); color: var(--clay-gold);
  display: flex; align-items: center; justify-content: center; cursor: pointer;
  transition: background var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
.step-btn:active {{ transform: scale(0.94); background: rgba(217,167,106,0.22); }}
#btn-sheet-toggle {{
  height: 44px; border-radius: 10px; border: 1.5px solid var(--clay-gold);
  background: linear-gradient(135deg, #1A463B, #113028); color: #FFFFFF;
  font-family: var(--font-body); font-size: 14px; font-weight: 800;
  display: flex; align-items: center; justify-content: center; gap: 8px; cursor: pointer;
  transition: background var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
#btn-sheet-toggle:active {{ transform: scale(0.97); }}
#btn-sheet-toggle .chev-ico {{ transition: transform var(--dur-fast) var(--ease-out); }}
#mobile-sheet.expanded #btn-sheet-toggle {{ background: var(--terracotta); border-color: #F2CE96; }}
#mobile-sheet.expanded #btn-sheet-toggle .chev-ico {{ transform: rotate(180deg); }}

/* Expandable 16-Zone Drawer */
#sheet-drawer {{
  display: flex; flex-direction: column; gap: 8px; overflow: hidden;
  max-height: 0; opacity: 0; pointer-events: none;
  transition: max-height var(--dur-quick) var(--ease-exit), opacity var(--dur-quick) ease;
}}
#mobile-sheet.expanded #sheet-drawer {{
  max-height: 52dvh; opacity: 1; pointer-events: auto;
  transition: max-height var(--dur-fast) var(--ease-out), opacity var(--dur-fast) ease;
}}
#zone-cat-bar {{
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 5px;
}}
.zone-cat-btn {{
  min-height: 36px; border-radius: 8px; border: 1px solid rgba(217,167,106,0.32);
  background: rgba(255,255,255,0.06); color: #DFD8CA;
  font-family: var(--font-body); font-size: 12px; font-weight: 700; cursor: pointer;
  transition: background var(--dur-quick) ease, color var(--dur-quick) ease;
}}
.zone-cat-btn.active {{
  background: var(--clay-gold); color: var(--forest-deep); border-color: var(--clay-gold); font-weight: 800;
}}
#zone-grid-16 {{
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px;
  overflow-x: hidden; overflow-y: auto; -webkit-overflow-scrolling: touch;
  padding: 0 2px 4px 0;
  scrollbar-width: thin; scrollbar-color: rgba(217,167,106,0.45) transparent;
}}
#zone-grid-16::-webkit-scrollbar {{ width: 4px; height: 0; }}
#zone-grid-16::-webkit-scrollbar-track {{ background: transparent; }}
#zone-grid-16::-webkit-scrollbar-thumb {{ background: rgba(217,167,106,0.45); border-radius: 999px; }}
.m-zone-btn {{
  display: flex; align-items: center; gap: 7px; text-align: left; min-width: 0; overflow: hidden;
  min-height: 50px; padding: 7px 8px; border-radius: 9px;
  background: rgba(255,255,255,0.07); border: 1.2px solid rgba(217,167,106,0.26);
  color: #FAF7F2; font-family: var(--font-body); cursor: pointer;
  transition: background var(--dur-quick) ease, border-color var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
.m-zone-btn:active {{ transform: scale(0.97); }}
.m-zone-btn.active {{
  background: rgba(194, 89, 58, 0.92); border-color: var(--clay-gold);
  box-shadow: 0 4px 14px rgba(194, 89, 58, 0.35);
}}
.m-zone-btn.zone-hidden {{ display: none; }}
.mz-dot {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; border: 1.5px solid rgba(255,255,255,0.75); }}
.mz-copy {{ display: flex; flex-direction: column; min-width: 0; gap: 1px; }}
.mz-code {{ font-size: 12.2px; font-weight: 800; color: #FFFFFF; line-height: 1.2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.mz-sub {{ font-size: 10.6px; color: #D7D0C2; line-height: 1.2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.m-zone-btn.active .mz-sub {{ color: #FFF1E2; }}

/* Tablet / Desktop Wide Screen Adaptation */
@media (min-width: 768px) {{
  #top-hud {{ padding: 14px 20px 10px 20px; }}
  #mobile-sheet {{
    left: auto; right: 16px; bottom: 16px; width: 420px;
    border-radius: 16px; border: 1.8px solid var(--clay-gold);
    padding: 12px 14px;
  }}
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }}
}}
</style>
</head>
<body>

<!-- Full-Screen 3D WebGL Canvas -->
<div id="sculta-3d-wrap">
  <canvas id="sculta-3d-canvas"></canvas>
  <img id="sculta-3d-fallback" src="./assets/3d/aunjai_building_iso.png" alt="AunJai Wellness 3D"/>
</div>

<!-- Splash Loading Screen -->
<div id="mobile-splash" role="status" aria-live="polite">
  <svg width="74" height="74" viewBox="0 0 64 64" fill="none" aria-hidden="true">
    <circle cx="32" cy="32" r="30" stroke="#D9A76A" stroke-width="2.4" fill="rgba(11,31,26,0.75)"/>
    <path d="M16 32L32 17L48 32" stroke="#F3EFE6" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M21 30V45H43V30" stroke="#D9A76A" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M32 39.5C32 39.5 26 35.8 26 31.6C26 29.6 27.5 28.2 29.2 28.2C30.5 28.2 31.5 29 32 29.9C32.5 29 33.5 28.2 34.8 28.2C36.5 28.2 38 29.6 38 31.6C38 35.8 32 39.5 32 39.5Z" fill="#C2593A"/>
  </svg>
  <div style="text-align:center;">
    <div style="font-family:var(--font-display);font-size:21px;font-weight:800;color:#FFFFFF;">อุ่นใจ เวลเนส เนอร์สซิ่งโฮม ขอนแก่น</div>
    <div style="font-size:13px;color:var(--clay-gold);margin-top:4px;font-weight:600;">กำลังโหลดอาคาร 3 มิติ (30 เตียง · 16 โซน · ไฟกลางคืน)</div>
  </div>
  <div class="splash-bar"><div class="splash-fill"></div></div>
</div>

<!-- Top Floating Glass HUD -->
<header id="top-hud">
  <div class="hud-row">
    <div class="brand-pill">
      <svg width="24" height="24" viewBox="0 0 64 64" fill="none" aria-hidden="true">
        <circle cx="32" cy="32" r="30" stroke="#D9A76A" stroke-width="3" fill="#0B1F1A"/>
        <path d="M16 33L32 18L48 33" stroke="#FAF7F2" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="32" cy="37" r="6" fill="#C2593A"/>
      </svg>
      <span class="brand-title">อุ่นใจ 3D</span>
      <span id="sculta-fps-badge">60 FPS</span>
    </div>
    <div class="mood-strip" role="group" aria-label="เลือกเวลาและแสงไฟ">
      <button type="button" class="m-pill active" id="btn-3d-day">{ico("sun", 14)} กลางวัน</button>
      <button type="button" class="m-pill" id="btn-3d-sunset">{ico("sunset", 14)} เย็น</button>
      <button type="button" class="m-pill" id="btn-3d-night">{ico("moon", 14)} กลางคืน</button>
    </div>
  </div>

  <div class="hud-row">
    <div class="scroll-bar" role="toolbar" aria-label="เลือกชั้นอาคารและเครื่องมือ">
      <button type="button" class="m-chip active" data-3d-view="exterior">{ico("building", 14)} ภาพรวม</button>
      <button type="button" class="m-chip" data-3d-view="f2">{ico("layers", 14)} ชั้น 2 (20 เตียง)</button>
      <button type="button" class="m-chip" data-3d-view="f1">{ico("heart_pulse", 14)} ชั้น 1 (10 เตียง)</button>
      <button type="button" class="m-chip" data-3d-view="garden">{ico("trees", 14)} สวน &amp; บึง</button>
      <button type="button" class="m-chip" id="btn-3d-pins">{ico("map_pin", 14)} ป้าย 3D</button>
      <button type="button" class="m-chip" id="btn-3d-quality">60fps</button>
      <button type="button" class="m-chip" id="btn-3d-reset">{ico("refresh", 14)} รีเซ็ต</button>
    </div>
  </div>
</header>

<div id="gesture-hint">1 นิ้วหมุน 360° · 2 นิ้วซูม/แพน · แตะ Focus Zones ด้านล่าง</div>
<span id="sculta-mode-label" style="display:none;"></span>

<!-- Bottom Collapsible Focus Zone Thumb Sheet -->
<section id="mobile-sheet" aria-label="เลือกโซนโฟกัสอาคาร 3 มิติ">
  <div class="sheet-handle" id="sheet-handle" title="แตะเปิด/ปิดรายการ Focus Zones"></div>
  <div class="zone-summary">
    <div id="zone-live-title">ภาพรวมเมืองขอนแก่น &amp; อาคาร 2 ชั้น (30 เตียง)</div>
    <div id="zone-live-desc">หมุนชมอาคารอุ่นใจ เวลเนส ริมบึงแก่นนคร ครบ 16 โซน พร้อมระบบไฟกลางคืน 8 โซน และลิฟต์เคลื่อนที่จริง</div>
  </div>

  <div class="dock-actions">
    <button type="button" class="step-btn" id="btn-zone-prev" aria-label="โซนก่อนหน้า">{ico("chevron_left", 20)}</button>
    <button type="button" id="btn-sheet-toggle" aria-expanded="false">
      {ico("compass", 16)} <span id="sheet-toggle-label">Focus Zones (16 โซน)</span> <span class="chev-ico">{ico("chevron_up", 16)}</span>
    </button>
    <button type="button" class="step-btn" id="btn-zone-next" aria-label="โซนถัดไป">{ico("chevron_right", 20)}</button>
  </div>

  <div id="sheet-drawer">
    <div id="zone-cat-bar" role="tablist" aria-label="กรองหมวดโซน">
      <button type="button" class="zone-cat-btn active" data-zone-cat="all">ทั้งหมด (16)</button>
      <button type="button" class="zone-cat-btn" data-zone-cat="ext">ภายนอก (4)</button>
      <button type="button" class="zone-cat-btn" data-zone-cat="f1">ชั้น 1 (8)</button>
      <button type="button" class="zone-cat-btn" data-zone-cat="f2">ชั้น 2 (4)</button>
    </div>
    <div id="zone-grid-16">
{zone_buttons_html}
    </div>
  </div>
</section>

<script id="glb-base64" type="text/plain">{glb_b64}</script>

<script>
window.__MOBILE_3D_APP = true;

(function initMobileShell() {{
  const sheet = document.getElementById('mobile-sheet');
  const toggleBtn = document.getElementById('btn-sheet-toggle');
  const toggleLbl = document.getElementById('sheet-toggle-label');
  const handle = document.getElementById('sheet-handle');
  const splash = document.getElementById('mobile-splash');
  const hint = document.getElementById('gesture-hint');
  const liveTitleEl = document.getElementById('zone-live-title');
  const liveDescEl = document.getElementById('zone-live-desc');
  const ZONE_KEYS = {repr([z[0] for z in ZONE_ITEMS])};
  let curZoneIdx = -1;

  function setSheetExpanded(exp) {{
    sheet.classList.toggle('expanded', exp);
    toggleBtn.setAttribute('aria-expanded', exp ? 'true' : 'false');
    if (exp) {{
      toggleLbl.textContent = 'ซ่อนรายการโซน';
    }} else {{
      toggleLbl.textContent = curZoneIdx >= 0
        ? `Focus Zones (${{curZoneIdx + 1}} / ${{ZONE_KEYS.length}})`
        : `Focus Zones (${{ZONE_KEYS.length}} โซน)`;
    }}
  }}

  toggleBtn.addEventListener('click', () => setSheetExpanded(!sheet.classList.contains('expanded')));
  handle.addEventListener('click', () => setSheetExpanded(!sheet.classList.contains('expanded')));

  document.getElementById('btn-zone-prev').addEventListener('click', () => {{
    curZoneIdx = curZoneIdx <= 0 ? ZONE_KEYS.length - 1 : curZoneIdx - 1;
    if (window.__focusSculta3DZone) window.__focusSculta3DZone(ZONE_KEYS[curZoneIdx]);
  }});
  document.getElementById('btn-zone-next').addEventListener('click', () => {{
    curZoneIdx = (curZoneIdx + 1) % ZONE_KEYS.length;
    if (window.__focusSculta3DZone) window.__focusSculta3DZone(ZONE_KEYS[curZoneIdx]);
  }});
  document.getElementById('btn-3d-reset').addEventListener('click', () => {{
    curZoneIdx = -1;
    if (window.__applySculta3DView) window.__applySculta3DView('exterior');
    setSheetExpanded(false);
  }});

  function hideHint() {{ if (hint) hint.classList.add('faded'); }}
  setTimeout(hideHint, 4200);
  const canvas = document.getElementById('sculta-3d-canvas');
  ['pointerdown', 'wheel', 'touchstart'].forEach(evt => {{
    canvas.addEventListener(evt, hideHint, {{ once: true, passive: true }});
  }});
  toggleBtn.addEventListener('click', hideHint, {{ once: true }});

  window.__on3DZoneApplied = function(zoneKey, cfg) {{
    const idx = ZONE_KEYS.indexOf(zoneKey);
    if (idx >= 0) curZoneIdx = idx;
    if (liveTitleEl && cfg) liveTitleEl.textContent = cfg.title;
    if (liveDescEl && cfg) liveDescEl.textContent = cfg.label;
    setSheetExpanded(false);
  }};

  window.__on3DViewApplied = function(mode) {{
    curZoneIdx = -1;
    const vMap = {{
      exterior: ['ภาพรวมเมืองขอนแก่น & อาคาร 2 ชั้น (30 เตียง)', 'ซุ้มประตู ป้อม รปภ. รถสัญจร รอบบึงแก่นนคร และอาคารสไตล์โมเดิร์นทรอปิคอล'],
      f2: ['เปิดหลังคาชั้น 2 (14 ห้อง · 20 เตียง)', 'U3 Care Desk + ห้องผ้าสะอาด (ตะวันตก), ลิฟต์กลาง U5 และ U4 มุมหนังสือ-ชงชา (ตะวันออก)'],
      f1: ['ผ่าดูชั้น 1 (7 ห้อง · 10 เตียง + G7 + G4 + WC)', 'ผ่าตัดคลีนไร้กันสาดลอย เห็นครบทุกห้องนอน โถง Wellness 100 ตร.ม. ครัวหลังบ้าน และกายภาพ'],
      garden: ['สวนบำบัด 250 ตร.ม. ศาลาไทย น้ำพุบัว & บึงแก่นนคร', 'ทางเดินวนกันลื่น 1.80 ม. ศาลาไทย NE บ่อน้ำพุบัว 2 ชั้น SE ท่าน้ำไม้ และริมบึง']
    }};
    if (vMap[mode] && liveTitleEl && liveDescEl) {{
      liveTitleEl.textContent = vMap[mode][0];
      liveDescEl.textContent = vMap[mode][1];
    }}
    if (!sheet.classList.contains('expanded')) {{
      toggleLbl.textContent = `Focus Zones (${{ZONE_KEYS.length}} โซน)`;
    }}
  }};

  window.__on3DReady = function() {{
    if (splash) splash.classList.add('hidden');
    window.__mobile3DReady = true;
  }};
}})();
</script>

<script type="module">
{shared_3d_module}
if (window.__ensureSculta3D) window.__ensureSculta3D();
</script>
</body>
</html>
'''
    OUT_MOBILE.write_text(html, encoding="utf-8")
    print(f"Generated Standalone Mobile 3D Explorer: {OUT_MOBILE} ({OUT_MOBILE.stat().st_size:,} bytes)")
    return OUT_MOBILE


if __name__ == "__main__":
    build_mobile_3d()
