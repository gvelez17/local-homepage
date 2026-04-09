# local-homepage

A local browser homepage with drag-and-drop bookmark tiles, backed by a JSON file on disk.

![Dark themed grid of favicon tiles organized in groups](https://img.shields.io/badge/style-dark_grid-1a1a2e)

## Features

- **Favicon tile grid** — grouped bookmarks with icons fetched automatically
- **Drag and drop** — move tiles between groups, reorder within groups, changes save to disk instantly
- **Double-click to rename** — edit any tile label inline
- **Delete on hover** — X button appears on hover to remove tiles
- **Bookmarklet** — "Add to Home" bookmarklet works from any page, opens a popup with group dropdown
- **JSON data file** — human-readable, easy to edit by hand or with scripts
- **Zero dependencies** — Python 3 standard library only, no npm, no build step

## Files

```
homepage.html   — the homepage UI
add.html        — popup for the bookmarklet
server.py       — Python server (serves files + save/add/groups API)
homepage.json   — your bookmarks data
install.sh      — macOS launch agent installer
```

## Install (macOS)

```bash
git clone <this-repo> ~/homepage
cd ~/homepage
./install.sh
```

This starts a background server on port 8033 that persists across reboots.

Open **http://localhost:8033/homepage.html** and set it as your browser homepage.

### Custom port

```bash
./install.sh 9090
```

### Custom directory

Keep the server code in one place but serve bookmarks from another:

```bash
./install.sh 8033 ~/my-bookmarks
```

(The directory must contain `homepage.json`.)

## Manual start (no install)

```bash
python3 server.py
# or
python3 server.py --port 9090 --dir ~/my-bookmarks
```

## Usage

### Organize

- **Drag** tiles between groups to move them
- **Double-click** a tile label to rename it
- **Hover** and click the red X to delete a tile

### Add bookmarks

1. Drag the **"+ Add to Home"** link from the bottom of the homepage into your browser's bookmarks bar
2. Navigate to any page you want to save
3. Click the bookmarklet — a popup lets you pick a group and edit the title
4. The bookmark is added to `homepage.json` on disk

### Edit data directly

`homepage.json` is a simple object — keys are group names, values are arrays of `{title, url}`:

```json
{
  "Work": [
    {"title": "GitHub", "url": "https://github.com"},
    {"title": "Linear", "url": "https://linear.app"}
  ],
  "Personal": [
    {"title": "News", "url": "https://news.ycombinator.com"}
  ]
}
```

Group order in the JSON determines display order. Add/remove/reorder groups by editing the file.

### Import browser bookmarks

Export your bookmarks as HTML from your browser, then use a script to convert:

```python
# Example: parse bookmarks HTML into homepage.json format
# (adapt the parsing to your needs)
from html.parser import HTMLParser
import json
# ... parse and write homepage.json
```

## Manage the server

```bash
# Stop
launchctl unload ~/Library/LaunchAgents/com.local-homepage.plist

# Start
launchctl load ~/Library/LaunchAgents/com.local-homepage.plist

# Restart (after editing server.py)
launchctl unload ~/Library/LaunchAgents/com.local-homepage.plist && \
launchctl load ~/Library/LaunchAgents/com.local-homepage.plist

# Logs
tail -f ~/homepage/server.log
```

## Linux

No `launchctl` on Linux. Use a systemd user service instead:

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/local-homepage.service <<EOF
[Unit]
Description=Local Homepage Server

[Service]
ExecStart=$(which python3) $(pwd)/server.py --port 8033
Restart=always

[Install]
WantedBy=default.target
EOF

systemctl --user enable --now local-homepage
```

## How it works

`server.py` is a Python `http.server` with three extra endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/groups` | GET | Returns group names as JSON array |
| `/save` | POST | Overwrites `homepage.json` with request body |
| `/add` | POST | Appends a bookmark to a group in `homepage.json` |

Everything else is served as static files. The homepage fetches `/homepage.json` on load, renders tiles, and POSTs back to `/save` on every drag/rename/delete.

## License

MIT
