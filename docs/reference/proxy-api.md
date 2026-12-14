# Proxy HTTP API reference

`adb-ws-proxy` serves all endpoints on one port (`LISTEN_ADDR`). It speaks
plain HTTP/1.1 and WebSocket; TLS is provided by a reverse proxy in front of it.

| Endpoint | Method | Auth | Purpose |
|---|---|---|---|
| [`/connect`](#get-connect) | `GET` (WebSocket) | token, origin, subnet | Relay to a device's `adbd` |
| [`/adb-server`](#get-adb-server) | `GET` (WebSocket) | token, origin | Relay to the configured `adb` server |
| [`/bookmarks`](#get-put-bookmarks) | `GET`, `PUT`, `OPTIONS` | token, origin | Favorites document |
| [`/healthz`](#probes) | `GET` | none | Liveness probe |
| [`/readyz`](#probes) | `GET` | none | Readiness probe |
| [`/startupz`](#probes) | `GET` | none | Startup probe |

Any other path returns `404 not found`.

## Authentication

Every endpoint except the probes requires the `AUTH_TOKEN` value. It is
accepted from these sources, in order of precedence:

1. `Authorization: Bearer <token>` header.
2. WebSocket subprotocol `adm-token-<hex>`, where `<hex>` is the token's UTF-8
   bytes in lowercase hexadecimal. For the token `secret`:
   `Sec-WebSocket-Protocol: adm-token-736563726574`. The proxy echoes the
   selected protocol in its `101` response.
3. `?token=<token>` query parameter.

Tokens are compared in constant time.

The web UI uses the subprotocol form (2) for `/connect` and `/adb-server`, and the
header form (1) for `/bookmarks`. From release 3.0.0 the UI sends only form 2 on
WebSocket upgrades, and therefore requires a proxy from release 3.0.0 or later.

If `ALLOWED_ORIGIN` is set, the request's `Origin` header must match one of its
values. On `/bookmarks` a request without an `Origin` header passes this check
(releases after 3.0.2); see
[Notes on `ALLOWED_ORIGIN`](./proxy-configuration.md#notes-on-allowed_origin).

## `GET /connect`

```
GET /connect?host=<ip>&port=<port>
Upgrade: websocket
```

WebSocket upgrade that relays raw bytes, in both directions, to `<ip>:<port>`
over TCP.

| Parameter | Description |
|---|---|
| `host` | IPv4 or IPv6 literal. Must fall inside `ALLOWED_SUBNETS`. Hostnames are rejected. |
| `port` | TCP port, 1–65535. |

The upstream TCP connection is opened before the upgrade completes, so an
unreachable device fails the handshake with `502`.

## `GET /adb-server`

```
GET /adb-server
Upgrade: websocket
```

WebSocket upgrade that relays raw bytes to `ADB_SERVER_ADDR`. Takes no
parameters. Not subject to `ALLOWED_SUBNETS`. An ADB-server client opens one
WebSocket per ADB smart-socket.

## `GET`, `PUT /bookmarks`

Plain HTTP. Available only when `BOOKMARKS_PATH` is set; otherwise every
request returns `404`.

| Method | Request body | Response |
|---|---|---|
| `GET` | — | `200`, `application/json`: the stored document. Before the first save: `{"version":1,"bookmarks":[]}`. |
| `PUT` | JSON object, at most 64 KiB, with `Content-Length` | `200 ok` on success. The file is replaced atomically (temporary file, then rename). |
| `OPTIONS` | — | `200`: CORS preflight response. No token required. |

The proxy treats the document as opaque; its schema belongs to the UI.

## Probes

Unauthenticated, plain-text responses.

| Path | `200` body | Other responses |
|---|---|---|
| `/healthz` | `ok` | — |
| `/readyz` | `ok` | `503 unavailable` when `MAX_CONNECTIONS` relays are open |
| `/startupz` | `ok` | — |

## Error responses

Rejected requests receive a plain-text HTTP error and a line in the proxy's
stderr log of the form `[<peer>] reject <status>: <reason>`. Browsers cannot read
the body of a failed WebSocket handshake, so the log is the place to look.

| Status | Body | Cause |
|---|---|---|
| `400` | `host and port query parameters are required` | `/connect` without valid `host` and `port` |
| `400` | `host must be an IP address` | `/connect` `host` is not an IP literal |
| `400` | `bad request` | Malformed HTTP request |
| `400` | `body must be a JSON object` | `PUT /bookmarks` body is not a JSON object |
| `401` | `unauthorized` | Missing or wrong token |
| `403` | `origin not allowed` | `Origin` not in `ALLOWED_ORIGIN` |
| `403` | `target is not in an allowed subnet` | `/connect` target outside `ALLOWED_SUBNETS` |
| `404` | `not found` | Unknown path, or `/bookmarks` with `BOOKMARKS_PATH` unset |
| `405` | `method not allowed` | Wrong HTTP method |
| `408` | `request head not received in time` | Request head (or `PUT /bookmarks` body) not received within 10 s |
| `411` | — | `PUT /bookmarks` without `Content-Length` |
| `413` | — | `PUT /bookmarks` body over 64 KiB |
| `426` | `expected a websocket upgrade` | Relay endpoint requested without a WebSocket upgrade |
| `500` | `failed to read bookmarks` / write error | `BOOKMARKS_PATH` not readable or writable |
| `502` | `upstream connection failed: <error>` | TCP connection to the device or `adb` server failed |
| `503` | `too many connections` | `MAX_CONNECTIONS` reached |

## Connection limits and timeouts

| Limit | Value |
|---|---|
| Time to deliver the request head (and `/bookmarks` body) | 10 s |
| Server ping interval on open relays | 30 s |
| Idle timeout: relay closed after no client traffic (including Pong) | 60 s |
| Maximum WebSocket message / frame size | 4 MiB |
| Maximum `/bookmarks` document | 64 KiB |

On `SIGTERM` or `SIGINT` the proxy stops accepting connections, stops the
`adb` server it started (if any), and exits. Open relays end with the process.

## Related

- [Proxy configuration reference](./proxy-configuration.md)
- [How to troubleshoot connection problems](../how-to/troubleshoot-connections.md)
