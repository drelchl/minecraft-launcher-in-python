import subprocess
from _Core.versions import build_classpath
from _Core.config import ASSETS_DIR, BASE_DIR

def launch_game(version_id, version_data, username):
    main_class = version_data["mainClass"]
    classpath = build_classpath(version_data)
    cmd = [
        "java", "-Xmx2G",
        "-cp", classpath,
        main_class,
        "--username", username,
        "--version", version_id,
        "--gameDir", str(BASE_DIR),
        "--assetsDir", str(ASSETS_DIR),
        "--assetIndex", version_data["assetIndex"]["id"],
        "--uuid", "offline-uuid",
        "--accessToken", "offline-token",
        "--userType", "legacy",
        "--offline"
    ]
    subprocess.Popen(cmd)
