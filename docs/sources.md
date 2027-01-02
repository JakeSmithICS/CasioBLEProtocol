# Sources

Use the evidence mark that applies to the claim and name the source near the claim. [DEC] covers what the Android app declares, checks or sends. A handset-side branch alone gives no wire evidence.

| Evidence mark | Use |
| --- | --- |
| [DEC] | CASIO WATCHES code or bundled data. Give the class, method or asset. |
| [HW: model] | A capture or a tested implementation confirms the stated result on that model. Give the project and the capture, test or code reference. |
| [?] | The value, interpretation or model coverage remains open. State the specific gap. |

Use the hardware model in the mark even where several models share a handler. Evidence for a shared UUID gives no evidence about a sibling watch’s payload, timings or supported operations. Cite a Casio product page or manual for user-facing features and specifications.

## CASIO WATCHES 4.7.0

The teardown used Android package com.casio.wac_app, version 4.7.0, version code 410. Class paths below are relative to re/jadx-base/sources/com/casio/casiolib in the teardown checkout.

| Subject | Source in the checkout |
| --- | --- |
| Model index, name matching and capability gates | util/CasioLibUtil.java, DeviceType and its switch map |
| Handler routing and connection steps | ble/client/BleConfigurationHandlers.java, createHandler, the dispatch switch map and the named handler |
| Service and characteristic UUIDs | ble/common/BleConstants.java, GattUuid |
| Opcode, GATT operation and client-side payload | ble/client/RemoteCasioWatchFeaturesService.java |
| Session policy and scan filters | ble/client/BleConfiguration.java, ConnectWatchClient.java and GattClientService.java |
| Log transfer paths | ble/client/WatchDataForQW3475LogReceiver.java and WatchDataForQW3515LifelogReceiver.java |
| Firmware and DST package handling | ble/client/BleConfigurationAirDataSequence.java and the bundled AirData manifests |

The model index was checked against the device enum and the handler factory. Both isBefore and isAfter include the matching model index. isEqualsModel compares index values. A comparison with a device enum constant applies to that entry only.

The decompiled QW3515 receiver confirms the Android transfer path. The application-level record layout remains open in these sources. [?]

## Hardware evidence

| Model or coverage | Reference | Evidence used |
| --- | --- | --- |
| F-B100W | [TRRRST Watch v0.5 source](https://github.com/taxmeifyoucan/trrrst-watch/tree/ef67538dac3bce077315a868c9ad5ddfa027f4d6) | Protocol tests, time-sync tests, the captured exercise record fixture and the implemented requests. |
| F-B100W | [WildHeat F-B100W](https://github.com/WildHeat/F-B100W) | Watch-side timing and wake behaviour reported by the project. |
| GBD-200 | [Casio GBD-200 HCI capture notes](https://github.com/dakk/casio-gshock-bt-proto/blob/master/PROTOCOL.md) | Capture-derived feature traffic, step and sport transfers, interval timer and session events. |
| Other Casio watches | [gshock_api](https://github.com/izivkov/gshock_api), [Gadgetbridge device support](https://gadgetbridge.org/gadgets/wearables/casio/) | Sources for further model-specific checks. A support listing alone does not verify a byte layout in this reference. |

## Manufacturer references

- [F-B100W module 3589 operation guide](https://support.casio.com/global/en/wat/manual/3589_en/)
- [F-B100W module 3589 specifications](https://support.casio.com/global/en/wat/manual/3589_en/UQIDSYbzkzocku.html)
- [GBA-400 Bluetooth support](https://www.casio.com/intl/watches/gshock/product.GBA-400-1A/), [module 5413 Bluetooth settings](https://support.casio.com/global/en/wat/manual/5413_en/YLGNSYboiqyekj.html)
