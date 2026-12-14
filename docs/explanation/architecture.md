# About the architecture

Android Device Manager is a web page that talks ADB — the same protocol the
`adb` command-line tool uses — directly from your browser. This page discusses
how the pieces fit together and why they are shaped the way they are.

## The big picture

```
                       ┌───────────────────────────────────────────┐
                       │        Static Web UI (Vite + React)       │
                       │   Device Info · Shell · Files · Apps ·    │
                       │        Logcat · Screen (scrcpy)           │
                       │                  Adb                      │
                       │            (@yume-chan/adb)               │
                       ├───────────────────────────────────────────┤
                       │            Transport layer                │
                       │  ┌────────┐  ┌──────────┐  ┌────────────┐ │
                       │  │ WebUSB │  │ WS daemon│  │ WS adb-srv │ │
                       │  └───┬────┘  └────┬─────┘  └─────┬──────┘ │
                       └──────┼────────────┼──────────────┼────────┘
                          USB │       wss://│         wss://│
                              │      ┌──────┴──────────────┴──────┐
                              │      │      Rust WS→TCP proxy     │
                              │      │  /connect      /adb-server │
                              │      └──────┬──────────────┬──────┘
                              │       TCP   │          TCP │ :5037
                              │      :5555  │              │
                              │             │        ┌─────┴──────┐
                              │             │        │ adb server │
                              │             │        └─────┬──────┘
                          ┌───┴─────────────┴──────────────┴───┐
                          │           Android device(s)        │
                          │               (adbd)               │
                          └────────────────────────────────────┘
```

There are only two programs: a **static web UI** and an optional **proxy**. The
web UI is plain files — HTML, JavaScript, CSS, and a bundled copy of the scrcpy
server — so it can be hosted anywhere that serves files over HTTPS. Nothing
about a device ever passes through a server you didn't choose to run.

The ADB implementation itself comes from
[Tango](https://github.com/yume-chan/ya-webadb) (`@yume-chan/*`), a TypeScript
ADB library. The app adds the user interface, the transports, and the proxy.

## One `Adb`, many ways to reach it

The central design decision is that every connection, however it was made,
ends up as the same kind of object: a Tango `Adb` instance. The feature panels —
Device Info, Shell, Files, Apps, Logcat, Screen — are written against `Adb`
alone and never ask how the device is attached.

This is what lets a USB phone and a phone on the other side of the building sit
side by side in the tab bar and behave identically. It also keeps each panel
small: a panel only has to know how to *use* ADB, never how to *reach* it. A new
way of connecting adds one transport file and no panel changes.

The three transports differ only in how bytes travel:

- **USB** uses WebUSB, a browser API that lets a page claim a USB device. The
  browser speaks ADB to the phone's `adbd` directly; no other software is
  involved.
- **Network (direct)** needs help, because a web page cannot open a raw TCP
  socket. The proxy accepts a WebSocket and relays its bytes, unmodified, to
  the phone's `adbd` port. The browser still does all of the ADB work.
- **ADB server** hands the hard parts to a real `adb` server running next to
  the proxy. The browser becomes a client of that server, as the `adb`
  command-line tool is. See [About connection modes](./connection-modes.md) for
  why this mode exists.

## Why the proxy is "dumb"

The proxy is deliberately a byte relay. It authenticates the request, checks
that the destination is allowed, opens a TCP connection, and then shuffles
bytes in both directions until one side hangs up. It does not parse ADB and
keeps no state about devices.

That restraint has several benefits. The proxy is small enough to audit, its
security rules are easy to state (see [About security](./security.md)), and it
never needs to change when Tango or Android adds a feature. It is also
stateless, so restarting it loses nothing but the connections that were open.
The only thing it can optionally store is the favorites list, as an opaque blob
whose format belongs to the UI.

TLS is likewise left out of the binary. Every deployment already has an
opinion about certificates — Caddy, nginx, a Kubernetes ingress — and the proxy
defers to it rather than carrying a second, weaker TLS stack.

## Many devices at once

Each connected device gets its own `Adb` instance and its own workspace: a tab
strip and a set of panels. Workspaces stay mounted while you look at another
device, and within a workspace a panel stays mounted once you have opened it.
That is why a shell session, a logcat stream, or a running mirror is still
there when you come back. The Screen panel pauses video decoding while it is
hidden, to save CPU, and catches up from the last keyframe when shown.

When a device goes away — unplugged, Wi-Fi dropped, tab closed — its `Adb`
reports the disconnect, and the workspace and everything in it are torn down.

## Why so few dependencies

The project keeps a short dependency list on purpose: React, xterm.js and Tango
in the browser; Tokio, tokio-tungstenite and futures-util in the proxy. There is
no UI kit, CSS framework, state library, or router. An ADB tool holds real
power over real devices, and every dependency is code that runs with that
power. Fewer packages also mean fewer breaking upgrades — Tango alone is
pre-1.0 and moves quickly enough.

## Further reading

- [About connection modes](./connection-modes.md)
- [About security](./security.md)
- [Proxy HTTP API reference](../reference/proxy-api.md)
- [Development reference](../reference/development.md)
