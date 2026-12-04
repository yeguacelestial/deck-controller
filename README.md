<p align="center">
  <img src="docs/images/banner.jpg" alt="Deck Controller Banner" width="100%" />
</p>

<h1 align="center">Deck Controller</h1>

<p align="center">
  <strong>Turn your Steam Deck into a native, ultra-low-latency Bluetooth Xbox controller + dual-trackpad mouse for Windows PC — directly from SteamOS Quick Settings &amp; Bluetooth Settings, with ZERO Decky Loader.</strong>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SteamOS-LCD%20%26%20OLED-1a9fff?style=flat-square" alt="SteamOS" />
  <img src="https://img.shields.io/badge/Decky%20Loader-Not%20Required-10e88a?style=flat-square" alt="No Decky Loader" />
  <img src="https://img.shields.io/badge/Windows%2011-Native%20XInput%20%2B%20Rumble-0078d4?style=flat-square" alt="Windows XInput" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License" />
</p>

---

## Highlights

- **Zero Decky Loader** — Runs purely on built-in SteamOS Python 3 + `systemd --user`, installed in `/var/lib/deck-controller` and `~/.local/share/deck-controller` so it survives SteamOS updates.
- **Native SteamOS UI & Full Gamepad Navigation** — Integrates directly into **Quick Settings (`⋯` → ⚙)** and **`STEAM` → Settings → Bluetooth** as native SteamOS toggles. Navigate every option with the D-pad/stick and **`A`** button (no touch required) with automatic UI language detection (**English, Spanish, French, German, Portuguese, Italian**).
- **Plug-and-Play Native Windows XInput + Graduated Rumble** — Presents the authentic Windows-mode Xbox One S Bluetooth HID descriptor (`045E:02FD`), binding natively to Windows `xinputhid.sys` / `GameInput` (`IG_00`) with full graduated left/right LRA rumble + Xbox Impulse Trigger rumble folded in. **Zero Windows drivers required.**
- **Simultaneous Dual Trackpads (Plug-and-Play Mouse & Scroll)** — Exposes a second HID Top-Level Collection (`Report ID 0x05`) so Windows detects a native HID Mouse alongside your Xbox controller:
  - **Right Trackpad**: smooth mouse cursor + left-click press
  - **Left Trackpad**: vertical & horizontal scroll with subtle haptic ticks + right-click press
  - **Back Paddles**: `R4 = A`, `R5 = B`, `L4 = X`, `L5 = Y` · **`STEAM`** = Xbox Guide
- **Wired-Like Low Latency + Aggressive Battery Savings** — `MAX_IN_FLIGHT = 1` Bluetooth queue, `nice -15` process priority, no-sniff active link, `4W` APU TDP cap, `200 MHz` GPU lock, `2.4 GHz` CPU cap (no high-voltage boost spikes), and `balance_power` EPP — automatically restoring your Steam Deck's exact stock settings on exit.
- **Dimmed Always-On Display (AOD) + Universal PC Game Hero Art** — Automatically dims the display ~1.5 s after connecting to show a faint neon battery ring + `%`, a subtle `Hold (•••) 2s to exit controller mode` hint, and (with the optional zero-dependency Windows companion) fullscreen dimmed HD Hero artwork of **any** game running on Windows (Steam, Xbox/Game Pass, Epic, GOG, standalone folders, emulators) with reactive neon ring color.

---

## Screenshots

<table>
  <tr>
    <td width="38%" align="center">
      <img src="docs/images/quick-settings.png" alt="SteamOS Quick Settings Integration" />
      <br /><sub><strong>Quick Settings (<code>⋯</code> → ⚙)</strong> — Native rows, full D-pad nav</sub>
    </td>
    <td width="62%" align="center">
      <img src="docs/images/settings-bluetooth.png" alt="SteamOS Settings Bluetooth Integration" />
      <br /><sub><strong>STEAM → Settings → Bluetooth</strong> — Native SteamOS toggles</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/dimmed-aod.png" alt="Dimmed Always-On Display with Reactive Battery Ring and Game Hero Cover" width="82%" />
      <br /><sub><strong>Dimmed Always-On Display (AOD)</strong> — Faint reactive neon battery ring, fullscreen dimmed game Hero art, and subtle exit hint</sub>
    </td>
  </tr>
</table>

---

## Installation on Steam Deck (No Decky Loader)

> **Prerequisites:** Make sure you have set a SteamOS user password (`passwd` in Konsole if you haven't set one yet).

### Option 1 — One-Line Install (Recommended)

Switch to **Desktop Mode**, open **Konsole**, and run:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
```

### Option 2 — Clone & Install

```bash
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller
./install.sh
```

### What `install.sh` does

1. Installs the root-owned Bluetooth/power daemon to `/var/lib/deck-controller` (survives SteamOS updates).
2. Adds a minimal least-privilege sudoers rule at `/etc/sudoers.d/zz-deck-controller` (validated via `visudo -cf`) allowing only `--profile *` and `--restore`.
3. Installs the lightweight background UI bridge (`service.py`, ~14 MB RAM) and optional standalone GTK4 Desktop app (`app.py`) to `~/.local/share/deck-controller`.
4. Enables Steam's built-in local CEF bridge (`~/.steam/steam/.cef-enable-remote-debugging`) — **no Decky Loader, no binaries patched**.
5. Enables and starts `deck-controller.service` (`systemd --user`).

> **First-time note:** If `.cef-enable-remote-debugging` was newly enabled, return to **Gaming Mode** (or reboot once) so Steam activates the native UI switches.

---

## First-Time Pairing with Windows PC

1. In Steam Deck **Gaming Mode**, open **`⋯` → Quick Settings (⚙)** (or **`STEAM` → Settings → Bluetooth**).
2. Navigate down to **`Pair new device`** and press **`A`** (discoverable for 3 minutes).
3. On Windows 11/10, open **Settings → Bluetooth & devices → Add device → Bluetooth**.
4. Select **`Xbox Wireless Controller`**.
5. Done! From now on, simply toggle **`Controller mode`** ON — it reconnects automatically to your PC and smoothly enters dimmed AOD mode.

---

## Controls & Exiting Controller Mode

| Action | Control |
| --- | --- |
| **Start / Stop Controller mode** | Toggle **`Controller mode`** in `⋯ → ⚙` or `STEAM → Settings → Bluetooth` |
| **Exit immediately back to SteamOS** | **Hold `⋯` (Quick Access) for 2 seconds** |
| **Temporarily wake dimmed screen (7s)** | Tap the dimmed screen (or short-press `⋯`) |
| **Xbox Guide button** | `STEAM` button |
| **Back paddles** | `R4 = A` · `R5 = B` · `L4 = X` · `L5 = Y` |
| **Mouse cursor + Left Click** | Right Trackpad (touch to move, click to left-click) |
| **Vertical/Horizontal Scroll + Right Click** | Left Trackpad (slide to scroll with haptics, click to right-click) |

---

## Optional: Windows Universal Game Cover Sync

Want your Steam Deck's dimmed AOD screen to automatically display the HD Hero artwork of whatever game you launch on Windows (Steam, Xbox/Game Pass, Epic, GOG, standalone folders, emulators) and clear automatically when you exit the game?

On your **Windows PC** (requires Python 3.10+):

```powershell
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller\windows
powershell -ExecutionPolicy Bypass -File .\install-cover-sync.ps1
```

- **Auto-discovers your Steam Deck** on your local network automatically (`steamdeck.local` + fast LAN probe on port `17892`), or pass `-DeckIP 192.168.x.x` to pin a specific IP.
- Runs silently at logon via Windows Task Scheduler (`DeckControllerCoverSync`) with **~0% CPU** and **zero third-party Python packages**.
- To uninstall on Windows: `powershell -ExecutionPolicy Bypass -File .\uninstall-cover-sync.ps1`.

---

## How It Works

```mermaid
flowchart LR
    subgraph SteamDeck["Steam Deck (SteamOS — No Decky Loader)"]
        UI["Steam Gaming Mode UI<br/>Quick Settings & Settings → Bluetooth"]
        SVC["deck-controller.service<br/>(systemd --user · HTTP :17892 · Local CEF Bridge)"]
        DAEMON["Root Daemon (/var/lib/deck-controller)<br/>sdcd Bluetooth HID (045E:02FD + Report 0x05)<br/>4W TDP / 200MHz GPU / nice -15"]
        UI <-->|"Local CEF + REST"| SVC
        SVC -->|"sudo -n python3 -I"| DAEMON
    end
    subgraph WindowsPC["Windows 11 / 10 PC"]
        XINPUT["Native xinputhid.sys / GameInput<br/>Xbox Wireless Controller (IG_00) + HID Mouse (COL02)"]
        SYNC["Optional Cover Sync (.pyw)<br/>Universal Game Detection → HD Hero Art"]
    end
    DAEMON <==>|"Low-Latency Bluetooth HID<br/>Inputs + Graduated Rumble"| XINPUT
    SYNC -.->|"LAN HTTP POST /game & DELETE /game"| SVC
```

---

## Uninstall (Steam Deck)

```bash
./uninstall.sh
```

Or if you installed via one-liner:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/uninstall.sh | bash
```

Everything is cleanly removed and your Steam Deck's stock Bluetooth, USB, CPU, GPU, and backlight settings are restored.

---

## Credits & License

- Built on top of the standalone `sdcd` daemon from [`jmedina21/deck-as-controller`](https://github.com/jmedina21/deck-as-controller) (MIT License), enhanced with native Windows-mode Xbox One S HID (`045E:02FD`), dual-trackpad HID mouse/scroll (`Report ID 0x05`), ultra-low-latency `MAX_IN_FLIGHT = 1`, BlueZ auto-trust, hardware low-latency power-saving, native SteamOS CEF UI integration (zero Decky Loader), and universal dimmed AOD Hero covers.
- Windows-mode Xbox One S Bluetooth HID descriptor informed by [`atar-axis/xpadneo`](https://github.com/atar-axis/xpadneo).
- Released under the **MIT License** — see [LICENSE](LICENSE).
