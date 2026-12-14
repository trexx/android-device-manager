# Android Device Manager documentation

Android Device Manager lets you manage Android devices from a web browser: read
device details, open a shell, move files, manage apps, follow logcat, and
mirror and control the screen. It connects over USB straight from the browser,
or over the network through a small proxy you host.

The documentation is organised by what you need right now, following the
[Diátaxis](https://diataxis.fr) approach.

## Tutorials — learning by doing

New here? Start with a lesson. Each one walks you through a complete, working
session, and is written for someone new to ADB.

- [Your first session: explore a phone over USB](./tutorials/first-session-usb.md)
- [Go wireless: manage a phone over Wi-Fi](./tutorials/go-wireless.md)

## How-to guides — getting a job done

Directions for specific tasks, for when you already know the basics: connecting
devices in each mode, transferring files, managing apps, reading logs,
mirroring the screen, and hosting your own instance with Docker, behind TLS, or
on Kubernetes.

→ [All how-to guides](./how-to/README.md)

## Reference — looking things up

Exact, complete descriptions to consult while you work: every panel and
control, browser and device requirements, the proxy's settings, endpoints and
error codes, the Docker images, and the development setup.

→ [All reference pages](./reference/README.md)

## Explanation — understanding how it works

Background to read away from the keyboard: how the browser, proxy and device
fit together, why there are three connection modes, and how trust and security
are handled.

→ [All explanation pages](./explanation/README.md)

## Contributing

Start with the [development reference](./reference/development.md) and the
[implementation notes](./explanation/implementation-notes.md).
