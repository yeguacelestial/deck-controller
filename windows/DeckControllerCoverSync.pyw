"""Deck Controller Cover Sync — Universal Windows Game Cover Companion.

Automatically detects ANY active game on Windows (Steam, Xbox/Game Pass, Epic,
GOG, Battle.net, Ubisoft, EA, Riot, standalone/portable folders, Unity/Unreal,
and emulators) and pushes its HD Hero artwork once to your Steam Deck's dimmed
Always-On Display (AOD) over LAN.

- Zero third-party dependencies (pure Python 3.10+ standard library)
- Automatic Steam Deck LAN discovery (mDNS + fast parallel subnet probe)
- ~0% CPU usage; clears Deck cover automatically when the game exits
"""
from concurrent.futures import ThreadPoolExecutor
import ctypes
from ctypes import wintypes
import glob
import hashlib
import json
import os
import pathlib
import re
import socket
import time
import urllib.parse
import urllib.request
import winreg

DECK_PORT = 17892
APP_DIR = pathlib.Path(os.environ.get("LOCALAPPDATA", ".")) / "DeckController"
CONFIG_PATH = APP_DIR / "config.json"
CACHE_DIR = APP_DIR / "covers"
LOG_PATH = APP_DIR / "sync.log"
POLL_SECONDS = 2.0

IGNORED_EXES = {
    "explorer.exe", "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe", "opera.exe",
    "code.exe", "devenv.exe", "windowsterminal.exe", "powershell.exe", "pwsh.exe", "cmd.exe",
    "conhost.exe", "steam.exe", "steamwebhelper.exe", "discord.exe", "spotify.exe",
    "slack.exe", "teams.exe", "ms-teams.exe", "whatsapp.exe", "telegram.exe",
    "notepad.exe", "notepad++.exe", "taskmgr.exe", "shellexperiencehost.exe",
    "searchhost.exe", "startmenuexperiencehost.exe", "lockapp.exe", "applicationframehost.exe",
    "systemsettings.exe", "dwm.exe", "python.exe", "pythonw.exe", "obs64.exe",
    "xboxpcapp.exe", "xboxpcappft.exe", "epicgameslauncher.exe",
    "vlc.exe", "mpv.exe", "wmplayer.exe", "photos.exe", "battle.net.exe", "upc.exe",
    "eadesktop.exe", "galaxyclient.exe", "riotclientux.exe", "playnite.desktopapp.exe",
}

EMULATOR_EXES = {
    "dolphin.exe", "pcsx2-qt.exe", "pcsx2.exe", "rpcs3.exe", "ryujinx.exe",
    "yuzu.exe", "suyu.exe", "citron.exe", "cemu.exe", "retroarch.exe",
    "xenia.exe", "xenia_canary.exe", "ppssppwindows64.exe", "duckstation-qt-x64-releaseltcg.exe",
    "melonds.exe", "azahar.exe", "shadps4.exe",
}

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", RECT), ("rcWork", RECT), ("dwFlags", wintypes.DWORD)]


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


def log(msg: str):
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
    except OSError:
        pass


# ---------------- Automatic Steam Deck LAN Discovery ----------------

_cached_deck_host: str = ""
_last_discovery: float = 0.0


def _load_saved_host() -> str:
    try:
        if CONFIG_PATH.exists():
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            return str(data.get("deck_host", "")).strip()
    except Exception:
        pass
    return ""


def _save_host(host: str):
    try:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps({"deck_host": host}, indent=2), encoding="utf-8")
    except OSError:
        pass


def _ping_host(host: str, timeout: float = 0.6) -> str | None:
    try:
        req = urllib.request.Request(f"http://{host}:{DECK_PORT}/ping", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return host
    except Exception:
        return None
    return None


def _get_local_subnet_prefix() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 80))
        ip = s.getsockname()[0]
        s.close()
        parts = ip.split(".")
        if len(parts) == 4:
            return ".".join(parts[:3])
    except Exception:
        pass
    return ""


def discover_deck_host() -> str:
    global _cached_deck_host, _last_discovery
    for cand in (_cached_deck_host, _load_saved_host(), "steamdeck.local"):
        if cand and _ping_host(cand, timeout=1.0):
            _cached_deck_host = cand
            return cand

    now = time.monotonic()
    if now - _last_discovery < 30.0:
        return ""
    _last_discovery = now

    prefix = _get_local_subnet_prefix()
    if not prefix:
        return ""

    candidates = [f"{prefix}.{i}" for i in range(1, 255)]
    with ThreadPoolExecutor(max_workers=48) as pool:
        for res in pool.map(lambda ip: _ping_host(ip, timeout=0.35), candidates):
            if res:
                _cached_deck_host = res
                _save_host(res)
                log(f"Auto-discovered Steam Deck at {res}:{DECK_PORT}")
                return res
    return ""


def deck_request(method: str, path: str, body: bytes | None = None, headers: dict | None = None) -> bool:
    global _cached_deck_host
    hosts = []
    for h in (_cached_deck_host, _load_saved_host(), "steamdeck.local"):
        if h and h not in hosts:
            hosts.append(h)

    for host in hosts:
        url = f"http://{host}:{DECK_PORT}{path}"
        req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                if resp.status == 200:
                    _cached_deck_host = host
                    return True
        except Exception:
            continue

    found = discover_deck_host()
    if found and found not in hosts:
        url = f"http://{found}:{DECK_PORT}{path}"
        req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
    return False


# ---------------- Universal Game Detection ----------------

def get_process_path(pid: int) -> str:
    hproc = kernel32.OpenProcess(0x1000, False, pid)
    if not hproc:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(hproc, 0, buf, ctypes.byref(size)):
            return buf.value
    finally:
        kernel32.CloseHandle(hproc)
    return ""


def clean_game_title(raw: str, is_emulator: bool = False) -> str:
    s = raw.strip()
    if is_emulator:
        parts = [p.strip() for p in re.split(r"\s+\|\s+|\s+-\s+", s) if p.strip()]
        emu_words = (
            "dolphin", "pcsx2", "rpcs3", "ryujinx", "yuzu", "suyu", "citron", "cemu",
            "retroarch", "xenia", "ppsspp", "duckstation", "melonds", "vulkan", "opengl", "dx12", "fps",
        )
        filtered = [p for p in parts if not any(w in p.lower() for w in emu_words)]
        if filtered:
            s = max(filtered, key=len)
    s = re.sub(r"\s*[\(\[].*?[\)\]]\s*", " ", s).strip()
    s = re.sub(r"\s+[-–:|]\s+(DirectX|DX11|DX12|Vulkan|OpenGL|Shipping|64-?bit).*$", "", s, flags=re.I).strip()
    s = re.sub(r"\s+v?\d+\.\d+[\.\d]*.*$", "", s, flags=re.I).strip()
    return s.strip(" -–:|")


def title_from_exe_path(exe_path: str) -> str:
    parts = pathlib.Path(exe_path).parts
    for idx, part in enumerate(parts):
        if part.lower() in ("xboxgames", "common", "epic games", "games", "juegos") and idx + 1 < len(parts):
            cand = clean_game_title(parts[idx + 1])
            if cand and len(cand) >= 2:
                return cand
    stem = pathlib.Path(exe_path).stem
    stem = re.sub(r"[-_ ]?(Win64|Win32|x64|Shipping)+$", "", stem, flags=re.I)
    return clean_game_title(stem.replace("_", " ").replace("-", " "))


def looks_like_game_exe(exe_path: str) -> bool:
    if not exe_path:
        return False
    exe_name = os.path.basename(exe_path).lower()
    if exe_name in IGNORED_EXES:
        return False
    low = exe_path.lower()
    if any(skip in low for skip in (
        "\\windows\\", "\\appdata\\", "\\program files\\microsoft", "\\programdata\\",
        "crashreport", "unins", "redist", "setup", "updater", "launcher",
    )):
        if "xboxgames" not in low and "windowsapps" not in low:
            return False
    if exe_name in EMULATOR_EXES or "-shipping.exe" in exe_name:
        return True
    if any(tok in low for tok in (
        "xboxgames", "steamapps\\common", "epic games", "gog galaxy\\games",
        "ubisoft", "ea games", "riot games", "battle.net", "blizzard",
        "rockstar games", "hoyoverse", "mihoyo", "genshin", "\\games\\", "\\juegos\\",
        "\\binaries\\win64\\",
    )):
        return True
    try:
        if (pathlib.Path(exe_path).parent / "UnityPlayer.dll").exists():
            return True
    except OSError:
        pass
    return False


def scan_running_game_process() -> tuple[str, str, str]:
    snap = kernel32.CreateToolhelp32Snapshot(0x00000002, 0)
    if snap == wintypes.HANDLE(-1).value or not snap:
        return "", "", ""
    try:
        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        if not kernel32.Process32FirstW(snap, ctypes.byref(pe)):
            return "", "", ""
        while True:
            exe_name = pe.szExeFile.lower()
            if exe_name not in IGNORED_EXES and pe.th32ProcessID > 4:
                exe_path = get_process_path(pe.th32ProcessID)
                if exe_path and looks_like_game_exe(exe_path) and exe_name not in EMULATOR_EXES:
                    title = title_from_exe_path(exe_path)
                    if title and len(title) >= 2:
                        return f"game:{exe_name}:{title.lower()}", title, exe_path
            if not kernel32.Process32NextW(snap, ctypes.byref(pe)):
                break
    finally:
        kernel32.CloseHandle(snap)
    return "", "", ""


def is_window_fullscreen(hwnd) -> bool:
    rect = RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    hmon = user32.MonitorFromWindow(hwnd, 2)
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(MONITORINFO)
    if hmon and user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
        mr = mi.rcMonitor
        mw, mh = mr.right - mr.left, mr.bottom - mr.top
    else:
        mw, mh = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    ww, wh = rect.right - rect.left, rect.bottom - rect.top
    return (ww >= mw - 24) and (wh >= mh - 24)


def get_foreground_game() -> tuple[str, str, str]:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return "", "", ""
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return "", "", ""
    exe_path = get_process_path(pid.value)
    if not exe_path:
        return "", "", ""
    exe_name = os.path.basename(exe_path).lower()
    if exe_name in IGNORED_EXES:
        return "", "", ""

    tlen = user32.GetWindowTextLengthW(hwnd)
    tbuf = ctypes.create_unicode_buffer(tlen + 1)
    user32.GetWindowTextW(hwnd, tbuf, tlen + 1)
    win_title = tbuf.value.strip()

    is_emu = exe_name in EMULATOR_EXES
    if not (looks_like_game_exe(exe_path) or is_window_fullscreen(hwnd)):
        return "", "", ""

    title = clean_game_title(win_title, is_emulator=is_emu)
    if is_emu and (not title or len(title) < 3):
        return "", "", ""

    folder_title = title_from_exe_path(exe_path)
    if not is_emu and folder_title and (
        not title or len(title) < 2 or title.lower().endswith(".exe")
        or (title.lower() in folder_title.lower() and len(folder_title) > len(title) + 3)
    ):
        title = folder_title

    if not title or len(title) < 2:
        return "", "", ""
    return f"game:{exe_name}:{title.lower()}", title, exe_path


# ---------------- 4-Tier HD Hero Cover Resolver ----------------

def _norm_words(s: str) -> set[str]:
    cleaned = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    stop = {"the", "of", "and", "edition", "game", "pc", "for", "windows"}
    words = [w for w in cleaned.split() if w and w not in stop]
    return set(words) if words else set(cleaned.split())


def title_match_score(query: str, candidate: str) -> float:
    low_c, low_q = candidate.lower(), query.lower()
    for bad in ("soundtrack", "mixtape", "ost", "artbook", "demo", "pack"):
        if bad in low_c and bad not in low_q:
            return 0.0
    q, c = _norm_words(query), _norm_words(candidate)
    if not q or not c:
        return 0.0
    if re.sub(r"[^a-z0-9]+", "", low_q) == re.sub(r"[^a-z0-9]+", "", low_c):
        return 2.0
    inter = len(q & c)
    if inter == 0:
        return 0.0
    recall, precision = inter / len(q), inter / len(c)
    if recall < 0.70 or precision < 0.55:
        return 0.0
    return 2.0 * recall * precision / (recall + precision)


def download_url(url: str, timeout: float = 8.0) -> bytes | None:
    if url.startswith("//"):
        url = "https:" + url
    req = urllib.request.Request(url, headers={"User-Agent": "DeckControllerCoverSync/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        return None
    return None


def get_steam_running() -> tuple[int, str]:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            appid, _ = winreg.QueryValueEx(k, "RunningAppID")
            spath, _ = winreg.QueryValueEx(k, "SteamPath")
            return int(appid or 0), str(spath or "")
    except OSError:
        return 0, ""


def get_steam_app_name(steam_path: str, appid: int) -> str:
    if not steam_path:
        return ""
    roots = [pathlib.Path(steam_path)]
    vdf = pathlib.Path(steam_path) / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        try:
            txt = vdf.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
                roots.append(pathlib.Path(m.group(1).replace("\\\\", "\\")))
        except OSError:
            pass
    for root in roots:
        acf = root / "steamapps" / f"appmanifest_{appid}.acf"
        if acf.exists():
            try:
                m = re.search(r'"name"\s+"([^"]+)"', acf.read_text(encoding="utf-8", errors="ignore"))
                if m:
                    return m.group(1).strip()
            except OSError:
                pass
    return ""


def find_local_steam_hero(steam_path: str, appid: int) -> bytes | None:
    if not steam_path:
        return None
    cache = pathlib.Path(steam_path) / "appcache" / "librarycache"
    candidates = [
        cache / f"{appid}_library_hero.jpg",
        cache / f"{appid}_library_hero.png",
        cache / str(appid) / "library_hero.jpg",
        cache / str(appid) / "library_hero.png",
    ]
    for pat in (str(cache / str(appid) / "*library_hero*.jpg"), str(cache / f"{appid}_header.jpg")):
        candidates.extend(pathlib.Path(p) for p in glob.glob(pat))
    for p in candidates:
        if p.exists() and p.stat().st_size > 4096:
            try:
                return p.read_bytes()
            except OSError:
                pass
    return None


def fetch_steam_hero_bytes(steam_path: str, appid: int) -> bytes | None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / f"steam_{appid}.jpg"
    if cached.exists() and cached.stat().st_size > 4096:
        return cached.read_bytes()

    data = find_local_steam_hero(steam_path, appid)
    if not data:
        for url in (
            f"https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{appid}/library_hero.jpg",
            f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/library_hero.jpg",
            f"https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/{appid}/library_hero_2x.jpg",
        ):
            data = download_url(url)
            if data and len(data) > 4096:
                break
    if not data:
        raw_meta = download_url(f"https://store.steampowered.com/api/appdetails?appids={appid}", timeout=6.0)
        if raw_meta:
            try:
                info = json.loads(raw_meta.decode("utf-8", errors="ignore")).get(str(appid), {}).get("data") or {}
                for field in ("background_raw", "background", "header_image"):
                    u = info.get(field)
                    if u:
                        data = download_url(u, timeout=8.0)
                        if data and len(data) > 4096:
                            break
            except Exception:
                pass
    if not data:
        data = download_url(f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg")
    if data:
        try:
            cached.write_bytes(data)
        except OSError:
            pass
    return data


def search_steam_hero(title: str, steam_path: str) -> tuple[bytes | None, str]:
    q = re.sub(r"\s+", " ", re.sub(r"[^a-zA-Z0-9\s]+", " ", title)).strip()
    raw = download_url("https://store.steampowered.com/api/storesearch/?l=english&cc=US&term=" + urllib.parse.quote(q), timeout=6.0)
    if not raw:
        return None, ""
    try:
        items = (json.loads(raw.decode("utf-8", errors="ignore")).get("items") or [])[:6]
    except Exception:
        return None, ""
    best, best_score = None, 0.0
    for it in items:
        name = str(it.get("name") or "")
        sc = title_match_score(title, name)
        if sc > best_score:
            best_score, best = sc, (int(it["id"]), name)
    if best and best_score >= 0.70:
        data = fetch_steam_hero_bytes(steam_path, best[0])
        if data:
            return data, best[1]
    return None, ""


def search_xbox_catalog_hero(title: str) -> tuple[bytes | None, str]:
    q = re.sub(r"\s+", " ", re.sub(r"[^a-zA-Z0-9\s]+", " ", title)).strip()
    url = (
        "https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/Games/products?query="
        + urllib.parse.quote(q) + "&market=US&languages=en-us&top=10"
    )
    raw = download_url(url, timeout=7.0)
    if not raw:
        return None, ""
    try:
        products = json.loads(raw.decode("utf-8", errors="ignore")).get("Products") or []
    except Exception:
        return None, ""
    best_uri, best_name, best_score = None, "", 0.0
    priority = ("SuperHeroArt", "TitledHeroArt", "BrandedKeyArt", "FeaturePromotionalSquareArt", "Poster")
    for prod in products:
        lps = prod.get("LocalizedProperties") or []
        if not lps:
            continue
        lp = lps[0]
        pname = str(lp.get("ProductTitle") or "")
        sc = title_match_score(title, pname)
        if sc < 0.68 or sc <= best_score:
            continue
        imgs = lp.get("Images") or []
        chosen = None
        for want in priority:
            for im in imgs:
                if im.get("ImagePurpose") == want and im.get("Uri"):
                    chosen = im["Uri"]
                    break
            if chosen:
                break
        if chosen:
            best_score, best_uri, best_name = sc, chosen, pname
    if best_uri:
        data = download_url(best_uri, timeout=8.0)
        if data and len(data) > 4096:
            return data, best_name
    return None, ""


def search_wikipedia_cover(title: str) -> tuple[bytes | None, str]:
    url = (
        "https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch="
        + urllib.parse.quote(title + " video game")
        + "&gsrlimit=3&prop=pageimages&piprop=original&pilicense=any&format=json"
    )
    raw = download_url(url, timeout=7.0)
    if not raw:
        return None, ""
    try:
        pages = list((json.loads(raw.decode("utf-8", errors="ignore")).get("query") or {}).get("pages", {}).values())
    except Exception:
        return None, ""
    best_src, best_name, best_score = None, "", 0.0
    for pg in pages:
        src = (pg.get("original") or {}).get("source")
        pt = re.sub(r"\s*\(.*?\)\s*$", "", str(pg.get("title") or "")).strip()
        if not src:
            continue
        sc = title_match_score(title, pt)
        if sc >= 0.60 and sc > best_score:
            best_score, best_src, best_name = sc, src, pt
    if best_src:
        data = download_url(best_src, timeout=8.0)
        if data and len(data) > 4096:
            return data, best_name
    return None, ""


def find_local_game_art(exe_path: str) -> bytes | None:
    if not exe_path:
        return None
    p = pathlib.Path(exe_path).parent
    for root in (p, p.parent, p.parent.parent):
        if not root.exists() or len(root.parts) <= 2:
            continue
        for pat in ("*Splash*.png", "*Hero*.jpg", "*Hero*.png", "*Wide*.png", "*Banner*.jpg"):
            for img in root.glob(pat):
                if img.stat().st_size > 15000:
                    try:
                        return img.read_bytes()
                    except OSError:
                        pass
    return None


def resolve_universal_cover(title: str, steam_path: str, exe_path: str) -> tuple[bytes | None, str]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    slug = hashlib.sha1(title.lower().encode("utf-8")).hexdigest()[:12]
    cached = CACHE_DIR / f"game_{slug}.img"
    meta = CACHE_DIR / f"game_{slug}.txt"
    if cached.exists() and cached.stat().st_size > 4096:
        name = meta.read_text(encoding="utf-8", errors="ignore").strip() if meta.exists() else title
        return cached.read_bytes(), name or title

    for fetcher in (
        lambda: search_steam_hero(title, steam_path),
        lambda: search_xbox_catalog_hero(title),
        lambda: search_wikipedia_cover(title),
        lambda: (find_local_game_art(exe_path), title),
    ):
        data, matched = fetcher()
        if data and len(data) > 4096:
            try:
                cached.write_bytes(data)
                meta.write_text(matched or title, encoding="utf-8")
            except OSError:
                pass
            return data, matched or title
    return None, title


def main():
    mutex = kernel32.CreateMutexW(None, False, "Global\\DeckControllerCoverSyncMutex")
    if kernel32.GetLastError() == 183:
        return

    log("DeckControllerCoverSync started.")
    last_key = ""
    last_title = ""
    last_bytes: bytes | None = None
    sent_to_deck = False
    need_clear = False
    last_ping = 0.0
    failed_keys: set[str] = set()

    try:
        while True:
            appid, steam_path = get_steam_running()
            cur_key, cur_title, cur_bytes = "", "", None

            if appid > 0:
                cur_key = f"steam:{appid}"
                if cur_key != last_key:
                    cur_title = get_steam_app_name(steam_path, appid)
                    cur_bytes = fetch_steam_hero_bytes(steam_path, appid)
                    log(f"Steam game {appid} ({cur_title}), cover={len(cur_bytes) if cur_bytes else 0}B")
                else:
                    cur_title, cur_bytes = last_title, last_bytes
            else:
                fg_key, fg_title, exe_path = get_foreground_game()
                if not fg_key:
                    fg_key, fg_title, exe_path = scan_running_game_process()
                if fg_key:
                    cur_key = fg_key
                    if cur_key != last_key and cur_key not in failed_keys:
                        cur_bytes, cur_title = resolve_universal_cover(fg_title, steam_path, exe_path)
                        if not cur_bytes:
                            failed_keys.add(cur_key)
                        log(f"Game '{cur_title}' (from '{fg_title}'), cover={len(cur_bytes) if cur_bytes else 0}B")
                    elif cur_key == last_key:
                        cur_title, cur_bytes = last_title, last_bytes

            if cur_key != last_key:
                had_game = bool(last_key)
                last_key, last_title, last_bytes = cur_key, cur_title, cur_bytes
                sent_to_deck = False
                if not cur_key and had_game:
                    need_clear = True
                elif cur_key:
                    need_clear = False

            if need_clear:
                if deck_request("DELETE", "/game") or deck_request("POST", "/clear", body=b""):
                    need_clear = False
                    log("Game closed -> Deck cover cleared.")
            elif last_key and last_bytes and not sent_to_deck:
                safe_hdr = "".join(c for c in last_title if 32 <= ord(c) < 127)
                if deck_request(
                    "POST",
                    "/game",
                    body=last_bytes,
                    headers={"Content-Type": "application/octet-stream", "X-Game-Title": safe_hdr},
                ):
                    sent_to_deck = True
                    last_ping = time.monotonic()
                    log(f"Pushed cover for '{last_title}' to Steam Deck.")
            elif last_key and last_bytes and sent_to_deck:
                now = time.monotonic()
                if now - last_ping > 10.0:
                    last_ping = now
                    if not deck_request("GET", "/ping"):
                        sent_to_deck = False

            time.sleep(POLL_SECONDS)
    finally:
        if mutex:
            kernel32.CloseHandle(mutex)


if __name__ == "__main__":
    main()
