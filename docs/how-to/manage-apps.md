# How to install, disable, and remove apps

This guide shows you how to manage the apps on a connected device with the
**Apps** panel.

## Find an app

Open **Apps**. The list shows **Third-party** apps by default; switch to
**System** or **All** with the drop-down. Type part of the package name into
**Search packages…** to narrow the list, then click a package to see its
version, install path and dates, and its action buttons.

If you know the app's name but not its package id, open its page in the Play
Store on a computer: the id is the `id=` value in the address.

## Install an APK

Click **Install APK** and choose the file. An existing version of the same app
is replaced and keeps its data. If Android refuses — for example
`INSTALL_FAILED_UPDATE_INCOMPATIBLE` when the signing key differs — the error is
shown; uninstall the old version first.

## Turn off an app without removing it

Expand the package and click **Disable**. The app disappears from the launcher
and can't run, but stays installed; click **Enable** to restore it. This also
works for many pre-installed apps that can't be uninstalled.

Disabling system components can make a device unstable. If that happens,
re-enable the package here, or from Settings → Apps.

## Reset an app

- **Force stop** ends the app's processes — the same as Settings → App info →
  Force stop.
- **Clear data** erases everything the app has stored and returns it to a
  freshly installed state. You are asked to confirm.

## Uninstall an app

Expand the package, click **Uninstall**, and confirm. Pre-installed system apps
usually can't be uninstalled this way; disable them instead.

## Related

- [Feature panels reference — Apps](../reference/feature-panels.md#apps)
