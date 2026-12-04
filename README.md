<h1 align="center">Deck Controller</h1>

<p align="center">
  <strong>Use your Steam Deck as a native Bluetooth Xbox controller &amp; mouse for Windows — right from Quick Settings, with zero Decky Loader.</strong>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.es.md">Español</a> · <a href="#install">Install</a> · <a href="#screenshots">Screenshots</a> · <a href="docs/preview.mp4">HD 60fps Video</a>
</p>

<p align="center">
  <a href="docs/preview.mp4">
    <img src="docs/images/preview.gif" alt="Deck Controller Motion Preview" width="100%" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SteamOS-LCD%20%26%20OLED-1a9fff?style=flat-square" alt="SteamOS" />
  <img src="https://img.shields.io/badge/Decky%20Loader-Not%20Required-10e88a?style=flat-square" alt="No Decky Loader" />
  <img src="https://img.shields.io/badge/Windows%2011%20%2F%2010-Native%20XInput-0078d4?style=flat-square" alt="Windows XInput" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT" />
</p>

---

### Why you'll love it

- **Zero Decky Loader** — Lives natively inside **Quick Settings (`⋯` → ⚙)** and **`STEAM` → Settings → Bluetooth**, survives SteamOS updates, and navigates 100% with your D-pad & **`A`** button.
- **True plug-and-play on Windows** — Shows up as a real **Xbox Wireless Controller** (native XInput + graduated rumble) *and* a **dual-trackpad mouse** (right pad = cursor + left-click, left pad = scroll + right-click) with zero extra Windows drivers.
- **Wired-like latency, all-day battery** — Single-packet BT queue (`< 1 ms` buffering), `4W` TDP cap, and `200 MHz` GPU lock while connected — everything restores automatically when you exit.
- **Smart dimmed display (AOD)** — Auto-dims after connecting to show a faint neon battery ring, live HD artwork of whatever PC game you're playing, and a subtle `Hold (•••) 2s to exit` hint.
- **Speaks your language** — Automatically matches your Steam Deck UI language (EN, ES, FR, DE, PT, IT).

---

## Install

Switch your Steam Deck to **Desktop Mode**, open **Konsole**, and run:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
```

> Make sure you have a SteamOS password set first (`passwd` in Konsole if you've never set one). After installing, return to **Gaming Mode** (or reboot once if it's your first time enabling local CEF).

### Pair once, then it's one toggle

1. Open **`⋯` → Quick Settings (⚙)** → select **`Pair new device`**.
2. On Windows, go to **Settings → Bluetooth & devices → Add device → `Xbox Wireless Controller`**.
3. Next time, just flip **`Controller mode`** ON — it reconnects automatically and dims the screen.
4. Done playing? **Hold `⋯` for 2 seconds** to jump right back to your Steam Deck.

---

## Screenshots

<table>
  <tr>
    <td width="35%" align="center">
      <img src="docs/images/quick-settings.png" alt="Quick Settings" />
      <br /><sub><strong>Quick Settings (<code>⋯</code> → ⚙)</strong></sub>
    </td>
    <td width="65%" align="center">
      <img src="docs/images/settings-bluetooth.png" alt="Settings Bluetooth" />
      <br /><sub><strong>STEAM → Settings → Bluetooth</strong></sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/dimmed-aod.png" alt="Dimmed AOD with Game Cover" width="84%" />
      <br /><sub><strong>Dimmed AOD</strong> — Faint reactive battery ring &amp; live PC game cover</sub>
    </td>
  </tr>
</table>

---

## Optional: Show PC Game Covers on Dimmed Screen

Want the dimmed screen to show live HD Hero artwork for **any** game you play on Windows (Steam, Game Pass, Epic, GOG, standalone games, emulators)?

On your Windows PC (Python 3.10+), run in PowerShell:

```powershell
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller\windows
powershell -ExecutionPolicy Bypass -File .\install-cover-sync.ps1
```

It auto-discovers your Steam Deck on Wi-Fi, runs silently at ~0% CPU, and clears the cover automatically when you close the game.

---

<details>
<summary><strong>Controls &amp; Button Map</strong></summary>

| Input | Function |
| --- | --- |
| **Hold `⋯` (2s)** | Exit Controller mode &amp; restore Steam Deck |
| **Tap dimmed screen** | Temporarily wake screen (7s) |
| **`STEAM` button** | Xbox Guide |
| **`R4 / R5 / L4 / L5`** | `A / B / X / Y` |
| **Right Trackpad** | Mouse cursor + Left-click |
| **Left Trackpad** | Scroll (with haptics) + Right-click |

</details>

<details>
<summary><strong>Uninstall</strong></summary>

**Steam Deck:**
```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/uninstall.sh | bash
```

**Windows Cover Sync:**
```powershell
powershell -ExecutionPolicy Bypass -File .\windows\uninstall-cover-sync.ps1
```

</details>

---

<sub>MIT License · Built on [`jmedina21/deck-as-controller`](https://github.com/jmedina21/deck-as-controller) with Windows-mode Xbox One S HID reference from [`atar-axis/xpadneo`](https://github.com/atar-axis/xpadneo).</sub>
