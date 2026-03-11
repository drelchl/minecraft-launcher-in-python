from pathlib import Path

BASE_DIR = Path(__file__).parent
VERSIONS_DIR = BASE_DIR / "versions"
LIBRARIES_DIR = BASE_DIR / "libraries"
ASSETS_DIR = BASE_DIR / "assets"

MANIFEST_URL = "https://launchermeta.mojang.com/mc/game/version_manifest.json"
MAX_THREADS = 8
