# How to transfer files to and from a device

This guide shows you how to copy files between your computer and a connected
device with the **Files** panel.

## Copy a file from the device

1. Open the **Files** panel. It starts in `/sdcard`, the device's shared
   storage (photos are in `DCIM/Camera`, downloads in `Download`).
2. Navigate by clicking folders; use the breadcrumb or **Up** to go back.
3. Click the file's name, or its **↓** button.

In Chromium-based browsers a save dialog opens and the file streams straight to
disk, so even multi-gigabyte videos are fine. Other browsers load the whole file
into memory first; avoid very large files there.

## Copy files to the device

1. Navigate to the destination folder.
2. Either click **Upload** and choose one or more files, or drag files from your
   computer onto the file list.

Files with the same name are overwritten without asking.

## Delete a file or folder

Click its **×** button and confirm. A folder is deleted with everything in it.
There is no undo.

## Reaching other locations

Breadcrumb to `/` to browse the whole filesystem. The panel runs as ADB's
`shell` user, so app-private directories such as `/data/data` show a
permission error; that is Android's protection, not a fault. To read an app's
own files, use the **Shell** panel with `run-as <package>` (debuggable apps
only).

## Related

- [Feature panels reference — Files](../reference/feature-panels.md#files)
