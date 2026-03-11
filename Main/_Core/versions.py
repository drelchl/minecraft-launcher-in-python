import requests
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from _Core.config import VERSIONS_DIR, LIBRARIES_DIR, MAX_THREADS, MANIFEST_URL
from _Core.utils import download_file
from _Core.assets import download_asset_index

def get_versions():
    r = requests.get(MANIFEST_URL)
    return r.json()["versions"]

def install_version(version, progress_callback=None, file_progress_callback=None):
    version_id = version["id"]
    folder = VERSIONS_DIR / version_id
    folder.mkdir(parents=True, exist_ok=True)

    # Version JSON
    r = requests.get(version["url"])
    version_json_path = folder / f"{version_id}.json"
    version_json_path.write_bytes(r.content)
    version_data = r.json()
    if progress_callback:
        progress_callback("version_json", 100)

    # Client jar
    client_url = version_data["downloads"]["client"]["url"]
    client_path = folder / f"{version_id}.jar"
    download_file(client_url, client_path, progress_callback=file_progress_callback)

    # Libraries
    lib_tasks = []
    for lib in version_data.get("libraries", []):
        artifact = lib.get("downloads", {}).get("artifact")
        if artifact:
            path_parts = artifact["path"].split("/")
            lib_path = LIBRARIES_DIR.joinpath(*path_parts)
            lib_tasks.append((artifact["url"], lib_path))

    def lib_worker(task):
        url, path = task
        download_file(url, path, progress_callback=file_progress_callback)

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        executor.map(lib_worker, lib_tasks)

    # Assets
    download_asset_index(version_data, progress_callback=file_progress_callback)

    return client_path, version_data

def build_classpath(version_data):
    jars = [str(LIBRARIES_DIR / Path(lib["downloads"]["artifact"]["path"]))
            for lib in version_data.get("libraries", [])
            if "downloads" in lib and "artifact" in lib["downloads"]]
    jars.append(str(VERSIONS_DIR / version_data["id"] / f"{version_data['id']}.jar"))
    return ":".join(jars)
