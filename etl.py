import requests
import pandas as pd
from config import API_KEY, BASE_URL

def fetch_objects(classification, target=2500):
    page = 1
    records = []

    while len(records) < target:
        params = {
            "apikey": API_KEY,
            "classification": classification,
            "size": 100,
            "page": page
        }

        response = requests.get(BASE_URL, params=params).json()
        records.extend(response.get("records", []))

        if page >= response["info"]["pages"]:
            break

        page += 1

    # REMOVE DUPLICATES BY ID
    seen = set()
    unique_records = []
    for r in records:
        if r.get("id") not in seen:
            seen.add(r.get("id"))
            unique_records.append(r)

    return unique_records[:target]


def transform(records):
    meta, media, colors = [], [], []

    for r in records:
        obj_id = r.get("id")

        if not obj_id:
            continue

        meta.append({
            "id": obj_id,
            "title": r.get("title"),
            "culture": r.get("culture"),
            "period": r.get("period"),
            "century": r.get("century"),
            "medium": r.get("medium"),
            "dimensions": r.get("dimensions"),
            "description": r.get("description"),
            "department": r.get("department"),
            "classification": r.get("classification"),
            "accessionyear": r.get("accessionyear"),
            "accessionmethod": r.get("accessionmethod")
        })

        media.append({
            "objectid": obj_id,
            "imagecount": r.get("imagecount"),
            "mediacount": r.get("mediacount"),
            "colorcount": r.get("colorcount"),
            "rank": r.get("rank"),
            "datebegin": r.get("datebegin"),
            "dateend": r.get("dateend")
        })

        for c in r.get("colors", []):
            colors.append({
                "objectid": obj_id,
                "color": c.get("color"),
                "spectrum": c.get("spectrum"),
                "hue": c.get("hue"),
                "percent": c.get("percent"),
                "css3": c.get("css3")
            })

    # REMOVE DUPLICATES
    meta_df = pd.DataFrame(meta).drop_duplicates(subset=["id"])
    media_df = pd.DataFrame(media).drop_duplicates(subset=["objectid"])
    colors_df = pd.DataFrame(colors).drop_duplicates()

    return meta_df, media_df, colors_df