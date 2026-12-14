# Requirements reference

## Browser

| Feature | Chrome / Edge / other Chromium | Firefox | Safari |
|---|---|---|---|
| USB connection (WebUSB) | Yes | No | No |
| Network and ADB-server connections | Yes | Yes | Yes |
| Device Info, Shell, Files, Apps, Logcat | Yes | Yes | Yes |
| Screen mirror (WebCodecs) | Chromium 94 or later | Untested | Untested |
| Streamed downloads to disk (Files) | Yes | No (buffered in memory) | No (buffered in memory) |

Chromium-based browsers are the supported and tested target. The page must be served from a secure context: `https://`, or `http://localhost`
during development. A page served over `https://` must use a `wss://` proxy URL.

## Android device

| Connection mode | Requirement on the device |
|---|---|
| USB | Developer options → **USB debugging** on |
| Network (direct) | A plain ADB TCP port, enabled with `adb tcpip <port>` (resets on reboot) |
| ADB server, wireless | Android 11 or later, Developer options → **Wireless debugging** on |
| ADB server, USB | USB debugging on, cable to the adb server's host |

Every connection mode requires accepting the device's **Allow USB debugging?**
prompt once per key.

## Proxy host

| Requirement | Needed for |
|---|---|
| TCP reach to the device's ADB port | Network (direct) mode |
| An `adb` server at `ADB_SERVER_ADDR` (bundled in the Docker image) | ADB-server mode |
| Same LAN segment as the devices (mDNS) | ADB-server discovery and wireless pairing |
| TLS termination in front | Any deployment reached from other machines |

## Building from source

| Component | Requirement |
|---|---|
| Web UI | Node.js `^20.19.0` or `>=22.12.0`; network access during `npm install` (downloads the scrcpy server) |
| Proxy | Rust, stable toolchain |
| Docker images | Docker with BuildKit; network access during build |
