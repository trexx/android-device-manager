# About security

ADB is powerful: whoever holds an ADB connection to a phone can read its files,
install and remove apps, see its screen, and type on it. This page discusses
who holds what trust in Android Device Manager, and why the project draws the
lines where it does.

## Trust on the device: RSA keys

An Android device only accepts an ADB connection from a key it has approved.
The first time a new key connects, the phone shows **Allow USB debugging?**
with the key's fingerprint, and you decide.

For USB and Network modes the key belongs to your **browser**. It is generated
in the page the first time you connect and stored in the browser's IndexedDB
for that site. It is never uploaded anywhere — not to the proxy, not to the
host that serves the page. Clearing the site's data deletes the key, and the
phone will ask again next time.

Because the key is tied to the browser *and the site's origin*, a copy of the
UI served from a different address is, to the phone, a different computer.

In ADB-server mode the key belongs to the **adb server** instead. The browser
never sees it; the server performs pairing and holds the result. That is why
the Docker instructions put the server's key directory on a volume — without
it, a restarted container is a stranger to every phone it paired with.

## Trust on the network: the proxy token

The proxy holds no keys at all; it relays bytes. Its job is to make sure it
can't be used as an open door into your network. It does that with a few
simple rules, enforced on every request:

- **A shared token.** Every WebSocket upgrade, and every favorites request,
  must carry the token configured in `AUTH_TOKEN`. The proxy refuses to start
  without one. Comparisons are constant-time.
- **A destination allowlist.** Direct (`/connect`) relays may only target IP
  addresses inside `ALLOWED_SUBNETS` — by default the private ranges. The proxy
  can't be pointed at the internet or at hostnames.
- **A connection cap.** `MAX_CONNECTIONS` bounds how much a token holder (or a
  bug) can open at once.
- **An optional origin check.** `ALLOWED_ORIGIN` restricts which web pages may
  use the proxy, which blunts cross-site attempts from other tabs.

The browser sends the token as a WebSocket subprotocol rather than in the URL.
That is a deliberate choice: URLs end up in reverse-proxy access logs, but
subprotocol headers usually don't.

## The two relays have different blast radii

`/connect` names a single destination per connection, checked against the
allowlist. A leaked token lets someone reach devices that have plain ADB open
inside your subnets — still serious, but bounded.

`/adb-server` always targets one fixed address: the adb server. But that server
already holds the trust of every device it has paired with, so the token grants
control of *all of them*. The subnet and origin rules don't narrow this. Treat
the adb server's host as a control point, keep the token secret, and serve it
only over TLS.

## Why TLS is outside the proxy

Both the UI and the proxy are meant to sit behind a TLS terminator such as
Caddy, nginx, or an ingress controller. Keeping TLS out of the proxy keeps it
small and leaves certificate management to tools that do it well. The
consequence is a rule rather than an option: in production, always use
`https://` for the UI and `wss://` for the proxy. Browsers enforce half of
this anyway — WebUSB needs a secure page, and a secure page may not open
unencrypted `ws://` connections.

## The page itself

Production builds carry a Content-Security-Policy that limits where scripts and
styles may come from. Connections are allowed to any host, because the proxy
URL is something you type in; everything else is restricted to the page's own
origin. The favorites list stored on the proxy holds device names and private
IP addresses, never credentials.

## Further reading

- [How to put the app behind TLS](../how-to/serve-over-tls.md)
- [Proxy configuration reference](../reference/proxy-configuration.md)
- [About connection modes](./connection-modes.md)
