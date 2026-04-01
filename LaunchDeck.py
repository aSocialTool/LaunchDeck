# LaunchDeck v4 (Bugfix: Play Logic + Accurate Cover Matching)

import os
import json
import time
import threading
import subprocess
import requests
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

DATA_FILE = "launchdeck_data.json"

BG_MAIN = "#1b1b1b"
BG_SIDEBAR = "#242424"
CARD_BG = "#2b2b2b"
CARD_HOVER = "#353535"
ACCENT = "#3a86ff"
TEXT = "#ffffff"
SUBTEXT = "#c0c0c0"

class LaunchDeckApp:
    def __init__(self, root):
        self.root = root
        self.root.title("LaunchDeck")
        self.root.geometry("1150x720")
        self.root.configure(bg=BG_MAIN)

        self.game_data = self.load_data()
        self.base_folder = self.game_data.get("base_folder", "")

        self.setup_ui()

        if self.base_folder and os.path.exists(self.base_folder):
            self.scan_games(auto=True)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        return {"base_folder": "", "games": {}}

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.game_data, f, indent=4)

    # ---------------- UI ----------------
    def setup_ui(self):
        self.sidebar = tk.Frame(self.root, width=220, bg=BG_SIDEBAR)
        self.sidebar.pack(side="left", fill="y")

        tk.Label(self.sidebar, text="LaunchDeck", fg=TEXT, bg=BG_SIDEBAR,
                 font=("Segoe UI", 16, "bold")).pack(pady=20)

        self.sidebar_button("Select Folder", self.select_folder)
        self.sidebar_button("Scan Games", lambda: self.scan_games(auto=False))

        self.main_area = tk.Frame(self.root, bg=BG_MAIN)
        self.main_area.pack(side="right", fill="both", expand=True)

        self.topbar = tk.Frame(self.main_area, bg=BG_MAIN, height=50)
        self.topbar.pack(fill="x")

        tk.Label(self.topbar, text="Your Library", fg=TEXT, bg=BG_MAIN,
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=20)

        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.scan_games(auto=True))

        tk.Entry(self.topbar, textvariable=self.search_var,
                 bg=BG_SIDEBAR, fg=TEXT, relief="flat").pack(side="right", padx=20)

        self.canvas = tk.Canvas(self.main_area, bg=BG_MAIN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.main_area, orient="vertical", command=self.canvas.yview)
        self.frame = tk.Frame(self.canvas, bg=BG_MAIN)

        self.frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.canvas.create_window((0, 0), window=self.frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def sidebar_button(self, text, command):
        tk.Button(self.sidebar, text=text, command=command,
                  bg=BG_SIDEBAR, fg=TEXT,
                  activebackground=ACCENT, activeforeground="white",
                  relief="flat", font=("Segoe UI", 10), pady=10
                  ).pack(fill="x", padx=15, pady=5)

    # ---------------- LOGIC ----------------
    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.base_folder = folder
            self.game_data["base_folder"] = folder
            self.save_data()
            self.scan_games(auto=False)

    # -------- IMPROVED COVER MATCHING --------
    def fetch_cover(self, game_name, save_path):
        try:
            query = game_name.replace("_", " ").replace("-", " ").lower()
            url = f"https://store.steampowered.com/api/storesearch/?term={query}&l=english&cc=US"
            res = requests.get(url, timeout=5).json()

            best_match = None

            for item in res.get("items", []):
                name = item["name"].lower()

                # PRIORITY 1: exact match
                if name == query:
                    best_match = item
                    break

                # PRIORITY 2: startswith match ("portal" vs "portal 2")
                if name.startswith(query + " "):
                    continue  # skip things like "portal 2"

                if query in name and not best_match:
                    best_match = item

            if best_match:
                appid = best_match["id"]
                img_url = f"https://steamcdn-a.akamaihd.net/steam/apps/{appid}/library_600x900_2x.jpg"
                img = requests.get(img_url, timeout=5).content
                with open(save_path, "wb") as f:
                    f.write(img)
                return True

        except Exception as e:
            print("Cover error:", e)

        return False

    def scan_games(self, auto=False):
        for widget in self.frame.winfo_children():
            widget.destroy()

        if not self.base_folder:
            return

        games_dict = self.game_data.setdefault("games", {})
        search = self.search_var.get().lower()

        row = col = 0
        max_cols = 5

        for game_folder in os.listdir(self.base_folder):
            if search and search not in game_folder.lower():
                continue

            full_path = os.path.join(self.base_folder, game_folder)
            if not os.path.isdir(full_path):
                continue

            if game_folder not in games_dict:
                games_dict[game_folder] = {
                    "exe_path": "",
                    "playtime_seconds": 0,
                    "launch_args": "",
                    "cover_art": ""
                }

            self.create_card(game_folder, games_dict[game_folder], full_path, row, col)

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

        self.save_data()

    def create_card(self, name, data, path, row, col):
        card = tk.Frame(self.frame, bg=CARD_BG)
        card.grid(row=row, column=col, padx=12, pady=12)

        card.bind("<Enter>", lambda e: card.config(bg=CARD_HOVER))
        card.bind("<Leave>", lambda e: card.config(bg=CARD_BG))

        cover_label = tk.Label(card, bg=CARD_BG)
        cover_label.pack()

        cover_path = data.get("cover_art")
        default_cover = os.path.join(path, "cover.jpg")

        if not cover_path or not os.path.exists(cover_path):
            if os.path.exists(default_cover):
                cover_path = default_cover
            else:
                if self.fetch_cover(name, default_cover):
                    cover_path = default_cover

        if cover_path and os.path.exists(cover_path):
            img = Image.open(cover_path)
            img = img.resize((150, 220))
            photo = ImageTk.PhotoImage(img)
            cover_label.config(image=photo)
            cover_label.image = photo
            data["cover_art"] = cover_path
        else:
            cover_label.config(text="No Cover", fg=SUBTEXT)

        btn_frame = tk.Frame(card, bg=CARD_BG)
        btn_frame.pack(fill="x", pady=5)

        tk.Button(btn_frame, text="Play",
                  command=lambda: self.launch_game(name, data, path),
                  bg=ACCENT, fg="white", relief="flat").pack(side="left", expand=True, fill="x", padx=2)

        tk.Button(btn_frame, text="Edit",
                  command=lambda: self.edit_game(name, data, path),
                  bg="#555", fg="white", relief="flat").pack(side="right", expand=True, fill="x", padx=2)

        tk.Label(card, text=name, fg=TEXT, bg=CARD_BG,
                 font=("Segoe UI", 10, "bold"), wraplength=140).pack()

        hours = data.get("playtime_seconds", 0) / 3600
        tk.Label(card, text=f"{hours:.1f} hrs", fg=SUBTEXT, bg=CARD_BG,
                 font=("Segoe UI", 8)).pack()

    # -------- FIXED EXECUTABLE DETECTION --------
    def find_exes(self, folder):
        return [f for f in os.listdir(folder) if f.lower().endswith(".exe")]

    def select_exe_dialog(self, game_name, path):
        return filedialog.askopenfilename(
            initialdir=path,
            title=f"Select Executable for {game_name}",
            filetypes=(("Executables", "*.exe"), ("All files", "*.*"))
        )

    def launch_game(self, name, data, path):
        exe_path = data.get("exe_path")

        if not exe_path or not os.path.exists(exe_path):
            exes = self.find_exes(path)

            if len(exes) == 0:
                messagebox.showerror("Error", "No executable found")
                return

            elif len(exes) == 1:
                exe_path = os.path.join(path, exes[0])
                data["exe_path"] = exe_path

            else:
                messagebox.showinfo("Multiple EXEs",
                                    f"Multiple executables found for {name}.\nPlease select one.")
                selected = self.select_exe_dialog(name, path)
                if not selected:
                    return
                exe_path = selected
                data["exe_path"] = exe_path

        threading.Thread(target=self.run_game, args=(name, exe_path, data), daemon=True).start()

    def run_game(self, name, exe, data):
        start = time.time()

        cmd = [exe]
        if data.get("launch_args"):
            cmd.extend(data["launch_args"].split())

        subprocess.run(cmd, cwd=os.path.dirname(exe))

        duration = time.time() - start
        self.game_data["games"][name]["playtime_seconds"] += duration
        self.save_data()
        self.root.after(0, lambda: self.scan_games(auto=True))

    # -------- EDIT MENU --------
    def edit_game(self, name, data, path):
        win = tk.Toplevel(self.root)
        win.title(f"Edit {name}")
        win.geometry("420x320")
        win.configure(bg=BG_MAIN)

        tk.Label(win, text=name, bg=BG_MAIN, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(pady=10)

        tk.Label(win, text="Executable", bg=BG_MAIN, fg=TEXT).pack(anchor="w", padx=20)
        exe_var = tk.StringVar(value=data.get("exe_path", ""))
        tk.Entry(win, textvariable=exe_var, width=45).pack(padx=20)

        def browse_exe():
            p = self.select_exe_dialog(name, path)
            if p:
                exe_var.set(p)

        tk.Button(win, text="Browse", command=browse_exe).pack(pady=5)

        tk.Label(win, text="Launch Arguments", bg=BG_MAIN, fg=TEXT).pack(anchor="w", padx=20)
        args_var = tk.StringVar(value=data.get("launch_args", ""))
        tk.Entry(win, textvariable=args_var, width=45).pack(padx=20)

        tk.Label(win, text="Custom Cover", bg=BG_MAIN, fg=TEXT).pack(anchor="w", padx=20)
        cover_var = tk.StringVar(value=data.get("cover_art", ""))
        tk.Entry(win, textvariable=cover_var, width=45).pack(padx=20)

        def browse_cover():
            p = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png")])
            if p:
                cover_var.set(p)

        tk.Button(win, text="Browse Cover", command=browse_cover).pack(pady=5)

        def save():
            data["exe_path"] = exe_var.get()
            data["launch_args"] = args_var.get()
            if cover_var.get():
                data["cover_art"] = cover_var.get()

            self.save_data()
            self.scan_games(auto=True)
            win.destroy()

        tk.Button(win, text="Save", bg=ACCENT, fg="white",
                  font=("Segoe UI", 10, "bold"), command=save).pack(pady=15)


if __name__ == "__main__":
    root = tk.Tk()
    app = LaunchDeckApp(root)
    root.mainloop()
