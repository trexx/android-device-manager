# How to troubleshoot connection problems

This guide helps you find out why a device won't connect and fix it. Start with
the section for the connection mode you are using.

## USB

| Symptom | Fix |
|---|---|
| The USB section says *WebUSB is unavailable here* | Use a Chromium-based browser, over `https://` or `http://localhost`. |
| The device isn't listed in the chooser | Use a data-capable cable, unlock the device, check USB debugging is on. On Linux, make sure your user may access the device (udev rules, `plugdev` group). |
| "Unable to claim interface" / access denied | Another program holds the device. Run `adb kill-server`; close Android Studio, scrcpy and other ADB tools. |
| Connected, then immediately disconnected | The device was asked to authorize and the prompt was dismissed. Reconnect and tap **Allow**. |

## Network and ADB server

For anything that goes through the proxy, **the proxy's log is the first place
to look.** The browser cannot see why a WebSocket handshake failed, but the
proxy logs every rejection:

```
[203.0.113.7:51544] reject 403 Forbidden: target is not in an allowed subnet
```

With Docker: `docker logs <container>`. Match the status to the fix below.

| Proxy log | Fix |
|---|---|
| *(nothing logged)* | The browser isn't reaching the proxy. Check the **Proxy URL**: host, port, and `wss://` for an `https://` page. Check firewalls and the reverse proxy in front. |
| `401 Unauthorized` | The **Auth token** doesn't match `AUTH_TOKEN`. Re-enter it. |
| `403 … origin not allowed` | Add the UI's exact origin (scheme, host, port) to `ALLOWED_ORIGIN`. |
| `403 … target is not in an allowed subnet` | Add the device's network to `ALLOWED_SUBNETS`. |
| `400 … host must be an IP address` | Enter an IP address, not a hostname. |
| `502 … upstream connection failed` | The proxy can't reach the device (Network) or the adb server (ADB server). See below. |
| `503 … too many connections` | Raise `MAX_CONNECTIONS`, or close devices and mirror sessions you aren't using. |
| `426 Upgrade Required` | A reverse proxy in front is not passing WebSocket upgrades through. Enable WebSocket support there. |

### "Upstream connection failed" in Network mode

- The ADB port is closed: `adb tcpip` was reset by a reboot. Run it again.
- The device's IP changed. Check it on the device.
- The proxy host can't route to the device. From the proxy host, test with
  `nc -vz <device-ip> 5555`.

### "Upstream connection failed" in ADB-server mode

The proxy can't reach `ADB_SERVER_ADDR`. Check the proxy's start-up log for
`warning: could not start adb server`. If you run an external server, set
`START_ADB_SERVER=0` and point `ADB_SERVER_ADDR` at it.

### Pairing or wireless connect fails

- The device and the proxy host must be on the same network, and a Docker proxy
  needs `--network host`.
- The pairing code and pair port expire when the pairing dialog closes; start
  again from **Pair device with pairing code**.
- The connect port is not the pair port, and it changes each time Wireless
  debugging is turned on. Read it again from the Wireless debugging screen.
- Pairings vanish after a container restart if `/home/nonroot/.android` is not
  on a volume.

## Every connection asks to authorize again

The browser's key lives in the site's storage. It is lost when you clear site
data, use a private window, or open the app from a different address (each
origin has its own key). Use one stable URL for the app.

## Related

- [Proxy HTTP API reference — error responses](../reference/proxy-api.md#error-responses)
- [Proxy configuration reference](../reference/proxy-configuration.md)
- [About security](../explanation/security.md)
