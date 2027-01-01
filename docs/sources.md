# Sources

Protocol knowledge in this repository is drawn from decompiled Casio software artifacts and corroborating open-source protocol implementations. No official protocol specification from Casio is public [?].

## Verification marks

Every factual claim in this repository carries one of three marks:

| Mark | Meaning |
|---|---|
| [HW] | Verified on real hardware, through community captures or community implementations |
| [DEC] | Taken from decompiled Casio software artifacts |
| [?] | Inferred, or unverified on the specific model |

Claims marked [DEC] describe client-side behaviour recovered from the artifacts. Watch-side behaviour counts as verified only when a hardware capture or a community implementation confirms it.

## Decompiled Casio software artifacts

The [DEC] claims come from decompiled Casio software artifacts: Java sources produced by a decompiler, native libraries, and bundled data files. The artifacts cover the transport constants, the connection handlers, the bulk transfer receivers, and the per-family capability flags. Payload layouts that live in compiled components rather than Java sources remain gaps, for example the QW3515 lifelog payload layout and the CRC-16 polynomial [DEC] [?].

## Community projects

| Project | URL | Coverage |
|---|---|---|
| trrrst-watch | https://github.com/taxmeifyoucan/trrrst-watch | F-B100W protocol implementation, verified on real hardware through reads, writes, and HCI captures [HW] |
| casio-gshock-bt-proto | https://github.com/dakk/casio-gshock-bt-proto | Reverse-engineered G-Shock Bluetooth protocol documentation and probes [?] |
| gshock_api | https://github.com/izivkov/gshock_api | Community protocol library for the Casio BLE command family and transport, covering many models including F-B100W [?] |
| F-B100W | https://github.com/WildHeat/F-B100W | Real-world F-B100W behaviour notes: auto-sync windows and wake-up methods [HW] |

Where a community project covers the same model as a [DEC] claim, this repository cross-checks the two sources and marks any conflict [?].

## Credit

Protocol knowledge itself is not copyrightable, but the written documents are copyright their contributors. Credit the projects listed above when you reuse this material.
