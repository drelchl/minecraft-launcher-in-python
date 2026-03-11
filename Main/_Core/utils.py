import requests
import time
from pathlib import Path
from _Core.config import ASSETS_DIR

def download_file(url: str, dest_path: Path, retries=3, progress_callback=None):
    for attempt in range(retries):
        try:
            if dest_path.exists():
                if progress_callback:
                    progress_callback(dest_path.name, 100)
                return
            r = requests.get(url, stream=True, timeout=10)
            total = int(r.headers.get("content-length", 0))
            downloaded = 0
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            with open(dest_path, "wb") as f:
                for chunk in r.iter_content(1024*1024):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if progress_callback and total > 0:
                            progress_callback(dest_path.name, int(downloaded/total*100))
            return
        except Exception:
            time.sleep(1)
    print(f"Failed to download {url} after {retries} retries.")
