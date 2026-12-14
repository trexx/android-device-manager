# About the implementation: notes for contributors

This page collects the non-obvious things learned while building the app —
mostly where Tango, Vite, scrcpy, or a browser behaves differently from what you
might expect. Read it before changing transports, bumping `@yume-chan/*`, or
touching the Screen panel. For build commands, layout and conventions, see the
[development reference](../reference/development.md).

## The browser speaks only plain ADB

Tango's browser transport implements the classic, plain ADB protocol: no TLS,
no SPAKE2 pairing, no mDNS. Android 11+ Wireless debugging needs all three, so
the browser cannot use it directly. Rather than re-implement that cryptography
in the page, the app delegates it to a real `adb` server (ADB-server mode).
[About connection modes](./connection-modes.md) discusses the user-facing side
of this.

WebUSB is Chromium-only and needs a secure context. Only one process can claim
a device's USB interface, which is why `adb kill-server` comes first.

## Tango 3 API changes that are easy to misremember

The app is on Tango's 3.0.0 prerelease stream, which brought scrcpy 4.x support.
All `@yume-chan/*` packages move together and are pinned to exact versions,
because the API is still changing. When in doubt, read the installed `.d.ts`
files rather than relying on memory or older examples.

- **Authentication** is `adbDaemonAuthenticate({ serial, connection,
  credentialManager })`, with `AdbWebCryptoCredentialManager(new
  TangoIndexedDbStorage(), name)`. The store (database `Tango` version 2, store
  `Authentication`, `{ privateKey, name }` records) migrates keys from Tango 2's
  version-1 layout, so earlier authorizations survive.
- **Use ≥ 3.0.0-beta.4.** In beta.3 every `TangoIndexedDbStorage` operation
  threw (`callback must not be an async function`, plus a stray `AbortError`),
  so every connect failed at auth. The app shipped its own store with the
  identical layout until beta.4 fixed it upstream, so keys written in that
  period are read as-is. The beta.4 store keeps one connection open for its
  lifetime, which suits a single long-lived credential manager.
  `credential-storage.test.ts` covers this against `fake-indexeddb`; after a
  Tango bump, still verify in a real browser: connect, accept the prompt,
  reload, reconnect — there should be no second prompt.
- **`adb.sync`** is a pooled service property (`adb.sync.readdir/read/write/
  isDirectory`), not a factory. There is nothing to dispose per call.
- **Subprocesses:** `adb.subprocess.shellProtocol.spawn(cmd).wait().toString()`
  gives `{ stdout, stderr, exitCode }`; the none protocol yields a plain string.
  `spawn` joins array commands *unescaped* and runs them under `sh -c`, so the
  array form is not a quoting mechanism. Quote anything user-derived with
  `escapeArg`, or validate it (as the app does for package ids).
- **Renderers** take an options object: `new WebGLVideoFrameRenderer({ canvas })`.

## Vite and the scrcpy packages

The scrcpy decoder family is listed in `optimizeDeps.exclude` in
`vite.config.ts`, and so is `fetch-scrcpy-server`: its
`new URL('./server.bin', import.meta.url)` asset reference breaks if Vite
pre-bundles it.

Tango 3's WebCodecs decoder no longer pulls in CommonJS packages, so the old
`optimizeDeps.include` workaround for `yuv-buffer`/`yuv-canvas` is gone. If a
`does not provide an export named 'default'` error reappears after a dependency
bump, an excluded package has grown a CommonJS dependency again — force
pre-bundling of that dependency with `optimizeDeps.include`.

## scrcpy at runtime

- The default tunnel is **reverse** (the device dials back to the client). That
  isn't possible over the adb-server relay, so the app passes
  `tunnelForward: true`, which works over USB and both relays. Over the network
  this opens several sockets through the proxy per session, which matters for
  `MAX_CONNECTIONS`.
- `ScrcpyOptions4_1.Init` makes `videoCodec` required; the app passes `"h264"`
  unless the user picked another encoder.
- The latest `injectTouch` message requires an `actionButton` field.
- scrcpy 4.x changed the video stream framing: after the codec id comes a
  *session* packet carrying the size, and the frame header's top bits mark
  session, configuration and keyframe packets.

### The black-canvas problem

The WebGL renderer cannot upload hardware-decoded YUV `VideoFrame`s to a GL
texture on **ANGLE's Vulkan backend**. It fails silently: `texImage2D` sets a
GL error rather than throwing, and the incomplete texture samples as opaque
black — indistinguishable from a genuinely dark screen, so there is nothing to
catch. `ScreenMirror` therefore probes `WEBGL_debug_renderer_info` once and uses
the Bitmap renderer on Vulkan backends, WebGL everywhere else.

## Content-Security-Policy

Production builds carry a `<meta>` CSP injected by the inline `adm-csp` plugin
in `vite.config.ts`. It is build-only, because the dev server injects inline
styles and HMR code. `style-src` needs `'unsafe-inline'` because xterm injects
`<style>` elements; `connect-src` allows any host because the proxy URL is
user-entered. If you add an external resource, extend the policy and re-check
the Screen panel under `npm run preview` — the browser console reports
violations.

## What is tested, and what isn't

Pure parsing and helper logic — the logcat, `dumpsys` and `df` parsers,
package-id validation, path and URL helpers, proxy-config migration — and the
IndexedDB key store have Vitest unit tests that run in CI. Everything that
touches a device is verified by hand against real hardware, because a faithful
fake of `adbd` would be a project of its own.
