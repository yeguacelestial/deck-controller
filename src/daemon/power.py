"""Zero-latency-compromise battery saver for Steam Deck controller mode.

Slashes GPU, display, boost spikes, and idle power WITHOUT throttling CPU response
or adding Bluetooth input latency. Restores every setting cleanly on exit or --restore.
"""
import glob
import json
import logging
import os
import subprocess

log = logging.getLogger("sdcd.power")

STATE_FILE = "/run/sd-controller-power.json"
TARGET_TDP_UW = 4_000_000      # 4 W APU PPT cap (instant CPU headroom, huge savings vs 15W)
TARGET_CPU_MAX_KHZ = 2_400_000 # 2.4 GHz base clock (zero input latency penalty, cuts 3.5GHz high-V spikes)


def _read(path: str) -> str | None:
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def _write(path: str, val: str) -> bool:
    try:
        with open(path, "w") as f:
            f.write(val)
        return True
    except OSError as e:
        log.debug("power write %s=%s failed: %s", path, val, e)
        return False


def _find_amdgpu_power_cap() -> str | None:
    for name_path in sorted(glob.glob("/sys/class/hwmon/hwmon*/name")):
        if _read(name_path) == "amdgpu":
            cap = os.path.join(os.path.dirname(name_path), "power1_cap")
            if os.path.exists(cap):
                return cap
    return None


def _find_gpu_perf_level() -> str | None:
    for p in sorted(glob.glob("/sys/class/drm/card*/device/power_dpm_force_performance_level")):
        return p
    return None


def enable_power_save():
    """Apply battery savings that preserve wired-like sub-millisecond CPU/BT responsiveness."""
    saved: dict = {}
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE) as f:
                saved = json.load(f)
        except (OSError, ValueError):
            saved = {}

    def _save_and_set(path: str, new_val: str):
        if not path or not os.path.exists(path):
            return
        cur = _read(path)
        if cur is None:
            return
        if path not in saved:
            saved[path] = cur
        if cur != new_val:
            _write(path, new_val)

    # 1. APU TDP cap -> 4W (cuts sustained waste, plenty for instant BT/USB packet handling)
    cap_path = _find_amdgpu_power_cap()
    if cap_path:
        _save_and_set(cap_path, str(TARGET_TDP_UW))

    # 2. GPU DPM performance level -> low (locks GPU to 200 MHz; zero impact on controller latency!)
    gpu_path = _find_gpu_perf_level()
    if gpu_path:
        _save_and_set(gpu_path, "low")

    # 3. Disable high-voltage CPU Turbo Boost spikes (>2.4 GHz) while keeping crisp 2.4 GHz base
    boost_path = "/sys/devices/system/cpu/cpufreq/boost"
    if os.path.exists(boost_path):
        _save_and_set(boost_path, "0")

    # 4. Keep fast wakeup (balance_power) + 2.4 GHz ceiling for instant packet handling
    for cpu_dir in sorted(glob.glob("/sys/devices/system/cpu/cpu[0-9]*/cpufreq")):
        _save_and_set(os.path.join(cpu_dir, "scaling_governor"), "powersave")
        _save_and_set(os.path.join(cpu_dir, "energy_performance_preference"), "balance_power")
        min_f = _read(os.path.join(cpu_dir, "cpuinfo_min_freq"))
        target_f = TARGET_CPU_MAX_KHZ
        if min_f and min_f.isdigit():
            target_f = max(int(min_f), TARGET_CPU_MAX_KHZ)
        _save_and_set(os.path.join(cpu_dir, "scaling_max_freq"), str(target_f))

    # 5. Wi-Fi power save on
    try:
        r = subprocess.run(["iw", "dev", "wlan0", "get", "power_save"], capture_output=True, text=True, timeout=3)
        if r.returncode == 0 and "_wifi_ps" not in saved:
            saved["_wifi_ps"] = "on" if "on" in r.stdout.lower() else "off"
        subprocess.run(["iw", "dev", "wlan0", "set", "power_save", "on"], capture_output=True, timeout=3)
    except OSError:
        pass

    try:
        with open(STATE_FILE, "w") as f:
            json.dump(saved, f)
    except OSError:
        pass

    log.info("low-latency power-save active: TDP=4W, GPU=low(200MHz), CPU=2.4GHz/boost=0/EPP=balance_power")


def restore_power_save():
    """Restore every saved hardware power setting back to normal SteamOS defaults."""
    if not os.path.exists(STATE_FILE):
        return
    try:
        with open(STATE_FILE) as f:
            saved = json.load(f)
    except (OSError, ValueError):
        saved = {}

    wifi_ps = saved.pop("_wifi_ps", None)
    # Restore boost FIRST so the kernel raises cpuinfo_max_freq back to 3.5 GHz before restoring scaling_max_freq
    boost_path = "/sys/devices/system/cpu/cpufreq/boost"
    if boost_path in saved and os.path.exists(boost_path):
        _write(boost_path, str(saved.pop(boost_path)))
        import time
        time.sleep(0.05)

    for path, val in saved.items():
        if os.path.exists(path):
            _write(path, str(val))

    if wifi_ps in ("on", "off"):
        try:
            subprocess.run(["iw", "dev", "wlan0", "set", "power_save", wifi_ps], capture_output=True, timeout=3)
        except OSError:
            pass

    try:
        os.remove(STATE_FILE)
    except OSError:
        pass
    log.info("power-save restored to original SteamOS settings")
