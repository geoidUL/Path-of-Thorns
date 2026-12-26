<div align="center">

# ⚔️ Path of Thorns

### **Shadow-Parkour Platformer & Boss Rush**

*40 handcrafted levels across 8 biomes + Level 41: King of Thorns (3-phase boss fight).*  
*100% offline. Built for **🐧 Linux** and **📱 Android**.*

<br />

![Version](https://img.shields.io/badge/Version-v1.0.0-DC143C?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Android-1793D1?style=for-the-badge&logo=linux&logoColor=white)
![Offline](https://img.shields.io/badge/Offline-100%25-success?style=for-the-badge)
![Refresh Rate](https://img.shields.io/badge/FPS-60%20%7C%20144%20%7C%20210Hz-8A2BE2?style=for-the-badge)
![Languages](https://img.shields.io/badge/Languages-6-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

<br />

[Features](#-features) • [Biomes](#-the-8-biomes--boss) • [Linux Setup](#-linux-setup) • [Controls](#-controls) • [Android](#-android) • [License](#-license)

</div>

---

> [!TIP]
> **Play natively on Linux with zero hassle.** `Path of Thorns` launches as an OS desktop window (GTK 3/4 + WebKitGTK, or PyQt6/PySide6/PyQt5 WebEngine), and automatically falls back to an **isolated standalone app window** (no tabs, no URL bar) via Chromium/Chrome/Brave/Vivaldi/Edge, GNOME Web, or chromeless Firefox if native webview libraries aren't installed yet.

<!--
💡 Optional showcase: drop screenshots into assets/ or docs/ and uncomment this block!
<div align="center">
  <img src="docs/gameplay.png" alt="Path of Thorns Gameplay" width="48%" />
  <img src="docs/boss.png" alt="King of Thorns Boss Fight" width="48%" />
</div>
-->

## ✨ Features

| Feature | Details |
| :--- | :--- |
| **Standalone Desktop Window** | Executable `Path-of-Thorns.desktop` (`0755`), custom cosmic icon, `F11` fullscreen toggle, blocked external navigation |
| **Native Saves** | Disk saves in `~/.local/share/path-of-thorns/save.json` (GTK/Qt mode) or isolated app-profile `localStorage` in fallback mode |
| **High-Refresh-Rate Ready** | Frame-rate independent physics and particles — tested for **60Hz**, **144Hz**, and **210Hz** displays |
| **Collectibles & QoL** | **40 Relics (`★`)**, checkpoints, instant restart (`R`), unlock-all toggle in Level Select, and procedural Web Audio SFX |
| **Live Language Switcher** | **6 languages**: English (`EN`), Română (`RO`), Français (`FR`), Polski (`PL`), Deutsch (`DE`), Русский (`RU`) |

*(Window, save file, fullscreen, and keyboard details above apply to the Linux version.)*

---

## 🗺️ The 8 Biomes & Boss

<details open>
<summary><b>40 Handcrafted Parkour Levels + Level 41 Boss Arena</b></summary>
<br />

| Levels | Biome | Highlights |
| :---: | :--- | :--- |
| `1–5` | **Ashen Cavern** | Core movement & live tutorial checklist |
| `6–10` | **Lichen Grove** | Crumbling ledges, spores & moving lifts |
| `11–15` | **Crystal Pits** | Vertical wall-jump chimneys & lantern chains |
| `16–20` | **Path of Thorns** | Sawblades, tight dash gates & Sentinels |
| `21–25` | **Bone Catacombs** | Crumble bridges & oscillating saws |
| `26–30` | **Ember Abyss** | Faster lifts & aggressive pogo sequences |
| `31–35` | **Storm Spire** | Periodic horizontal gale wind gusts |
| `36–40` | **Void Sanctum** | Grand finale gauntlet |
| `41` | **👑 King of Thorns** | **3-phase boss fight**: telegraph charges, leaping shockwaves, floor thorn spikes, stagger windows, and deflectable thorn orbs (`E`) |

</details>

---

## 🐧 Linux Setup

### Requirements *(optional)*

For the full native OS window with direct `save.json` writes, install **one** of these runtimes *(otherwise the launcher automatically opens an isolated standalone app window)*:

<details open>
<summary><b>Arch / CachyOS / Manjaro</b></summary>

```bash
sudo pacman -S python-gobject webkit2gtk-4.1 gst-plugins-good
```

</details>

<details>
<summary><b>Fedora</b></summary>

```bash
sudo dnf install python3-gobject webkit2gtk4.1 gstreamer1-plugins-good
```

</details>

<details>
<summary><b>Ubuntu / Debian / Mint / Pop!_OS</b></summary>

```bash
sudo apt install python3-gi gir1.2-webkit2-4.1 gstreamer1.0-plugins-good
```

</details>

### Quick Start & Installation

#### Run directly without installing
```bash
chmod +x start.sh path_of_thorns.py
./start.sh
```

#### Rootless desktop install *(adds App Menu icon & CLI command, no `sudo`)*
```bash
chmod +x install.sh
./install.sh
```
After installing, launch **Path of Thorns** from your application menu or run `path-of-thorns`.

#### Optional launch flags
```bash
./start.sh --fullscreen   # Launch directly in fullscreen
./start.sh --diag         # Print runtime diagnostics
./start.sh --dev          # Enable WebKit inspector & context menu
./start.sh --native-only  # Require GTK/Qt WebEngine (disable app-window fallback)
```

#### Build an AppImage *(optional)*
```bash
./build_appimage.sh
```

#### Uninstall
```bash
./uninstall.sh            # Keeps save.json progress
./uninstall.sh --purge    # Removes save.json as well
```

---

## 🎮 Controls — Linux

*(Keyboard-only during gameplay; menus support both keyboard and mouse. Cursor auto-hides in gameplay.)*

| Action | Keys |
| :--- | :--- |
| Move Left / Right | `A` / `D` or `←` / `→` |
| Jump / Double Jump / Wall-Jump | `Space`, `W`, or `↑` |
| Attack (Melee Slash) | **`E`** |
| **Pogo Bounce** *(spikes, lanterns, saws, enemies)* | **`S` + `E`** *(in mid-air)* |
| Upward Slash | `W` + `E` |
| Shadow Dash *(i-frames)* | `Shift` or `K` |
| Focus Heal *(uses Soul)* | `F` or `Q` |
| Instant Restart Level | `R` |
| Controls Tutorial | `H` |
| Mute / Unmute Audio | `M` |
| Fullscreen Toggle | `F11` |
| Pause / Back | `Esc` or `P` |

---

## 📱 Android

> [!NOTE]
> The Android version is a **web app** that runs in your browser with on-screen touch controls. It is **not an APK**.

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

## 📄 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for details.

<div align="center">
<sub>Defy the thorns. Claim the sanctum.</sub>
</div>