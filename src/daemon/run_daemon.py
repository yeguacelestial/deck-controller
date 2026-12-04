#!/usr/bin/env python3
"""Root-owned entry point for standalone Steam Deck Bluetooth Controller daemon."""
import argparse
import logging
import os
import sys

APP_ROOT = "/var/lib/deck-controller"
ALLOWED_SETTINGS_DIR = "/home/deck/.config/deck-controller"
ALLOWED_PROFILES = {"xbox_elite", "dualsense_edge", "dualsense", "switch_pro", "steam"}

if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)


def main() -> int:
    parser = argparse.ArgumentParser(prog="deck-controller-daemon")
    parser.add_argument("--profile", default="xbox_elite", choices=sorted(ALLOWED_PROFILES))
    parser.add_argument("--restore", action="store_true")
    parser.add_argument("--screen-off", action="store_true", default=True)
    parser.add_argument("--no-screen-off", dest="screen_off", action="store_false")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    level = logging.DEBUG if (args.debug or os.path.exists("/run/sdcd-debug")) else logging.INFO
    logging.basicConfig(stream=sys.stderr, level=level, format="%(asctime)s %(name)s: %(message)s")

    import power

    if args.restore:
        from sdcd import bluez, deck, usb
        deck.rebind_all()
        usb.remove_gadget()
        bluez.restore_stock()
        power.restore_power_save()
        return 0

    os.makedirs(ALLOWED_SETTINGS_DIR, exist_ok=True)
    options = {
        "profile": args.profile,
        "connection": "bluetooth",
        "screen_off": args.screen_off,
        "pad_haptics": True,
        "qam_to_host": False,
        "keep_awake": True,
        "switch_deck_layout": False,
    }
    from sdcd.daemon import Daemon
    # Highest normal-scheduler priority so BT/USB input packets never wait behind background tasks
    try:
        os.nice(-15)
    except OSError:
        pass
    power.enable_power_save()
    try:
        Daemon(ALLOWED_SETTINGS_DIR, options).run()
    finally:
        power.restore_power_save()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
