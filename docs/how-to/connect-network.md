# How to connect to a device over the network

This guide shows you how to reach a device's ADB port over your network,
through the proxy (**Network** mode). Use it for devices that stay powered on —
test devices, kiosks, TV boxes, emulators. For cable-free access to an
Android 11+ phone, [pair it with Wireless debugging](./pair-wireless-debugging.md)
instead.

## Before you begin

- A running proxy that can reach the device. See
  [How to self-host with Docker Compose](./self-host-docker.md) or
  [How to run from source](./run-from-source.md).
- The device's IP address must be inside the proxy's `ALLOWED_SUBNETS` (by
  default, any private address).
- A way to run `adb` against the device once, usually over USB.

## Steps

1. Open a plain ADB port on the device. With the device attached to a computer
   that has `adb`:

   ```bash
   adb tcpip 5555
   ```

   For an emulator or a device with ADB-over-network in its settings, enable
   that instead and note the port.

2. Find the device's IP address (Settings → About phone → Status, or
   `adb shell ip -f inet addr show wlan0`). You can unplug the cable now.
3. In the **Proxy** section, enter the **Proxy URL** (`wss://…`, or
   `ws://localhost:8080` for a local proxy) and the **Auth token**. They are
   saved in this browser.
4. In the **Network** section, enter the **Device IP** and **Port**, then click
   **Connect**.
5. If the device shows **Allow USB debugging?**, tick **Always allow** and tap
   **Allow**. This happens once per browser.

## Keeping it working

`adb tcpip` lasts until the device reboots. After a reboot, repeat step 1. To
reconnect without retyping the address, [save it as a
favorite](./save-favorites.md).

## Related

- [How to troubleshoot connection problems](./troubleshoot-connections.md)
- [Proxy configuration reference](../reference/proxy-configuration.md)
- [About connection modes](../explanation/connection-modes.md)
