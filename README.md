# CasioBLEProtocol

Reference for the Bluetooth Low Energy protocol used by Casio connected watches. Independent research. Coverage varies by watch model and operation.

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

The reports group devices by the app’s primary connection handler. A shared handler can take different paths for different models. One report records an enum entry with no handler.

## Find your watch

Open [families/INDEX.md](families/INDEX.md) and search for the model name, for example `F-B100W`. Follow the link to the family protocol map. Read [docs/core-transport.md](docs/core-transport.md) for the transport layer that every family document assumes. The project wiki has one page per watch model, and each page links to the relevant family protocol map.

## Conventions

- Message arrays include the feature opcode at index 0. A payload offset of N in a layout table means message byte N + 1.
- Multi-byte integers are little-endian unless stated otherwise.
- Use [DEC] for app behaviour, [HW: model] for model-specific hardware evidence and [?] for unresolved claims.

## Contributions

Hardware captures are the contribution this project needs most. Most family maps rest on decompiled artifacts alone and list what still needs verifying on a real watch. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to capture and submit one.

## Coverage

| Area | Coverage |
| --- | --- |
| Device index | 141 app entries, 140 factory cases and 34 primary handlers |
| Protocol reports | 34 handler reports and one GBA-400 report with no handler in this app build |
| App sources | CASIO WATCHES 4.7.0 for Android |
| Hardware evidence reviewed | Selected F-B100W and GBD-200 exchanges |
| Wiki | 141 device pages linked to their reports |

Read the Verification status section in a report before applying a wire layout to another model. Run the report check after editing the template, index or reports.

    python3 tools/check_reports.py

## Provenance

See [docs/sources.md](docs/sources.md). Protocol knowledge is drawn from decompiled Casio software artifacts and corroborating open-source protocol implementations.

## Licence

The documentation is a research reference. The contributors retain copyright in the written documents. Credit the sources in [docs/sources.md](docs/sources.md) when you reuse this material.
