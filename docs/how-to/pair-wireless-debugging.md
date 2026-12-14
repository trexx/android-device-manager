# How to pair a device with Wireless debugging

This guide shows you how to connect an Android 11+ device over Wi-Fi with no
cable, using **ADB server** mode. Pairing is done by the `adb` server that runs
alongside the proxy; the browser never handles the pairing keys.

## Before you begin

- A proxy with an `adb` server, on the same network as the device. The proxy's
  Docker image includes one; run it with `--network host` so the server can
  reach the device. See [How to self-host with Docker
  Compose](./self-host-docker.md).
- The **Proxy URL** and **Auth token** filled in on the landing page.
- The device and the proxy host on the same Wi-Fi network.

## Pair once

1. In the **ADB server** section, click **Connect to server**. The section
   lists the server's devices; it may say *No devices. Pair or connect one
   below.*
2. On the device, open Developer options → **Wireless debugging**, turn it on,
   and tap **Pair device with pairing code**. Leave this screen open.
3. In the app, expand **Pair / connect a device**. Under **Pair (Android 11+
   wireless debugging)**, enter the IP address, the **pair port** and the
   six-digit **code** shown on the device, and click **Pair**.

The device closes its pairing dialog and lists the server under *Paired
devices*.

## Connect

4. On the device's **Wireless debugging** screen, note the IP address and port
   at the top. This *connect port* is different from the pair port, and it
   changes each time Wireless debugging is turned on.
5. Under **Connect (wireless connect port, or tcpip)**, enter that IP and port
   and click **Connect**.
6. The device appears in the server's list with state `device`. Click its
   **Connect** button to open its panels.

Next time, only steps 4–6 are needed — as long as the adb server keeps its key.
If you run the proxy in Docker, mount a volume on `/home/nonroot/.android`, or
every restart forgets all pairings.

## Variations

- **Devices attached to the proxy host by USB** appear in the server's list
  without pairing; click **Connect**.
- **A plain `adb tcpip` port** can also be connected through the server: enter
  its IP and port under **Connect**.
- **To reconnect with one click**, use **☆ Save** next to **Connect**. See
  [How to save devices as favorites](./save-favorites.md).

## Related

- [How to troubleshoot connection problems](./troubleshoot-connections.md)
- [About connection modes](../explanation/connection-modes.md)
- [About security](../explanation/security.md) — why the `/adb-server` token
  deserves extra care
