# eve-aetherial-portal-lights

A small utility that mirrors Eve's mood onto a WLED light strip. The `wled_mood_sync.py` script watches a JSON file for a `mood` value, maps that mood to a color, and streams the color to a WLED controller using the UDP real-time protocol.

## Requirements
- Python 3.10+
- Network access to a WLED controller (UDP real-time port, default `21324`)

## Mood mapping
The script ships with a default map of moods to RGB colors. Unknown moods fall back to `neutral` (white):

| Mood      | RGB (0-255) |
|-----------|-------------|
| `happy`   | (255, 195, 0) |
| `calm`    | (64, 156, 255) |
| `focused` | (128, 0, 255) |
| `energetic` | (255, 64, 64) |
| `sleepy`  | (32, 0, 64) |
| `neutral` | (255, 255, 255) |

## Usage
1. Create a JSON file that contains a string `mood` property, e.g.:
   ```json
   {"mood": "happy"}
   ```

2. Run the script and point it at your WLED device:
   ```bash
   python wled_mood_sync.py mood.json --host 192.168.1.42 --port 21324 --leds 60 --interval 2.0
   ```

3. Update the `mood` value in the JSON file. When the value changes, the new color is sent to WLED.

### Arguments
- `json_file` (positional): Path to the JSON file containing the `mood` key.
- `--host` (required): Hostname or IP of the WLED controller.
- `--port` (optional): UDP real-time port (default: `21324`).
- `--leds` (optional): Number of LEDs to update (default: `30`).
- `--interval` (optional): Polling interval in seconds (default: `2.0`).

### Behavior
- Invalid files or parse errors are logged and retried on the next interval.
- Keyboard interrupt (Ctrl+C) stops the sync loop gracefully.

## Development
Run a quick syntax check:
```bash
python -m py_compile wled_mood_sync.py
```

Feel free to adjust the mood-to-color mapping in `MOOD_COLORS` inside `wled_mood_sync.py` to fit your lighting setup.
