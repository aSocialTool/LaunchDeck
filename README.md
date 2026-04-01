# LaunchDeck
A Game Launcher for Windows in Python developed by AI (ChatGPT and Gemini respectively)
# 🎮 LaunchDeck

A modern, lightweight local game launcher for Windows.

LaunchDeck automatically scans your game folders, downloads cover art, tracks playtime, and lets you launch games from a clean UI — no heavy clients required.

---

## ✨ Features

* 🎮 Auto-detects games from a selected folder
* 🖼️ Automatic cover art downloading (Steam-based)
* ⏱️ Playtime tracking (hours + minutes)
* ⚙️ Editable game settings:

  * Executable selection
  * Launch arguments
  * Custom cover art
* 🔍 Live search filtering
* 🧠 Smart EXE detection (handles multiple executables properly)
* 🎨 Clean modern UI (dark mode)

---

## 🖥️ Requirements

* Windows 8.1 / 10 / 11
* Python 3.8+

### Python Dependencies

Install required packages:

```bash
pip install pillow requests tk
```

---

## 🚀 How to Run

```bash
python LaunchDeck.py
```

1. Click **Select Folder**
2. Choose your main games directory
3. Click **Scan Games**
4. Click **Play** on any game

---

## ⚙️ How It Works

* Each subfolder = one game
* LaunchDeck scans for `.exe` files
* If multiple executables are found:

  * You will be prompted to choose one
* Playtime is tracked automatically per session

---

## 🖼️ Cover Art Notes

* Covers are downloaded from Steam
* Stored locally as `cover.jpg` inside each game folder
* You can override covers manually in the Edit menu

---

## 🛠️ Editing Games

Click **Edit** on any game to:

* Set or change executable
* Add launch arguments
* Set custom cover art

---

## 📁 Data Storage

LaunchDeck saves data locally:

```
launchdeck_data.json
```

This includes:

* Game paths
* Playtime
* Covers
* Launch settings

---

## 🔒 Notes

* No online accounts required
* No telemetry
* Fully local

---

## 🚧 Future Ideas

* Favorites system ⭐
* Recently played section
* Controller support 🎮
* Better cover matching (AppID system)
* UI animations

---
