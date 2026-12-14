# Android Device Manager

A web based Android debugging utility. Manage Android devices from your web
browser — no app to install on the phone, no desktop software required.

![Android Device Manager mirroring a phone's screen](docs/images/overview.png)

## Overview

Plug a phone in over USB, or reach it over your network, and you get:

- **Device info** — model, Android version, battery, storage, and screen
  resolution at a glance.
- **Shell** — a full interactive terminal on the device.
- **Files** — browse, download, upload (drag and drop), and delete.
- **Apps** — search installed apps, install APKs, disable, force-stop, clear
  data, and uninstall.
- **Logcat** — the live system log, colour-coded and filterable.
- **Screen** — mirror the display and control it with mouse and keyboard.

Connect several devices at once, over any mix of USB, Wi-Fi, and Android 11+
**Wireless debugging**. Each gets its own tab, and sessions keep running while
you switch between them.

<table>
  <tr>
    <td><img src="docs/images/files.png" alt="Files panel"></td>
    <td><img src="docs/images/apps.png" alt="Apps panel"></td>
  </tr>
  <tr>
    <td><img src="docs/images/logcat.png" alt="Logcat panel"></td>
    <td><img src="docs/images/shell.png" alt="Shell panel"></td>
  </tr>
</table>

### Privacy and security

Over USB, everything happens in your browser; nothing is sent to a server. The
key your phone trusts is created in your browser and never leaves it. Network
access goes only through a proxy you run, which requires a secret token and
refuses to connect anywhere outside your private network ranges. Read
[About security](docs/explanation/security.md) for the details.

### Built with

[Tango (ya-webadb)](https://github.com/yume-chan/ya-webadb) for ADB in the
browser, [scrcpy](https://github.com/Genymobile/scrcpy) for screen mirroring,
[xterm.js](https://xtermjs.org) for the terminal, and React. The proxy is
written in Rust.

## Usage

### Try it

You need Google Chrome or Microsoft Edge, [Node.js](https://nodejs.org) 22, and
an Android phone with USB debugging turned on.

```bash
git clone https://github.com/trexx/android-device-manager.git
cd android-device-manager/web
npm install && npm run dev
```

Open <http://localhost:5173>, plug in the phone, and click **Connect via USB**.
The [first tutorial](docs/tutorials/first-session-usb.md) walks you through
this step by step.

### Host it yourself

[How to self-host with Docker Compose](docs/how-to/self-host-docker.md) sets up
the web UI and the proxy behind HTTPS in a few minutes, using the published
images (see [Releases](#releases)).

### Documentation

The documentation lives in [`docs/`](docs/README.md) and is also published as the
[wiki](https://github.com/trexx/android-device-manager/wiki).

- **[Tutorials](docs/tutorials/README.md)** — start here if you're new.
- **[How-to guides](docs/how-to/README.md)** — connect devices, manage apps,
  deploy.
- **[Reference](docs/reference/README.md)** — panels, requirements, proxy
  settings and API.
- **[Explanation](docs/explanation/README.md)** — architecture, connection
  modes, security.

## Configuration

The web UI has no server-side configuration; the proxy URL and token are entered
in the browser. The proxy is configured through environment variables:

| Variable | Default | Description |
|---|---|---|
| `AUTH_TOKEN` | _(required)_ | Shared secret for every endpoint except the health probes. |
| `LISTEN_ADDR` | `0.0.0.0:8080` | Address and port to bind. |
| `ALLOWED_SUBNETS` | `10.0.0.0/8,172.16.0.0/12,192.168.0.0/16` | Networks that direct connections may reach. |
| `MAX_CONNECTIONS` | `20` | Concurrent relay limit. |
| `ALLOWED_ORIGIN` | _(any)_ | Web origins allowed to use the proxy. |
| `ADB_SERVER_ADDR` | `127.0.0.1:5037` | `adb` server used by ADB-server mode. |
| `START_ADB_SERVER` | `1` | Start that `adb` server at boot; `0` for an external one. |
| `BOOKMARKS_PATH` | _(disabled)_ | File for storing favorites, shared by every browser. |

Details and caveats are in the
[proxy configuration reference](docs/reference/proxy-configuration.md).

## Development

Build commands, project layout, conventions and dependencies are in the
[development reference](docs/reference/development.md); read the
[implementation notes](docs/explanation/implementation-notes.md) before changing
transports or the Screen panel.

### CI

On pushes to `main` and on pull requests, `.github/workflows/ci.yml` runs
`npm ci`, `npm run typecheck`, `npm test` and `npm run build` in `web/` on
Node 26 (`npm ci` downloads the scrcpy server, so it needs network access), and
`cargo fmt --check`, `cargo clippy` (warnings are errors), `cargo test` and
`cargo build --release` in `proxy/`. `.github/workflows/container-check.yml`
lints both Dockerfiles with hadolint and builds the images without pushing
them. `.github/workflows/wiki.yml` publishes `docs/` to the wiki when it changes
on `main`.

## Releases

Pushing a version tag (`*.*.*`) runs `.github/workflows/build.yml`, which builds
two images and pushes them to ghcr.io, tagged with the version and `latest`:
`ghcr.io/trexx/android-device-manager-web` from `web/` and
`ghcr.io/trexx/android-device-manager-proxy` (with `adb` built in for wireless
pairing) from `proxy/`. See the [Docker images
reference](docs/reference/docker-images.md) for how to run them.
