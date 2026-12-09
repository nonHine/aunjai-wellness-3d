import json
import math
import urllib.request
from pathlib import Path

ROOT = Path(r"C:\Users\NonHi\Desktop\Semester 2\HS001004\khon_kaen_wellness_nursing_home")
META_PATH = ROOT / "assets" / "maps" / "map_coords.json"
OUT_PATH = ROOT / "assets" / "maps" / "khon_kaen_roads.json"

meta = json.loads(META_PATH.read_text(encoding="utf-8"))
pts = meta["points"]

# Calibrate Web Mercator linear mapping to the existing 1240x780 Z15 satellite canvas using 2 anchor points
def latlon_to_merc(lat, lon):
    x = lon
    y = math.log(math.tan(math.pi / 4.0 + math.radians(lat) / 2.0))
    return x, y

p1 = pts["kku_srinagarind"]
p2 = pts["bueng_kaen_lake"]
m1x, m1y = latlon_to_merc(p1["lat"], p1["lon"])
m2x, m2y = latlon_to_merc(p2["lat"], p2["lon"])
sx = (p2["x"] - p1["x"]) / (m2x - m1x)
sy = (p2["y"] - p1["y"]) / (m2y - m1y)

def latlon_to_px(lat, lon):
    mx, my = latlon_to_merc(lat, lon)
    return [round(p1["x"] + (mx - m1x) * sx, 1), round(p1["y"] + (my - m1y) * sy, 1)]

routes_spec = [
    ("z2_to_kkh", "zone2_selected", "khonkaen_hosp", "ไป รพ.ขอนแก่น (ถ.ศรีจันทร์)", "#D9A76A"),
    ("z2_to_bkh", "zone2_selected", "bangkok_hosp", "ไป รพ.กรุงเทพขอนแก่น (ถ.มะลิวัลย์)", "#E88B5A"),
    ("z2_to_sri", "zone2_selected", "kku_srinagarind", "ไป รพ.ศรีนครินทร์ มข. (ถ.มิตรภาพ)", "#FAF7F2"),
    ("z1_to_sri", "zone1_kangsdan", "kku_srinagarind", "โซน 1 กังสดาล → รพ.ศรีนครินทร์", "#C2593A"),
]

out = {"source": "OSRM / OpenStreetMap Khon Kaen real road network", "routes": {}}

for key, a_id, b_id, label, color in routes_spec:
    a, b = pts[a_id], pts[b_id]
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{a['lon']},{a['lat']};{b['lon']},{b['lat']}"
        f"?overview=full&geometries=geojson"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "AunJaiKhonKaenPlanner/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    route = data["routes"][0]
    coords_lonlat = route["geometry"]["coordinates"]
    # Downsample slightly if very dense while preserving every turn
    latlngs = [[round(lat, 6), round(lon, 6)] for lon, lat in coords_lonlat]
    px_pts = [latlon_to_px(lat, lon) for lat, lon in latlngs]
    out["routes"][key] = {
        "label": label,
        "color": color,
        "from": a_id,
        "to": b_id,
        "distance_km": round(route["distance"] / 1000.0, 2),
        "duration_min_osrm": round(route["duration"] / 60.0, 1),
        "latlngs": latlngs,
        "pixels": px_pts,
    }
    print(f"Fetched {key}: {len(latlngs)} road nodes | {out['routes'][key]['distance_km']} km")

OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Saved real Khon Kaen road routes to {OUT_PATH}")
