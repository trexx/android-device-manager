#!/usr/bin/env bash
# Regenerate the screenshots in docs/images/ against a fake device.
# See docs/how-to/update-screenshots.md.
#
# Needs: python3, ffmpeg, cargo, node, and Playwright with Chromium
# resolvable by `require('playwright')` (e.g. via NODE_PATH).
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
work=$(mktemp -d)
pids=()
cleanup() {
  if [ ${#pids[@]} -gt 0 ]; then kill "${pids[@]}" 2>/dev/null || true; fi
  rm -rf "$work"
}
trap cleanup EXIT

for tool in python3 ffmpeg cargo node; do
  command -v "$tool" >/dev/null || { echo "run.sh: $tool not found" >&2; exit 1; }
done
node -e "require('playwright')" 2>/dev/null || {
  echo "run.sh: Playwright not found. Install it outside the project, e.g." >&2
  echo "  npm install -g playwright && npx playwright install chromium" >&2
  echo "  export NODE_PATH=\$(npm root -g)" >&2
  exit 1
}
for port in 5555 8080 5173; do
  if (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null; then
    echo "run.sh: port $port is already in use" >&2; exit 1
  fi
done

wait_port() {
  for _ in $(seq 1 150); do
    (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null && return 0
    sleep 0.2
  done
  echo "run.sh: nothing listening on port $1" >&2
  tail -n 20 "$work"/*.log >&2
  exit 1
}

echo "Rendering the phone screen"
node "$here/capture.cjs" phone "$work/phone.png"
ffmpeg -y -loglevel error -loop 1 -i "$work/phone.png" -t 1 -r 10 \
  -vf format=yuv420p -c:v libx264 -profile:v baseline -level 3.1 -g 1 \
  -x264-params threads=1:sliced-threads=0 -bsf:v h264_mp4toannexb "$work/phone.h264"

echo "Starting the fake device on 127.0.0.1:5555"
python3 "$here/fakeadbd.py" 5555 "$work/phone.h264" >"$work/fakeadbd.log" 2>&1 &
pids+=($!)

echo "Building and starting the proxy on 127.0.0.1:8080"
(cd "$root/proxy" && cargo build --release --quiet)
AUTH_TOKEN=secret ALLOWED_SUBNETS=127.0.0.0/8 LISTEN_ADDR=127.0.0.1:8080 \
  START_ADB_SERVER=0 BOOKMARKS_PATH="$work/bookmarks.json" \
  "$root/proxy/target/release/adb-ws-proxy" >"$work/proxy.log" 2>&1 &
pids+=($!)

echo "Starting the web dev server on localhost:5173"
[ -d "$root/web/node_modules" ] || (cd "$root/web" && npm ci)
(cd "$root/web" && exec node node_modules/vite/bin/vite.js --port 5173 --strictPort) >"$work/vite.log" 2>&1 &
pids+=($!)

wait_port 5555; wait_port 8080; wait_port 5173

echo "Capturing"
node "$here/capture.cjs"
echo "Done: screenshots written to docs/images/"
