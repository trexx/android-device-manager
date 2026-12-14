# How to mirror and control the screen

This guide shows you how to see a device's screen in the browser and operate it
with your mouse and keyboard, using the **Screen** panel.

## Before you begin

A Chromium-based browser (version 94 or later). Mirroring works over every
connection mode.

## Start mirroring

1. Open **Screen**.
2. Choose settings to suit the connection:
   - On USB or a fast local network, **1080p** or **Full** with **8 Mbps**
     gives the sharpest picture.
   - Over Wi-Fi or a remote link, **720p** with **2–4 Mbps** stays smooth.
   - Leave **Codec** on `h264` unless you have a reason to change it; every
     device supports it. `h265` and `av1` save bandwidth on devices that can
     encode them.
3. Click **Start**. The picture appears within a few seconds.

If start fails with an encoder error, the device can't produce the chosen codec;
pick `h264`.

## Operate the device

- **Tap and swipe:** click or drag on the picture.
- **Type:** click the picture once to focus it, then type.
- **Navigation and hardware keys:** use **Back**, **Home**, **Recents**,
  **Vol−**, **Vol+** and **Power**.
- **Rotate** turns the device's display.
- **Screenshot** saves the current frame as a PNG on your computer.

Click **Stop** when you're done. Switching to another panel or device leaves the
session running, paused, and it resumes when you return.

## If the picture stays black

- Wake and unlock the device; a sleeping screen mirrors as black.
- Some apps (banking, DRM video) block capture; their windows appear black.
- Over the proxy, each mirror session opens extra relay connections. If other
  devices start failing, raise the proxy's `MAX_CONNECTIONS`.

## Related

- [Feature panels reference — Screen](../reference/feature-panels.md#screen)
