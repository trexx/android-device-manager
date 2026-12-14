# Explanation

These pages are for reading away from the keyboard. They don't tell you what to
do; they discuss why Android Device Manager works the way it does, so that the
tutorials and guides make sense as a whole.

## Understanding the app

Start here if you want to know what is going on between your browser and your
phone.

- [About the architecture](./architecture.md) — the web UI, the proxy, and the
  single `Adb` object every connection becomes.
- [About connection modes](./connection-modes.md) — why there are three ways to
  connect, and how to choose between them.
- [About security](./security.md) — who holds which keys, what the proxy token
  protects, and where the risks are.

## For contributors

- [Implementation notes](./implementation-notes.md) — Tango, Vite, scrcpy and
  browser behaviours worth knowing before you change the code.
