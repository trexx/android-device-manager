# How to find a problem in logcat

This guide shows you how to narrow the device's system log down to the lines
that explain a crash or a misbehaving app, using the **Logcat** panel.

## Steps

1. Open **Logcat**. It starts streaming immediately, including recent history.
2. Click **Clear** to empty the view, then reproduce the problem on the device.
3. Set **Min level** to **Warn** to hide routine chatter. For a crash, **Error**
   is often enough: Java crashes are logged by `AndroidRuntime` as
   `FATAL EXCEPTION`.
4. Narrow further, as needed:
   - To follow one component, type its tag (or part of it) into **tag**.
   - To follow one app, find its process id in a matching line (the first
     number after the time) and enter it in **pid**.
   - To spot a word without hiding everything else, type it into **search
     (highlight)**.
5. Click **Pause** to stop the view moving while you read. Lines keep arriving
   in the background; **Resume** shows them.

Scrolling up also stops auto-scroll; click **↓ Jump to bottom** to follow the
log again.

## Keeping a copy

The panel keeps the most recent 5000 lines and has no export. To save a long
log, run `logcat -d > /sdcard/log.txt` in the **Shell** panel, then download
`/sdcard/log.txt` from **Files**.

## Related

- [Feature panels reference — Logcat](../reference/feature-panels.md#logcat)
