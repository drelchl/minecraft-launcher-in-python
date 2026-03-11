from _Core.config import BASE_DIR, VERSIONS_DIR, LIBRARIES_DIR, ASSETS_DIR

def create_dirs():
    for d in [BASE_DIR, VERSIONS_DIR, LIBRARIES_DIR, ASSETS_DIR]:
        d.mkdir(parents=True, exist_ok=True)
