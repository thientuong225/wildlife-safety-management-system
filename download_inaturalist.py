import requests
import os
import time

BASE_URL = "https://api.inaturalist.org/v1/observations"
PER_PAGE = 200
MAX_PAGES = 10   # 2000 ảnh / loài

SPECIES = {
    "Ardea_alba": 4836,
    "Mycteria_leucocephala": 4266,
    "Anastomus_oscitans": 4275,
    "Ardea_cinerea": 4831,
    "Ardea_purpurea": 4838,
    "Bubulcus_ibis": 4854,
    "Ardea_intermedia": 4850,
    "Egretta_garzetta": 4849,
    "Gallinula_chloropus": 12359,
    "Hirundo_rustica": 4908,
    "Hirundo_tahitica": 4906,
    "Cypsiurus_balasiensis": 4956,
    "Passer_montanus": 4605,
    "Lonchura_punctulata": 4690,
    "Columba_livia": 4418,
    "Spilopelia_chinensis": 4426,
    "Milvus_migrans": 4334,
    "Haliastur_indus": 4340,
    "Tyto_alba": 4484
}

def download_species(folder, taxon_id):
    os.makedirs(folder, exist_ok=True)
    seen = set()
    count = 0

    for page in range(1, MAX_PAGES + 1):
        params = {
    "taxon_id": taxon_id,
    "quality_grade": "needs_id",
    "term_id": 1,
    "term_value_id": 2,   # adult only
    "order_by": "id",
    "order": "asc",
    "per_page": PER_PAGE,
    "page": page
}


        r = requests.get(BASE_URL, params=params).json()
        results = r.get("results", [])
        if not results:
            break

        for obs in results:
            obs_id = obs["id"]
            for p in obs.get("photos", []):
                photo_id = p["id"]
                if photo_id in seen:
                    continue
                seen.add(photo_id)

                img_url = p["url"].replace("square", "original")
                img_name = f"{obs_id}_{photo_id}.jpg"

                try:
                    img = requests.get(img_url, timeout=15).content
                    with open(os.path.join(folder, img_name), "wb") as f:
                        f.write(img)
                    count += 1
                except:
                    pass

        time.sleep(1)

    return count

if __name__ == "__main__":
    ROOT = "dataset_inaturalist"
    os.makedirs(ROOT, exist_ok=True)

    for folder, taxon_id in SPECIES.items():
        print(f"\n⬇️ Downloading {folder}")
        c = download_species(os.path.join(ROOT, folder), taxon_id)
        print(f"✅ {folder}: {c} images")
