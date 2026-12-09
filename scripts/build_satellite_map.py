import json
import math
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
OUT_IMG = ROOT / "assets" / "maps" / "khon_kaen_satellite_clean.png"
OUT_JSON = ROOT / "assets" / "maps" / "map_coords.json"

ZOOM = 15
OUT_W, OUT_H = 1240, 780  # Crisp 1.59:1 frame for Slide 07

# Bounding points of interest in Khon Kaen (Lat, Lon)
POINTS = {
    "kku_srinagarind": {"lat": 16.4675, "lon": 102.8286, "label": "รพ.ศรีนครินทร์ มข.", "sub": "โรงเรียนแพทย์ตติยภูมิ", "type": "hospital"},
    "zone1_kangsdan":  {"lat": 16.4535, "lon": 102.8255, "label": "โซน 1: กังสดาล-มข.", "sub": "คะแนน 3.40 · แหล่งนักศึกษา/รถแน่น", "type": "zone1"},
    "bangkok_hosp":    {"lat": 16.4472, "lon": 102.8115, "label": "รพ.กรุงเทพขอนแก่น", "sub": "ถ.มะลิวัลย์ (15-20 นาที)", "type": "hospital"},
    "khonkaen_hosp":   {"lat": 16.4393, "lon": 102.8453, "label": "รพ.ขอนแก่น", "sub": "ถ.ศรีจันทร์ (10-15 นาที)", "type": "hospital"},
    "bueng_kaen_lake": {"lat": 16.4165, "lon": 102.8405, "label": "บึงแก่นนคร", "sub": "สวนสาธารณะ & ลู่วิ่ง 2.8 กม.", "type": "landmark"},
    "zone2_selected":  {"lat": 16.4188, "lon": 102.8355, "label": "โซน 2: รอบบึงแก่นนคร (เลือกใช้)", "sub": "คะแนน 4.44 · อาคาร 2 ชั้น 820 ตร.ม.", "type": "zone2"},
}

def latlon_to_world_px(lat: float, lon: float, z: int) -> tuple[float, float]:
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n * 256.0
    lat_rad = math.radians(lat)
    y = (1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n * 256.0
    return x, y

def fetch_tile(args):
    z, tx, ty = args
    url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = resp.read()
    return tx, ty, Image.open(BytesIO(data)).convert("RGB")

def main():
    xs = [latlon_to_world_px(p["lat"], p["lon"], ZOOM)[0] for p in POINTS.values()]
    ys = [latlon_to_world_px(p["lat"], p["lon"], ZOOM)[1] for p in POINTS.values()]

    # Pad comfortably vertically so both Srinagarind top and ENTIRE Bueng Kaen Nakhon lake fit cleanly
    min_y_pt, max_y_pt = min(ys), max(ys)
    span_y = (max_y_pt - min_y_pt) * 1.44
    cy = (min_y_pt + max_y_pt) / 2.0 + (max_y_pt - min_y_pt) * 0.08
    cx = (min(xs) + max(xs)) / 2.0

    crop_h = span_y
    crop_w = crop_h * (OUT_W / OUT_H)

    x0 = cx - crop_w / 2.0
    y0 = cy - crop_h / 2.0
    x1 = cx + crop_w / 2.0
    y1 = cy + crop_h / 2.0

    tx0, tx1 = int(math.floor(x0 / 256.0)), int(math.floor(x1 / 256.0))
    ty0, ty1 = int(math.floor(y0 / 256.0)), int(math.floor(y1 / 256.0))

    tile_jobs = [(ZOOM, tx, ty) for tx in range(tx0, tx1 + 1) for ty in range(ty0, ty1 + 1)]
    print(f"Fetching {len(tile_jobs)} Esri World Imagery tiles at Z={ZOOM}...")

    mosaic = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    with ThreadPoolExecutor(max_workers=8) as pool:
        for tx, ty, tile_img in pool.map(fetch_tile, tile_jobs):
            mosaic.paste(tile_img, ((tx - tx0) * 256, (ty - ty0) * 256))

    rel_x0 = x0 - tx0 * 256.0
    rel_y0 = y0 - ty0 * 256.0
    rel_x1 = x1 - tx0 * 256.0
    rel_y1 = y1 - ty0 * 256.0

    cropped = mosaic.crop((rel_x0, rel_y0, rel_x1, rel_y1)).resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)

    # Premium editorial calm grade: subtle desaturation + balanced contrast + soft edge polish
    graded = ImageEnhance.Color(cropped).enhance(0.68)
    graded = ImageEnhance.Contrast(graded).enhance(1.06)
    graded = ImageEnhance.Brightness(graded).enhance(0.95)
    OUT_IMG.parent.mkdir(parents=True, exist_ok=True)
    graded.save(OUT_IMG, format="PNG", optimize=True)

    # Project exact SVG viewBox coordinates (0..OUT_W, 0..OUT_H)
    projected = {}
    for key, p in POINTS.items():
        wx, wy = latlon_to_world_px(p["lat"], p["lon"], ZOOM)
        px = (wx - x0) / crop_w * OUT_W
        py = (wy - y0) / crop_h * OUT_H
        projected[key] = {
            **p,
            "x": round(px, 1),
            "y": round(py, 1),
        }

    meta = {
        "zoom": ZOOM,
        "width": OUT_W,
        "height": OUT_H,
        "source": "Esri World Imagery (Khon Kaen Z15)",
        "points": projected,
    }
    OUT_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {OUT_IMG} ({OUT_W}x{OUT_H}) and {OUT_JSON}")
    for k, v in projected.items():
        print(f"  {k}: x={v['x']}, y={v['y']}")

if __name__ == "__main__":
    main()
