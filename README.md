# CasioBLEProtocol

Reference for the Bluetooth Low Energy protocol used by Casio connected watches. Independent research, not affiliated with Casio. See Status for coverage.

## Repository layout

```
├── README.md                 overview and navigation
├── docs/                     protocol layers shared by all watches
│   ├── core-transport.md     GATT structure, message tunnelling, bulk transfers
│   ├── connection-kinds.md   connection reason byte and session shapes
│   ├── feature-catalogue.md    feature IDs and payload byte layouts
│   ├── sources.md            provenance and verification marks
│   └── template.md           standard family map section template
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

## How to contribute

Hardware captures are the contribution this project needs most. Most family maps rest on decompiled artifacts alone and list what still needs verifying on a real watch. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to capture and submit one.

## Status

| Area | State |
|---|---|
| Model index, 141 models to 34 handlers | complete |
| Family protocol maps, all 34 families | complete, one standard template |
| Core transport documents | complete |
| Feature catalogue, 89 feature IDs | complete |
| Project wiki, one page per watch model | complete, 141 pages |
| F-B100W family (family 32, QW3552) | complete, hardware-verified |

Hardware captures exist for the F-B100W (family 32) and the GBD-200 (family 22). Every other family map rests on decompiled artifacts alone and lists its outstanding hardware verification in its Verification status section.

## Provenance

See [docs/sources.md](docs/sources.md). Protocol knowledge is drawn from decompiled Casio software artifacts and corroborating open-source protocol implementations.

## Licence

Documentation is provided as a research reference. Protocol knowledge itself is not copyrightable, but the written documents are copyright their contributors. Credit the sources listed in `docs/sources.md` when you reuse this material.
