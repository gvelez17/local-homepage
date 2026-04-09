#!/bin/bash
# Install local-homepage as a macOS launch agent.
# Usage: ./install.sh [PORT] [DIR]
#   PORT  — port to serve on (default: 8033)
#   DIR   — directory containing homepage files (default: directory of this script)

set -e

PORT="${1:-8033}"
DIR="${2:-$(cd "$(dirname "$0")" && pwd)}"
PYTHON="$(which python3)"
LABEL="com.local-homepage"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"

echo "Installing local-homepage..."
echo "  Port:   $PORT"
echo "  Dir:    $DIR"
echo "  Python: $PYTHON"

# Unload existing if present
launchctl unload "$PLIST" 2>/dev/null || true

mkdir -p "$HOME/Library/LaunchAgents"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${LABEL}</string>
    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON}</string>
        <string>${DIR}/server.py</string>
        <string>--port</string>
        <string>${PORT}</string>
        <string>--dir</string>
        <string>${DIR}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>${DIR}/server.log</string>
    <key>StandardErrorPath</key>
    <string>${DIR}/server.log</string>
</dict>
</plist>
EOF

launchctl load "$PLIST"

echo ""
echo "Started! Open http://localhost:${PORT}/homepage.html"
echo ""
echo "To stop:      launchctl unload $PLIST"
echo "To restart:   launchctl unload $PLIST && launchctl load $PLIST"
echo "Logs:         $DIR/server.log"
