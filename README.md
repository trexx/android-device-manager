# Android Device Manager

Manage Android devices from your web browser — no app to install on the phone,
no desktop software required.

![Android Device Manager mirroring a phone's screen](docs/images/overview.png)

Plug a phone in over USB, or reach it over your network, and you get:

- **Device info** — model, Android version, battery, storage, and screen
  resolution at a glance.
- **Shell** — a full interactive terminal on the device.
- **Files** — browse, download, upload (drag and drop), and delete.
- **Apps** — search installed apps, install APKs, disable, force-stop, clear
  data, and uninstall.
- **Logcat** — the live system log, colour-coded and filterable.
- **Screen** — mirror the display and control it with mouse and keyboard.

Connect several devices at once, over any mix of USB, Wi-Fi, and Android 11+
**Wireless debugging**. Each gets its own tab, and sessions keep running while
you switch between them.

<table>
  <tr>
    <td><img src="docs/images/files.png" alt="Files panel"></td>
    <td><img src="docs/images/apps.png" alt="Apps panel"></td>
  </tr>
  <tr>
    <td><img src="docs/images/logcat.png" alt="Logcat panel"></td>
    <td><img src="docs/images/shell.png" alt="Shell panel"></td>
  </tr>
</table>

## Try it

You need Google Chrome or Microsoft Edge, [Node.js](https://nodejs.org) 22, and
an Android phone with USB debugging turned on.

```bash
git clone https://github.com/trexx/android-device-manager.git
cd android-device-manager/web
npm install && npm run dev
```

Open <http://localhost:5173>, plug in the phone, and click **Connect via USB**.

The [first tutorial](docs/tutorials/first-session-usb.md) walks you through
this step by step.

## Host it yourself

Ready-made images are published for every release:

- `ghcr.io/trexx/android-device-manager-web` — the web UI
- `ghcr.io/trexx/android-device-manager-proxy` — the network proxy, with `adb`
  built in for wireless pairing

[How to self-host with Docker Compose](docs/how-to/self-host-docker.md) sets up
both behind HTTPS in a few minutes.

## Documentation

The documentation lives in [`docs/`](docs/README.md) and is also published as the
[wiki](https://github.com/trexx/android-device-manager/wiki).

- **[Tutorials](docs/tutorials/README.md)** — start here if you're new.
- **[How-to guides](docs/how-to/README.md)** — connect devices, manage apps,
  deploy.
- **[Reference](docs/reference/README.md)** — panels, requirements, proxy
  settings and API.
- **[Explanation](docs/explanation/README.md)** — architecture, connection
  modes, security.

## Privacy and security

Over USB, everything happens in your browser; nothing is sent to a server. The
key your phone trusts is created in your browser and never leaves it. Network
access goes only through a proxy you run, which requires a secret token and
refuses to connect anywhere outside your private network ranges. Read
[About security](docs/explanation/security.md) for the details.

## Built with

[Tango (ya-webadb)](https://github.com/yume-chan/ya-webadb) for ADB in the
browser, [scrcpy](https://github.com/Genymobile/scrcpy) for screen mirroring,
[xterm.js](https://xtermjs.org) for the terminal, and React. The proxy is
written in Rust.

## Contributing

See the [development reference](docs/reference/development.md) and the
[implementation notes](docs/explanation/implementation-notes.md).
