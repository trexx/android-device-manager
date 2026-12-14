# About connection modes

Android Device Manager can reach a device three ways: **USB**, **Network**
(direct to the device), and **ADB server**. Once connected, all three behave
identically. This page discusses why there are three, and how to think about
choosing between them.

## USB: the simplest path

A cable and a Chromium browser are all USB needs. The page uses WebUSB to claim
the phone's ADB interface and talks to it directly — no proxy, no installed
software. It is the most private option too: nothing leaves your computer.

Its limits come from the browser and the cable. WebUSB exists only in
Chromium-based browsers, only on secure pages (HTTPS or `http://localhost`),
and a USB interface can be claimed by one program at a time — which is why a
running `adb` server on the same computer must be stopped first. And of course
the phone has to be plugged into the computer running the browser.

## Network (direct): plain ADB over Wi-Fi

Browsers cannot open TCP connections, so the network modes need the proxy to
turn a WebSocket into a TCP connection. In **Network** mode the proxy connects
to the phone's own `adbd` on a TCP port, and the browser speaks ADB through
that tunnel exactly as it would over USB.

The catch is that this only works with *classic, plain* ADB over TCP — the kind
you enable with `adb tcpip 5555`. That port has to be switched on by an
existing ADB connection, usually USB, and it turns off again when the phone
reboots. It is a good fit for devices that stay powered on: test benches, kiosks,
set-top boxes, or emulators.

## ADB server: delegating the hard parts

Android 11 introduced **Wireless debugging**, which needs no cable at all but is
much more involved than plain TCP: devices advertise themselves with mDNS, you
pair once using a six-digit code (a SPAKE2 key exchange), and every later
connection is wrapped in TLS. Tango's browser transport doesn't implement any
of this, and doing cryptographic pairing inside a web page would also mean the
page has to hold the long-lived trust relationship with your phone.

**ADB server** mode sidesteps both problems by letting a real `adb` server —
the same program behind the `adb` command — do the work. It runs next to the
proxy (the proxy's Docker image includes it). The browser asks the server to
pair, connect, and open streams; the server handles mDNS, SPAKE2 and TLS.
The phone ends up trusting the server's key, not the browser's.

This mode also lets the server's host do things a browser can't: see USB
devices plugged into *that* machine, and discover devices on its network.

The trade-off is reach. The `/adb-server` endpoint exposes the whole server,
so anyone with the proxy token can control every device the server knows — a
wider blast radius than direct mode, where each connection names one
allowlisted address. [About security](./security.md) discusses this further.

## Choosing

There is no single best mode; it depends on where the browser, the phone and
the proxy sit.

| If… | …then the natural choice is |
|---|---|
| The phone is on your desk and you just want to look around | **USB** |
| The device stays on and you can enable `adb tcpip` once | **Network** |
| You want cable-free access to an Android 11+ phone | **ADB server** |
| Devices are plugged into a different machine than your browser | **ADB server** on that machine |
| You run the proxy in Kubernetes, away from your LAN's mDNS | **Network** |

You can also mix them: each device in the tab bar uses whichever mode it was
connected with.

## Further reading

- [How to connect a device over USB](../how-to/connect-usb.md)
- [How to connect to a device over the network](../how-to/connect-network.md)
- [How to pair a device with Wireless debugging](../how-to/pair-wireless-debugging.md)
- [About the architecture](./architecture.md)
