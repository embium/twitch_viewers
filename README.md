# Twitch Viewers

A small Python script that keeps multiple concurrent viewers connected to a Twitch channel using [Streamlink](https://streamlink.github.io/).

> Use this only in accordance with Twitch's Terms of Service and applicable laws. Do not use it to manipulate view counts or evade platform protections.

## Requirements

- Python 3.10 or newer
- Streamlink 8.x or another compatible Streamlink release
- A network connection

## Installation

Create and activate a virtual environment, then install Streamlink:

```bash
python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependency:

```bash
python -m pip install streamlink
```

## Usage

Run the script with a Twitch channel name:

```bash
python main.py channel_name
```

For example:

```bash
python main.py example_channel
```

The default configuration uses five workers and the best available stream quality.

### Options

```text
python main.py CHANNEL [--quality QUALITY] [--workers WORKERS] [--proxy PROXY]
```

- `CHANNEL` — Twitch channel name, without the `https://twitch.tv/` prefix.
- `--quality` — Stream quality, such as `best` or `worst`. Defaults to `worst`.
- `--workers` — Number of concurrent workers. Defaults to `1`.
- `--proxy` — Optional HTTP proxy URL.

Example with options:

```bash
python main.py example_channel --quality best --workers 3 --proxy http://127.0.0.1:8080
```

The terminal periodically displays the number of currently connected workers. Press `Ctrl+C` to stop the script.

## Development checks

To check that the script compiles:

```bash
python -m py_compile main.py
```

## Notes

- Each worker connects to the same channel.
- Workers reconnect after a stream ends, with a short delay between attempts.
- Transient proxy and network failures, including HTTP 502/503/504 errors, are retried with exponential backoff up to 60 seconds.
- If the requested quality is unavailable or the channel is offline, the script exits with an error.
- A proxy must support the number of concurrent connections requested by `--workers`; a 504 from the proxy cannot be fixed by Streamlink.
