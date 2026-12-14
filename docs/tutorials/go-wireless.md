# Go wireless: manage a phone over Wi-Fi

In this tutorial we will start the proxy, pair a phone with it using Android's
**Wireless debugging**, and open the phone's panels without any cable.

It takes about 15 minutes.

> **Before you start**, you need:
>
> - to have finished [Your first session](./first-session-usb.md), with the app
>   still running at `http://localhost:5173`;
> - a **Linux** computer with [Docker](https://docs.docker.com/engine/install/)
>   — the same computer that runs the app;
> - a phone with **Android 11 or later**, on the same Wi-Fi network as the
>   computer, with Developer options already turned on.

## Step 1 — Start the proxy

In a new terminal, run:

```bash
docker run --rm --network host --init \
  -e AUTH_TOKEN=tutorial-secret \
  -v adm-adb-keys:/home/nonroot/.android \
  ghcr.io/trexx/android-device-manager-proxy:3.0.2
```

After a few seconds it prints:

```
adb-ws-proxy listening on 0.0.0.0:8080
  max connections: 20
  ...
```

The proxy is now waiting on port 8080, with its own `adb` server inside.
Leave this terminal running; it will log each connection we make.

## Step 2 — Tell the app about the proxy

In the browser, in the **Proxy** section:

- **Proxy URL:** `ws://localhost:8080`
- **Auth token:** `tutorial-secret`

Now, in the **ADB server** section, click **Connect to server**.

The section changes: it shows *No devices. Pair or connect one below.*, a
**Disconnect** button, and a **Pair / connect a device** link. The app is now
talking to the adb server inside the proxy.

> If the button shows an error instead, check the proxy's terminal. A line with
> `reject 401` means the token doesn't match; retype `tutorial-secret`.

## Step 3 — Pair the phone

On the phone, open **Settings → System → Developer options → Wireless
debugging**. Turn it on and tap **Allow**. Then tap **Pair device with pairing
code**.

The phone shows a six-digit **Wi-Fi pairing code** and an **IP address & Port**,
for example `192.168.1.42:37115`. Keep this screen open.

In the browser, click **Pair / connect a device**. Under **Pair (Android 11+
wireless debugging)**, fill in:

- the IP address (`192.168.1.42` in our example),
- the port, in the **pair port** box (`37115`),
- the six-digit code, in the **code** box,

and click **Pair**.

The pairing dialog on the phone closes by itself, and under **Paired devices**
the phone now lists the proxy's adb server.

> If the pairing fails, the code may have expired. Tap **Pair device with
> pairing code** again and use the new code and port.

## Step 4 — Connect

Look at the top of the phone's **Wireless debugging** screen. It shows another
**IP address & Port**, for example `192.168.1.42:41827`. Notice that this port
is *different* from the pairing port — this one is for connecting.

In the browser, under **Connect (wireless connect port, or tcpip)**, enter that
IP address and port and click **Connect**.

Your phone appears in the ADB server's list, with its model name and the state
`device`. Click its **Connect** button.

A tab for the phone opens, exactly as it did over USB, with **Device Info**
showing. Unlike last time, the phone didn't ask you to allow anything: it
already trusts the adb server from the pairing.

## Step 5 — Use it without a cable

Try the panels again — they work just as they did over USB. Open **Screen** and
click **Start**: the phone's screen appears, now streamed over Wi-Fi.

Walk to the other side of the room with the phone. As long as it stays on the
same Wi-Fi network, the browser keeps working.

Look at the proxy's terminal: each panel you open adds `relay open` lines.
Every ADB stream travels through the proxy as its own connection.

## Step 6 — Tidy up

Click the **×** on the device's tab, then **Disconnect** in the ADB server
section. Stop the proxy with Ctrl+C in its terminal.

The `adm-adb-keys` volume kept the adb server's key, so next time you start the
proxy with the same command you can skip pairing: go straight to Step 4 (the
connect port will be different).

## What you have done

You started the proxy with its built-in adb server, paired a phone using
Android's Wireless debugging, and managed it entirely over Wi-Fi.

Where to go next:

- To run this permanently, over HTTPS, see
  [How to self-host with Docker Compose](../how-to/self-host-docker.md).
- To reconnect with one click, see
  [How to save devices as favorites](../how-to/save-favorites.md).
- To understand why wireless needs the adb server, read
  [About connection modes](../explanation/connection-modes.md).
