# --- Build stage ---------------------------------------------------------
# Pinned to -bookworm (not the floating `rust:1-slim`, which tracks whatever
# Debian release is current upstream) so the builder's glibc never gets ahead
# of the distroless runtime stage's — distroless/cc-debian12 is bookworm-based
# (glibc 2.36); a binary built against a newer glibc (e.g. trixie's 2.39)
# fails to start there with "version `GLIBC_2.39' not found".
FROM rust:1-slim-bookworm@sha256:47145dcd375f5f2a29b245a79009b5a341c6001cf42e9bff5f5e5ab9f4abf16a AS builder
WORKDIR /app

# Cache dependencies separately from source for faster rebuilds.
COPY Cargo.toml Cargo.lock ./
RUN mkdir src && echo 'fn main() {}' > src/main.rs && \
    cargo build --release && \
    rm -rf src

COPY src ./src
# Touch so cargo rebuilds the real binary (the cached dummy is newer otherwise).
RUN touch src/main.rs && cargo build --release

# --- adb stage -------------------------------------------------------------
# Fetches a checksum-pinned `adb` binary from Google's official platform-tools
# release, isolated in its own stage so the curl/unzip/apt tooling used to get
# it never ends up in the runtime image — only the extracted binary is copied
# out below.
FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c AS adb-fetch

# Pinned platform-tools release. Both ARGs matter: the version picks the
# per-version archive (the same `platform-tools_r<version>-linux.zip` URLs that
# `sdkmanager` reads from Google's repository manifest,
# https://dl.google.com/android/repository/repository2-3.xml), and the SHA256
# is verified against what was downloaded, so the build fails if Google ever
# serves different bytes than what was last vetted. We don't use the
# "-latest" URL: its bytes change with every Google release, which broke the
# build on each new release instead of only on a deliberate bump.
# To bump: pick a version from the manifest above, download
# https://dl.google.com/android/repository/platform-tools_r<version>-linux.zip,
# run `sha256sum` on it, update both ARGs below, and confirm the new
# `adb --version`. No Renovate tracking — see .github/renovate.json's scrcpy
# entry for why (no datasource exists for platform-tools releases).
ARG PLATFORM_TOOLS_VERSION=37.0.1
ARG PLATFORM_TOOLS_SHA256=d230f13842f60f782a8645f9c813f8f845bf36089ea7289f28c48f17979313f1

# We fetch Google's official platform-tools zip instead of Debian's
# `android-tools-adb` package: distro packages lag Google's releases by years,
# and bookworm's adb predates `host:pair` (added in platform-tools 30.0.0
# alongside Android 11 wireless debugging) — pairing fails with "unknown host
# service" against a pre-30.0.0 adb (reproduced with Debian's package, v29.0.6).
# pipefail: a failed checksum must fail the RUN, not just the last command of the pipe.
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates unzip \
    && curl -fsSL -o /tmp/platform-tools.zip \
       "https://dl.google.com/android/repository/platform-tools_r${PLATFORM_TOOLS_VERSION}-linux.zip" \
    && echo "${PLATFORM_TOOLS_SHA256}  /tmp/platform-tools.zip" | sha256sum -c - \
    && unzip -p /tmp/platform-tools.zip platform-tools/adb > /usr/local/bin/adb \
    && chmod +x /usr/local/bin/adb \
    && /usr/local/bin/adb --version

# --- Runtime stage -------------------------------------------------------
# distroless/cc ships glibc + libgcc — what a prebuilt `adb` and our
# mostly-static Rust binary both need — and nothing else: no shell, no apt, no
# coreutils. That's why there's no docker-entrypoint.sh: the "start adb
# server" step now lives in main.rs (see `maybe_start_adb_server`), so the
# container never needs a shell to boot. The `:nonroot` variant runs as uid
# 65532 with HOME=/home/nonroot; anything mounted for adb keys or bookmarks
# must be writable by that uid.
FROM gcr.io/distroless/cc-debian12:nonroot@sha256:9dac0a79194e45a7da0158a9c6da57b217585af0786db3845d1f0ec1a0dd182f

# `adb` is needed for ADB-server mode (the /adb-server endpoint relays to a local
# adb server that does USB, mDNS discovery, and Android 11+ wireless pairing).
# The direct /connect relay doesn't need it. TLS is intentionally out of the
# binary — front it with Caddy/nginx for wss://.
COPY --from=adb-fetch /usr/local/bin/adb /usr/local/bin/adb
COPY --from=builder /app/target/release/adb-ws-proxy /usr/local/bin/adb-ws-proxy

# Defaults; AUTH_TOKEN is required at runtime. Override ALLOWED_SUBNETS,
# MAX_CONNECTIONS, ADB_SERVER_ADDR as needed. adb stores its keys under
# $HOME/.android. Set BOOKMARKS_PATH (e.g. /data/bookmarks.json, on a volume)
# to enable the /bookmarks favorites store. Set START_ADB_SERVER=0 to skip
# starting the in-container adb server (e.g. when ADB_SERVER_ADDR points at an
# external one).
ENV LISTEN_ADDR=0.0.0.0:8080 \
    HOME=/home/nonroot \
    PATH=/usr/local/bin:/usr/bin:/bin
EXPOSE 8080

# adb-ws-proxy starts a local adb server (for /adb-server mode) itself before
# serving, stops it again on SIGTERM, and exits promptly (`--init` is still
# worth adding so the adb daemon gets reaped if it dies on its own). For
# ADB-server mode the container needs LAN line-of-sight to devices (e.g.
# `--network host`) and a volume on /home/nonroot/.android to persist pairing
# keys.
ENTRYPOINT ["/usr/local/bin/adb-ws-proxy"]
