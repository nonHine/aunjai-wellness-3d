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
    "slides": '<rect x="2" y="4" width="20" height="14" rx="2"/><path d="M8 21h8"/><path d="M12 18v3"/>',
}

def ico(name: str, size: int = 15) -> str:
    return f'<svg class="svg-ico" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SVG_ICONS[name]}</svg>'

ZONE_ITEMS = [
    ("zone_a",       "ext", "#D9A76A", "โซน A · โรงจอด UD & ไม้กั้น",  "ช่อง UD สีฟ้า รถตู้ศูนย์ รปภ."),
    ("sala",         "ext", "#B87846", "โซน C-1 · ศาลาไทย NE",        "ชุดน้ำชา คอร์กี้ แมวส้ม นกสวน"),
    ("fountain",     "ext", "#4BB2C2", "โซน C-2 · บ่อน้ำพุ & ปลาคาร์ป", "ปลาคาร์ป 8 ตัว แมววิเชียรมาศ"),
    ("pier_lake",    "ext", "#3A949E", "ท่าน้ำไม้ & เป็ดบึงแก่นนคร",    "เป็ดแม่-ลูก 5 ตัว ทางเดินริมน้ำ"),
    ("g1_lobby",     "f1",  "#5DA385", "G1 โถงต้อนรับ & เช็กอิน",      "พนักงานต้อนรับ ญาติจากซอง S2"),
    ("g3_desk",      "f1",  "#C2593A", "G3 Smart Desk 24 ชม.",       "พยาบาลรับส่งเวรพร้อมแท็บเล็ต"),
    ("g4_rehab",     "f1",  "#6CC4A1", "G4 ห้องกายภาพบำบัด",         "บาร์คู่ จักรยานปั่น นักกายภาพ"),
    ("g7_service",   "f1",  "#9A8C78", "G7 เชฟครัว & รถส่งของเหนือ",   "เชฟหมวกขาว + แม่บ้านประตูเหนือ"),
    ("g8_wc",        "f1",  "#4FB6A8", "G8-WC ห้องน้ำกลาง UD",        "2 ห้องหลังลิฟต์ กันลื่น R10/R11"),
    ("g2_wellness",  "f1",  "#3A6B57", "G2 คลาส Wellness & อาหาร",    "ครูนำยืดเหยียด + ผู้สูงอายุ 4 ท่าน"),
    ("room_closeup", "f1",  "#E2A96B", "G5-2 ห้องนอน & พยาบาลเยี่ยม",  "พยาบาลตรวจแท็บเล็ต + ห้องน้ำ UD"),
    ("f1_rooms",     "f1",  "#D9A76A", "ห้องพักชั้น 1 · 10 เตียง",     "7 ห้องแถวใต้ เดี่ยว 4 + คู่ 3"),
    ("lift_focus",   "f2",  "#E6B86E", "G8/U5 ลิฟต์กระจก 2 ชั้น",     "ประตูเปิด-ปิดจริง + LED + รถเข็น"),
    ("u3_f2_desk",   "f2",  "#C2593A", "U3 Care Desk ชั้น 2",         "พยาบาลจอคู่ + ผู้ดูแลเดินตรวจ"),
    ("u4_f2_lounge", "f2",  "#4C8B72", "U4 มุมหนังสือ & ชงชา",         "ผู้สูงอายุ 2 ท่านอ่านหนังสือชมบึง"),
    ("f2_rooms",     "f2",  "#82B89B", "ห้องพักชั้น 2 · 20 เตียง",     "14 ห้อง + พยาบาลเยี่ยม U1-2"),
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
<title>อุ่นใจ เวลเนส 3D — Multi-Device Architectural Explorer</title>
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
  --glass-bg: rgba(11, 31, 26, 0.88);
  --glass-solid: rgba(11, 31, 26, 0.94);
  --moss: #3A6B57;
  --terracotta: #C2593A;
  --clay-gold: #D9A76A;
  --gold-line: rgba(217, 167, 106, 0.44);
  --font-display: 'Noto Serif Thai', Georgia, serif;
  --font-body: 'IBM Plex Sans Thai', 'Sarabun', -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --dur-micro: 90ms;
  --dur-quick: 170ms;
  --dur-fast: 300ms;
  --dur-slow: 520ms;
  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-opus-spring: cubic-bezier(0.34, 1.32, 0.64, 1);
  --ease-exit: cubic-bezier(0.32, 0.72, 0, 1);
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }}
:is(.brand-pill, .m-pill, .m-chip, .step-btn, #btn-sheet-toggle, .zone-cat-btn, .m-zone-btn):focus {{ outline: none; }}
:is(.brand-pill, .m-pill, .m-chip, .step-btn, #btn-sheet-toggle, .zone-cat-btn, .m-zone-btn):focus-visible {{
  outline: 2px solid var(--clay-gold); outline-offset: 2px;
}}
.hint-mouse {{ display: none; }}
@media (hover: hover) and (pointer: fine) {{
  .hint-touch {{ display: none; }}
  .hint-mouse {{ display: inline; }}
}}
html, body {{
  width: 100%; height: 100%; height: 100dvh; overflow: hidden;
  background: var(--forest-deep); color: var(--travertine);
  font-family: var(--font-body);
  overscroll-behavior: none;
  text-rendering: optimizeLegibility;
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

/* Splash Progress Loading Screen (Opus 5.5 Cinema Depth Zoom-Out Exit) */
#mobile-splash {{
  position: fixed; inset: 0; z-index: 900;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px;
  padding: 28px;
  background: radial-gradient(circle at 50% 35%, #183E34 0%, #0B1F1A 82%);
  transform: scale(1); filter: blur(0px);
  transition: opacity 480ms var(--ease-exit), transform 480ms var(--ease-exit), filter 480ms var(--ease-exit), visibility 0s linear 480ms;
}}
#mobile-splash.hidden {{ opacity: 0; transform: scale(1.07); filter: blur(6px); visibility: hidden; pointer-events: none; }}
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

/* ============================================================================
   1. BASELINE: PHONE PORTRAIT (< 768px, portrait)
   Two-Row Glass Top HUD (Full "อุ่นใจ 3D" never clipped!) + Bottom Thumb Sheet
============================================================================= */
#top-hud {{
  position: fixed; top: 0; left: 0; right: 0; z-index: 40;
  padding: max(10px, env(safe-area-inset-top)) max(10px, env(safe-area-inset-right)) 8px max(10px, env(safe-area-inset-left));
  display: flex; flex-direction: column; gap: 7px;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(8,22,19,0.76) 0%, rgba(8,22,19,0.34) 76%, rgba(8,22,19,0) 100%);
  animation: hudSlideDown 620ms var(--ease-opus-spring) 140ms backwards;
}}
@keyframes hudSlideDown {{
  0% {{ opacity: 0; transform: translate3d(0, -28px, 0) scale(0.97); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes sheetGlideUp {{
  0% {{ opacity: 0; transform: translate3d(0, 44px, 0) scale(0.96); }}
  100% {{ opacity: 1; transform: translate3d(0, 0, 0) scale(1); }}
}}
@keyframes zoneChipWave {{
  0% {{ opacity: 0; transform: perspective(900px) translate3d(0, 18px, 0) rotateX(8deg) scale(0.93); }}
  100% {{ opacity: 1; transform: perspective(900px) translate3d(0, 0, 0) rotateX(0deg) scale(1); }}
}}
.hud-bar-inner {{
  display: flex; flex-direction: column; gap: 7px; width: 100%;
}}
.hud-row-primary {{
  display: flex; align-items: center; justify-content: space-between; gap: 6px;
  pointer-events: auto;
}}
.brand-pill {{
  display: inline-flex; align-items: center; gap: 7px; flex-shrink: 0;
  background: var(--glass-bg); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
  border: 1.5px solid var(--gold-line); border-radius: 999px;
  padding: 5px 12px 5px 6px; box-shadow: 0 6px 18px rgba(0,0,0,0.32);
  text-decoration: none;
}}
.brand-title {{
  font-family: var(--font-display); font-size: 14px; font-weight: 800; color: #FFFFFF;
  white-space: nowrap; letter-spacing: 0.01em;
}}
.brand-desktop-sub {{ display: none; font-size: 12px; color: var(--clay-gold); font-weight: 600; }}

.mood-strip {{
  display: inline-flex; align-items: center; gap: 3px; flex-shrink: 0;
  background: var(--glass-bg); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
  border: 1.2px solid var(--gold-line); border-radius: 999px; padding: 3px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.28);
}}
.m-pill {{
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
  min-height: 32px; padding: 4px 9px; border-radius: 999px; border: 1px solid transparent;
  background: transparent; color: #E5DFD3; font-family: var(--font-body);
  font-size: 11.8px; font-weight: 700; white-space: nowrap; cursor: pointer;
  transition: background var(--dur-quick) ease, color var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
.m-pill:active {{ transform: scale(0.95); }}
.m-pill.active {{
  background: var(--clay-gold); color: var(--forest-deep); border-color: #F2CE96; font-weight: 800;
}}

.hud-row-controls {{
  display: flex; align-items: center; gap: 6px; overflow-x: auto; overflow-y: hidden;
  -webkit-overflow-scrolling: touch; scrollbar-width: none; pointer-events: auto;
  padding: 1px 0;
}}
.hud-row-controls::-webkit-scrollbar {{ display: none; }}
.layer-group, .util-group {{
  display: inline-flex; align-items: center; gap: 5px; flex-shrink: 0;
}}
.m-chip {{
  display: inline-flex; align-items: center; gap: 5px; flex-shrink: 0;
  min-height: 35px; padding: 5px 11px; border-radius: 999px;
  background: var(--glass-bg); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1.2px solid rgba(217,167,106,0.36); color: #F3EFE6;
  font-family: var(--font-body); font-size: 12.2px; font-weight: 700; white-space: nowrap;
  cursor: pointer; text-decoration: none;
  transition: background-color var(--dur-quick) var(--ease-out), border-color var(--dur-quick) var(--ease-out), transform var(--dur-micro) var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .m-chip:hover {{ border-color: var(--clay-gold); background: rgba(20,51,43,0.95); }}
}}
.m-chip:active {{ transform: scale(0.96); }}
.m-chip.active {{
  background: var(--terracotta); color: #FFFFFF; border-color: var(--clay-gold);
}}
.m-chip.slides-link {{
  background: rgba(217, 167, 106, 0.16); color: var(--clay-gold); border-color: var(--clay-gold);
}}
#sculta-fps-badge {{
  display: inline-flex; align-items: center; flex-shrink: 0;
  font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: #9EE0BE;
  background: rgba(11,31,26,0.82); border: 1px solid rgba(158,224,190,0.38);
  border-radius: 999px; padding: 5px 9px; white-space: nowrap;
}}

/* Gesture Hint Pill */
#gesture-hint {{
  position: fixed; left: 50%; top: 104px; transform: translateX(-50%); z-index: 30;
  max-width: calc(100vw - 24px);
  background: rgba(11,31,26,0.84); backdrop-filter: blur(8px);
  border: 1px solid var(--gold-line); border-radius: 14px;
  padding: 5px 14px; font-size: 11.2px; font-weight: 600; color: #F3EFE6;
  white-space: normal; text-align: center; line-height: 1.35; word-break: keep-all;
  pointer-events: none;
  transition: opacity 0.4s ease;
}}
#gesture-hint.faded {{ opacity: 0; }}

/* Bottom Collapsible Focus Zone Thumb Sheet (Phone Portrait Default) */
#mobile-sheet {{
  position: fixed; left: 0; right: 0; bottom: 0; z-index: 50;
  background: var(--glass-solid); backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
  border-top: 2px solid var(--clay-gold);
  border-radius: 18px 18px 0 0;
  padding: 8px 12px max(12px, env(safe-area-inset-bottom)) 12px;
  box-shadow: 0 -16px 42px rgba(0,0,0,0.56);
  display: flex; flex-direction: column; gap: 9px;
  max-height: 76dvh;
  transition: transform var(--dur-fast) var(--ease-out), width var(--dur-fast) var(--ease-out);
  animation: sheetGlideUp 640ms var(--ease-opus-spring) 220ms backwards;
}}
.sheet-handle {{
  width: 40px; height: 4px; border-radius: 999px; background: rgba(217,167,106,0.55);
  margin: 0 auto 1px auto; cursor: pointer;
}}
.zone-summary {{
  display: flex; flex-direction: column; gap: 3px; padding: 0 2px;
}}
#zone-live-title {{
  font-family: var(--font-display); font-size: 15.5px; font-weight: 800; color: var(--clay-gold);
  line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}
#zone-live-desc {{
  font-size: 12.2px; color: #E5DFD3; line-height: 1.44;
  text-wrap: pretty; word-break: keep-all; overflow-wrap: break-word;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}}

.dock-actions {{
  display: grid; grid-template-columns: 44px 1fr 44px; gap: 8px; align-items: center;
}}
.step-btn {{
  height: 44px; border-radius: 10px; border: 1.4px solid var(--gold-line);
  background: rgba(255,255,255,0.08); color: var(--clay-gold);
  display: flex; align-items: center; justify-content: center; cursor: pointer;
  transition: background-color var(--dur-quick) var(--ease-out), transform var(--dur-micro) var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .step-btn:hover {{ background: rgba(217,167,106,0.20); }}
}}
.step-btn:active {{ transform: scale(0.94); }}
#btn-sheet-toggle {{
  height: 44px; border-radius: 10px; border: 1.4px solid var(--clay-gold);
  background: linear-gradient(135deg, #1B483D, #113028); color: #FFFFFF;
  font-family: var(--font-body); font-size: 13.8px; font-weight: 800;
  display: flex; align-items: center; justify-content: center; gap: 7px; cursor: pointer;
  transition: background var(--dur-quick) ease, transform var(--dur-micro) ease;
}}
#btn-sheet-toggle:active {{ transform: scale(0.97); }}
#btn-sheet-toggle .chev-ico {{ transition: transform var(--dur-fast) var(--ease-out); }}
#mobile-sheet.expanded #btn-sheet-toggle {{ background: var(--terracotta); border-color: #F2CE96; }}
#mobile-sheet.expanded #btn-sheet-toggle .chev-ico {{ transform: rotate(180deg); }}

#sheet-drawer {{
  display: flex; flex-direction: column; gap: 8px; overflow: hidden;
  max-height: 0; opacity: 0; pointer-events: none;
  transform: translate3d(0, 8px, 0);
  transition: max-height var(--dur-quick) var(--ease-exit), opacity var(--dur-quick) var(--ease-exit), transform var(--dur-quick) var(--ease-exit);
}}
#mobile-sheet.expanded #sheet-drawer {{
  max-height: 52dvh; opacity: 1; pointer-events: auto;
  transform: translate3d(0, 0, 0);
  transition: max-height 320ms var(--ease-out), opacity 260ms var(--ease-out), transform 280ms var(--ease-out);
}}
#mobile-sheet.expanded .m-zone-btn {{
  animation: zoneChipWave 420ms var(--ease-opus-spring) var(--zd, 0ms) backwards;
}}
#zone-cat-bar {{
  display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 5px;
}}
.zone-cat-btn {{
  min-height: 35px; border-radius: 8px; border: 1px solid rgba(217,167,106,0.32);
  background: rgba(255,255,255,0.06); color: #DFD8CA;
  font-family: var(--font-body); font-size: 11.8px; font-weight: 700; cursor: pointer;
  white-space: nowrap;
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
  background: rgba(255,255,255,0.07); border: 1.2px solid rgba(217,167,106,0.24);
  color: #FAF7F2; font-family: var(--font-body); cursor: pointer;
  transition: background-color var(--dur-quick) var(--ease-out), border-color var(--dur-quick) var(--ease-out), transform var(--dur-micro) var(--ease-out);
}}
@media (hover: hover) and (pointer: fine) {{
  .m-zone-btn:hover {{ background: rgba(217,167,106,0.16); border-color: rgba(217,167,106,0.55); transform: translate3d(0, -1px, 0); }}
}}
.m-zone-btn:active {{ transform: scale(0.97); }}
.m-zone-btn.active {{
  background: rgba(194, 89, 58, 0.92); border-color: var(--clay-gold);
  box-shadow: 0 4px 14px rgba(194, 89, 58, 0.35);
}}
.m-zone-btn.zone-hidden {{ display: none; }}
.mz-dot {{ width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; border: 1.5px solid rgba(255,255,255,0.75); }}
.mz-copy {{ display: flex; flex-direction: column; min-width: 0; gap: 1px; }}
.mz-code {{ font-size: 12px; font-weight: 800; color: #FFFFFF; line-height: 1.22; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.mz-sub {{ font-size: 10.5px; color: #D7D0C2; line-height: 1.22; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.m-zone-btn.active .mz-sub {{ color: #FFF1E2; }}

/* ============================================================================
   2. PHONE LANDSCAPE (orientation: landscape & max-height: 520px)
   Single Ultra-Slim Top Bar (44px) + Compact Right Slide-Over Panel (>84% 3D!)
============================================================================= */
@media (orientation: landscape) and (max-height: 520px) {{
  #top-hud {{
    padding: 6px max(12px, env(safe-area-inset-right)) 6px max(12px, env(safe-area-inset-left));
    background: linear-gradient(180deg, rgba(8,22,19,0.72) 0%, rgba(8,22,19,0) 100%);
  }}
  .hud-bar-inner {{
    flex-direction: row; align-items: center; gap: 6px;
  }}
  .hud-row-primary {{
    flex-shrink: 0; gap: 6px;
  }}
  .brand-pill {{ padding: 3px 9px 3px 5px; }}
  .brand-title {{ font-size: 12.5px; }}
  .m-pill {{ min-height: 28px; padding: 3px 7px; font-size: 11px; }}
  .hud-row-controls {{ flex: 1; min-width: 0; }}
  .m-chip {{ min-height: 30px; padding: 3px 9px; font-size: 11.2px; }}
  #sculta-fps-badge {{ padding: 3px 7px; font-size: 10px; }}
  #gesture-hint {{ top: 48px; font-size: 11px; }}

  .sheet-handle {{ display: none; }}
  #mobile-sheet {{
    left: auto; right: max(10px, env(safe-area-inset-right)); bottom: 8px;
    width: 268px; max-height: calc(100dvh - 64px);
    border: 1.5px solid var(--clay-gold); border-radius: 13px;
    padding: 8px 10px; gap: 6px;
  }}
  #mobile-sheet:not(.expanded) .zone-summary {{ display: none; }}
  #mobile-sheet.expanded {{ width: 320px; top: 56px; bottom: 8px; max-height: none; }}
  #mobile-sheet.expanded #sheet-drawer {{ flex: 1 1 auto; min-height: 0; max-height: none; }}
  #mobile-sheet.expanded #zone-grid-16 {{ flex: 1 1 auto; min-height: 0; }}
  .dock-actions {{ grid-template-columns: 36px 1fr 36px; gap: 6px; }}
  .step-btn, #btn-sheet-toggle {{ height: 36px; font-size: 12.5px; border-radius: 8px; }}
  #zone-live-title {{ font-size: 13.5px; }}
  #zone-live-desc {{ font-size: 11px; -webkit-line-clamp: 1; }}
  #zone-grid-16 {{ grid-template-columns: 1fr; gap: 5px; }}
  .m-zone-btn {{ min-height: 40px; padding: 5px 8px; }}
}}

/* ============================================================================
   3. TABLET PORTRAIT & LANDSCAPE (768px..1180px, min-height: 521px)
   Single Unified Glass Bar + Clean Floating Bottom-Right Architectural Card
============================================================================= */
@media (min-width: 768px) and (min-height: 521px) {{
  #top-hud {{
    padding: 12px 16px;
    background: linear-gradient(180deg, rgba(8,22,19,0.62) 0%, rgba(8,22,19,0) 100%);
  }}
  .hud-bar-inner {{
    flex-direction: row; align-items: center; justify-content: space-between; gap: 8px;
    background: var(--glass-bg); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
    border: 1.4px solid var(--gold-line); border-radius: 14px;
    padding: 6px 10px; box-shadow: 0 12px 32px rgba(0,0,0,0.34);
    pointer-events: auto;
  }}
  .hud-row-primary {{ display: contents; }}
  .brand-pill {{
    background: transparent; border: none; box-shadow: none; padding: 2px 6px 2px 2px;
    backdrop-filter: none; order: 1;
  }}
  .hud-row-controls {{
    flex: 1 1 auto; min-width: 0; justify-content: flex-start; gap: 5px; order: 2;
  }}
  .mood-strip {{
    background: rgba(255,255,255,0.06); border-color: rgba(217,167,106,0.32);
    box-shadow: none; backdrop-filter: none; order: 3;
  }}
  .m-chip {{
    background: rgba(255,255,255,0.06); backdrop-filter: none;
    border-color: rgba(217,167,106,0.26); min-height: 32px; padding: 4px 8px;
    font-size: 11.4px; gap: 4px;
  }}
  .m-pill {{ min-height: 30px; padding: 4px 8px; font-size: 11.4px; }}
  #sculta-fps-badge {{ padding: 4px 7px; font-size: 10.5px; }}
  .hide-tablet {{ display: none; }}
  #gesture-hint {{ top: 72px; }}

  .sheet-handle {{ display: none; }}
  #mobile-sheet {{
    left: auto; right: 16px; bottom: 16px; width: 396px;
    border-radius: 15px; border: 1.6px solid var(--clay-gold);
    padding: 13px 15px; gap: 10px;
    box-shadow: 0 20px 54px rgba(0,0,0,0.48);
  }}
  #mobile-sheet.expanded #sheet-drawer {{ max-height: 54dvh; }}
  #zone-live-title {{ font-size: 16px; white-space: normal; overflow: visible; text-overflow: unset; }}
  #zone-live-desc {{ font-size: 12.6px; -webkit-line-clamp: 2; }}
}}

/* ============================================================================
   4. DESKTOP WIDE (>= 1181px & min-height: 521px)
   Unified Architectural Bar + Right Collapsible 368px Inspector Rail
============================================================================= */
@media (min-width: 1181px) and (min-height: 521px) {{
  #top-hud {{ padding: 14px 20px; }}
  .hud-bar-inner {{ padding: 7px 14px; border-radius: 15px; gap: 10px; }}
  .brand-title {{ font-size: 15.5px; }}
  .brand-desktop-sub {{ display: inline; }}
  .hide-tablet {{ display: inline; }}
  .m-chip {{ font-size: 12.6px; padding: 6px 11px; min-height: 34px; gap: 5px; }}
  .m-pill {{ font-size: 12.2px; padding: 5px 10px; min-height: 32px; }}
  #sculta-fps-badge {{ padding: 5px 9px; font-size: 11px; }}

  #mobile-sheet {{
    width: 368px; right: 20px; bottom: 20px;
  }}
  #mobile-sheet.expanded {{
    top: 80px; bottom: 20px; max-height: none;
  }}
  #mobile-sheet.expanded #sheet-drawer {{
    flex: 1 1 auto; min-height: 0; max-height: none;
  }}
  #mobile-sheet.expanded #zone-grid-16 {{
    flex: 1 1 auto; min-height: 0;
  }}
}}

/* Opt-in Reduced Motion ONLY via ?reduced=1 (Always-on full motion by default!) */
html[data-motion="reduced"] *, html[data-motion="reduced"] *::before, html[data-motion="reduced"] *::after {{ animation: none !important; }}
html[data-motion="reduced"] #mobile-splash,
html[data-motion="reduced"] #sheet-drawer,
html[data-motion="reduced"] #gesture-hint {{
  transform: none !important; filter: none !important;
  transition: opacity 180ms ease, visibility 0s linear 180ms !important;
}}
html[data-motion="reduced"] #mobile-sheet.expanded #sheet-drawer {{
  transition: opacity 180ms ease !important;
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
    <div style="font-size:13px;color:var(--clay-gold);margin-top:4px;font-weight:600;">กำลังโหลดอาคาร 3 มิติ (34 NPCs · โรงจอด UD · 6 กลุ่มสัตว์ · ไฟกลางคืน)</div>
  </div>
  <div class="splash-bar"><div class="splash-fill"></div></div>
</div>

<!-- Responsive Multi-Device Floating Top HUD -->
<header id="top-hud">
  <div class="hud-bar-inner">
    <div class="hud-row-primary">
      <a class="brand-pill" href="./index.html" title="กลับหน้าหลักโครงการอุ่นใจ">
        <svg width="24" height="24" viewBox="0 0 64 64" fill="none" aria-hidden="true">
          <circle cx="32" cy="32" r="30" stroke="#D9A76A" stroke-width="3" fill="#0B1F1A"/>
          <path d="M16 33L32 18L48 33" stroke="#FAF7F2" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="32" cy="37" r="6" fill="#C2593A"/>
        </svg>
        <span class="brand-title">อุ่นใจ 3D</span>
        <span class="brand-desktop-sub">· บึงแก่นนคร</span>
      </a>
      <div class="mood-strip" role="group" aria-label="เลือกเวลาและแสงไฟ">
        <button type="button" class="m-pill active" id="btn-3d-day">{ico("sun", 14)} กลางวัน</button>
        <button type="button" class="m-pill" id="btn-3d-sunset">{ico("sunset", 14)} เย็น</button>
        <button type="button" class="m-pill" id="btn-3d-night">{ico("moon", 14)} กลางคืน</button>
      </div>
    </div>

    <div class="hud-row-controls" role="toolbar" aria-label="เลือกชั้นอาคารและเครื่องมือ">
      <div class="layer-group">
        <button type="button" class="m-chip active" data-3d-view="exterior">{ico("building", 14)} ภาพรวม</button>
        <button type="button" class="m-chip" data-3d-view="f2">{ico("layers", 14)} ชั้น 2<span class="hide-tablet"> (20 เตียง)</span></button>
        <button type="button" class="m-chip" data-3d-view="f1">{ico("heart_pulse", 14)} ชั้น 1<span class="hide-tablet"> (10 เตียง)</span></button>
        <button type="button" class="m-chip" data-3d-view="garden">{ico("trees", 14)} สวน &amp; บึง</button>
      </div>
      <div class="util-group">
        <button type="button" class="m-chip" id="btn-3d-pins">{ico("map_pin", 14)} ป้าย 3D</button>
        <button type="button" class="m-chip" id="btn-3d-quality">60fps</button>
        <button type="button" class="m-chip" id="btn-3d-reset">{ico("refresh", 14)} รีเซ็ต</button>
        <a class="m-chip slides-link" href="./aunjai_presentation.html" title="เปิดสไลด์นำเสนอ 15 หน้า">{ico("slides", 14)} สไลด์<span class="hide-tablet"> 15 หน้า</span></a>
        <span id="sculta-fps-badge">60 FPS</span>
      </div>
    </div>
  </div>
</header>

<div id="gesture-hint"><span class="hint-touch">1 นิ้วหมุน 360° · 2 นิ้วซูม/แพน · แตะ Focus Zones เพื่อสำรวจ 16 จุด</span><span class="hint-mouse">ลากซ้ายหมุน 360° · ลากขวาแพน · ลูกกลิ้งซูม · คลิก Focus Zones สำรวจ 16 จุด</span></div>
<span id="sculta-mode-label" style="display:none;"></span>

<!-- Adaptive Focus Zone Panel (Bottom Thumb Sheet on Phone Portrait · Right Drawer on Landscape/Desktop) -->
<section id="mobile-sheet" aria-label="เลือกโซนโฟกัสอาคาร 3 มิติ">
  <div class="sheet-handle" id="sheet-handle" title="แตะเปิด/ปิดรายการ Focus Zones"></div>
  <div class="zone-summary">
    <div id="zone-live-title">ภาพรวมเมืองขอนแก่น &amp; อาคาร 2 ชั้น (30 เตียง)</div>
    <div id="zone-live-desc">โรงจอดรถ UD มีหลังคา · ไม้กั้นอัตโนมัติ · 34 NPCs ทำงานจริง &amp; 6 กลุ่มสัตว์บำบัดริมบึงแก่นนคร</div>
  </div>

  <div class="dock-actions">
    <button type="button" class="step-btn" id="btn-zone-prev" aria-label="โซนก่อนหน้า">{ico("chevron_left", 19)}</button>
    <button type="button" id="btn-sheet-toggle" aria-expanded="false">
      {ico("compass", 15)} <span id="sheet-toggle-label">Focus Zones (16 โซน)</span> <span class="chev-ico">{ico("chevron_up", 15)}</span>
    </button>
    <button type="button" class="step-btn" id="btn-zone-next" aria-label="โซนถัดไป">{ico("chevron_right", 19)}</button>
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
if (/(?:^|[?&])reduced=1(?:&|$)/i.test(window.location.search || '')) {{
  document.documentElement.dataset.motion = 'reduced';
}}

(function initResponsiveShell() {{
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

  const isDesktopRail = () => window.matchMedia('(min-width: 1181px) and (min-height: 521px)').matches;

  // Exponentially shrinking stagger wave on Focus Zone cards (capped ~210ms)
  document.querySelectorAll('.m-zone-btn').forEach((btn, i) => {{
    const ms = Math.round(20 + 190 * (1 - Math.exp(-0.28 * i)));
    btn.style.setProperty('--zd', `${{ms}}ms`);
  }});

  function setSheetExpanded(exp) {{
    sheet.classList.toggle('expanded', exp);
    toggleBtn.setAttribute('aria-expanded', exp ? 'true' : 'false');
    if (exp) {{
      toggleLbl.textContent = isDesktopRail() ? 'ซ่อนแผงโซน (เต็มจอ)' : 'ซ่อนรายการโซน';
    }} else {{
      toggleLbl.textContent = curZoneIdx >= 0
        ? `Focus Zones (${{curZoneIdx + 1}} / ${{ZONE_KEYS.length}})`
        : `Focus Zones (${{ZONE_KEYS.length}} โซน)`;
    }}
  }}

  // Open Inspector Rail automatically on Desktop wide screens; stay compact on Phone/Tablet!
  if (isDesktopRail()) setSheetExpanded(true);

  toggleBtn.addEventListener('click', () => setSheetExpanded(!sheet.classList.contains('expanded')));
  if (handle) handle.addEventListener('click', () => setSheetExpanded(!sheet.classList.contains('expanded')));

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
    if (!isDesktopRail()) setSheetExpanded(false);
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
    // Auto-collapse on Phone/Tablet to reveal full 3D view; keep docked rail open on Desktop!
    if (!isDesktopRail()) setSheetExpanded(false);
    else setSheetExpanded(sheet.classList.contains('expanded'));
  }};

  window.__on3DViewApplied = function(mode) {{
    curZoneIdx = -1;
    const vMap = {{
      exterior: ['ภาพรวมเมืองขอนแก่น & อาคาร 2 ชั้น (30 เตียง)', 'โรงจอดรถ UD มีหลังคา · ไม้กั้นอัตโนมัติ · 34 NPCs ทำงานจริง & 6 กลุ่มสัตว์บำบัดริมบึงแก่นนคร'],
      f2: ['เปิดหลังคาชั้น 2 (14 ห้อง · 20 เตียง)', 'U3 Care Desk + ห้องผ้าสะอาด, พยาบาลเดินตรวจ, ลิฟต์กลาง U5 และ U4 มุมอ่านหนังสือ-ชงชา'],
      f1: ['ผ่าดูชั้น 1 (7 ห้อง · 10 เตียง + G7 + G4 + G2)', 'เชฟทำครัว G7, คลาสยืดเหยียด G2, กายภาพบาร์คู่+จักรยาน G4 และพยาบาลตรวจแท็บเล็ตในห้องนอน'],
      garden: ['สวนบำบัด 250 ตร.ม. · 6 กลุ่มสัตว์ & บึงแก่นนคร', 'โกลเด้นฯ, คอร์กี้, แมวไทย 2 ตัว, ปลาคาร์ป 8 ตัวในบ่อน้ำพุ, เป็ดแม่-ลูก 5 ตัวริมท่าน้ำ & ผีเสื้อ 10 ตัว']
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
    print(f"Generated Multi-Device 3D Explorer: {OUT_MOBILE} ({OUT_MOBILE.stat().st_size:,} bytes)")
    return OUT_MOBILE


if __name__ == "__main__":
    build_mobile_3d()
