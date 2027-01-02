# QW3575 family protocol map

## Scope

`QW3575Handler` handles 2 device entries at family index 34. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GMW_BZ5000` | `GMW-BZ5000` | 34 | 131 | [DEC] |
| `GW_BX5600` | `GW-BX5600` | 34 | 132 | [DEC] |

Shared transport, feature catalogue and connection-kind reference live in ../docs/. This file covers only what the family handler adds on top of those shared layers.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

All feature access tunnels through two characteristics on the primary service 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, one opcode byte | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed read request, multiple mode | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed responses, multiple mode | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel | [DEC] |

The tunnelling rules, error format, timeouts and CCC descriptor usage match the shared transport document. This family enables the multiple-packed variant of the tunnelling. The client activates that mode when the MTU reported in watch condition reaches 185 bytes. [DEC]

## Feature and opcode table

Payload offsets exclude the opcode byte. Operation uses R for read, W for write and N for notify. Layouts come from the shared feature catalogue except where this family differs. [DEC]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | 14 bytes: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9 (0 = terminate, 3 = terminate and advertise again), availability confirmation at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Mandatory header 2 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds). This family is a world-time family and appends the second city block: city code u16le at 7, DST offset at 9 (0 = standard, 4 = daylight), time zone at 10 (signed, 15-minute units) | [DEC] |
| 0x15 | ALM_1 | R/W | One 4-byte alarm record: flags, reserved, hour, minute. Flags: 0x40 = daily, 0x20 = one-time, 0x10 = snooze. Bit 7 marks the hourly chime on alarm 1 only | [DEC] |
| 0x16 | ALM_2 | R/W | Four 4-byte alarm records for alarms 2 to 5, same layout as ALM_1 | [DEC] |
| 0x18 | TMR | R/W | Countdown timer, 15 payload bytes. Hours, minutes and seconds as binary bytes at offsets 0 to 2. State byte at offset 6, value 0xFC resets timer 1 | [DEC] |

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. [DEC] Invalid auto-reconnect hour or minute values get replaced with the default 00:30. [DEC]

The alarm records span two feature IDs in this family. The client reads 0x15 then 0x16 and concatenates them into one 20-byte value holding all five alarms. [DEC]

### World time and DST

This family uses the two-city world-time variant. The DST watch state carries two city slots instead of the five-slot layout used by other families. [DEC]

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | WT2City variant. Home and world watch numbers, DST state bytes, and two city number slots. The handler reads and writes this through the WT2City creator rather than the default creator | [DEC][?] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 | [DEC] |
| 0x1F | CITY_NAME | R/W | Enabled in this family. City names use the three-letter-code variant. Read takes a unit byte after the feature ID. Byte layout not recovered | [DEC][?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Enabled in this family. Read takes a unit byte after the feature ID: 0 = home time, 1 = world time 1, 2 = world time 2. Byte layout not recovered | [DEC][?] |

The handler reads the location and radio information before writing the DST watch state, which matches the family flag that orders the location read first. [DEC] The DST state write goes through the WT2City creator, which builds the two-city state value from the read data and the stored city settings. [DEC] The exact byte layout of the WT2City state value is not recovered. [?]

The HT-DST flag is enabled for both models through direct model-constant comparisons. This flag marks watches that store the home-time DST state and the DST setting as one combined value. [DEC] The effect on the wire format is not recovered. [?]

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Bytes 0 to 6 opaque. Byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | UTF-8, zero-padded. The write path truncates to a model-specific length | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3, MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, GPS map data, reminders, the user-profile feature 0x45, the exercise-profile feature 0x2D, tide data, swim data, sensor settings and mode customisation. [DEC] The stopwatch target time and program timer flags are also disabled. [DEC]

## Connect sequence

### New connection

The handler runs a message-driven state machine. Each step lists the action, the payload bytes and the marks. [DEC]

1. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC]
2. Enable the multiple-packed channel through its own CCC descriptor. This family enables that flag, so the write takes place. [DEC]
3. Read WATCH_NAME: write 23 to ALL_REQ. [DEC]
4. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
5. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
6. The family does not set the SMP pairing flag. No system bond flow runs at this point. [DEC]
7. Write APP_INFO: message 22 followed by 10 identifier bytes and one OS byte with value 02. [DEC]
8. Read BLE_SETTINGS (write 11 to ALL_REQ), modify the 14-byte payload, write the message back. The feature table lists the changed bytes. [DEC]
9. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string. [DEC]
10. Read WATCH_COND: write 28 to ALL_REQ. Battery and temperature arrive in this payload. [DEC]
11. Receive the usage-statistics transfer on DRSP category 0x05. A reset-pending flag finishes with commit. Kinds 0 and 1 finish with abort and the force flag set. Kind 3 finishes with abort and the force flag clear. Other kinds skip the transfer. [DEC]
12. Run the AirData sequence against bundled DST and firmware data. [DEC]
13. Read DST_WATCH_STATE through the WT2City reader. When multiple-packed mode is active the reader uses the packed channel, otherwise it uses the single-channel read. Write the state values back through the WT2City creator. [DEC]
14. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3 and 4 use the no-wait-response variant. [DEC]
15. Kinds 3 and 4 disconnect at once with a success-and-disconnect result. Other kinds wait 1000 ms and then finish the session. [DEC]

### Reconnection

A registered watch takes a shorter first half before the shared second half. [DEC]

1. Enable ALL_FEAT notifications as above. [DEC]
2. Read APP_INFO (write 22 to ALL_REQ) and compare the identifier against the stored value. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES for the connection kind. [DEC]
4. Run the AirData watch-setting write. A pending setting change flags a return-setting update. [DEC]
5. Write WATCH_NAME back with the stored name. [DEC]
6. Enter the shared second half at step 8 of the new connection sequence. [DEC]

Kind 128 skips the name write and enters the AirData update directly. [DEC]

## Connection kinds

The connection kind arrives in BLE_FEATURES payload byte 7 on every connection. It selects the session shape before any other step. [DEC]

| Kind | Name | Trigger | Family 34 handling | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Pairing | first connect | full sequence, no SMP bond | [DEC] |
| 1 | Reconnect | phone-initiated reconnect | full sequence | [DEC] |
| 2 | Find me | watch button | finish at once with find-me success | [DEC] |
| 3 | Automatic time | watch schedule | settings skipped, time write, disconnect | [DEC] |
| 4 | Get time | watch button | same handling as kind 3 | [DEC] |
| 5 | Return setting | settings return | BLE_SETTINGS read and write | [DEC] |
| 9 | Pairing, no part-time link | first connect on non-part-time models | accepted like kind 0 | [DEC] |
| 10 | Reconnect, no part-time link | reconnect on non-part-time models | accepted like kind 1 | [DEC] |
| 128 | Reconnect after BLE update | BLE firmware update finished | AirData write directly | [DEC] |

The automatic-time schedule runs 4 times per day from the base time stored in BLE_SETTINGS offsets 11 and 12. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. [DEC] Hour bit 7 disables the schedule. [DEC]

This family is a part-time link family and does not set the always-connect flag. Kinds 9 through 14 belong to always-connect models and should not occur on family 34 hardware. [DEC][?]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 4 | Get time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 9 | Pairing, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared dispatch. No family 34 model exposes those features, so these kinds should not occur. [DEC][?]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Enabled | [DEC] |
| `isUseMultiple` | Enabled | [DEC] |
| `isPartTimeLink` | Enabled | [DEC] |
| `isPartTimeLinkAndAlwaysConnect` | Disabled | [DEC] |
| `getTimeAdjustmentCount` | 4 | [DEC] |
| `isEnableAlmSetting` | Enabled | [DEC] |
| `isUseOver2AlmSetting` | Enabled | [DEC] |
| `isEnableTmrSetting` | Enabled | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the family index or against single model constants. Every flag in this family evaluates identically for both models because both share the family index and the model-constant flags that match name both models explicitly. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableTmrSetting | Countdown timer settings access | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseMultiple | Multiple-packed tunnelling variant | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isUseWT2City | Two-city world-time variant | [DEC] |
| isUseCityNameThreeLetterCode | City names as three-letter codes | [DEC] |
| isUseReadAndWriteCityName | City name feature 0x1F access | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isUseLocationAndRadioInformation | Location and radio feature 0x24 | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | Location read precedes DST state write | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | Location data rewritten on firmware update | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | Combined home-time DST state and setting | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |

### Disabled flags

Every flag below evaluates false for both family 34 models. [DEC]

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
| isUseCityNameOnDstSettings | isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep |
| isPartTimeLinkAndAlwaysConnect | isUseNotificationManagerServer | isUseScheduleTimerServer |
| isEnableHighPerformanceMode | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
| isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff |
| isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue | isUseShortReadTxPower |
| isLegacyDefaultAutoReconnectTime | isNeedGetSerial | isSendAnalyticsForAWS |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected |
| isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isUseCEPData | isUseLLEData |
| isUseLeapSecond | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isEnabledBatteryDataOnGoogleAnalytics | |

### Flag values

| Method | GMW_BZ5000 | GW_BX5600 | Marks |
|---|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 20 on the raw battery scale | 20 on the raw battery scale | [DEC] |
| getCityListHistorySize | 6 cities | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 18, DRSP category 0x05, 216 bytes | same | [DEC] |
| getDstIdModelNumForAirDataServer | "5713" | "5713" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "3575" | "3575" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (Dialog DA14531) | "14531-03" | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | "03" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5713 | same | [DEC] |

## Payload layouts

No payload layouts are recovered for this family outside the feature and opcode table. The WT2City state value, CITY_NAME and LOCATION_AND_RADIO_INFORMATION byte layouts are not recovered. [DEC][?]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. The message formats, command values and category assignments match the shared transport document. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 18 layout, 216 bytes | reset-pending connections commit, kinds 0 and 1 abort with force, kind 3 aborts without force | [DEC] |

The handler second half contains no exercise-record transfer on DRSP category 0x11 and no split-record transfer on category 0x00. Those transfers appear in the family 32 handler but not in this one. [DEC] Whether the watch hardware still stores step or exercise data that a client could request is unconfirmed. [?]

## Bond behaviour

The SMP pairing flag is disabled for both models. The new-connection path skips the system bond flow entirely. [DEC] The no-legacy-pairing flag is enabled, so the older pairing flow also stays out of the sequence. [DEC] The resulting pairing behaviour on hardware is unconfirmed. [?]

Neither model sets the serial-number request flag. The handler requests the serial number after the module-ID read, but the disabled flag turns the request into a no-op. [DEC]

## Differences between models

Both models share the family index and every capability flag evaluates identically for both. The only differences are the advertised name and the handler switch case. [DEC]

| Aspect | GMW-BZ5000 | GW-BX5600 | Marks |
|---|---|---|---|
| Handler switch case | 131 | 132 | [DEC] |
| Advertised contain-name | GMW-BZ5000 | GW-BX5600 | [DEC] |
| All capability flags | identical | identical | [DEC] |
| Watch software server number | 3575 | 3575 | [DEC] |
| DST data server number | 5713 | 5713 | [DEC] |
| Battery threshold, raw scale | 20 | 20 | [DEC] |

The HT-DST flag compares both model constants explicitly, so it covers both models rather than relying on the family index. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### [DEC] from decompiled artifacts

- Family index, model list, handler name and switch cases
- GATT service and characteristic UUIDs, including the multiple-packed endpoints
- All-features tunnelling rules, error format, timeouts
- Connect handshake sequence, both new-connect and reconnect paths
- Connection-kind dispatch and branch behaviour
- Capability flags and their per-model values
- WT2City world-time variant and three-letter city name codes
- Usage-statistics transfer category, version and size
- AirData server model numbers for DST data, watch software and BLE firmware
- Multiple-packed tunnelling enabled for this family
- Absence of the exercise and split record transfers in the handler second half

### [?] open questions

1. Advertised name and scan behaviour on real hardware.
2. MODULE_ID payload value per model.
3. WATCH_COND battery raw scale to percent mapping. The threshold 20 is known, the full scale is not.
4. WT2City DST_WATCH_STATE byte layout. The two-city variant exists in code, the exact slot layout is not recovered.
5. CITY_NAME payload layout with three-letter codes.
6. LOCATION_AND_RADIO_INFORMATION payload layout. The feature is enabled but the byte layout is not recovered.
7. Usage-statistics version 18 payload layout. The 216-byte size is known, the field meanings are not recovered.
8. Whether connection kinds 6, 7, 8, 11 and 17 can occur on family 34 hardware.
9. Pairing behaviour on hardware. Both pairing flags are disabled, which leaves the bond flow undefined.
10. Whether the watch stores step or exercise data reachable through DRSP category 0x11 even though the handler never requests it.
11. The on-air effect of the HT-DST flag on the DST state and setting encoding.
12. Multiple-packed tunnelling behaviour on hardware. The flag is enabled, no capture confirms the packed exchange.
