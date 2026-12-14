# How to put the app behind TLS

This guide shows you how to serve the web UI and the proxy over HTTPS with a
reverse proxy you already run. Neither component handles TLS itself. If you are
starting from scratch, [How to self-host with Docker
Compose](./self-host-docker.md) sets all of this up for you with Caddy.

Two layouts work. Pick one:

- **One hostname** (recommended): the reverse proxy serves the UI's files and
  forwards `/connect`, `/adb-server` and `/bookmarks` to the proxy. The proxy
  URL in the UI is `wss://<same host>`.
- **Two hostnames:** one for the UI, one for the proxy. The proxy URL is
  `wss://<proxy host>`.

In both cases, bind the proxy to localhost (`LISTEN_ADDR=127.0.0.1:8081`) so it
is only reachable through the reverse proxy.

## Caddy

One hostname:

```caddyfile
adm.example.com {
	@proxy path /connect /adb-server /bookmarks
	reverse_proxy @proxy 127.0.0.1:8081

	root * /srv/adm          # the contents of web/dist
	file_server
}
```

Two hostnames:

```caddyfile
adm.example.com {
	root * /srv/adm
	file_server
}

adm-proxy.example.com {
	reverse_proxy 127.0.0.1:8081
}
```

Caddy forwards WebSocket upgrades without extra configuration.

## nginx

One hostname (certificate directives omitted):

```nginx
server {
    listen 443 ssl;
    server_name adm.example.com;

    root /srv/adm;            # the contents of web/dist

    location ~ ^/(connect|adb-server|bookmarks)$ {
        proxy_pass http://127.0.0.1:8081;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header Host $host;
        proxy_read_timeout 1h;
    }
}

# in the http {} block:
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}
```

Without the `Upgrade`/`Connection` headers the proxy answers
`426 Upgrade Required`. Raise `proxy_read_timeout` above the proxy's 60-second
idle limit, or nginx may close quiet connections first.

## Restricting origins

Set `ALLOWED_ORIGIN` on the proxy to the origin the UI is served from: the UI's
hostname with **two hostnames**, or the shared one with **one hostname**:

```bash
ALLOWED_ORIGIN=https://adm.example.com
```

With one hostname and a proxy from release 3.0.2 or earlier, leave
`ALLOWED_ORIGIN` unset instead: those releases reject the favorites request,
which browsers send without an `Origin` header. See the
[configuration reference](../reference/proxy-configuration.md#notes-on-allowed_origin).

## Keep the token out of logs

The UI sends the token in a WebSocket header, not the URL. If any other client
uses the `?token=` query parameter, scrub `token=` from your reverse proxy's
access logs.

## Verify

Open the UI over `https://`, enter the `wss://` proxy URL and token, and connect
a device. If it fails, check the proxy's log, then see
[How to troubleshoot connection problems](./troubleshoot-connections.md).

## Related

- [Proxy HTTP API reference](../reference/proxy-api.md)
- [About security](../explanation/security.md)
