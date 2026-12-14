# Feature panels reference

Each connected device has a tab in the device bar and its own row of panels:
**Device Info**, **Shell**, **Files**, **Apps**, **Logcat**, and **Screen**.
Panels behave identically over every connection mode.

A panel loads the first time it is opened and then keeps running while hidden,
including when another device is selected. Closing a device's tab (**×**) or
losing the connection ends all of that device's panels.

## Device Info

![Device Info panel](../images/device-info.png)

| Field | Source on the device |
|---|---|
| Manufacturer | `getprop ro.product.manufacturer` |
| Model | `getprop ro.product.model` |
| Android | `getprop ro.build.version.release` and `ro.build.version.sdk` |
| Serial | The connection's id: USB serial, `host:port`, or the adb server's serial |
| Battery | `dumpsys battery` — level and charging status |
| Storage (/data) | `df -h /data` — used, total, percentage |
| Resolution | `wm size` — physical (or override) size |

**Refresh** reads all fields again. A field whose command fails is left blank;
the others still load.

## Shell

![Shell panel](../images/shell.png)

An interactive terminal (xterm.js) attached to a pseudo-terminal on the device,
equivalent to `adb shell`. Supports colours, cursor movement, and the device
shell's own line editing and tab completion. Runs as the `shell` user. One
session per device, lasting until the device disconnects.

## Files

![Files panel](../images/files.png)

A file browser over the ADB sync protocol.

| Control | Behaviour |
|---|---|
| Breadcrumb, **Up** | Navigate to a parent directory. Starts at `/sdcard`. |
| Folder name | Open the folder. A symlink to a directory opens it. |
| File name | Download the file. A symlink to a file downloads its target. |
| **↓** | Download. Chromium shows a save dialog and streams to disk; other browsers buffer the file in memory first. |
| **×** | Delete, after confirmation. |
| **Upload**, or drop files on the list | Upload into the current directory. |
| **Refresh** | Re-read the current directory. |

Columns: name, size, permissions (octal), modification time. Directories the
`shell` user may not read show an inline error.

## Apps

![Apps panel](../images/apps.png)

| Control | Behaviour | Device command |
|---|---|---|
| Filter: **Third-party** / **System** / **All** | Choose which packages are listed | `pm list packages -3` / `-s` / (none) |
| Search | Filter the list by package name, client-side | — |
| Package row | Expand to show details | `dumpsys package <id>` |
| **Disable** / **Enable** | Toggle the package; no confirmation | `pm disable-user --user 0 <id>` / `pm enable <id>` |
| **Force stop** | Stop the app's processes | `am force-stop <id>` |
| **Clear data** | Erase the app's data, after confirmation | `pm clear <id>` |
| **Uninstall** | Remove the app, after confirmation | `pm uninstall <id>` |
| **Install APK** | Push a local `.apk` to a temporary path and install it, replacing an existing version | `pm install -r <path>` |
| **Refresh** | Re-read the package list | — |

Details shown: version name and code, install path, first-install and
last-update times. Disabled packages carry a **DISABLED** badge. A non-zero exit
status or a `Failure [...]` line from `pm` is shown as an error.

## Logcat

![Logcat panel](../images/logcat.png)

A live stream of `logcat -v threadtime`.

| Control | Behaviour |
|---|---|
| **Min level** | Hide lines below Verbose / Debug / Info / Warn / Error / Fatal. Display filter only; does not change the device's log level. |
| **tag** | Show only lines whose tag contains the text (case-insensitive). |
| **pid** | Show only lines from that process id. |
| **search (highlight)** | Highlight lines whose tag or message contains the text (case-insensitive). |
| **Pause** / **Resume** | Stop and restart appending lines; the stream keeps running. |
| **Clear** | Empty the view. |
| **↓ Jump to bottom** | Resume auto-scroll after scrolling up. |

Lines are colour-coded by level. The view holds the most recent 5000 lines.
Auto-scroll follows new lines and pauses while you scroll up.

## Screen

![Screen panel](../images/screen-mirror.png)

Live screen mirroring and control using scrcpy (server 4.1, bundled with the
app). Audio is not mirrored.

Settings, chosen before **Start**:

| Setting | Values | Default |
|---|---|---|
| **Resolution** (longest side) | Full, 1080p (1920), 720p (1280), 480p (800) | 720p |
| **Bitrate** | 8, 4, 2, 1 Mbps | 4 Mbps |
| **Codec** | `h264`, `h265`, `av1`, `vp8`, `vp9` | `h264` |

A codec the device cannot encode fails at start with the scrcpy server's error.

Controls while running:

| Control | Behaviour |
|---|---|
| Click / drag on the picture | Touch input |
| Keyboard, with the picture focused | Key input |
| **Back**, **Home**, **Recents** | Android navigation keys |
| **Vol−**, **Vol+**, **Power** | Hardware keys |
| **Rotate** | Rotate the device's display |
| **Screenshot** | Save the current frame as a PNG |
| **Stop** | End the session |

Video decoding pauses while the panel is hidden and resumes from the last
keyframe when it is shown. Requires WebCodecs; see
[requirements](./requirements.md).

## Related

- [How to transfer files](../how-to/transfer-files.md)
- [How to manage apps](../how-to/manage-apps.md)
- [How to find a problem in logcat](../how-to/read-logcat.md)
- [How to mirror and control the screen](../how-to/mirror-screen.md)
