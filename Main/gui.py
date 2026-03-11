import tkinter as tk
from tkinter import ttk
from threading import Thread
import json
from _Core.paths import create_dirs
from _Core.versions import get_versions, install_version
from _Core.launcher import launch_game
from _Core.config import VERSIONS_DIR

create_dirs()

# --- State ---
current_task = None
version_states = {}  # version_id -> "not_installed" | "installing" | "installed"

# --- GUI ---
root = tk.Tk()
root.title("Minecraft Offline Launcher")
root.geometry("550x400")
root.configure(bg="#2e0a3d")  # Dark purple background

# --- Username ---
tk.Label(root, text="Username", bg="#2e0a3d", fg="#ff6ec7", font=("Arial", 12)).pack(pady=5)
username_entry = tk.Entry(root, font=("Arial", 12))
username_entry.insert(0, "Player")
username_entry.pack(pady=5)

# --- Version ---
tk.Label(root, text="Version", bg="#2e0a3d", fg="#ff6ec7", font=("Arial", 12)).pack(pady=5)
manifest = get_versions()

# Populate combobox with all versions
version_lookup = {v["id"]: v for v in manifest}
version_var = tk.StringVar()
version_box = ttk.Combobox(
    root,
    textvariable=version_var,
    values=list(version_lookup.keys())[:1500],
    font=("Arial", 12)
)
version_box.pack(pady=5)

# --- Progress Bars ---
tk.Label(root, text="Overall Progress", bg="#2e0a3d", fg="#ff6ec7").pack()
progress_var = tk.IntVar()
progress_bar = ttk.Progressbar(root, orient="horizontal", length=500, variable=progress_var)
progress_bar.pack(pady=5)

tk.Label(root, text="Current File Progress", bg="#2e0a3d", fg="#ff6ec7").pack()
file_var = tk.IntVar()
file_bar = ttk.Progressbar(root, orient="horizontal", length=500, variable=file_var)
file_bar.pack(pady=5)

status_label = tk.Label(root, text="", bg="#2e0a3d", fg="#ff6ec7")
status_label.pack(pady=5)

# --- Progress update ---
def update_progress(name, pct):
    if name == "overall":
        progress_var.set(pct)
        status_label.config(text=f"Overall progress: {pct}%")
    elif name != "done":
        file_var.set(pct)
        status_label.config(text=f"Downloading {name}: {pct}%")
    else:
        status_label.config(text="Download complete!")

# --- Button logic ---
def update_button_text(version_id):
    state = version_states.get(version_id, "not_installed")
    if state == "installing":
        btn.config(text="Cancel")
    elif state == "installed":
        btn.config(text="Play")
    else:
        btn.config(text="Install")

def start_install(version, username):
    version_id = version["id"]
    version_states[version_id] = "installing"
    update_button_text(version_id)

    def worker():
        try:
            def file_callback(name, pct):
                if version_states.get(version_id) != "installing":
                    raise Exception("Installation canceled")
                update_progress(name, pct)

            install_version(version, progress_callback=file_callback, file_progress_callback=file_callback)

            if version_states.get(version_id) == "installing":
                version_states[version_id] = "installed"
                update_button_text(version_id)

        except Exception as e:
            status_label.config(text=str(e))
            version_states[version_id] = "not_installed"
            update_button_text(version_id)

    Thread(target=worker, daemon=True).start()

def cancel_install():
    version_id = version_var.get()
    if version_states.get(version_id) == "installing":
        version_states[version_id] = "not_installed"
        status_label.config(text="Installation canceled")
        update_button_text(version_id)

def play_game_version(version_id, username):
    version_json_path = VERSIONS_DIR / version_id / f"{version_id}.json"
    if not version_json_path.exists():
        status_label.config(text=f"Version {version_id} is not installed")
        return

    with open(version_json_path) as f:
        version_data = json.load(f)

    if "mainClass" not in version_data:
        status_label.config(text=f"Version {version_id} cannot be launched")
        return

    launch_game(version_id, version_data, username)

def button_action():
    username = username_entry.get()
    version_id = version_var.get()
    if version_id not in version_lookup:
        status_label.config(text="Invalid version selected")
        return

    state = version_states.get(version_id, "not_installed")
    version = version_lookup[version_id]

    if state == "installing":
        cancel_install()
    elif state == "installed":
        play_game_version(version_id, username)
    else:
        start_install(version, username)

# --- Button ---
btn = tk.Button(
    root,
    text="Install",
    command=button_action,
    bg="#ff6ec7",
    fg="#2e0a3d",
    font=("Arial", 14),
    width=20
)
btn.pack(pady=15)

root.mainloop()
