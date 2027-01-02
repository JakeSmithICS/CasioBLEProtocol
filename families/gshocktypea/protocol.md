# GshockTypeA family protocol map

## Scope

`GshockTypeAHandler` handles 2 device entries at family index 1. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GSHOCK_TYPE_A_2KEY` | `GB-5600A` | 1 | 1 | [DEC] |
| `GSHOCK_TYPE_A_3KEY` | `GB-6900A` | 1 | 2 | [DEC] |

Two watch models share one handler and one connect sequence built from standard Bluetooth SIG services plus four Casio proprietary services.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The configuration handler requires every service in its primary list to be present on the watch. A missing service aborts the session with a not-found-service failure before any write. [DEC]

| Service | UUID | Role | Evidence |
| --- | --- | --- | --- |
| Casio Alert Notification Service | 26eb0000-b012-49a8-b1f8-394fb2032b0f | Alert notification, indication control point | [DEC] |
| Casio Phone Alert Status Service | 26eb0001-b012-49a8-b1f8-394fb2032b0f | Phone ringer status, ringer control point | [DEC] |
| Casio Current Time Service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time and local time information | [DEC] |
| Casio Immediate Alert Service | 26eb0005-b012-49a8-b1f8-394fb2032b0f | Phone finder, watch to phone | [DEC] |
| Casio Virtual Server Service | 26eb0007-b012-49a8-b1f8-394fb2032b0f | Watch request notifications and feature flags | [DEC] |
| Immediate Alert Service | 00001802-0000-1000-8000-00805f9b34fb | Standard phone to watch alert | [DEC] |
| Link Loss Service | 00001803-0000-1000-8000-00805f9b34fb | Standard link loss alert level | [DEC] |

| Characteristic | Service | UUID | Operation | Evidence |
| --- | --- | --- | --- | --- |
| Alert Level | Link Loss | 00002a06-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Alert Level | Casio Immediate Alert | 00002a06-0000-1000-8000-00805f9b34fb | watch to phone, notify | [DEC] |
| Alert Notification Control Point | Casio Alert Notification | 00002a44-0000-1000-8000-00805f9b34fb | watch to phone, indicate | [DEC] |
| Ringer Control Point | Casio Phone Alert Status | 00002a40-0000-1000-8000-00805f9b34fb | both directions | [DEC] |
| Current Time | Casio Current Time | 00002a2b-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Local Time Information | Casio Current Time | 00002a0f-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Casio A Not W Req Not | Casio Virtual Server | 26eb0009-b012-49a8-b1f8-394fb2032b0f | watch to phone, notify | [DEC] |
| Casio A Not Com Set Not | Casio Virtual Server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | watch to phone, notify | [DEC] |
| Casio Virtual Server Feature | Casio Virtual Server | 26eb0008-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| CCC descriptor | all of the above | 00002902-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |

The Casio Watch Features Service 26eb000d-b012-49a8-b1f8-394fb2032b0f is not in the primary list for this family. No feature tunnelling, no setting reads and no bulk transfer characteristics are used by the handler. [DEC]

## Feature and opcode table

| Command | Characteristic | Operation | Payload | Evidence |
| --- | --- | --- | --- | --- |
| Write link loss alert level | LLS Alert Level | write, no response | 1 byte: 0 no alert, 1 mild, 2 high | [DEC] |
| Enable find me notifications | CIAS Alert Level CCC | W | 01 00 | [DEC] |
| Enable alert notification indications | CANS Control Point CCC | W | 02 00 | [DEC] |
| Enable ringer notifications | CPASS Ringer Control Point CCC | W | 01 00 | [DEC] |
| Enable request notifications | CVSS A Not W Req Not CCC | W | 01 00 | [DEC] |
| Enable common setting notifications | CVSS A Not Com Set Not CCC | W | 01 00 | [DEC] |
| Write current time | CCTS Current Time | write, no response | 10 bytes, layout in Payload layouts | [DEC] |
| Write local time information | CCTS Local Time Information | write, no response | 2 bytes | [DEC] |
| Write virtual server features | CVSS Virtual Server Feature | write, no response | 2 bytes: flags, 00 | [DEC] |
| Watch request notification | CVSS A Not W Req Not | N | 3 bytes: service id u16le, request type | [DEC] |
| Ringer control | CPASS Ringer Control Point | W | 1 byte: 1 silent mode, 2 mute once, 3 cancel silent mode | [DEC] |

## Connect sequence

The handler runs a message driven state machine. Each step lists the trigger, the action and the exact payload. All steps apply to every connection. The handler has no separate reconnect branch and reads no identification characteristic, so a new connection and a reconnection run the same sequence. [DEC]

1. Service check. All seven primary services must exist. A missing service aborts the session. [DEC]
2. Write the link loss alert level to the Link Loss Service Alert Level characteristic. One byte, write type no response. The value comes from a stored preference: 0 no alert, 1 mild alert, 2 high alert, default mild alert (01). [DEC]
3. On write completion, enable notifications on the Casio Immediate Alert Service Alert Level characteristic through its CCC descriptor, value 01 00. [DEC]
4. Enable indications on the Casio Alert Notification Service Alert Notification Control Point characteristic, CCC value 02 00. [DEC]
5. Enable notifications on the Casio Phone Alert Status Service Ringer Control Point characteristic, CCC value 01 00. [DEC]
6. Enable notifications on the Casio Virtual Server Service A Not W Req Not characteristic, CCC value 01 00. [DEC]
7. Enable notifications on the Casio Virtual Server Service A Not Com Set Not characteristic, CCC value 01 00. [DEC]
8. The write phase finishes. If the notified setting phase has not finished yet, a 25 second no-response timer starts. Any watch request notification cancels that timer. [DEC]
9. The watch sends a request notification on A Not W Req Not. The 3-byte payload holds a service id u16le and a request type byte. Service id 2 means the Casio Current Time Service, request type 1 means current time, request type 2 means local time information. Service id 7 means the virtual server itself and triggers a virtual server feature write. Service id 8 means DST. [DEC]
10. For service id 2 request type 1, the client writes the current time because the family flag isWriteCurrentTimeOnChangedCasioANotWReqNot is true for model indices up to 4. The write goes to the Current Time characteristic with the 10-byte payload in Payload layouts and reason byte 01. [DEC]
11. For service id 2 request type 2, the client writes local time information: 2 bytes, timezone offset divided by 15 as a signed byte, then DST offset divided by 15. [DEC]
12. For service id 7, the client writes the virtual server feature value: 2 bytes, a flags byte then 00. Flag bit 0 (0x01) marks the Casio Current Time Service present, bit 1 (0x02) the Casio Alert Notification Service, bit 2 (0x04) the Casio Phone Alert Status Service, bit 3 (0x08) the Casio Immediate Alert Service. [DEC]
13. A successful current time write completes the notified setting phase. The handler sleeps 1500 ms and ends the session. [DEC]

Each request step carries a 20 second response timeout. The final wait after step 8 uses 25 seconds. [DEC]

## Connection kinds

No connection kind branching exists in this family. The handler reads no kind byte and no identification characteristic, so a new connection and a reconnection run the same sequence. [DEC]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Disabled | [DEC] |
| `isUseMultiple` | Disabled | [DEC] |
| `isPartTimeLink` | Disabled | [DEC] |
| `isPartTimeLinkAndAlwaysConnect` | Disabled | [DEC] |
| `getTimeAdjustmentCount` | 1 | [DEC] |
| `isEnableAlmSetting` | Disabled | [DEC] |
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Disabled | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

Both entries have family index 1. The app can still test an individual enum entry. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isWriteCurrentTimeOnChangedCasioANotWReqNot | Watch time request notification triggers a current time write | [DEC] |
| isUseDisableMtuReqBitForBLEValue | Sets the MTU request disable bit in BLE settings values | [DEC] |
| isLegacyDefaultAutoReconnectTime | Legacy auto reconnect defaults, hour 5 minute 0 | [DEC] |
| isUseWatchSoft | Watch software update channel exists | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware would update before watch software | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery data rides in usage statistics, default true | [DEC] |

### Disabled flags

Every flag below evaluates false for both family 1 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableAlmSetting |
| isUseOver2AlmSetting | isEnableTmrSetting | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableTimerNameSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableModeCustomize3Setting | isEnableBTCustomDispSetting | isUseWT5City |
| isUseWT2City | isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings |
| isUseReadAndWriteCityName | isUseLocationAndRadioInformation | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor |
| isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData | isUseReadAndWriteSettingForBasicOnUpdateROM |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep | isPartTimeLink |
| isPartTimeLinkAndAlwaysConnect | isUseMultiple | isUseNotificationManagerServer |
| isUseScheduleTimerServer | isEnableHighPerformanceMode | isUseReadConnectionInterval |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | enableExtendConnectingServer |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNoPairing | isLimitedWatchName |
| isUseGoogleAnalyticsData | isNeedCurrentTimeDiff | isUseSpecificateSettingForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isUseAllFeatures |
| isNeedGetSerial | isSendAnalyticsForAWS | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected |
| isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList | isUseCEPData |
| isUseLLEData | isUseLeapSecond | isUseMap |
| isUseSonyFirm | isUseCasioFirm | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isHTDSTWatchStateAndDSTSettingWatch | isUseAirDataAllFile |

### Flag values

| Method | Value for family 1 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 1 automatic time session per day | [DEC] |
| getCityListHistorySize | 5 cities | [DEC] |
| getBatteryM1Level | 255, no battery threshold applies | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage statistics version 1, but the transfer server is not created for this family | [DEC] |
| getDstIdModelNumForAirDataServer | "0000", the model has no DST data channel | [DEC] |
| getWatchSoftModelNumForAirDataServer | "0000", no watch software model number assigned | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00", no BLE firmware channel | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |
| getLimitedWatchNameLength | 20 bytes, the non-tunnelled limit | [DEC] |
| getServiceSize | -1, the default service size | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00", no BLE firmware channel | [DEC] |
| getMapFileNameForAirDataServer, getMapModelNumForAirDataServer | "00" and "0000", the map channel is disabled | [DEC] |
| getGpsLsiNameForAirDataServer, getSonyFirmFileNameForAirDataServer, getCasioFirmFileNameForAirDataServer | "0000a", "00" and "00", those channels are disabled | [DEC] |
| getSotbWatchSoftModelNumForAirDataServer, getStmWatchSoftModelNumForAirDataServer, getNordicBleFirmModelNumForAirDataServer, getSwimFirmModelNumForAirDataServer, getSwimFirmVendorNameForAirDataServer | "0000", those channels are disabled | [DEC] |

The flag isSendAWSFromUsageArea combines isSendAnalyticsForAWS with a stored area preference and is false for this family because the base flag is false. [DEC]

## Payload layouts

Offset convention: payload offsets in tables exclude any opcode or command byte that precedes them. Multi-byte integers are little-endian unless a table says otherwise.

### Current time payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 2 | Year u16le |
| 2 | 1 | Month, 1 to 12 |
| 3 | 1 | Day of month |
| 4 | 1 | Hour |
| 5 | 1 | Minute |
| 6 | 1 | Second |
| 7 | 1 | Day of week, 1 Monday to 7 Sunday |
| 8 | 1 | Fraction, milliseconds x 256 / 1000 |
| 9 | 1 | Adjust reason: 0 none, 1 manual, 4 timezone change, 8 DST |

The time value is computed in the home city timezone taken from the bundled city data, with the DST offset added when the city observes summer time at the current date. The adjust reason is fixed at 1 for this write path. [DEC] The byte layout matches the current time payload confirmed on family 32 hardware by the trrrst-watch community project. [HW: F-B100W]

### Watch request notification layout

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 2 | Service id u16le: 0 alert notification, 2 current time, 7 virtual server, 8 DST |
| 2 | 1 | Request type: 1 current time, 2 local time |

Notifications shorter than 3 bytes are ignored. [DEC]

## Bulk transfers

None. The bulk transfer server is created only for models with the usage statistics flag, which is false for family 1, and the handler issues no data request writes. The DRSP and CONVOY characteristics are not part of the primary service list. [DEC] The DRSP and CONVOY transfer mechanism itself is confirmed on other families' hardware: the trrrst-watch project on family 32 and the dakk protocol notes on family 22. [HW: GBD-200][HW: F-B100W]

## Bond behaviour

The configuration handler performs no bonding step. It never writes a setting-for-BLE value and never calls the system bond API, so no pairing task runs during the connect sequence. [DEC] The family flag isNoPairing is false, which means the generic pairing task would run if a setting-for-BLE write occurred, but this handler has no such write. [DEC] Whether the watch itself requests bonding outside the configuration flow is not recovered. [?]

The watch to phone finder path is prepared during connect: notifications on the Casio Immediate Alert Service Alert Level characteristic are enabled at step 3. The phone side reaction to an incoming alert level is handled outside the configuration handler and is not recovered here. [DEC][?]

## Differences between models

No protocol differences exist between GSHOCK_TYPE_A_2KEY and GSHOCK_TYPE_A_3KEY. Both share model index 1, the same handler, the same dispatch behaviour and identical capability flag values. The only differences are the advertised contain-names, GB-5600A and GB-6900A, and the dispatch case numbers 1 and 2. [DEC] The 2KEY and 3KEY names refer to the watch button count, which does not appear in the BLE protocol code. [?]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] All content: handler structure, service list, connect sequence, payload layouts, capability flags, pairing behaviour. Derived from the decompiled Casio software artifacts.
- [?] Current time payload layout and the general request notification mechanism are corroborated by community projects on other families: trrrst-watch for family 32, the dakk protocol notes for family 22. No community project covers family 1 models.
- [?] Watch side behaviour of every step. The phone side reaction to finder alerts. Whether the watch requests bonding outside the configuration flow. The meaning of the 2KEY and 3KEY name suffixes in protocol terms.

### Quirks

1. The connect sequence performs no reads at all. Every step is a write or a descriptor write, and all watch data arrives as notifications. [DEC]
2. The handler treats new connections and reconnections identically because it reads no identification characteristic to distinguish them. [DEC]
3. Any watch request notification cancels the pending no-response timer, not only the expected current time request. [DEC]
4. The current time write is driven by the watch, not by the client schedule. The client waits for the request notification after finishing its write phase. [DEC]

### Open questions

1. Whether GB-5600A and GB-6900A hardware exposes all seven primary services. The service list is a client requirement, not a capture. [?]
2. The exact home city data source used to compute the current time payload on these models. [?]
3. The phone side handling of finder alert notifications and ringer control writes outside the configuration handler. [?]
4. Whether the watch sends request notifications with service ids other than 2 and 7 in practice. [?]
