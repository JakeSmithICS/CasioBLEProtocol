# GMIX_GBA_400 unsupported note

Model GMIX_GBA_400, advertised contain-name GBA-400, family index 3. No protocol map exists for this model. [DEC]

## Why no map exists

The model appears in the device type enumeration of the decompiled Casio software artifacts with family index 3, the contain-name "GBA-400" and a service size of 10. The advertised name would carry the prefix "CASIO " before the contain-name. [DEC]

The repository family index lists the model with a null handler and no dispatch switch case. The handler factory in the artifacts has no case that maps this model to a handler class, and the model name does not appear anywhere in the handler definitions. The dispatch default branch throws an unsupported-operation exception for it. [DEC]

No connection handler means no GATT service list, no handshake sequence, no opcode table and no payload layouts are defined for this model in the artifacts. There is nothing to document at protocol level. [DEC]

## Traces in the artifacts

A few capability flags name the model directly, which confirms the enumeration entry exists even though no handler consumes it. [DEC]

| Flag | Value for GMIX_GBA_400 | Marks |
|---|---|---|
| isEnableAppControl | true | [DEC] |
| isEnableHighPerformanceMode | true | [DEC] |
| isPartTimeLink | true | [DEC] |
| isRequestConnectionPriorityOnConnect | true | [DEC] |
| isUseAllFeatures | false | [DEC] |
| isSmpPairing | false | [DEC] |

Family index 3 sits between family 2, which routes to GshockTypeBHandler, and family 4, which routes to CasioStb1000Handler. Neither neighbour claims this model. [DEC]

## Verification status

Derived from the decompiled Casio software artifacts [DEC]: the enumeration entry, the null handler in the repository index, the missing dispatch case, and the flag values above.

Confirmed by hardware captures or community projects [HW]: none. No community project covers the GBA-400.

Not recovered [?]: whether the GBA-400 hardware speaks any BLE protocol at all, and which handler family it would belong to if support were ever added.
