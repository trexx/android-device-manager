# How to self-host with Docker Compose

This guide shows you how to run your own Android Device Manager on a Linux
machine with Docker: the web UI and the proxy behind one HTTPS address, with
favorites and wireless pairing kept across restarts.

The result is a single site, for example `https://adm.example.com`, where
[Caddy](https://caddyserver.com) serves the UI and forwards the proxy's
endpoints (`/connect`, `/adb-server`, `/bookmarks`) to the proxy. Because both
share one origin, there is only one certificate and one URL to remember.

## Before you begin

- A Linux host with Docker Engine and Compose v2.17 or later, on the same
  network as your devices (required for wireless pairing).
- Ports 80 and 443 free on that host.
- A hostname for the site. Either a public DNS name pointing at the host (Caddy
  then gets a trusted certificate automatically), or a LAN-only name such as
  `adm.home.arpa` (see [LAN-only certificates](#lan-only-certificates)).

HTTPS is not optional: browsers only allow USB access and the cryptography that
direct network connections need on secure pages.

## Steps

1. Create a directory and, in it, a file called `.env`. Generate a long random
   token, for example with `openssl rand -hex 32`:

   ```ini
   ADM_HOST=adm.example.com
   AUTH_TOKEN=paste-a-long-random-token-here
   ```

2. Create `Caddyfile`:

   ```caddyfile
   {$ADM_HOST} {
   	@proxy path /connect /adb-server /bookmarks
   	reverse_proxy @proxy 127.0.0.1:8081

   	root * /srv
   	file_server
   }
   ```

3. Create `compose.yaml`. Replace `3.0.2` with the
   [latest release](https://github.com/trexx/android-device-manager/tags):

   ```yaml
   services:
     proxy:
       image: ghcr.io/trexx/android-device-manager-proxy:3.0.2
       network_mode: host          # LAN + mDNS reach for the bundled adb server
       init: true
       restart: unless-stopped
       environment:
         AUTH_TOKEN: ${AUTH_TOKEN:?set AUTH_TOKEN in .env}
         LISTEN_ADDR: 127.0.0.1:8081
         BOOKMARKS_PATH: /home/nonroot/.android/bookmarks.json
       volumes:
         - adb-keys:/home/nonroot/.android

     web:
       build:
         dockerfile_inline: |
           FROM caddy:2
           COPY --from=ghcr.io/trexx/android-device-manager-web:3.0.2 / /srv
       network_mode: host
       restart: unless-stopped
       environment:
         ADM_HOST: ${ADM_HOST}
       volumes:
         - ./Caddyfile:/etc/caddy/Caddyfile:ro
         - caddy-data:/data

   volumes:
     adb-keys:
     caddy-data:
   ```

   The proxy listens only on `127.0.0.1`, so it is reachable solely through
   Caddy. Leave `ALLOWED_ORIGIN` unset with proxy 3.0.2: that release rejects
   the browser's same-origin favorites requests, which carry no `Origin`
   header. With a later release you can add
   `ALLOWED_ORIGIN: https://${ADM_HOST}`. The `adb-keys` volume keeps the adb
   server's pairings and the favorites file.

4. Start it:

   ```bash
   docker compose up -d --build
   docker compose logs proxy
   ```

   The proxy log should end with its configuration, including
   `bookmarks: /home/nonroot/.android/bookmarks.json`.

5. Open `https://<ADM_HOST>` and, in the **Proxy** section, enter
   **Proxy URL** `wss://<ADM_HOST>` and your **Auth token**. A **Favorites**
   section appears once the token is accepted.

## Verify

Click **Connect to server** in the **ADB server** section. It should change to a
device list (possibly *No devices…*) with a **Disconnect** button. You can now
[pair a device](./pair-wireless-debugging.md) or [connect one over the
network](./connect-network.md).

## LAN-only certificates

If the hostname isn't publicly resolvable, Caddy can't get a public
certificate. Add `tls internal` as the first line inside the site block to use
Caddy's own certificate authority:

```caddyfile
{$ADM_HOST} {
	tls internal
	…
}
```

Browsers will warn about the certificate until you trust Caddy's root
certificate, which is in the `caddy-data` volume at
`/data/caddy/pki/authorities/local/root.crt`. Install it in your operating
system's or browser's trust store on each computer you use.

## Upgrading

Change both version numbers in `compose.yaml`, then:

```bash
docker compose up -d --build
```

Pairings and favorites live in the `adb-keys` volume and survive upgrades.

## Related

- [Docker images reference](../reference/docker-images.md)
- [Proxy configuration reference](../reference/proxy-configuration.md)
- [How to put the app behind TLS](./serve-over-tls.md) — for an existing
  reverse proxy instead of Caddy
- [About security](../explanation/security.md)
