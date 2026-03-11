import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from _Core.utils import download_file
from _Core.config import ASSETS_DIR, MAX_THREADS

def download_asset_index(version_data, progress_callback=None):
    # Download asset index JSON
    asset_index_url = version_data["assetIndex"]["url"]
    asset_index_id = version_data["assetIndex"]["id"]
    asset_index_path = ASSETS_DIR / "indexes" / f"{asset_index_id}.json"
    asset_index_path.parent.mkdir(parents=True, exist_ok=True)
    download_file(asset_index_url, asset_index_path, progress_callback=progress_callback)

    # Load JSON
    with open(asset_index_path) as f:
        asset_index = json.load(f)

    objects = asset_index.get("objects", {})
    total = len(objects)
    completed = 0

    def download_worker(item):
        nonlocal completed
        name, obj = item
        hash = obj["hash"]
        folder = hash[:2]
        asset_path = ASSETS_DIR / "objects" / folder / hash
        asset_path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://resources.download.minecraft.net/{folder}/{hash}"
        download_file(url, asset_path, progress_callback=progress_callback)
        completed += 1
        if progress_callback:
            progress_callback("overall", int(completed / total * 100))

    # Parallel download
    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        executor.map(download_worker, objects.items())

    return asset_index
