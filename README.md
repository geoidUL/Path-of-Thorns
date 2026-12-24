# Path of Thorns (v1.0.0 — Linux & Android)

A standalone 2D shadow-parkour platformer & boss rush game with **40 handcrafted levels across 8 biomes** plus **Level 41: King of Thorns (3-phase boss fight)**.

**Available for 🐧 Linux and 📱 Android** (see [Android](#android)).

On Linux it runs natively as an **OS desktop window** (GTK 3/4 + WebKitGTK, or PyQt6/PySide6/PyQt5 WebEngine), and automatically falls back to an **isolated standalone app window** (no tabs, no URL bar — via Chromium/Chrome/Brave/Vivaldi/Edge, GNOME Web, or chromeless Firefox, native or Flatpak) if native webview libraries aren't installed yet. 100% offline.

---

## Features
*Window, save file, fullscreen and keyboard details below apply to the Linux version.*

- **Standalone Desktop Window** with executable `Path-of-Thorns.desktop` (`0755`), custom cosmic icon, `F11` fullscreen toggle, blocked external navigation, and native disk saves (`~/.local/share/path-of-thorns/save.json` in GTK/Qt mode, or isolated app-profile `localStorage` in fallback mode).
- **40 Parkour Levels across 8 Biomes**:
  1. Ashen Cavern (1–5) — Core movement & live tutorial checklist
  2. Lichen Grove (6–10) — Crumbling ledges, spores & moving lifts
  3. Crystal Pits (11–15) — Vertical wall-jump chimneys & lantern chains
  4. Path of Thorns (16–20) — Sawblades, tight dash gates & Sentinels
  5. Bone Catacombs (21–25) — Crumble bridges & oscillating saws
  6. Ember Abyss (26–30) — Faster lifts & aggressive pogo sequences
  7. Storm Spire (31–35) — Periodic horizontal gale wind gusts
  8. Void Sanctum (36–40) — Grand finale gauntlet
- **Level 41 — Final Boss: King of Thorns** — 3-phase arena battle with telegraph charges, leaping shockwaves, floor thorn spikes, stagger windows, and deflectable thorn orbs (`E`).
- **6 Languages (live switcher):** English (`EN`), Română (`RO`), Français (`FR`), Polski (`PL`), Deutsch (`DE`), Русский (`RU`).
- **40 Collectible Relics (`★`)**, checkpoints, instant restart (`R`), unlock-all toggle in Level Select, and procedural Web Audio SFX.
- **High-refresh-rate ready:** Frame-rate independent physics/particles (tested for 60Hz, 144Hz, and 210Hz displays).

---

## Requirements (Linux)

For the full native OS window with direct `save.json` writes, install **one** of these runtimes *(optional — otherwise the launcher opens automatically in a standalone isolated app window)*:

- **Arch / CachyOS / Manjaro:**
  ```bash
  sudo pacman -S python-gobject webkit2gtk-4.1 gst-plugins-good
  ```
- **Fedora:**
  ```bash
  sudo dnf install python3-gobject webkit2gtk4.1 gstreamer1-plugins-good
  ```
- **Ubuntu / Debian / Mint / Pop!_OS:**
  ```bash
  sudo apt install python3-gi gir1.2-webkit2-4.1 gstreamer1.0-plugins-good
  ```

---

## Quick Start & Installation (Linux)

### Run directly without installing
```bash
chmod +x start.sh path_of_thorns.py
./start.sh
```

### Rootless desktop install (adds App Menu icon & CLI command, no `sudo`)
```bash
chmod +x install.sh
./install.sh
```
After installing, launch **Path of Thorns** from your application menu or run `path-of-thorns`.

### Optional flags
```bash
./start.sh --fullscreen   # Launch directly in fullscreen
./start.sh --diag         # Print runtime diagnostics
./start.sh --dev          # Enable WebKit inspector & context menu
./start.sh --native-only  # Require GTK/Qt WebEngine (disable app-window fallback)
```

### Optional AppImage build
```bash
./build_appimage.sh
```

### Uninstall
```bash
./uninstall.sh            # Keeps save.json progress
./uninstall.sh --purge    # Removes save.json as well
```

---

## Controls — Linux (Keyboard-Only During Gameplay)

| Action | Keys |
| :--- | :--- |
| Move Left / Right | `A` / `D` or `←` / `→` |
| Jump / Double Jump / Wall-Jump | `Space`, `W`, or `↑` |
| Attack (Melee Slash) | **`E`** |
| **Pogo Bounce** (spikes, lanterns, saws, enemies) | **`S` + `E`** (in mid-air) |
| Upward Slash | `W` + `E` |
| Shadow Dash (i-frames) | `Shift` or `K` |
| Focus Heal (uses Soul) | `F` or `Q` |
| Instant Restart Level | `R` |
| Controls Tutorial | `H` |
| Mute / Unmute Audio | `M` |
| Fullscreen Toggle | `F11` |
| Pause / Back | `Esc` or `P` |

*(Menus support both keyboard navigation and mouse cursor. The cursor is hidden automatically during gameplay.)*

---

## Android

The Android version is a web app that runs in your browser, with on-screen touch controls. It is not an APK.

### How to play
1. Download the Android ZIP and extract it on your phone.
2. Open `index.html` with a browser such as Chrome.
3. Rotate your phone to **landscape**.

### Touch controls

| Action | Button |
| :--- | :--- |
| Move Left / Right | `◀ LEFT` / `▶ RIGHT` |
| Jump | `▲ JUMP` |
| Attack | `⚔ ATK` |
| Pogo Bounce | `↓⚔ POGO` |
| Dash | `» DASH` |
| Heal | `✦ HEAL` |
| Restart / Mute / Pause | `↻` / `🔊` / `⏸` |

---

## License
MIT License — see `LICENSE`.
