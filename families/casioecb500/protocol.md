# CasioEcb500 family protocol map

## Scope

`CasioEcb500Handler` handles 1 device entry at family index 6. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `CASIO_ECB_500` | `ECB-500` | 6 | 8 | [DEC] |

The factory selects this handler for `ConnectType.NORMAL` and `CasioEqb500FindMeHandler` for other connect types. [DEC]

An alternate connect path uses CasioEqb500FindMeHandler when the connect type is find me.

The family uses direct GATT characteristic access and does not use the all-features tunnel.

The handler factory routes switch case 8 by connect type. Connect type NORMAL selects CasioEcb500Handler. Any other connect type selects CasioEqb500FindMeHandler. [DEC] Family index 6 is shared with the EQB-510, which has its own normal handler CasioEqb510Handler at switch case 7. [DEC]

This family does not use the all-features tunnel. The capability flag isUseAllFeatures() evaluates false because the model index 6 is below the threshold of 9. [DEC] Every feature access is a direct GATT read or write on the characteristic that carries the value.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The normal handler declares two primary services. The configuration fails if either is missing. [DEC]

| Service | UUID |
| --- | --- |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f |
| Casio virtual server | 26eb0007-b012-49a8-b1f8-394fb2032b0f |

Characteristics accessed during the normal configuration session: [DEC]

| Characteristic | Service | UUID | Operation |
| --- | --- | --- | --- |
| Setting for BLE | Casio watch features | 26eb000f-b012-49a8-b1f8-394fb2032b0f | R/W |
| Setting for alarm | Casio watch features | 26eb0013-b012-49a8-b1f8-394fb2032b0f | R |
| DST watch state | Casio watch features | 26eb0025-b012-49a8-b1f8-394fb2032b0f | R/W |
| Version information | Casio watch features | 26eb0028-b012-49a8-b1f8-394fb2032b0f | R/W |
| Alert level | Casio immediate alert | 00002a06-0000-1000-8000-00805f9b34fb | notify (CCC write) |
| Alert level | Link loss (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |
| Alert level | Immediate alert (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |
| Alert request notification (A_NOT_W_REQ_NOT) | Casio virtual server | 26eb0009-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Alert command setting notification (A_NOT_COM_SET_NOT) | Casio virtual server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Current time | Casio current time | 00002a2b-0000-1000-8000-00805f9b34fb | W |

The watch features service 26eb000d-b012-49a8-b1f8-394fb2032b0f, the Casio immediate alert service 26eb0005-b012-49a8-b1f8-394fb2032b0f, and the standard link loss and immediate alert services are accessed but are not in the primary service list. Their absence does not fail the configuration. The corresponding operation is skipped and the state machine advances. [DEC]

The CCC descriptor is 00002902-0000-1000-8000-00805f9b34fb. The enable value is 01 00 for notifications. [DEC]

## Feature and opcode table

No feature class identifiers or opcodes are used by this family. Every feature access is a direct GATT read or write on the characteristic that carries the value. [DEC]

## Connect sequence

The handler is a message-driven state machine. All steps are [DEC].

1. Session start. When the wait-on-first-write flag is set, pause 2000 ms. Read Setting for BLE from 26eb000f on the watch features service.
2. On read completion, modify the payload through updateCwfsSBLE and write it back to 26eb000f. If the read returned no value, skip to step 3.
3. Write the alert level to 00002a06 on the standard link loss service 00001803. The value comes from the stored link loss alert level preference.
4. Write 01 00 to the CCC descriptor of the alert level characteristic 00002a06 on the Casio immediate alert service 26eb0005.
5. Write 01 00 to the CCC descriptor of the A_NOT_W_REQ_NOT characteristic 26eb0009 on the Casio virtual server service 26eb0007.
6. Read the alarm setting from 26eb0013 on the watch features service. The read is a single direct characteristic read. The split two-slot alarm read applies only to all-features families and is not used here even though the over-two-alarm capability flag is true.
7. Read the DST watch state from 26eb0025 on the watch features service.
8. Build the DST watch state values through DstWatchStateValuesCreator.getDstWatchStateValuesOn5427 and write them back. This creator targets the 5427 module generation and writes a single value with watch numbers 41, 42 and 43.
9. Wait 100 ms. Write the alert level to 00002a06 on the standard immediate alert service 00001802.
10. Wait 100 ms. Write 01 00 to the CCC descriptor of the A_NOT_COM_SET_NOT characteristic 26eb000a on the Casio virtual server service 26eb0007.
11. Mark the write-setting phase complete. The session finishes when the notified-setting phase also completes.

### Find-me notification chain

When the watch sends an alert level notification on the Casio immediate alert service 26eb0005, the handler sets the find-me success cause, marks the notified-setting phase complete, and finishes the session. [DEC] This is the watch-to-phone find-me direction. The phone sounds the alert outside the configuration flow. [DEC]

### Version information chain

This chain runs when the virtual server feature write completes. The trigger for that write sits outside the configuration handler. [?]

1. Read the version information from 26eb0028 on the watch features service.
2. Extract the DST data version byte. Compare it against the bundled DST data version. If they match, write the version information back unchanged. If they differ and the session is a pairing connect, set a flag that shows a reconnect request to the user and write the version back. Otherwise send the bundled DST data to the watch through the CONVOY channel with the city-selection flag set to true.
3. On DST data send completion, mark the DST version as updated and write the bundled DST version to the version information characteristic.
4. On version information write completion, if the DST version was updated, show a time zone updated notification to the user.

The pairing-connect branch that defers the DST update is unreachable in the reviewed build because the enable-update-DST-on-pairing check always returns false. [DEC]

The difference from the EQB-510 handler is the city-selection flag passed to the DST data send: true for ECB-500, false for EQB-510. [DEC] The meaning of that flag is not recovered. [?]

### Current time request chain

This chain runs when the watch sends an A_NOT_W_REQ_NOT notification carrying service identifier 2 and value 1. Service identifier 2 is the Casio current time service. [DEC]

1. Clear the write-enable-CCC flag. Write 00 00 to the CCC descriptor of 26eb0009 to disable notifications.
2. Write 00 00 to the CCC descriptor of 26eb000a to disable notifications.
3. Write the current time to 00002a2b on the Casio current time service 26eb0002.
4. On write completion, mark the notified-setting phase complete.

### Connect types

The connection client defines two connect types: NORMAL and FINDME. [DEC] The FINDME type is set when a configuration session finishes with the find-me success cause and routes the next connection to the find-me handler. [DEC] The find-me handler for this family is documented in the EQB-500 family map. It declares only the Casio immediate alert service 26eb0005-b012-49a8-b1f8-394fb2032b0f as primary and runs a three-step sequence: enable alert level notifications, enable the virtual server command setting notification, finish. [DEC]

During a FINDME connection the signal strength polling reads the device name characteristic on the generic access service instead of the TX power level characteristic on the TX power service. [DEC]

## Connection kinds

The connection kind byte in the BLE features characteristic is not read during the configuration session. The handler runs a fixed operation sequence and never calls the kind-setting method. [DEC]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Disabled | [DEC] |
| `isUseMultiple` | Disabled | [DEC] |
| `isPartTimeLink` | Enabled | [DEC] |
| `isPartTimeLinkAndAlwaysConnect` | Disabled | [DEC] |
| `getTimeAdjustmentCount` | 1 | [DEC] |
| `isEnableAlmSetting` | Enabled | [DEC] |
| `isUseOver2AlmSetting` | Enabled | [DEC] |
| `isEnableTmrSetting` | Enabled | [DEC] |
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
| isEnableAlmSetting | Alarm settings access |
| isUseOver2AlmSetting | Over-two-alarm layout flag, inert on legacy transport |
| isEnableTmrSetting | Countdown timer settings access |
| isUseCityNameOnDstSettings | City name used on DST settings |
| isPartTimeLink | Part-time link session model |
| isUseShortConnectionInterval | Short connection interval written on connect |
| enableExtendConnectingServer | Extended connect handling |
| isUseSTWOnExtendConnecting | Stopwatch on extended connect |
| isRequestConnectionPriorityOnConnect | High connection priority requested |
| isCountUpConnectingPeriodValue | Connecting period counts up |
| isUseDisableMtuReqBitForBLEValue | Disable-MTU-request bit set in BLE settings byte 4 |
| isLegacyDefaultAutoReconnectTime | Default auto reconnect time is 05:00 instead of 00:30 |

Flags that evaluate false for this model: [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableTimerNameSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableModeCustomize3Setting | isEnableBTCustomDispSetting | isUseWT5City |
| isUseWT2City | isUseCityNameThreeLetterCode | isUseReadAndWriteCityName |
| isUseLocationAndRadioInformation | isReadLocationAndRadioInformationBeforeWriteDstWatchState | isUseLocationAndRadioInformationOnHighAccuracy |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteSettingForBasicOnUpdateROM | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM |
| isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isPartTimeLinkAndAlwaysConnect | isUseMultiple | isUseNotificationManagerServer |
| isUseScheduleTimerServer | isEnableHighPerformanceMode | isUseReadConnectionInterval |
| isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot | isMoveHandOnChangeDay |
| isSpecialSupportForRandomAddress | isNoPairing | isLimitedWatchName |
| isUseGoogleAnalyticsData | isNeedCurrentTimeDiff | isUseSpecificateSettingForBLEValue |
| isUseShortReadTxPower | isUseAllFeatures | isNeedGetSerial |
| isSendAnalyticsForAWS | isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected |
| isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isUseCEPData | isUseLLEData |
| isUseLeapSecond | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isUseBleFirmAirData | isUseNordicBleFirmAirData |
| isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId |
| isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery | isNeedReadQxCodeOnConfig |
| isNeedCreateBond | isPairingInsteadOfLlsAl | isSmpPairing |
| isUseSotbWatchSoft | isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate |
| isNeedCheckBatteryLevelBeforeUpdate | isUseAirDataAllFile | |

Flag values: [DEC]

| Method | Value |
|---|---|
| getTimeAdjustmentCount | 1 automatic time session per day |
| getCityListHistorySize | 6 cities |
| getBatteryM1Level | 255 (no low-battery threshold defined) |
| getBatteryLevelOnUpdateROM | 255 |
| getGoogleAnalyticsDataType | usage-statistics version 1 |
| getDstIdModelNumForAirDataServer | "0000" (no DST data server model) |

## Payload layouts

### Alarm setting payload

The alarm setting characteristic carries the alarm records. The decompiled artifacts define a four-byte record per alarm. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Flags: 0x40 alarm on daily, 0x20 one time, 0x10 snooze, 0x80 hourly chime on alarm 1 only |
| 1 | 1 | Reserved |
| 2 | 1 | Hour, 0 to 23 |
| 3 | 1 | Minute, 0 to 59 |

The over-two-alarm capability flag isUseOver2AlmSetting() is true for this model. On all-features families this splits the five alarms across two feature identifiers, 0x15 for alarm 1 and 0x16 for alarms 2 to 5. On this legacy family the split does not apply because the split read requires the all-features server, which is absent. [DEC] How many alarm records the single direct read returns is not recovered. [?]

### DST watch state payload

The DST watch state characteristic carries a fourteen-byte value. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Home time watch number |
| 1 | 1 | World time watch number |
| 2 | 1 | Home time DST state: bit 0 DST on, bit 1 auto full, bit 2 auto repeat |
| 3 | 1 | World time DST state, same bits as byte 2 |
| 4 to 5 | 2 | City number 1, little-endian |
| 6 to 7 | 2 | City number 2, little-endian |
| 8 to 9 | 2 | City number 3, little-endian |
| 10 to 11 | 2 | City number 4, little-endian |
| 12 to 13 | 2 | City number 5, little-endian |

City number special values: 0xFFFF no city, 0xFFFD unsupported, 0xFFFE, 0xFFFC and 0xFFFB cleared. [DEC]

The DstWatchStateValuesCreator.getDstWatchStateValuesOn5427 function reads the home city from the bundled DST data, sets the home watch number to 41, maps the world city numbers through the platform city numbering, and writes city numbers at offsets 6, 10 and 12. Offset 4 is set to 0xFFFF. [DEC] The EQB-510 uses the standard creator instead, which writes watch number 0 at offset 0 and reads city numbers from offsets 4 and 6. [DEC]

### Version information payload

The version information characteristic carries the firmware and data versions. The layout is identical to the EQB-510 version information payload. Byte 0 holds the DST data version, byte 1 the DST identifier, byte 3 the rewritable watch software version, and byte 12 the BLE firmware version. [DEC] Only byte 0 is read by this handler. [DEC]

### BLE settings payload

The Setting for BLE characteristic uses the legacy layout because isUseAllFeatures() is false. [DEC]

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

On read-modify-write during connect, updateCwfsSBLE applies these changes for this model: [DEC]

1. isUseReadConnectionInterval() is false, so the connection interval is rewritten. isUseShortConnectionInterval() is true, so setBLEShortConnectionInterval runs. This sets bytes 5 to 6 to 80 little-endian (100 ms divided by 1.25 ms), byte 7 to 4, and byte 8 to 0.
2. isPartTimeLink() is true and isPartTimeLinkAndAlwaysConnect() is false, so the auto reconnect hour and minute are validated. Invalid values are replaced with the default. The default is 05:00 because isLegacyDefaultAutoReconnectTime() is true.
3. isUseSpecificateSettingForBLEValue() is false, so the alert bitfields in bytes 0 to 3 are not overwritten.

The write path also computes a non-conflicting auto reconnect schedule across all paired watches and writes the result back to bytes 17 and 18. [DEC] Unlike the EQB-500 and EQB-510, isMoveHandOnChangeDay() is false for this model, so the midnight shift does not apply. [DEC]

### Current time payload

The current time characteristic carries a ten-byte value. The layout is identical to the EQB-510 current time payload: year little-endian at offsets 0 to 1, month at 2, day at 3, hour at 4, minute at 5, second at 6, day of week at 7 with Monday 1 to Sunday 7, sub-second fraction at 8, and adjust reason at 9 with values 0 none, 1 manual, 4 timezone change, 8 daylight saving. [DEC]

## Bulk transfers

No DRSP or CONVOY bulk transfer channel is opened during the normal configuration session. The DST data send in the version information chain writes through the CONVOY characteristic with data kind 2, but the message format and chunking for that transfer are not recovered from the decompiled artifacts. [DEC] [?]

## Bond behaviour

The SMP pairing flag isSmpPairing() is false. The create-bond flag isNeedCreateBond() is false. The no-pairing flag isNoPairing() is false because the model index 6 is below the threshold of 7. [DEC]

The bond flow in the write path checks the system bond state after writing Setting for BLE. When the device is not bonded and isNoPairing() is false, a pairing task runs that can call the system createBond API. [DEC] Whether this produces a bond on the ECB-500 is not verified on hardware. [?]

## Differences between models

Family index 6 holds two models: EQB-510 at switch case 7 and ECB-500 at switch case 8. Both share the same capability flags because the flags compare the model index, and both models have index 6. [DEC] The handlers differ in these steps:

| Step | EQB-510 | ECB-500 |
|---|---|---|
| DST watch state creator | getDstWatchStateValues | getDstWatchStateValuesOn5427 |
| Alarm read | none | reads alarm setting after virtual server CCC |
| Casio immediate alert CCC | not written | written before virtual server CCC |
| Find-me notification | not handled | sets find-me success cause |
| DST data send flag | false | true |
| Move-hand-on-change-day | true | false |

The capability flags that differ between the two models at the same family index come from model-specific comparisons rather than the index comparison: isUseOver2AlmSetting(), isEnableTmrSetting(), isUseCityNameOnDstSettings() and isMoveHandOnChangeDay() test the model enum directly. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

| Claim | Mark |
|---|---|
| Handler names, family index, switch case, primary service lists | [DEC] |
| Connect type enum and factory dispatch | [DEC] |
| Characteristic UUIDs and directions | [DEC] |
| Normal connect handshake sequence | [DEC] |
| Find-me notification chain | [DEC] |
| Version information chain | [DEC] |
| Current time request chain | [DEC] |
| Alarm setting payload layout | [DEC] |
| DST watch state payload layout | [DEC] |
| BLE settings payload offsets 17, 18, 19 for legacy families | [DEC] |
| Current time payload layout | [DEC] |
| Capability flag values | [DEC] |
| Default auto reconnect time 05:00 | [DEC] |
| Short connection interval value 80 (100 ms) | [DEC] |
| Split alarm read inert on legacy transport | [DEC] |
| Connection kind not read during configuration | [DEC] |
| Number of alarm records returned by the direct read | [?] |
| Trigger for the virtual server feature write | [?] |
| CONVOY message format for the DST data send | [?] |
| Meaning of the DST data send city-selection flag | [?] |
| Whether the system bond flow produces a bond on this model | [?] |
| Watch-side behaviour of every characteristic | [?] |
| Advertised name on real hardware | [?] |

No community project covers the ECB-500. The trrrst-watch project covers the F-B100W at family index 32. The dakk protocol notes cover the GBD-200 at family index 22. Neither overlaps this family.
