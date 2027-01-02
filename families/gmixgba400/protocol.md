# GMIX_GBA_400 protocol report

## Scope

The device enum identifies `GMIX_GBA_400` as family index 3. The app factory has no handler for this entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GMIX_GBA_400` | `GBA-400` | 3 | None | [DEC] |

The enum includes the name match `GBA-400` and service-size parameter 10. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The app build has no handler from which to establish a GATT inventory for the GBA-400. [?]

## Feature and opcode table

The app build has no handler from which to establish the GBA-400 feature IDs. [?]

## Connect sequence

The app factory has no dispatch case for this model and rejects the entry. [DEC]

## Connection kinds

The connection kinds used by the GBA-400 companion app remain open. [?]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isEnableAppControl` | Enabled | [DEC] |
| `isEnableHighPerformanceMode` | Enabled | [DEC] |
| `isPartTimeLink` | Enabled | [DEC] |
| `isRequestConnectionPriorityOnConnect` | Enabled | [DEC] |
| `isUseAllFeatures` | Disabled | [DEC] |

## Payload layouts

The reviewed app build leaves the GBA-400 byte layout open. [?]

## Bulk transfers

The reviewed sources leave GBA-400 bulk transfer support open. [?]

## Bond behaviour

The GBA-400 pairing flow remains open. The flags above belong to the CASIO WATCHES device enum. [?]

## Differences between models

This entry covers one model. [DEC]

## Verification status

### Evidence scope

Casio documents Bluetooth Smart support and a separate GBA-400+ app. See the [GBA-400 product page](https://www.casio.com/intl/watches/gshock/product.GBA-400-1A/) and the [module 5413 guide](https://support.casio.com/global/en/wat/manual/5413_en/YLGNSYboiqyekj.html).

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

The GBA-400+ wire protocol needs a separate source or device capture. [?]
