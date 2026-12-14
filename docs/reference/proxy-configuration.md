# Proxy configuration reference

`adb-ws-proxy` is configured entirely through environment variables. It takes
no command-line arguments.

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `AUTH_TOKEN` | _(required)_ | Shared secret required by every endpoint except the probes. The proxy refuses to start if it is unset or empty. |
| `LISTEN_ADDR` | `0.0.0.0:8080` | Address and port to bind. |
| `ALLOWED_SUBNETS` | `10.0.0.0/8,172.16.0.0/12,192.168.0.0/16` | Comma-separated CIDR ranges. `/connect` targets must be IP literals inside one of them. |
| `MAX_CONNECTIONS` | `20` | Maximum concurrent relays (`/connect` and `/adb-server` combined). `/readyz` returns `503` at this limit. |
| `ALLOWED_ORIGIN` | _(unset — any origin)_ | Comma-separated origins, e.g. `https://adm.example.com`. If set, the request's `Origin` header must match one of them. Applies to WebSocket upgrades and `/bookmarks`; see the notes below for a missing header. |
| `ADB_SERVER_ADDR` | `127.0.0.1:5037` | Target of the `/adb-server` relay. |
| `START_ADB_SERVER` | `1` | `1`: run `adb start-server` at boot (best effort — a failure only logs a warning) and stop that server on shutdown. `0`: don't; use when `ADB_SERVER_ADDR` points at an external server. |
| `BOOKMARKS_PATH` | _(unset — disabled)_ | File in which `/bookmarks` stores the favorites list, e.g. `/home/nonroot/.android/bookmarks.json`. The directory must exist and be writable by the proxy's user. When unset, `/bookmarks` returns `404` and the UI hides **Favorites**. |

## Notes on `ALLOWED_ORIGIN`

How a request without an `Origin` header is treated depends on the endpoint:

| Endpoint | No `Origin` header |
|---|---|
| `/connect`, `/adb-server` | Rejected with `403`. Browsers always send `Origin` on WebSocket upgrades. |
| `/bookmarks` | Passes the origin check; the token is still required. |

Browsers omit `Origin` on same-origin `GET` requests, so the `/bookmarks` rule
is what lets a UI served from the same origin as the proxy load its favorites
while `ALLOWED_ORIGIN` is set. Every cross-origin request a page can attach the
token to carries `Origin` and is checked.

Proxy releases up to and including 3.0.2 reject a missing `Origin` on
`/bookmarks` too: with those, a same-origin UI gets `403` for its favorites
while `ALLOWED_ORIGIN` is set.

## Sizing `MAX_CONNECTIONS`

Connections in use per open device:

| Activity | Relays held |
|---|---|
| Device connected in **Network** mode | 1 |
| Device connected in **ADB server** mode | 1 per open ADB stream (shell, logcat, sync, …) |
| Screen mirror session over either relay | 2 to 3 additional |

## Examples

Direct relay only, home network:

```bash
AUTH_TOKEN=change-me ALLOWED_SUBNETS=192.168.1.0/24 ./adb-ws-proxy
```

Behind TLS, restricted to one UI origin, with favorites stored on disk:

```bash
AUTH_TOKEN=change-me \
ALLOWED_ORIGIN=https://adm.example.com \
BOOKMARKS_PATH=/var/lib/adm/bookmarks.json \
LISTEN_ADDR=127.0.0.1:8081 \
./adb-ws-proxy
```

Using an `adb` server that runs elsewhere:

```bash
AUTH_TOKEN=change-me START_ADB_SERVER=0 ADB_SERVER_ADDR=10.0.0.5:5037 ./adb-ws-proxy
```

## Startup output

On start the proxy prints its effective configuration to stderr:

```
adb-ws-proxy listening on 0.0.0.0:8080
  max connections: 20
  allowed subnets: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16
  allowed origins: (any — set ALLOWED_ORIGIN to restrict)
  adb-server target: 127.0.0.1:5037 (/adb-server)
  bookmarks: (disabled — set BOOKMARKS_PATH to enable)
```

## Related

- [Proxy HTTP API reference](./proxy-api.md)
- [Docker images reference](./docker-images.md)
- [About security](../explanation/security.md)
