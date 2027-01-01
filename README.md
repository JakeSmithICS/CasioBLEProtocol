# CasioBLEProtocol

> **Work in progress.** This repository documents the Bluetooth Low Energy (BLE)
> protocol used by Casio connected watches, reverse engineered from the official
> CASIO WATCHES Android app (v4.7.0) and corroborated by open-source community
> projects. Content is added incrementally — see [Status](#status) below.

A companion reference for anyone building their own companion app for a Casio
watch — especially privacy-focused, fully-offline apps that don't want Casio's
cloud services, analytics, or account system.

---

## How this repo is organised

Casio watches don't each have a unique protocol. The official app groups its
~139 supported models into **families** that share a connection handler, and
watches in the same family speak (almost) the same protocol. This repo mirrors
that structure so you can find your watch quickly:

```
├── README.md                 ← you are here: overview + navigation
├── docs/                     ← protocol layers shared by ALL watches
│   ├── core-transport.md     ← GATT services/characteristics, All-Features
│   │                          tunneling, DRSP/CONVOY bulk transfers, errors
│   ├── connection-kinds.md   ← the "why did the watch connect" byte and the
│   │                          session shapes it triggers
│   ├── feature-catalog.md    ← every feature ID and its payload byte layout
│   └── sources.md            ← where this knowledge comes from + verification levels
└── families/                 ← one directory per protocol family
    ├── INDEX.md              ← every supported model → its family → its doc
    └── <family-slug>/
        └── protocol.md       ← that family's complete map: handshake, features,
                                 payloads, quirks, capability flags
```

**Finding your watch:** open [`families/INDEX.md`](families/INDEX.md), search for
your model name (e.g. `F-B100W`), follow the link to its family's `protocol.md`,
then read [`docs/core-transport.md`](docs/core-transport.md) for the shared
transport layer that every family doc assumes.

## Conventions used in every document

- **Message arrays include the feature opcode at index 0** (matching what a
  BLE notification delivers). Where the official app's code documents
  "payload offset N", the message byte is at `N + 1`.
- Multi-byte integers are **little-endian** unless stated otherwise.
- Verification levels are marked per claim:
  - **[HW]** — verified on real hardware (community captures / HCI logs)
  - **[APP]** — derived from the official app's decompiled code
  - **[?]** — inferred or unverified on the specific model

## Status

| Area | State |
|---|---|
| Core transport (`docs/`) | 🚧 in progress |
| Feature catalog (`docs/feature-catalog.md`) | 🚧 in progress |
| Family maps (`families/`) | 🚧 in progress — see [families/INDEX.md](families/INDEX.md) |
| F-B100W family (family 32, QW3552) | ✅ mapped (hardware-verified) |

## Sources & attribution

See [`docs/sources.md`](docs/sources.md). In short: the official CASIO WATCHES
app (decompiled), the open-source projects
[taxmeifyoucan/trrrst-watch](https://github.com/taxmeifyoucan/trrrst-watch),
[dakk/casio-gshock-bt-proto](https://github.com/dakk/casio-gshock-bt-proto),
[izivkov/gshock_api](https://github.com/izivkov/gshock_api) and community
reverse-engineering notes. This repo is an independent research reference and
is not affiliated with Casio.

## License

Documentation is provided as a research reference. Protocol knowledge itself is
not copyrightable, but the written documents are © their contributors. If you
reuse this material, credit the sources listed in `docs/sources.md`.
