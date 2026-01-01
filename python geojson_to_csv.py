import json
import csv

INPUT_FILE = "all_polygons.geojson"
OUTPUT_FILE = "polygons.csv"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    geojson = json.load(f)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["polygon_id", "point_index", "lon", "lat"])  # 標題列

    for pid, feature in enumerate(geojson["features"], start=1):
        geom = feature.get("geometry", {})
        coords = geom.get("coordinates", [])
        # 支援 Polygon 與 MultiPolygon
        if geom.get("type") == "Polygon":
            for ring in coords:
                for idx, (lon, lat) in enumerate(ring):
                    writer.writerow([pid, idx, lon, lat])
        elif geom.get("type") == "MultiPolygon":
            for polygon in coords:
                for ring in polygon:
                    for idx, (lon, lat) in enumerate(ring):
                        writer.writerow([pid, idx, lon, lat])

print(f"Saved CSV to {OUTPUT_FILE}")
