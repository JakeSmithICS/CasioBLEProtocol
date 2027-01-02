# CasioEqb500 family protocol map

## Scope

`CasioEqb500Handler` handles 1 device entry at family index 5. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `CASIO_EQB_500` | `EQB-500` | 5 | 6 | [DEC] |

The factory selects this handler for `ConnectType.NORMAL` and `CasioEqb500FindMeHandler` for other connect types. [DEC]

An alternate connect path uses CasioEqb500FindMeHandler when the connect type is find me.

The family uses direct GATT characteristic access and does not use the all-features tunnel.

The handler factory routes switch case 6 by connect type. Connect type NORMAL selects CasioEqb500Handler. Any other connect type selects CasioEqb500FindMeHandler. [DEC] The only other connect type in the decompiled enum is FINDME. [DEC]

This family does not use the all-features tunnel. The capability flag isUseAllFeatures() evaluates false because the model index 5 is below the threshold of 9. [DEC] Every feature access is a direct GATT read or write on the characteristic that carries the value.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The normal handler declares two primary services. The configuration fails if either is missing. [DEC]

| Service | UUID | Handler |
| --- | --- | --- |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f | CasioEqb500Handler |
| Casio virtual server | 26eb0007-b012-49a8-b1f8-394fb2032b0f | CasioEqb500Handler |
| Casio immediate alert | 26eb0005-b012-49a8-b1f8-394fb2032b0f | CasioEqb500FindMeHandler |

Characteristics accessed during the normal configuration session: [DEC]

| Characteristic | Service | UUID | Operation |
| --- | --- | --- | --- |
| Setting for BLE | Casio watch features | 26eb000f-b012-49a8-b1f8-394fb2032b0f | read, write, indicate (CCC write) |
| Setting for basic | Casio watch features | 26eb0011-b012-49a8-b1f8-394fb2032b0f | R/W |
| Alert level | Link loss (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |
| Alert level | Immediate alert (standard) | 00002a06-0000-1000-8000-00805f9b34fb | W |
| Alert request notification (A_NOT_W_REQ_NOT) | Casio virtual server | 26eb0009-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Alert command setting notification (A_NOT_COM_SET_NOT) | Casio virtual server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |
| Current time | Casio current time | 00002a2b-0000-1000-8000-00805f9b34fb | W |
| Local time information | Casio current time | 00002a0f-0000-1000-8000-00805f9b34fb | W |
| Virtual server feature | Casio virtual server | 26eb0008-b012-49a8-b1f8-394fb2032b0f | W |

The watch features service 26eb000d-b012-49a8-b1f8-394fb2032b0f and the standard link loss and immediate alert services are accessed but are not in the primary service list. Their absence does not fail the configuration. The corresponding operation is skipped and the state machine advances. [DEC]

Characteristics accessed during the find-me session: [DEC]

| Characteristic | Service | UUID | Operation |
| --- | --- | --- | --- |
| Alert level | Casio immediate alert | 00002a06-0000-1000-8000-00805f9b34fb | notify (CCC write) |
| Alert command setting notification (A_NOT_COM_SET_NOT) | Casio virtual server | 26eb000a-b012-49a8-b1f8-394fb2032b0f | notify (CCC write) |

The CCC descriptor is 00002902-0000-1000-8000-00805f9b34fb. The enable value is 01 00 for notifications and 02 00 for indications. The Setting for BLE characteristic uses indications. [DEC]

## Feature and opcode table

No feature class identifiers or opcodes are used by this family. Every feature access is a direct GATT read or write on the characteristic that carries the value. [DEC]

## Connect sequence

The handler is a message-driven state machine. All steps are [DEC].

1. Session start. When the wait-on-first-write flag is set, pause 2000 ms. The random-address check returns false in the reviewed build, so the BLE features read is skipped and the state machine advances directly.
2. Select the default handler task. The random-address task is selected only when the limited-random-address check passes, which requires the random-address flag that always returns false. Read Setting for BLE from 26eb000f on the watch features service.
3. On read completion, modify the payload through updateCwfsSBLE and write it back to 26eb000f. If the read returned no value, skip to step 4.
4. Write the alert level to 00002a06 on the standard link loss service 00001803. The value comes from the stored link loss alert level preference.
5. Read Setting for basic from 26eb0011 on the watch features service.
6. Run checkAndUpdateCwfsSBasic against the value. This rewrites the second city DST offset and time zone from the bundled city data. If the value changed, write it back to 26eb0011 and continue to step 7. If nothing changed, continue to step 7 directly.
7. Write 01 00 to the CCC descriptor of the A_NOT_W_REQ_NOT characteristic 26eb0009 on the Casio virtual server service 26eb0007.
8. Write 02 00 to the CCC descriptor of the Setting for BLE characteristic 26eb000f to enable indications.
9. Wait 100 ms. Write the alert level to 00002a06 on the standard immediate alert service 00001802.
10. Wait 100 ms. Write 01 00 to the CCC descriptor of the A_NOT_COM_SET_NOT characteristic 26eb000a on the Casio virtual server service 26eb0007.
11. Mark the write-setting phase complete. The session finishes when the notified-setting phase also completes.

### Current time request chain

This chain runs when the watch sends an A_NOT_W_REQ_NOT notification carrying service identifier 2 and value 1. Service identifier 2 is the Casio current time service. [DEC]

1. Clear the write-enable-CCC flag. Write 00 00 to the CCC descriptor of 26eb0009 to disable notifications.
2. Write 00 00 to the CCC descriptor of 26eb000a to disable notifications.
3. Write the current time to 00002a2b on the Casio current time service 26eb0002. The payload is the ten-byte time value described below.
4. On write completion, mark the notified-setting phase complete.

### BLE settings notification chain

When the watch sends a Setting for BLE notification on 26eb000f, the handler marks the notified-setting phase complete. [DEC]

### Random-address branch

A second handler task exists for the limited-random-address case. It is unreachable in the reviewed build because the random-address check always returns false. [DEC] The branch differs from the default task in these steps:

1. After the Setting for basic read and optional write, write 02 00 to the Setting for BLE CCC descriptor instead of the A_NOT_W_REQ_NOT CCC descriptor.
2. On Setting for BLE CCC completion, write the virtual server feature flags to 26eb0008 on the Casio virtual server service. The flags byte marks which Casio services are present: bit 0 current time, bit 1 alert notification, bit 2 phone alert status, bit 3 immediate alert. A second byte follows with value 0. [DEC]
3. On virtual server feature write completion, write the local time information to 00002a0f on the Casio current time service. The payload is two bytes: time zone offset divided by 15, then DST offset divided by 15. [DEC]
4. On local time information write completion, write the current time to 00002a2b.
5. Request a high connection priority through the platform Bluetooth stack.

### Connect types

The connection client defines two connect types: NORMAL and FINDME. [DEC] The connect type is stored in the watch record and passed to the handler factory on every connection. [DEC]

The FINDME type is set when a configuration session finishes with the find-me success cause. That cause is produced when the watch connects to request a phone alert. [DEC] On the next connection the stored FINDME type routes the session to the find-me handler instead of the normal handler. [DEC]

During a FINDME connection the signal strength polling reads the device name characteristic on the generic access service instead of the TX power level characteristic on the TX power service. [DEC]

### Find-me connect handshake

The find-me handler declares one primary service, the Casio immediate alert service 26eb0005. [DEC] All steps are [DEC].

1. Session start. When the wait-on-first-write flag is set, pause 2000 ms. The random-address check returns false, so the state machine advances directly.
2. Record the limited-random-address flag, which is false in the reviewed build. Write 01 00 to the CCC descriptor of the alert level characteristic 00002a06 on the Casio immediate alert service 26eb0005.
3. Write 01 00 to the CCC descriptor of the A_NOT_COM_SET_NOT characteristic 26eb000a on the Casio virtual server service 26eb0007. This service is not in the primary list for this handler. If it is absent the operation is skipped and the state machine advances.
4. Mark both phases complete and finish the session.

When the watch sends an alert level notification on the Casio immediate alert service, the configuration layer records the find-me event. Alert level value 2 is high alert and value 0 is no alert. [DEC]

## Connection kinds

The connection kind byte in the BLE features characteristic is not read during a normal configuration session. The handler runs a fixed operation sequence and never calls the kind-setting method. [DEC] The BLE features read appears only in the random-address branch, which is unreachable in the reviewed build because the random-address check always returns false. [DEC]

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
| isEnableAlmSetting | Alarm settings access |
| isPartTimeLink | Part-time link session model |
| isTriggerEmailCheckFromWatch | Watch can trigger an email check |
| enableExtendConnectingServer | Extended connect handling |
| isUseSTWOnExtendConnecting | Stopwatch on extended connect |
| isMoveHandOnChangeDay | Hand move on day change, shifts auto reconnect off midnight |
| isRequestConnectionPriorityOnConnect | High connection priority requested |
| isSpecialSupportForRandomAddress | Random-address support branch exists |
| isCountUpConnectingPeriodValue | Connecting period counts up |
| isUseDisableMtuReqBitForBLEValue | Disable-MTU-request bit set in BLE settings byte 4 |
| isLegacyDefaultAutoReconnectTime | Default auto reconnect time is 05:00 instead of 00:30 |

Flags that evaluate false for this model: [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isUseOver2AlmSetting |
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
| isPartTimeLinkAndAlwaysConnect | isUseMultiple | isUseNotificationManagerServer |
| isUseScheduleTimerServer | isEnableHighPerformanceMode | isUseReadConnectionInterval |
| isUseShortConnectionInterval | isWriteCurrentTimeOnChangedCasioANotWReqNot | isNoPairing |
| isLimitedWatchName | isUseGoogleAnalyticsData | isNeedCurrentTimeDiff |
| isUseSpecificateSettingForBLEValue | isUseShortReadTxPower | isUseAllFeatures |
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
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | isUseAirDataAllFile |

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

1. isUseReadConnectionInterval() is false, so the connection interval is rewritten. isUseShortConnectionInterval() is false and isEnableHighPerformanceMode() is false, so setBLEHighPerformanceMode(false) runs. This sets bytes 5 to 6 to 240 little-endian (300 ms divided by 1.25 ms), byte 7 to 4, and byte 8 to 0.
2. isPartTimeLink() is true and isPartTimeLinkAndAlwaysConnect() is false, so the auto reconnect hour and minute are validated. Invalid values are replaced with the default. The default is 05:00 because isLegacyDefaultAutoReconnectTime() is true.
3. isUseSpecificateSettingForBLEValue() is false, so the alert bitfields in bytes 0 to 3 are not overwritten.

The write path also computes a non-conflicting auto reconnect schedule across all paired watches and writes the result back to bytes 17 and 18. [DEC] When isMoveHandOnChangeDay() is true, as it is for this model, an auto reconnect time between 00:00 and 00:04 is moved to 00:05. [DEC]

### Basic settings payload

The Setting for basic characteristic carries the watch preferences and the second city block. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Bitflags: 0x01 24-hour display, 0x02 operation sound, 0x04 auto light, 0x10 power saving, 0x20 beep, 0x40 vibration |
| 1 | 1 | Light duration in seconds, 3 or 6 |
| 3 | 1 | Date order |
| 4 | 1 | Language |
| 7 to 8 | 2 | Second city code, little-endian |
| 9 | 1 | Second city DST offset, 0 standard time, 4 daylight time |
| 10 | 1 | Second city time zone, signed, units of 15 minutes |

The checkAndUpdateCwfsSBasic function looks up the second city code in the bundled city list and rewrites bytes 9 and 10 from the current DST rule. [DEC] Bytes 2, 5 and 6 are not assigned in the decompiled artifacts. [?]

### Current time payload

The current time characteristic carries a ten-byte value. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 to 1 | 2 | Year, little-endian |
| 2 | 1 | Month, 1 to 12 |
| 3 | 1 | Day of month, 1 to 31 |
| 4 | 1 | Hour, 0 to 23 |
| 5 | 1 | Minute, 0 to 59 |
| 6 | 1 | Second, 0 to 59 |
| 7 | 1 | Day of week, Monday 1 to Sunday 7 |
| 8 | 1 | Sub-second fraction, milliseconds multiplied by 256 then divided by 1000 |
| 9 | 1 | Adjust reason, 0 none, 1 manual, 4 timezone change, 8 daylight saving |

## Bulk transfers

No bulk transfer channels are used. The DRSP and CONVOY characteristics are not accessed by either handler. No bulk transfer categories apply. [DEC]

## Bond behaviour

The SMP pairing flag isSmpPairing() is false. The create-bond flag isNeedCreateBond() is false. The no-pairing flag isNoPairing() is false because the model index 5 is below the threshold of 7. [DEC]

The bond flow in the write path checks the system bond state after writing Setting for BLE. When the device is not bonded and isNoPairing() is false, a pairing task runs that can call the system createBond API. [DEC] Whether this produces a bond on the EQB-500 is not verified on hardware. [?]

## Differences between models

The EQB-500 is the only model at family index 5. The alternate connect path through CasioEqb500FindMeHandler is shared with the EQB-510 and ECB-500 at family index 6. [DEC] The find-me handler is identical across all three models. The normal handler differs: the EQB-500 handler includes the random-address branch and the basic-setting read, while the EQB-510 and ECB-500 handlers add DST watch state and version information steps. [DEC]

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
| Find-me connect handshake sequence | [DEC] |
| Current time request chain | [DEC] |
| Random-address branch existence and unreachability | [DEC] |
| BLE settings payload offsets 17, 18, 19 for legacy families | [DEC] |
| Setting for basic payload layout | [DEC] |
| Current time payload layout | [DEC] |
| Capability flag values | [DEC] |
| Default auto reconnect time 05:00 | [DEC] |
| Connection kind not read during normal configuration | [DEC] |
| Setting for basic bytes 2, 5, 6 meaning | [?] |
| Whether the system bond flow produces a bond on this model | [?] |
| Watch-side behaviour of every characteristic | [?] |
| Advertised name on real hardware | [?] |
| Whether the random-address branch ever activates on production devices | [?] |

No community project covers the EQB-500. The trrrst-watch project covers the F-B100W at family index 32. The dakk protocol notes cover the GBD-200 at family index 22. Neither overlaps this family.
