# How to connect a device over USB

This guide shows you how to connect an Android device to Android Device Manager
with a cable, straight from the browser. No proxy is involved.

## Before you begin

- A Chromium-based browser (Chrome, Edge, Brave, …).
- The app open over `https://`, or `http://localhost` if you run it yourself.
- **USB debugging** enabled on the device (Settings → About phone → tap
  *Build number* seven times, then Settings → System → Developer options).

## Steps

1. If the `adb` tool is installed on this computer, stop its server so it
   releases the device:

   ```bash
   adb kill-server
   ```

   Only one program can hold a device's USB interface at a time. Some IDEs
   (Android Studio) restart the server on their own; close them too.

2. Plug in the device and click **Connect via USB**.
3. Choose the device in the browser's chooser and click **Connect**.
4. The first time this browser connects, the device shows **Allow USB
   debugging?**. Tick **Always allow from this computer** and tap **Allow**.

The device appears as a tab below the connection sections, and its panels open.

## Reconnecting

Devices this browser has already been allowed to use are listed under
**Previously authorized:** in the USB section. Click one to reconnect without
the chooser.

## If it doesn't work

- **The device isn't in the chooser:** check the cable carries data, unlock the
  device, and set its USB mode to *File transfer* if asked.
- **"Unable to claim interface" or similar:** something else holds the device.
  Run `adb kill-server` again and close other ADB tools.
- **The prompt never appears on the device:** unplug, revoke USB debugging
  authorizations in Developer options, plug back in, and try again.

See [How to troubleshoot connection problems](./troubleshoot-connections.md) for
more.

## Related

- [Requirements](../reference/requirements.md)
- [About connection modes](../explanation/connection-modes.md)
