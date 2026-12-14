# Development reference

Build commands, project layout, conventions and dependencies for contributors.
For the reasoning behind the more surprising details, see the
[implementation notes](../explanation/implementation-notes.md).

## Commands

### Web UI (`web/`)

Requires Node.js `^20.19.0 || >=22.12.0`.

| Command | Effect |
|---|---|
| `npm install` | Install dependencies; the `postinstall` hook downloads the scrcpy server binary (needs network access) |
| `npm run dev` | Development server at `http://localhost:5173` |
| `npm run build` | Type-check (`tsc -b`) and build static files into `web/dist/` |
| `npm run preview` | Serve the production build locally |
| `npm run typecheck` | Type-check without emitting |
| `npm test` | Vitest unit tests (`src/**/*.test.ts`) |

### Proxy (`proxy/`)

Requires stable Rust.

| Command | Effect |
|---|---|
| `cargo build --release` | Build `target/release/adb-ws-proxy` |
| `cargo test` | Unit tests |
| `cargo clippy --all-targets` | Lints |
| `cargo fmt` | Format |

### Continuous integration

`.github/workflows/ci.yml` runs on pushes to `main` and on pull requests:

- **Web:** `npm ci`, `npm run typecheck`, `npm test`, `npm run build`.
- **Proxy:** format check, clippy, tests, release build.

`.github/workflows/container-check.yml` runs on the same events: it lints both
Dockerfiles with hadolint and builds both images without pushing them.

`.github/workflows/build.yml` builds and publishes both Docker images when a
`*.*.*` tag is pushed.

`.github/workflows/wiki.yml` regenerates the GitHub Wiki from `docs/` with the
`publish-wiki` action from `trexx/actions`, on pushes to `main` that touch
`docs/`, and on manual dispatch. The wiki is overwritten each time; edit
`docs/` instead. Each doc becomes a page named after its `#` heading, so keep
headings unique.

## Project layout

```
web/
├── src/
│   ├── lib/                    # transports, ADB helpers, per-feature logic (no JSX)
│   │   ├── adb-manager.ts          # shared RSA credential store + authenticate()
│   │   ├── usb-transport.ts        # WebUSB connect
│   │   ├── ws-stream.ts            # WebSocket ⇄ byte duplex (backpressure)
│   │   ├── ws-transport.ts         # Network transport (/connect)
│   │   ├── adb-server-transport.ts # ADB-server transport (/adb-server)
│   │   ├── bookmarks.ts            # /bookmarks client (favorites)
│   │   ├── proxy-url.ts            # proxy URL helpers
│   │   ├── shell.ts                # runCommand / runChecked
│   │   ├── device-info.ts          # getprop / dumpsys / df parsing
│   │   ├── file-browser.ts         # adb.sync list/pull/push, rm
│   │   ├── app-manager.ts          # pm / dumpsys / am
│   │   ├── logcat.ts               # logcat spawn + threadtime parser
│   │   └── scrcpy-client.ts        # push server, start session, video + control
│   ├── context/                # DeviceContext (connected devices), ProxyContext (proxy URL + token)
│   ├── components/             # DeviceSwitcher + one component per panel
│   │   └── connection/             # landing sections: Proxy, Favorites, USB, Network, ADB server
│   ├── App.tsx                 # per-device workspaces (tab strip + persistent panels)
│   ├── App.css                 # all styles
│   └── main.tsx
├── vite.config.ts              # React plugin, scrcpy optimizeDeps handling, CSP plugin
└── Dockerfile                  # data-only image
proxy/
├── src/main.rs                 # listener, routing, WebSocket handshake, relay
├── src/bookmarks.rs            # /bookmarks endpoint
└── Dockerfile                  # build, adb fetch, distroless runtime
docs/                           # this documentation
tools/
└── screenshots/                # fake device + capture script for docs/images
```

## Conventions

These are hard constraints. Justify any exception in the pull request.

- **Minimal dependencies.** No CSS framework, component library, state
  library, or router. Any new dependency needs a written justification.
- **Pin `@yume-chan/*` to exact versions**, and move all of them together.
- **Every transport produces an identical `Adb`.** Panels must not depend on
  how a device is connected.
- **Styling is plain CSS** with custom properties, in the single
  `web/src/App.css`. Dark mode follows `prefers-color-scheme`.
- **The proxy is never an open relay:** check the token on every upgrade,
  check `/connect` targets against the subnet allowlist, cap concurrency.
- **scrcpy packages belong in `optimizeDeps.exclude`** in `vite.config.ts`.
- **Quote or validate user-derived shell arguments**; Tango does not escape them.

## Dependencies

| Area | Runtime | Development |
|---|---|---|
| Web | `react`, `react-dom`, `@xterm/xterm`, `@xterm/addon-fit`, `@yume-chan/{adb, adb-daemon-webusb, adb-credential-web, stream-extra, scrcpy, adb-scrcpy, scrcpy-decoder-webcodecs, fetch-scrcpy-server}` | `vite`, `@vitejs/plugin-react`, `typescript`, `@types/*`, `vitest`, `fake-indexeddb` |
| Proxy | `tokio`, `tokio-tungstenite`, `futures-util` | — |

Renovate (`.github/renovate.json`) proposes dependency updates. The
`@yume-chan/*` group follows prereleases and stays on manual review.

## Testing

| Covered by unit tests | Verified by hand on hardware |
|---|---|
| logcat, `dumpsys` and `df` parsers; package-id validation; path and URL helpers; proxy-config migration; the IndexedDB key store | Everything that talks to a device: each transport, each panel, pairing |
