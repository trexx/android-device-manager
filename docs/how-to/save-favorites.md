# How to save devices as favorites

This guide shows you how to keep a list of network devices you can reconnect to
with one click, shared by every browser that uses the same proxy.

Favorites are stored by the proxy, not in the browser, so the feature appears
only when the proxy has somewhere to keep them.

## Enable favorites on the proxy

Set `BOOKMARKS_PATH` to a file in a writable directory and restart the proxy.
With Docker, the simplest place is the volume that already holds the adb keys:

```bash
docker run --network host --init \
  -e AUTH_TOKEN=change-me \
  -e BOOKMARKS_PATH=/home/nonroot/.android/bookmarks.json \
  -v adb-keys:/home/nonroot/.android \
  ghcr.io/trexx/android-device-manager-proxy:3.0.2
```

Once the proxy URL and token are entered in the UI, a **Favorites** section
appears on the landing page.

## Save a device

- **Network (direct) device:** connect it in the **Network** section, then click
  **☆ Save** under **Connect**.
- **Wireless (ADB server) device:** enter its IP and connect port under
  **Pair / connect a device → Connect**, then click **☆ Save**.

Enter a name when asked.

## Use and manage favorites

In the **Favorites** section, each entry shows its name, address and kind
(`DIRECT` or `WIRELESS`):

![The connection sections with one saved favorite](../images/connection-sections.png)

- **Connect** opens the device. It shows **Added** while the device is open.
- **✎** renames the entry.
- **✕** removes it.

A wireless favorite goes through the adb server directly; you don't need to
click **Connect to server** first.

A wireless device's connect port changes whenever Wireless debugging is
restarted on the device. If **Connect** fails, remove the entry and save it
again with the new port.

## Related

- [Proxy configuration reference](../reference/proxy-configuration.md#environment-variables)
- [Proxy HTTP API reference](../reference/proxy-api.md#get-put-bookmarks)
