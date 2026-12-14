# How to run from source

This guide shows you how to build and run the web UI and the proxy on your own
computer, without Docker — for development, or to try the app locally.

## Before you begin

- Node.js `^20.19.0` or `>=22.12.0`.
- Rust (stable), if you need the proxy. USB-only use doesn't.
- `adb` on your `PATH`, if you want ADB-server mode.

## Run the web UI

```bash
git clone https://github.com/trexx/android-device-manager.git
cd android-device-manager/web
npm install        # also downloads the scrcpy server; needs network access
npm run dev
```

Open `http://localhost:5173` in a Chromium-based browser. `localhost` counts as
a secure origin, so USB works without HTTPS.

To serve the production build instead, run `npm run build` and serve
`web/dist/` from any static web server, or preview it with `npm run preview`.

## Run the proxy

In a second terminal:

```bash
cd android-device-manager/proxy
cargo build --release
AUTH_TOKEN=change-me ./target/release/adb-ws-proxy
```

It listens on port 8080 and, if `adb` is installed, starts an `adb` server for
ADB-server mode. Stop it with Ctrl+C.

In the UI's **Proxy** section, use **Proxy URL** `ws://localhost:8080` and the
token you chose.

## Use the UI from another computer

Browsers treat only `localhost` as secure over plain HTTP. To use the app from
another machine, serve it over HTTPS — see [How to put the app behind
TLS](./serve-over-tls.md).

## Related

- [Development reference](../reference/development.md)
- [Proxy configuration reference](../reference/proxy-configuration.md)
