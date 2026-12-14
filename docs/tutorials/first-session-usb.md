# Your first session: explore a phone over USB

In this tutorial we will run Android Device Manager on your computer, plug in an
Android phone, and use each panel in turn: we'll read the phone's details, run a
command on it, download a file, watch its log, and finally control its screen
from the browser.

It takes about 20 minutes. Nothing we do changes anything on the phone.

> **Before you start**, you need:
>
> - a computer with **Google Chrome** or **Microsoft Edge**, and
>   [Node.js](https://nodejs.org) 22 or later;
> - an Android phone or tablet and a USB cable that carries data (the one that
>   came with the phone is ideal).

## Step 1 — Start the app

Open a terminal and run:

```bash
git clone https://github.com/trexx/android-device-manager.git
cd android-device-manager/web
npm install
npm run dev
```

`npm install` takes a minute or two. When `npm run dev` is ready it prints:

```
  VITE v8.x  ready in 300 ms

  ➜  Local:   http://localhost:5173/
```

Open **http://localhost:5173** in Chrome or Edge. You should see the landing
page, with sections for **Proxy**, **USB**, **Network** and **ADB server**, and
*No devices connected* below them:

![The landing page with no devices connected](../images/landing.png)

Leave the terminal running for the rest of the tutorial.

## Step 2 — Turn on USB debugging

On the phone:

1. Open **Settings → About phone** and tap **Build number** seven times. The
   phone says *You are now a developer!* (It may ask for your PIN.)
2. Go back to **Settings → System → Developer options** and turn on **USB
   debugging**. Confirm with **OK**.

The exact menu names vary a little between manufacturers; search Settings for
"build number" and "USB debugging" if you can't find them.

## Step 3 — Connect the phone

Plug the phone into the computer. If the computer has the `adb` tool installed,
run `adb kill-server` first — otherwise you can skip that.

In the browser, click **Connect via USB**. A small window lists USB devices;
choose your phone and click **Connect**.

Now look at the phone. It shows **Allow USB debugging?** with a key
fingerprint. Tick **Always allow from this computer** and tap **Allow**.

A tab with your phone's name appears below the connection sections, and the
**Device Info** panel opens:

![Device Info for a connected phone](../images/device-info.png)

Notice the green dot on the device's tab: that phone is connected and ready.

> If the chooser doesn't list your phone, unlock the phone and try a different
> cable or USB port. If the browser says it can't claim the device, something
> else is using it — run `adb kill-server` and click **Connect via USB** again.

## Step 4 — Run a command

Click the **Shell** tab. A terminal opens with a prompt that ends in `$`. This
is a shell running *on the phone*.

Type this and press Enter:

```bash
getprop ro.product.model
```

The phone answers with its model name — the same one Device Info showed. Now
try:

```bash
ls /sdcard
```

You'll see the folders of the phone's shared storage, such as `DCIM`,
`Download` and `Pictures`:

![The Shell panel after running a few commands](../images/shell.png)

## Step 5 — Download a file

Click the **Files** tab. It opens in `/sdcard`, the folder we just listed.
Click **Download** to open that folder:

![The Files panel showing the Download folder](../images/files.png)

Pick any file and click its **↓** button. Chrome asks where to save it; choose a
location and the file is copied from the phone to your computer.

Notice the breadcrumb at the top (`/ sdcard / Download`). Click **sdcard** in it
to go back up.

## Step 6 — Watch the log

Click the **Logcat** tab. Lines start scrolling immediately: this is the phone's
system log, live. Each line has a time, a process id, a coloured level letter,
and a tag.

Now pick up the phone and open any app. You'll see a burst of new lines as the
app starts.

To quiet things down, set **Min level** to **Warn**. Only warnings (yellow) and
errors (red) remain:

![The Logcat panel streaming log lines](../images/logcat.png)

## Step 7 — Control the screen

Click the **Screen** tab and then **Start**. After a moment the phone's screen
appears in the browser:

![The Screen panel mirroring the phone](../images/screen-mirror.png)

Click **Home** — the phone goes to its home screen, and so does the picture.
Now click on an app icon in the picture: the app opens on the phone. Click
**Back** to return.

Click **Stop** when you're done.

## Step 8 — Disconnect

Click the **×** on the device's tab. The panels close and the landing page says
*No devices connected* again. You can now unplug the phone.

Next time you open the app in this browser, the phone appears under
**Previously authorized:** in the USB section, and connects without asking
again.

## What you have done

You ran Android Device Manager locally, connected a phone over USB, and used
every panel: you read the phone's details, ran shell commands, copied a file,
filtered the live log, and operated the phone from its mirrored screen.

Where to go next:

- To manage a phone without a cable, continue with
  [Go wireless](./go-wireless.md).
- For specific jobs, such as installing an APK, see the
  [how-to guides](../how-to/README.md).
- To understand what happened when you clicked **Allow**, read
  [About security](../explanation/security.md).
