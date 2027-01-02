# CasioStb1000 family protocol map

## Scope

`CasioStb1000Handler` handles 1 device entry at family index 4. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `CASIO_STB_1000` | `STB-1000` | 4 | 5 | [DEC] |

The family uses direct GATT characteristic access and does not use the all-features tunnel.

The handler factory routes switch case 5 to CasioStb1000Handler unconditionally. There is no alternate connect type for this family. [DEC]

This family does not use the all-features tunnel. The capability flag isUseAllFeatures() evaluates false because the model index 4 is below the threshold of 9. [DEC] Every feature access is a direct GATT read or write on the characteristic that carries the value. There is no ALL_REQ or ALL_FEAT endpoint, no opcode byte prefix, and no tunnel error notification.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The handler declares nine primary services. The configuration fails if any is missing. [DEC]

| Service | UUID |
| --- | --- |
| Casio alert notification | 26eb0000-b012-49a8-b1f8-394fb2032b0f |
| Casio phone alert status | 26eb0001-b012-49a8-b1f8-394fb2032b0f |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f |
| Casio immediate alert | 26eb0005-b012-49a8-b1f8-394fb2032b0f |
| Casio virtual server | 26eb0007-b012-49a8-b1f8-394fb2032b0f |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f |
| Immediate alert (standard) | 00001802-0000-1000-8000-00805f9b34fb |
| Link loss (standard) | 00001803-0000-1000-8000-00805f9b34fb |
| More alert notification | 26eb001a-b012-49a8-b1f8-394fb2032b0f |

Characteristics accessed during the configuration session: [DEC]

| Characteristic | Service | UUID | Operation |
| --- | --- | --- | --- |
| Setting for BLE | Casio watch features | 26eb000f-b012-49a8-b1f8-394fb2032b0f | R/W |
| DST flag | Casio watch features | 26eb0017-b012-49a8-b1f8-394fb2032b0f | R/W |
| Destination of key commander | Casio watch features | 26eb001e-b012-49a8-b1f8-394fb2032b0f | W/N |
| Alert level | Casio immediate alert | 00002a06-0000-1000-8000-00805f9b34fb | notify (CCC write) |
| Ringer control point | Casio phone alert status | 00002a40-0000-1000-8000-00805f9b34fb | notify (CCC write) |
| Alert request notification (A_NOT_W_REQ_NOT) | Casio virtual server | 26eb0009-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Alert command setting notification (A_NOT_COM_SET_NOT) | Casio virtual server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Alert level | Immediate alert (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |
| Alert level | Link loss (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |

The CCC descriptor is 00002902-0000-1000-8000-00805f9b34fb on every notifying characteristic. The enable value is 01 00 for notifications. [DEC]

## Feature and opcode table

No feature class identifiers or opcodes are used by this family. Every feature access is a direct GATT read or write on the characteristic that carries the value. [DEC]

## Connect sequence

The handler is a message-driven state machine. Each step lists the trigger message, the GATT operation, and the characteristic. All steps are [DEC].

### Main configuration chain

1. Session start. Read Setting for BLE from 26eb000f on the watch features service.
2. On read completion, modify the payload through updateCwfsSBLE and write it back to 26eb000f. If the read returned no value, skip to step 3.
3. Write the alert level to 00002a06 on the standard link loss service 00001803. The value comes from the stored link loss alert level preference.
4. Write the application control name string to the destination of key commander characteristic 26eb001e on the watch features service. The string comes from the stored app control name preference.
5. Write 01 00 to the CCC descriptor of 26eb001e to enable notifications.
6. Write 01 00 to the CCC descriptor of the alert level characteristic 00002a06 on the Casio immediate alert service 26eb0005.
7. Write 01 00 to the CCC descriptor of the ringer control point characteristic 00002a40 on the Casio phone alert status service 26eb0001.
8. Write 01 00 to the CCC descriptor of the A_NOT_W_REQ_NOT characteristic 26eb0009 on the Casio virtual server service 26eb0007.
9. Wait 100 ms. Write the alert level to 00002a06 on the standard immediate alert service 00001802.
10. Wait 100 ms. Write 01 00 to the CCC descriptor of the A_NOT_COM_SET_NOT characteristic 26eb000a on the Casio virtual server service 26eb0007.
11. Mark the write-setting phase complete. The session finishes when the notified-setting phase also completes.

### Notified-setting chain

This chain runs when the watch sends a notification on the destination of key commander characteristic.

1. The watch notifies on 26eb001e. Read the DST flag from 26eb0017 on the watch features service.
2. Run checkAndUpdateCwfsDf against the value. This rewrites the summer time flags for every city in the bundled DST data and handles the extra city case. If the value changed, write it back to 26eb0017 and continue to step 3. If nothing changed, mark the notified-setting phase complete.
3. On write completion, mark the notified-setting phase complete.

The session finishes when both phases are complete. A 60 second no-response timer fails the session if the notified-setting phase does not complete after the write-setting phase. [DEC]

## Connection kinds

The connection kind byte in the BLE features characteristic is not read during the configuration session. The handler runs a fixed operation sequence and never calls the kind-setting method. [DEC] How the watch decides to connect, and whether the connection kind influences behaviour outside the configuration handler, is not recovered. [?]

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

Flags that evaluate true for this model: [DEC]

| Flag | Effect |
|---|---|
| isEnableAppControl | App control name written to key commander destination |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | Current time written when the virtual server request notification arrives |
| isUseDisableMtuReqBitForBLEValue | Disable-MTU-request bit set in BLE settings byte 4 |
| isLegacyDefaultAutoReconnectTime | Default auto reconnect time is 05:00 instead of 00:30 |

Flags that evaluate false for this model: [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAlmSetting | isUseOver2AlmSetting |
| isEnableTmrSetting | isEnableStwTargetTimeSetting | isEnableProgramTmrSetting |
| isEnableTimerNameSetting | isEnableExerciseSetting | isEnableTideData |
| isEnableReminderSetting | isEnableRunModeFaceSetting | isEnableCustomAlertSetting |
| isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting |
| isEnableNotificationManager | isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting |
| isEnableTargetValueSetting | isEnableUserProfileSetting | isEnableMarkingNaviPointSetting |
| isEnableModeCustomizeSetting | isEnableModeCustomize2Setting | isEnableModeCustomize3Setting |
| isEnableBTCustomDispSetting | isUseWT5City | isUseWT2City |
| isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings | isUseReadAndWriteCityName |
| isUseLocationAndRadioInformation | isReadLocationAndRadioInformationBeforeWriteDstWatchState | isUseLocationAndRadioInformationOnHighAccuracy |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteSettingForBasicOnUpdateROM | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM |
| isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isPartTimeLink | isPartTimeLinkAndAlwaysConnect | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseReadConnectionInterval | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| enableExtendConnectingServer | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
| isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress | isNoPairing |
| isLimitedWatchName | isUseGoogleAnalyticsData | isNeedCurrentTimeDiff |
| isUseSpecificateSettingForBLEValue | isCountUpConnectingPeriodValue | isUseShortReadTxPower |
| isUseAllFeatures | isNeedGetSerial | isSendAnalyticsForAWS |
| isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isUseCEPData | isUseLLEData | isUseLeapSecond |
| isUseMap | isUseSonyFirm | isUseCasioFirm |
| isUseBleFirmAirData | isUseNordicBleFirmAirData | isUseSwimFirmAirData |
| isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM |
| isUsePrimaryBattery | isNeedReadQxCodeOnConfig | isNeedCreateBond |
| isPairingInsteadOfLlsAl | isSmpPairing | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate |
| isUseAirDataAllFile | | |

Flag values: [DEC]

| Method | Value |
|---|---|
| getTimeAdjustmentCount | 1 automatic time session per day |
| getCityListHistorySize | 5 cities |
| getBatteryM1Level | 255 (no low-battery threshold defined) |
| getBatteryLevelOnUpdateROM | 255 |
| getGoogleAnalyticsDataType | usage-statistics version 1 |
| getDstIdModelNumForAirDataServer | "0000" (no DST data server model) |

## Payload layouts

### BLE settings payload

The Setting for BLE characteristic holds the BLE link and alert preferences. For this legacy family the payload offsets differ from the all-features layout. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 to 2 | 3 | Alert bitfields for notification categories |
| 3 | 1 | Vibration pattern and alarm sound |
| 4 | 1 | Flags including the disable-MTU-request bit 0x08 |
| 5 to 6 | 2 | Connection interval, little-endian, units of 1.25 ms |
| 7 to 8 | 2 | Slave latency, little-endian |
| 9 | 1 | Termination request, 0 terminate, 3 terminate and advertise |
| 17 | 1 | Auto reconnect hour, bits 0 to 6, bit 7 set means disabled |
| 18 | 1 | Auto reconnect minute, 0 to 59 |
| 19 | 1 | Connecting period in minutes |

The offsets 17, 18 and 19 apply because isUseAllFeatures() is false. All-features families use offsets 11, 12 and 13 instead. [DEC]

On read-modify-write during connect, updateCwfsSBLE applies these changes for this model: [DEC]

1. isUseReadConnectionInterval() is false, so the connection interval is rewritten. isUseShortConnectionInterval() is false and isEnableHighPerformanceMode() is false, so setBLEHighPerformanceMode(false) runs. This sets bytes 5 to 6 to 240 little-endian (300 ms divided by 1.25 ms), byte 7 to 4, and byte 8 to 0.
2. isPartTimeLink() is false, so the auto reconnect hour and minute are not validated or replaced.
3. isUseSpecificateSettingForBLEValue() is false, so the alert bitfields in bytes 0 to 3 are not overwritten.

The default auto reconnect time is 05:00 because isLegacyDefaultAutoReconnectTime() is true. The non-legacy default is 00:30. [DEC]

### DST flag payload

The DST flag characteristic carries city and summer time data. The payload is at least 17 bytes. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 to 2 | 3 | City code as three ASCII characters |
| remaining | varies | Summer time flags per city, time zone offset |

The checkAndUpdateCwfsDf function iterates the bundled city list and rewrites the summer time flag for each city. When the city code matches the extra-city code, it also validates the time zone against the stored extra city and falls back to the UTC city on mismatch. [DEC] The exact bit layout of the summer time flags is not recovered. [?]

## Bulk transfers

No bulk transfer channels are used. The DRSP and CONVOY characteristics are not accessed by this handler. No bulk transfer categories apply. [DEC]

## Bond behaviour

The SMP pairing flag isSmpPairing() is false. The create-bond flag isNeedCreateBond() is false. The no-pairing flag isNoPairing() is false because the model index 4 is below the threshold of 7. [DEC]

The bond flow in the write path checks the system bond state after writing Setting for BLE. When the device is not bonded and isNoPairing() is false, a pairing task runs that can call the system createBond API. [DEC] Whether this produces a bond on the STB-1000 is not verified on hardware. [?]

## Differences between models

The STB-1000 is the only model at family index 4. It sits between the G-Shock type B families at index 2 and 3 and the EQB-500 at index 5. Compared to the EQB family handlers, the STB-1000 handler uses nine primary services instead of two, writes the control name to the key commander destination, reads and writes the DST flag, and does not read the basic setting or the DST watch state. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

| Claim | Mark |
|---|---|
| Handler name, family index, switch case, primary service list | [DEC] |
| Characteristic UUIDs and directions | [DEC] |
| Connect handshake sequence and message flow | [DEC] |
| Setting for BLE payload offsets 17, 18, 19 for legacy families | [DEC] |
| updateCwfsSBLE modification logic | [DEC] |
| DST flag check and update logic | [DEC] |
| Capability flag values | [DEC] |
| Default auto reconnect time 05:00 | [DEC] |
| Connection kind not read during configuration | [DEC] |
| DST flag bit-level layout | [?] |
| Whether the system bond flow produces a bond on this model | [?] |
| Watch-side behaviour of every characteristic | [?] |
| Advertised name on real hardware | [?] |

No community project covers the STB-1000. The trrrst-watch project covers the F-B100W at family index 32. The dakk protocol notes cover the GBD-200 at family index 22. Neither overlaps this family.
