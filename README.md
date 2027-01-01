# CasioBLEProtocol

Reference for the Bluetooth Low Energy protocol used by Casio connected watches. Independent research, not affiliated with Casio. Content is added in stages. See Status.

## Repository layout

```
├── README.md                 overview and navigation
├── docs/                     protocol layers shared by all watches
│   ├── core-transport.md     GATT structure, message tunnelling, bulk transfers
│   ├── connection-kinds.md   connection reason byte and session shapes
│   ├── feature-catalogue.md    feature IDs and payload byte layouts
│   └── sources.md            provenance and verification marks
└── families/                 one directory per protocol family
    ├── INDEX.md              model to family to document links
    ├── index.json            machine-readable model mapping
    └── <family-slug>/
        └── protocol.md       handshake, features, payloads, capability flags
```

Watches in the same family share a connection handler and speak almost the same protocol. The family documents mirror that grouping.

## Find your watch

Open [families/INDEX.md](families/INDEX.md) and search for the model name, for example `F-B100W`. Follow the link to the family protocol map. Read [docs/core-transport.md](docs/core-transport.md) for the transport layer that every family document assumes. The project wiki has one page per watch model, and each page links to the relevant family protocol map.

## Conventions

- Message arrays include the feature opcode at index 0. A payload offset of N in a layout table means message byte N + 1.
- Multi-byte integers are little-endian unless stated otherwise.
- Verification marks: [HW] verified on real hardware, [DEC] from decompiled Casio software artifacts, [?] inferred or unverified on the specific model.

## Status

| Area | State |
|---|---|
| Model index, 141 models to 34 handlers | complete |
| Family protocol maps | in progress, see [families/INDEX.md](families/INDEX.md) |
| Core transport documents | in progress |
| Feature catalogue | in progress |
| F-B100W family (family 32, QW3552) | complete, hardware-verified |

## Provenance

See [docs/sources.md](docs/sources.md). Protocol knowledge is drawn from decompiled Casio software artifacts and corroborating open-source protocol implementations.

## Licence

Documentation is provided as a research reference. Protocol knowledge itself is not copyrightable, but the written documents are copyright their contributors. Credit the sources listed in `docs/sources.md` when you reuse this material.
