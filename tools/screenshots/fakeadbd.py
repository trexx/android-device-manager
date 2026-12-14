#!/usr/bin/env python3
"""A tiny fake adbd (classic plain ADB over TCP) for documentation screenshots.

Speaks just enough of the protocol for the Android Device Manager panels:
CNXN without auth, exec:/shell: services, sync: (LIST/STAT/RECV/SEND), and a
scrcpy forward tunnel that replays a pre-encoded H.264 stream in scrcpy 4.x
framing (codec id, session packet, then config/keyframe packets).

Usage: fakeadbd.py [port=5555] [clip.h264]   (listens on 127.0.0.1 only)
Normally started by run.sh; see docs/how-to/update-screenshots.md.
"""
import asyncio, struct, sys, time, random, os

A_CNXN, A_OPEN, A_OKAY, A_WRTE, A_CLSE, A_AUTH = (
    0x4E584E43, 0x4E45504F, 0x59414B4F, 0x45545257, 0x45534C43, 0x48545541)
MAXDATA = 256 * 1024
H264_PATH = sys.argv[2] if len(sys.argv) > 2 else None

PROPS = {
    "ro.product.manufacturer": "Google",
    "ro.product.model": "Pixel 8",
    "ro.build.version.release": "15",
    "ro.build.version.sdk": "35",
    "ro.serialno": "39021FDH2004K7",
    "ro.product.device": "shiba",
}
BATTERY = """Current Battery Service state:
  AC powered: false
  USB powered: true
  Wireless powered: false
  status: 2
  health: 2
  present: true
  level: 78
  scale: 100
  voltage: 4123
  temperature: 291
  technology: Li-ion
"""
DF = """Filesystem       Size  Used Avail Use% Mounted on
/dev/block/dm-48 110G   41G   69G  38% /data
"""
WM = "Physical size: 1080x2400\n"

THIRD = ["com.example.notes", "com.example.weather", "org.example.podcasts",
         "com.example.camera.pro", "net.example.reader", "com.example.fitness",
         "io.example.chat", "com.example.banking", "org.example.maps.offline",
         "com.example.musicplayer", "com.example.todo", "dev.example.terminal"]
SYSTEM = ["android", "com.android.systemui", "com.android.settings",
          "com.android.phone", "com.android.providers.media", "com.android.shell",
          "com.android.bluetooth", "com.android.launcher3", "com.android.webview"]
DISABLED = {"com.example.banking"}

def pm_list(flags):
    if "-d" in flags:
        pk = sorted(DISABLED)
    elif "-3" in flags:
        pk = THIRD
    elif "-s" in flags:
        pk = SYSTEM
    else:
        pk = SYSTEM + THIRD
    return "".join(f"package:{p}\n" for p in pk)

def dumpsys_package(pkg):
    ver = {"com.example.notes": ("4.12.1", "41201")}.get(pkg, ("2.3.0", "20300"))
    return f"""Packages:
  Package [{pkg}] (a1b2c3d):
    userId=10213
    pkg=Package{{{pkg}}}
    codePath=/data/app/~~Xy3k9QpL2v==/{pkg}-Zq1w2e3r==
    versionCode={ver[1]} minSdk=26 targetSdk=35
    versionName={ver[0]}
    firstInstallTime=2026-03-02 18:41:07
    lastUpdateTime=2026-11-28 09:12:55
"""

# A small fake filesystem: path -> (is_dir, size, children or None)
NOW = int(time.time())
FS = {
    "/": ["sdcard", "data", "system", "vendor", "storage"],
    "/sdcard": ["Alarms", "DCIM", "Documents", "Download", "Movies", "Music",
                "Pictures", "Podcasts", "Ringtones", "notes-backup.zip"],
    "/sdcard/Download": ["app-release.apk", "boarding-pass.pdf", "IMG_20261201_101544.jpg",
                         "meeting-notes.txt", "wallpapers"],
    "/sdcard/DCIM": ["Camera", "Screenshots"],
    "/sdcard/Download/wallpapers": [],
    "/sdcard/DCIM/Camera": ["PXL_20261205_154102.jpg", "PXL_20261207_090312.mp4"],
}
SIZES = {"app-release.apk": 18_734_112, "boarding-pass.pdf": 284_331,
         "IMG_20261201_101544.jpg": 3_912_442, "meeting-notes.txt": 4_182,
         "notes-backup.zip": 52_118_904, "PXL_20261205_154102.jpg": 4_501_223,
         "PXL_20261207_090312.mp4": 88_120_441}

def norm(p):
    p = "/" + "/".join(x for x in p.split("/") if x)
    return p

def stat_of(path):
    path = norm(path)
    name = path.rsplit("/", 1)[-1]
    if path in FS or (name and "." not in name):
        return (0o040000 | 0o771, 3488, NOW - 86400 * 3)
    if name in SIZES or "." in name:
        return (0o100000 | 0o660, SIZES.get(name, 1024), NOW - 86400 * random.randint(1, 40))
    return None

LOG_TAGS = [("I", "ActivityManager", "Start proc 8123:com.example.notes/u0a213 for top-activity {com.example.notes/.MainActivity}"),
            ("D", "WifiNetworkFactory", "Received network request NetworkRequest [ TRACK_DEFAULT ]"),
            ("W", "PackageManager", "Not granting permission android.permission.SYSTEM_ALERT_WINDOW to package com.example.chat"),
            ("I", "chatty", "uid=1000(system) Binder:1543_4 identical 3 lines"),
            ("D", "NotesSync", "Sync finished: 12 notes, 0 conflicts in 412 ms"),
            ("E", "WeatherProvider", "Request failed: java.net.UnknownHostException: Unable to resolve host \"api.example.com\""),
            ("V", "InputDispatcher", "Delivering touch to (server) window 6f1e2a com.android.launcher3"),
            ("I", "BatteryService", "Battery level 78, plugged=USB, status=Charging"),
            ("D", "ConnectivityService", "NetworkAgentInfo [WIFI () - 104] validation passed"),
            ("W", "Looper", "Slow dispatch took 214ms main h=android.app.ActivityThread$H c=null m=159"),
            ("I", "Choreographer", "Skipped 31 frames!  The application may be doing too much work on its main thread."),
            ("D", "BluetoothAdapter", "isLeEnabled(): ON"),
            ("E", "AndroidRuntime", "FATAL EXCEPTION: main Process: com.example.todo, PID: 9021"),
            ("I", "MediaProvider", "Scanned /storage/emulated/0/DCIM/Camera/PXL_20261205_154102.jpg"),
            ("D", "NotesSync", "Scheduling next sync in 900000 ms")]

def logline(i):
    lvl, tag, msg = LOG_TAGS[i % len(LOG_TAGS)]
    t = time.localtime()
    ms = int((time.time() % 1) * 1000)
    pid = {"NotesSync": 8123, "WeatherProvider": 7311, "AndroidRuntime": 9021}.get(tag, 1543)
    return f"{time.strftime('%m-%d %H:%M:%S', t)}.{ms:03d}  {pid:5d}  {pid + i % 7:5d} {lvl} {tag:<16}: {msg}\n"

def load_h264():
    data = open(H264_PATH, "rb").read()
    # split Annex-B NAL units
    idx, starts = 0, []
    while True:
        i = data.find(b"\x00\x00\x01", idx)
        if i < 0: break
        s = i - 1 if i > 0 and data[i - 1] == 0 else i
        starts.append((s, i + 3)); idx = i + 3
    nals = []
    for k, (s, h) in enumerate(starts):
        e = starts[k + 1][0] if k + 1 < len(starts) else len(data)
        nals.append(data[s:e])
    def ntype(n):
        j = n.find(b"\x00\x00\x01") + 3
        return n[j] & 0x1F
    config = b"".join(n for n in nals if ntype(n) in (7, 8))
    frames = [n for n in nals if ntype(n) in (1, 5)]
    return config, frames

class Conn:
    def __init__(self, r, w):
        self.r, self.w = r, w
        self.next_id = 1
        self.sockets = {}  # local_id -> Stream
        self.lock = asyncio.Lock()

    async def send(self, cmd, a0, a1, data=b""):
        hdr = struct.pack("<6I", cmd, a0, a1, len(data), sum(data) & 0xFFFFFFFF, cmd ^ 0xFFFFFFFF)
        async with self.lock:
            self.w.write(hdr + data)
            await self.w.drain()

    async def run(self):
        while True:
            hdr = await self.r.readexactly(24)
            cmd, a0, a1, ln, _, _ = struct.unpack("<6I", hdr)
            data = await self.r.readexactly(ln) if ln else b""
            if cmd == A_CNXN:
                banner = ("device::" + ";".join(f"{k}={v}" for k, v in [
                    ("ro.product.name", "shiba"), ("ro.product.model", "Pixel 8"),
                    ("ro.product.device", "shiba"), ("features", "cmd")]) + ";").encode()
                await self.send(A_CNXN, 0x01000000, MAXDATA, banner)
            elif cmd == A_OPEN:
                service = data.rstrip(b"\x00").decode()
                lid = self.next_id; self.next_id += 1
                st = Stream(self, lid, a0, service)
                self.sockets[lid] = st
                await self.send(A_OKAY, lid, a0)
                asyncio.create_task(st.start())
            elif cmd == A_WRTE:
                st = self.sockets.get(a1)
                await self.send(A_OKAY, a1, a0)
                if st: st.feed(data)
            elif cmd == A_CLSE:
                st = self.sockets.pop(a1, None)
                if st: st.closed = True; st.feed(None)
            elif cmd == A_OKAY:
                pass

class Stream:
    def __init__(self, conn, lid, rid, service):
        self.c, self.lid, self.rid, self.service = conn, lid, rid, service
        self.q = asyncio.Queue()
        self.buf = b""
        self.closed = False

    def feed(self, d): self.q.put_nowait(d)

    async def write(self, data):
        if isinstance(data, str): data = data.encode()
        for i in range(0, len(data), MAXDATA):
            if self.closed: return
            await self.c.send(A_WRTE, self.lid, self.rid, data[i:i + MAXDATA])

    async def close(self):
        if not self.closed:
            self.closed = True
            await self.c.send(A_CLSE, self.lid, self.rid)

    async def read(self, n):
        while len(self.buf) < n:
            d = await self.q.get()
            if d is None: raise EOFError
            self.buf += d
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    async def start(self):
        s = self.service
        try:
            if s.startswith("exec:") or (s.startswith("shell:") and len(s) > 6):
                await self.exec(s.split(":", 1)[1])
            elif s == "shell:":
                await self.pty()
            elif s == "sync:":
                await self.sync()
            elif s.startswith("localabstract:scrcpy"):
                await self.scrcpy()
            else:
                await self.close()
        except EOFError:
            pass

    async def exec(self, cmd):
        print("exec:", cmd, flush=True)
        argv = cmd.split()
        out = ""
        if argv[:1] == ["getprop"]:
            out = PROPS.get(argv[1], "") + "\n"
        elif cmd == "dumpsys battery": out = BATTERY
        elif cmd.startswith("df"): out = DF
        elif cmd == "wm size": out = WM
        elif argv[:3] == ["pm", "list", "packages"]: out = pm_list(argv[3:])
        elif argv[:2] == ["dumpsys", "package"]: out = dumpsys_package(argv[2])
        elif argv[:1] == ["logcat"]:
            i = 0
            # backlog then live trickle
            for i in range(120):
                await self.write(logline(i))
            while not self.closed:
                i += 1
                await self.write(logline(i))
                await asyncio.sleep(0.4)
            return
        elif "app_process" in cmd:
            await self.write("[server] INFO: Device: [Google] google Pixel 8 (Android 15)\n")
            while not self.closed:
                await asyncio.sleep(1)
            return
        await self.write(out)
        await self.close()

    async def pty(self):
        prompt = "shiba:/ $ "
        canned = {
            "uname -a": "Linux localhost 6.1.99-android14-11 #1 SMP PREEMPT Tue Oct 14 2026 aarch64 Toybox\r\n",
            "getprop ro.product.model": "Pixel 8\r\n",
            "whoami": "shell\r\n",
            "ls /sdcard": "Alarms  DCIM  Documents  Download  Movies  Music  Pictures  Podcasts  Ringtones  notes-backup.zip\r\n",
            "df -h /data": DF.replace("\n", "\r\n"),
        }
        await self.write(prompt)
        line = ""
        while True:
            d = await self.q.get()
            if d is None: return
            for ch in d.decode(errors="ignore"):
                if ch in "\r\n":
                    await self.write("\r\n")
                    cmd = line.strip()
                    line = ""
                    if cmd in canned: await self.write(canned[cmd])
                    elif cmd: await self.write(f"/system/bin/sh: {cmd.split()[0]}: inaccessible or not found\r\n")
                    await self.write(prompt)
                elif ch == "\x7f":
                    if line: line = line[:-1]; await self.write("\b \b")
                else:
                    line += ch
                    await self.write(ch)

    async def sync(self):
        while True:
            hdr = await self.read(8)
            rid, ln = hdr[:4], struct.unpack("<I", hdr[4:])[0]
            if rid == b"QUIT": await self.close(); return
            if rid in (b"LIST", b"STAT", b"RECV", b"SEND"):
                path = (await self.read(ln)).decode()
            print("sync:", rid, path if rid != b"QUIT" else "", flush=True)
            if rid == b"LIST":
                p = norm(path)
                out = b""
                for name in FS.get(p, []):
                    mode, size, mtime = stat_of(p.rstrip("/") + "/" + name)
                    nb = name.encode()
                    out += b"DENT" + struct.pack("<4I", mode, size, mtime, len(nb)) + nb
                out += b"DONE" + struct.pack("<4I", 0, 0, 0, 0)
                await self.write(out)
            elif rid == b"STAT":
                st = stat_of(path.rstrip("/") if path.endswith("/") and len(path) > 1 else path)
                if path.endswith("/") and st and not (st[0] & 0o040000): st = None
                st = st or (0, 0, 0)
                await self.write(b"STAT" + struct.pack("<3I", *st))
            elif rid == b"RECV":
                body = b"hello from the fake device\n"
                await self.write(b"DATA" + struct.pack("<I", len(body)) + body + b"DONE" + struct.pack("<I", 0))
            elif rid == b"SEND":
                while True:
                    h = await self.read(8)
                    n = struct.unpack("<I", h[4:])[0]
                    if h[:4] == b"DATA": await self.read(n); continue
                    break  # DONE (mtime in length field)
                await self.write(b"OKAY" + struct.pack("<I", 0))

    async def scrcpy(self):
        Stream.scrcpy_count = getattr(Stream, "scrcpy_count", 0) + 1
        if Stream.scrcpy_count % 2 == 0:
            # control socket: swallow input
            while (await self.q.get()) is not None: pass
            return
        config, frames = load_h264()
        await self.write(b"\x00")  # dummy byte
        await self.write(b"Pixel 8".ljust(64, b"\x00"))
        await self.write(struct.pack(">I", 0x68323634))
        await self.write(struct.pack(">III", 0x80000000, 540, 1200))  # session packet
        await self.write(struct.pack(">QI", 1 << 62, len(config)) + config)
        pts = 0
        i = 0
        while not self.closed:
            f = frames[i % len(frames)]
            await self.write(struct.pack(">QI", (1 << 61) | pts, len(f)) + f)
            pts += 100_000; i += 1
            await asyncio.sleep(0.1)

async def handle(r, w):
    print("client connected", flush=True)
    try:
        await Conn(r, w).run()
    except (asyncio.IncompleteReadError, ConnectionError):
        print("client gone", flush=True)

async def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5555
    srv = await asyncio.start_server(handle, "127.0.0.1", port)
    print("fake adbd on", port, flush=True)
    async with srv: await srv.serve_forever()

asyncio.run(main())
