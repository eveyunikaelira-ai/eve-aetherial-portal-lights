"""Synchronize WLED LEDs with a mood value stored in JSON.

This script reads a JSON file containing a ``mood`` property and maps that mood to a color.
It then sends the color to a WLED instance over the UDP real-time protocol.
"""

import argparse
import json
import socket
import time
from pathlib import Path
from typing import Dict, Tuple

# Mapping of mood names to RGB tuples (0-255)
MOOD_COLORS: Dict[str, Tuple[int, int, int]] = {
    "happy": (255, 195, 0),
    "calm": (64, 156, 255),
    "focused": (128, 0, 255),
    "energetic": (255, 64, 64),
    "sleepy": (32, 0, 64),
    "neutral": (255, 255, 255),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync WLED LEDs to a JSON mood value.")
    parser.add_argument("json_file", type=Path, help="Path to JSON file containing a 'mood' key.")
    parser.add_argument("--host", required=True, help="Hostname or IP address of the WLED controller.")
    parser.add_argument("--port", type=int, default=21324, help="UDP real-time port for WLED (default: 21324).")
    parser.add_argument("--leds", type=int, default=30, help="Number of LEDs to update (default: 30).")
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds (default: 2.0).")
    return parser.parse_args()


def load_mood(path: Path) -> str:
    """Load the current mood string from a JSON file."""
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    mood = payload.get("mood")
    if not isinstance(mood, str):
        raise ValueError("JSON file must contain a string 'mood' property.")
    return mood.lower()


def mood_to_color(mood: str) -> Tuple[int, int, int]:
    """Map a mood string to an RGB tuple."""
    return MOOD_COLORS.get(mood, MOOD_COLORS["neutral"])


def build_payload(color: Tuple[int, int, int], led_count: int) -> bytes:
    """Construct the UDP payload for the WLED real-time protocol."""
    r, g, b = color
    return bytes([r, g, b] * max(1, led_count))


def send_color(sock: socket.socket, address: Tuple[str, int], payload: bytes) -> None:
    """Send the RGB payload to WLED via UDP."""
    sock.sendto(payload, address)


def main() -> None:
    args = parse_args()
    json_file: Path = args.json_file
    if not json_file.exists():
        raise FileNotFoundError(f"JSON file not found: {json_file}")

    address = (args.host, args.port)
    print(f"Connecting to WLED at {address} and watching {json_file}")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        last_mood: str | None = None
        try:
            while True:
                try:
                    mood = load_mood(json_file)
                except (OSError, json.JSONDecodeError, ValueError) as exc:
                    print(f"Error reading mood file: {exc}")
                    time.sleep(args.interval)
                    continue

                if mood != last_mood:
                    color = mood_to_color(mood)
                    payload = build_payload(color, args.leds)
                    send_color(sock, address, payload)
                    print(f"Mood '{mood}' -> color {color}; sent {len(payload)} bytes")
                    last_mood = mood

                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("Stopping mood sync.")


if __name__ == "__main__":
    main()
