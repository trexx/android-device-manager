# Docker images reference

Both images are published to the GitHub Container Registry for every release
tag (`MAJOR.MINOR.PATCH`, for example `3.0.2`). See the repository's
[tags](https://github.com/trexx/android-device-manager/tags) for available
versions.

| Image | Contents |
|---|---|
| `ghcr.io/trexx/android-device-manager-proxy` | The proxy, plus the `adb` binary |
| `ghcr.io/trexx/android-device-manager-web` | The built static site — data only |

## `android-device-manager-proxy`

| Property | Value |
|---|---|
| Base | `gcr.io/distroless/cc-debian12:nonroot` — no shell, no package manager |
| User | `nonroot`, uid/gid `65532` |
| Entrypoint | `/usr/local/bin/adb-ws-proxy` |
| Exposed port | `8080` |
| `HOME` | `/home/nonroot` |
| Bundled `adb` | `/usr/local/bin/adb`, from a checksum-pinned Google platform-tools release |
| adb key directory | `/home/nonroot/.android` |

Environment variables set by the image: `LISTEN_ADDR=0.0.0.0:8080`,
`HOME=/home/nonroot`. All other settings use the proxy's defaults; see the
[proxy configuration reference](./proxy-configuration.md). `AUTH_TOKEN` must be
supplied.

Recommended `docker run` options:

| Option | Purpose |
|---|---|
| `--network host` | Lets the bundled `adb` server reach LAN devices and mDNS (ADB-server mode) |
| `-v <volume>:/home/nonroot/.android` | Keeps the adb server's key, and therefore pairings, across restarts |
| `--init` | Reaps the `adb` daemon if it exits on its own |
| `--device /dev/bus/usb/...` | Passes USB devices to the adb server; they must be readable by uid 65532 (udev rule or `--group-add`) |

A bind-mounted directory must be writable by uid 65532; a named volume is
initialised with the right owner.

Build arguments: `PLATFORM_TOOLS_VERSION` — the platform-tools release to
bundle — and `PLATFORM_TOOLS_SHA256` — the checksum of that release's Linux
archive. Change them together; the Dockerfile comment above the `ARG`s
describes how to compute the checksum.

## `android-device-manager-web`

| Property | Value |
|---|---|
| Base | `scratch` |
| Contents | The contents of `web/dist/` at `/` (`index.html`, `assets/`, the scrcpy server) |
| Server, shell, entrypoint, ports | None |

The image cannot run on its own. Ways to use it:

- **Copy into another image:**
  ```dockerfile
  FROM caddy:2
  COPY --from=ghcr.io/trexx/android-device-manager-web:3.0.2 / /usr/share/caddy
  ```
- **Kubernetes `image` volume** (beta since Kubernetes 1.33), mounted read-only
  into a web-server container:
  ```yaml
  volumes:
    - name: site
      image:
        reference: ghcr.io/trexx/android-device-manager-web:3.0.2
        pullPolicy: IfNotPresent
  ```
- **Extract to the host:**
  ```bash
  docker create --name adm-web ghcr.io/trexx/android-device-manager-web:3.0.2 x
  docker cp adm-web:/. ./site && docker rm adm-web
  ```

## Related

- [How to self-host with Docker Compose](../how-to/self-host-docker.md)
- [How to deploy on Kubernetes](../how-to/deploy-kubernetes.md)
