# GshockTypeB family protocol map

## Scope

`GshockTypeBHandler` handles 2 device entries at family index 2. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GSHOCK_TYPE_B_2KEY` | `GB-5600B` | 2 | 3 | [DEC] |
| `GSHOCK_TYPE_B_3KEY` | `GB-6900B`, `GB-X6900B` | 2 | 4 | [DEC] |

The connect sequence extends the family 1 pattern with the Casio Watch Features Service: a setting read and write, a key commander destination write, an immediate alert write and a DST flag update.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The configuration handler requires every service in its primary list to be present. A missing service aborts the session before any write. [DEC]

| Service | UUID | Role | Evidence |
| --- | --- | --- | --- |
| Casio Alert Notification Service | 26eb0000-b012-49a8-b1f8-394fb2032b0f | Alert notification, indication control point | [DEC] |
| Casio Phone Alert Status Service | 26eb0001-b012-49a8-b1f8-394fb2032b0f | Phone ringer status, ringer control point | [DEC] |
| Casio Current Time Service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time and local time information | [DEC] |
| Casio Immediate Alert Service | 26eb0005-b012-49a8-b1f8-394fb2032b0f | Phone finder, watch to phone | [DEC] |
| Casio Virtual Server Service | 26eb0007-b012-49a8-b1f8-394fb2032b0f | Watch request notifications and feature flags | [DEC] |
| Casio Watch Features Service | 26eb000d-b012-49a8-b1f8-394fb2032b0f | Settings, key commander destination, DST flag | [DEC] |
| More Alert Notification Service | 26eb001a-b012-49a8-b1f8-394fb2032b0f | Extended alert notifications, unused by the handler | [DEC] |
| Immediate Alert Service | 00001802-0000-1000-8000-00805f9b34fb | Standard phone to watch alert | [DEC] |
| Link Loss Service | 00001803-0000-1000-8000-00805f9b34fb | Standard link loss alert level | [DEC] |

| Characteristic | Service | UUID | Operation | Evidence |
| --- | --- | --- | --- | --- |
| Alert Level | Link Loss | 00002a06-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Alert Level | Immediate Alert | 00002a06-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Alert Level | Casio Immediate Alert | 00002a06-0000-1000-8000-00805f9b34fb | watch to phone, notify | [DEC] |
| Alert Notification Control Point | Casio Alert Notification | 00002a44-0000-1000-8000-00805f9b34fb | watch to phone, indicate | [DEC] |
| Ringer Control Point | Casio Phone Alert Status | 00002a40-0000-1000-8000-00805f9b34fb | both directions | [DEC] |
| Current Time | Casio Current Time | 00002a2b-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Local Time Information | Casio Current Time | 00002a0f-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Casio A Not W Req Not | Casio Virtual Server | 26eb0009-b012-49a8-b1f8-394fb2032b0f | watch to phone, notify | [DEC] |
| Casio A Not Com Set Not | Casio Virtual Server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | watch to phone, notify | [DEC] |
| Casio Virtual Server Feature | Casio Virtual Server | 26eb0008-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| Setting for BLE | Casio Watch Features | 26eb000f-b012-49a8-b1f8-394fb2032b0f | both directions, read and write | [DEC] |
| Destination of Key Commander | Casio Watch Features | 26eb001e-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| DST Flag | Casio Watch Features | 26eb0017-b012-49a8-b1f8-394fb2032b0f | both directions, read and write | [DEC] |
| CCC descriptor | all of the above | 00002902-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |

The Setting for BLE, Destination of Key Commander and DST Flag accesses go to their characteristics directly. If the watch also exposes the All Features characteristic 26eb002d, the client attaches its tunnelling server and the same accesses tunnel as class 0x11, 0x19 and a direct read respectively. Family 2 watches are not expected to expose that characteristic. [DEC][?]

## Feature and opcode table

| Command | Characteristic | Operation | Payload | Evidence |
| --- | --- | --- | --- | --- |
| Read setting for BLE | CWFS Setting for BLE | R | response payload in Payload layouts | [DEC] |
| Write setting for BLE | CWFS Setting for BLE | write, no response | modified read value | [DEC] |
| Write link loss alert level | LLS Alert Level | write, no response | 1 byte: 0 no alert, 1 mild, 2 high | [DEC] |
| Write discover request | IAS Alert Level | write, with response | 1 byte: F4 | [DEC] |
| Enable find me notifications | CIAS Alert Level CCC | W | 01 00 | [DEC] |
| Enable alert notification indications | CANS Control Point CCC | W | 02 00 | [DEC] |
| Enable ringer notifications | CPASS Ringer Control Point CCC | W | 01 00 | [DEC] |
| Enable request notifications | CVSS A Not W Req Not CCC | W | 01 00 | [DEC] |
| Enable common setting notifications | CVSS A Not Com Set Not CCC | W | 01 00 | [DEC] |
| Write key commander destination | CWFS Destination of Key Commander | write, no response | UTF-8 music control target name bytes | [DEC] |
| Write current time | CCTS Current Time | write, no response | 10 bytes, layout in Payload layouts | [DEC] |
| Write local time information | CCTS Local Time Information | write, no response | 2 bytes | [DEC] |
| Write virtual server features | CVSS Virtual Server Feature | write, no response | 2 bytes: flags, 00 | [DEC] |
| Read DST flag | CWFS DST Flag | R | response payload in Payload layouts | [DEC] |
| Write DST flag | CWFS DST Flag | write, no response | modified read value | [DEC] |
| Watch request notification | CVSS A Not W Req Not | N | 3 bytes: service id u16le, request type | [DEC] |

## Connect sequence

The handler runs a message driven state machine. New connections and reconnections run the same sequence because the handler reads no identification characteristic. [DEC]

1. Service check. All nine primary services must exist. [DEC]
2. If the connection follows a Bluetooth state change, sleep 2000 ms before the first write. Read Setting for BLE from 26eb000f. Response timeout 10 seconds. [DEC]
3. On a successful read, modify the value and write it back. The modification clears the high performance mode fields: bytes 5 and 6 become the connection interval 240 in 1.25 ms units (F0 00), byte 7 becomes the slave latency 4, byte 8 becomes 00. No other bytes change for this family. On a failed read, skip to step 5. [DEC]
4. After the setting write completes, an unbonded watch enters the pairing task described below. The write response timeout is 10 seconds. [DEC]
5. Write the link loss alert level to the Link Loss Service Alert Level characteristic. One byte, write type no response. The value comes from a stored preference: 0 no alert, 1 mild alert, 2 high alert, default mild alert (01). [DEC]
6. Enable notifications on the Casio Immediate Alert Service Alert Level characteristic, CCC value 01 00. [DEC]
7. Enable indications on the Casio Alert Notification Service Alert Notification Control Point characteristic, CCC value 02 00. [DEC]
8. Enable notifications on the Casio Phone Alert Status Service Ringer Control Point characteristic, CCC value 01 00. [DEC]
9. Enable notifications on the Casio Virtual Server Service A Not W Req Not characteristic, CCC value 01 00. [DEC]
10. Write the Destination of Key Commander characteristic 26eb001e with the UTF-8 bytes of the configured music control target name. Write type no response. A null name would be replaced by the string NAP. [DEC]
11. Sleep 100 ms, then write the value F4 to the standard Immediate Alert Service Alert Level characteristic with write type with response. The value is a vendor specific discover request, not a standard alert level. [DEC]
12. Sleep 100 ms, then enable notifications on the Casio Virtual Server Service A Not Com Set Not characteristic, CCC value 01 00. [DEC]
13. The write phase finishes. If the notified setting phase has not finished, a 60 second no-response timer starts. Any watch request notification cancels that timer. [DEC]
14. The watch sends a request notification on A Not W Req Not: service id 2, request type 1. The client writes the current time to the Current Time characteristic with the 10-byte payload and reason byte 01, because the family flag isWriteCurrentTimeOnChangedCasioANotWReqNot is true for model indices up to 4. Request type 2 instead triggers a 2-byte local time information write. Service id 7 triggers the virtual server feature write. [DEC]
15. A successful current time write completes the watch driven part. The handler sleeps 500 ms and writes the Destination of Key Commander again with the same name. [DEC]
16. Sleep 4000 ms, then read the DST Flag characteristic 26eb0017. [DEC]
17. Update the DST flag value from the bundled city data: for each city, the summer time bit at byte (city index / 8) + 4, bit (city index mod 8), is set or cleared to match the bundled rule. If any bit changed, write the value back. If nothing changed, skip the write. [DEC]
18. The notified setting phase finishes and the session ends. [DEC]

Each request step carries a 20 second response timeout except the setting read and write at 10 seconds. The final wait after step 13 uses 60 seconds. [DEC]

## Connection kinds

No connection kind branching exists in this family. New connections and reconnections run the same sequence because the handler reads no identification characteristic. [DEC]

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

Both entries have family index 2. The app can still test an individual enum entry. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isWorkSpeedServer | Family marked for the work speed server, consumer outside the reviewed code | [DEC][?] |
| isEnableAppControl | Application control support, consumer outside the configuration handler | [DEC][?] |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | Watch time request notification triggers a current time write | [DEC] |
| isRequestConnectionPriorityOnConnect | High connection priority requested on whitelisted handsets | [DEC] |
| isUseDisableMtuReqBitForBLEValue | Sets the MTU request disable bit in BLE settings values | [DEC] |
| isLegacyDefaultAutoReconnectTime | Legacy auto reconnect defaults, hour 5 minute 0 | [DEC] |
| isUseWatchSoft | Watch software update channel exists | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware would update before watch software | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery data rides in usage statistics, default true | [DEC] |

The connection priority request fires only on handset models in a fixed allow list, only when the phone is not a Samsung device, and only in the bond states the code accepts. The family flag alone does not trigger it. [DEC]

### Disabled flags

Every flag below evaluates false for both family 2 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isEnableAlmSetting | isUseOver2AlmSetting | isEnableTmrSetting |
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableTimerNameSetting |
| isEnableExerciseSetting | isEnableTideData | isEnableReminderSetting |
| isEnableRunModeFaceSetting | isEnableCustomAlertSetting | isEnableRunMeasurementSetting |
| isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting | isEnableNotificationManager |
| isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting |
| isEnableUserProfileSetting | isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting |
| isEnableModeCustomize2Setting | isEnableModeCustomize3Setting | isEnableBTCustomDispSetting |
| isUseWT5City | isUseWT2City | isUseCityNameThreeLetterCode |
| isUseCityNameOnDstSettings | isUseReadAndWriteCityName | isUseLocationAndRadioInformation |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteSettingForBasicOnUpdateROM | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteCityNameOnUpdateROM |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep |
| isPartTimeLink | isPartTimeLinkAndAlwaysConnect | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseReadConnectionInterval | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| enableExtendConnectingServer | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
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

| Method | Value for family 2 | Marks |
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

### BLE setting payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Alert bitfield: bits 0 to 1 other alerts, bits 2 to 3 mail, bits 6 to 7 calls |
| 1 | 1 | Alert bitfield: bits 6 to 7 calendar |
| 2 | 1 | Alert bitfield: bits 4 to 5 SNS |
| 3 | 1 | Low nibble vibration pattern, high nibble alarm pattern |
| 4 | 1 | Flags, bit 0x04 and bit 0x08 among them |
| 5 | 2 | Connection interval u16le in 1.25 ms units |
| 7 | 2 | Slave latency u16le |
| 9 | 1 | Termination: 0 disconnect, 3 disconnect and advertise |
| 10 | 1 | Bit 0x40 availability confirmation enable, bit 0x80 confirmation data |
| 17 | 1 | Auto reconnect hour, bit 7 set means disabled |
| 18 | 1 | Auto reconnect minute |
| 19 | 1 | Connecting period |

The auto reconnect offsets 17, 18 and 19 apply because this family does not use feature tunnelling. Tunnelled models use offsets 11, 12 and 13 instead. [DEC] The connect write changes only bytes 5 to 8 for this family. The generic write path also recalculates the auto reconnect hour and minute to avoid collisions with other registered watches, spreading sessions evenly across the day. [DEC]

### DST flag payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 3 | City code, three ASCII characters |
| 3 | 1 | Timezone as a signed byte, the value 0x80 reads as 0 |
| 4 | 13 | Summer time bitfield, city index i at byte (i / 8) + 4 bit (i mod 8) |

The read value must hold at least 17 bytes or the update is skipped. [DEC]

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

The time value is computed in the home city timezone taken from the bundled city data, with the DST offset added when the city observes summer time. [DEC] The byte layout matches the current time payload confirmed on family 32 hardware by the trrrst-watch community project. [HW: F-B100W]

## Bulk transfers

None. The bulk transfer server is created only for models with the usage statistics flag, which is false for family 2, and the handler issues no data request writes. [DEC] The DRSP and CONVOY transfer mechanism is confirmed on other families' hardware: the trrrst-watch project on family 32 and the dakk protocol notes on family 22. [HW: GBD-200][HW: F-B100W]

## Bond behaviour

The setting write at step 4 is followed by a bond state check. When the watch is unbonded, the pairing task runs: it polls the bond state every 300 ms, calls the system bond API once, waits up to 30 polls (9 seconds) for the bond to complete, then continues the sequence at step 5. A watch that reports the pairing error status during the setting write makes the listener wait rather than fail. [DEC] The family flag isNoPairing is false, which enables this task. [DEC]

The system bond API call is enabled unconditionally in the reviewed build. [DEC] Whether GB-5600B and GB-6900B hardware accepts legacy bonding and what pin or confirmation it requires is not recovered. [?]

The service discovery manager characteristic ffffff47-0000-1000-8000-00805f9b34fb can also carry a pairing request from the watch: command 2 makes the client write the mild alert level to the link loss characteristic instead of bonding, because the family flag isPairingInsteadOfLlsAl is false. [DEC]

## Differences between models

No protocol differences exist between GSHOCK_TYPE_B_2KEY and GSHOCK_TYPE_B_3KEY. Both share model index 2, the same handler and identical capability flag values. GSHOCK_TYPE_B_3KEY answers to two advertised names, GB-6900B and GB-X6900B, which is the only model level difference in the family. [DEC]

Compared with family 1, the family 2 handler adds the Casio Watch Features Service and the More Alert Notification Service to its primary list, reads and rewrites the setting for BLE value, writes the key commander destination twice, writes the discover request F4 to the standard immediate alert service, and finishes with a DST flag read and conditional write. Family 1 performs none of these steps. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] All content: handler structure, service list, connect sequence, payload layouts, capability flags, pairing behaviour. Derived from the decompiled Casio software artifacts.
- [?] The current time payload layout and the general request notification mechanism are corroborated by community projects on other families: trrrst-watch for family 32, the dakk protocol notes for family 22. No community project covers family 2 models.
- [?] Watch side behaviour of every step. The music control target name string written to the key commander destination. The pin or confirmation flow of legacy bonding. The consumers of the work speed and application control flags. Whether family 2 hardware exposes the All Features characteristic.

### Quirks

1. The key commander destination is written twice per session, once before the immediate alert write and once after the current time write, with a 4000 ms pause before the DST flag read that follows the second write. [DEC]
2. The client sends the vendor request value F4. It is written with response to the standard immediate alert service. [DEC]
3. A failed setting read does not abort the session. The sequence continues at the link loss alert write. [DEC]
4. The setting write modification for this family reduces to the high performance mode clear in bytes 5 to 8. The alert bitfields and auto reconnect fields pass through unchanged. [DEC]
5. Any watch request notification cancels the pending 60 second no-response timer, not only the expected current time request. [DEC]

### Open questions

1. Whether GB-5600B, GB-6900B and GB-X6900B hardware exposes all nine primary services. The service list is a client requirement, not a capture. [?]
2. The configured music control target name and its maximum length on the wire. [?]
3. The DST flag city list and bit assignments used by the bundled city data for these models. [?]
4. Whether the watch sends request notifications with service ids other than 2 and 7 in practice. [?]
5. The behaviour of the More Alert Notification Service characteristics 26eb001b and 26eb001c, which are required to exist but never touched by the handler. [?]
