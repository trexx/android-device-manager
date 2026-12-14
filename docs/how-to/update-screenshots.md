# How to update the documentation screenshots

This guide shows you how to regenerate the images in `docs/images/` after a UI
change. A script drives the real web UI against a simulated phone, so the
screenshots come out the same every time and show no real device's data.

## Before you begin

You need a checkout of the repository and these tools on your `PATH`:

- Python 3
- `ffmpeg` with `libx264`
- Rust (`cargo`) and Node.js 22
- [Playwright](https://playwright.dev) with its Chromium browser, installed
  outside the project so `web/package.json` stays unchanged:

  ```bash
  npm install -g playwright
  npx playwright install chromium
  export NODE_PATH=$(npm root -g)
  ```

Ports 5555, 8080 and 5173 on `127.0.0.1` must be free.

## Regenerate every screenshot

From the repository root, run:

```bash
./tools/screenshots/run.sh
```

The script:

1. renders `tools/screenshots/phone.html` and encodes it as a short H.264 clip;
2. starts `tools/screenshots/fakeadbd.py`, a simulated Pixel 8 that answers
   on `127.0.0.1:5555`;
3. builds and starts the proxy on `127.0.0.1:8080` with the token `secret`;
4. starts the web dev server on `localhost:5173`;
5. runs `tools/screenshots/capture.cjs`, which connects through the
   **Network** section, visits every panel and writes the PNGs.

It stops everything it started when it finishes, and takes about a minute.
Addresses in the images read `192.168.1.42` instead of `127.0.0.1`.

Review the result with `git diff --stat docs/images` and look at each changed
image before committing. `files.png` and `logcat.png` change on every run
because their timestamps do; leave them out of the commit unless the UI in them
changed.

## Capture the dark theme

Set `SCHEME`:

```bash
SCHEME=dark ./tools/screenshots/run.sh
```

## Change what the screenshots show

- **Device details, files, apps, log lines and shell replies** come from the
  tables at the top of `tools/screenshots/fakeadbd.py`.
- **The mirrored phone screen** is `tools/screenshots/phone.html`, rendered at
  540 × 1200.
- **Which panels are captured, and how they are cropped,** is
  `tools/screenshots/capture.cjs`. A new image also needs a reference from the
  page that shows it.

The fake device covers only the ADB services the panels use: `exec:` and
`shell:`, the sync protocol, and a scrcpy video tunnel. If a panel starts
using a new command, add a canned reply for it in `fakeadbd.py`, or the panel
shows an error in the screenshot.
