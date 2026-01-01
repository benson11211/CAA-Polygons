import requests
import json
import time
import warnings

warnings.filterwarnings("ignore")  # 忽略 SSL 警告

URL = "https://dronegis.caa.gov.tw/server/rest/services/Hosted/UAV_fs/FeatureServer/3/query"

BATCH_SIZE = 25  # 小批量，避免 404
TIMEOUT = 60     # 每次請求超時

def get_all_object_ids():
    """取得所有 objectIds"""
    params = {
        "where": "1=1",
        "returnIdsOnly": "true",
        "f": "json"
    }
    r = requests.get(URL, params=params, verify=False, timeout=TIMEOUT)
    r.raise_for_status()
    data = r.json()
    return data["objectIds"]

def fetch_features_by_batch(object_ids):
    """分批抓取 features，單筆失敗就跳過"""
    all_features = []
    total = len(object_ids)
    
    for i in range(0, total, BATCH_SIZE):
        batch = object_ids[i:i+BATCH_SIZE]
        params = {
            "objectIds": ",".join(map(str, batch)),
            "outFields": "*",
            "returnGeometry": "true",
            "f": "geojson"
        }
        try:
            r = requests.get(URL, params=params, verify=False, timeout=TIMEOUT)
            r.raise_for_status()
            data = r.json()
            features = data.get("features", [])
            all_features.extend(features)
            print(f"Batch {i//BATCH_SIZE + 1}: Fetched {len(features)} features, total so far {len(all_features)}")
            time.sleep(0.1)
        except requests.exceptions.HTTPError as e:
            print(f"[WARN] Batch {i//BATCH_SIZE + 1} failed ({e}), retrying individually...")
            for oid in batch:
                try:
                    params_single = {
                        "objectIds": str(oid),
                        "outFields": "*",
                        "returnGeometry": "true",
                        "f": "geojson"
                    }
                    r = requests.get(URL, params=params_single, verify=False, timeout=TIMEOUT)
                    r.raise_for_status()
                    data = r.json()
                    features = data.get("features", [])
                    if features:
                        all_features.extend(features)
                except:
                    print(f"[WARN] objectId {oid} not found, skipped")
    return all_features

def save_to_geojson(features, filename="all_polygons.geojson"):
    """儲存成 GeoJSON"""
    geojson = {"type": "FeatureCollection", "features": features}
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(features)} features to {filename}")

def main():
    print("Getting all objectIds...")
    object_ids = get_all_object_ids()
    print(f"Total objectIds: {len(object_ids)}")

    print("Fetching all features in batches...")
    features = fetch_features_by_batch(object_ids)

    print("Saving to GeoJSON...")
    save_to_geojson(features)

    print("All done!")

if __name__ == "__main__":
    main()
