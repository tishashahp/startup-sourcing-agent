#!/bin/bash
# Makes the agent run by itself every Monday at 8:12. If the Mac is asleep then, it runs when it wakes.
set -e
cd "$(dirname "$0")"; HERE="$(pwd)"; PY="$(command -v python3)"
if ! security find-generic-password -s apify-token >/dev/null 2>&1; then
  read -r -p "Do you have your Apify key ready? Type y or n: " A
  if [ "$A" = "y" ]; then echo "Paste the key when asked. You won't see it on screen, and it is kept in your Mac's Keychain."; security add-generic-password -a "$USER" -s apify-token -w; fi
fi
echo "Running the agent once now. This can take a few minutes."
"$PY" run.py
P="$HOME/Library/LaunchAgents/local.startup-sourcing.plist"; mkdir -p "$(dirname "$P")"
cat > "$P" <<X
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>Label</key><string>local.startup-sourcing</string>
<key>ProgramArguments</key><array><string>$PY</string><string>$HERE/run.py</string></array>
<key>StartCalendarInterval</key><dict><key>Weekday</key><integer>1</integer><key>Hour</key><integer>8</integer><key>Minute</key><integer>12</integer></dict>
<key>StandardOutPath</key><string>$HERE/last-run.log</string><key>StandardErrorPath</key><string>$HERE/last-run.log</string></dict></plist>
X
launchctl unload "$P" 2>/dev/null || true; launchctl load "$P"
echo "Done. It will now run every Monday at 8:12."
open "$(ls -t reports/report-*.html | head -1)"
