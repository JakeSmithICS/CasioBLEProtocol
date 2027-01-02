# QW5641 family protocol map

## Scope

`QW5641Handler` handles 2 device entries at family index 28. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GBA_900` | `GBA-900` | 28 | 110 | [DEC] |
| `GBA_950` | `GBA-950` | 28 | 111 | [DEC] |

This family sets the always-connect flag. The always-connect flag sets this family apart from the part-time link families in this set. [DEC]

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

The tunnelling rules, error format, timeouts and CCC descriptor usage match the shared transport document. This family enables the multiple-packed variant of the tunnelling. [DEC]

## Feature and opcode table

Payload offsets exclude the opcode byte. Operation uses R for read, W for write and N for notify. Layouts come from the shared feature catalogue except where this family differs. [DEC]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | 14 bytes: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9 (0 = terminate, 3 = terminate and advertise again), availability confirmation at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Mandatory header 2 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds) | [DEC] |
| 0x15 | ALM_1 | R/W | One 4-byte alarm record: flags, reserved, hour, minute. Flags: 0x40 = daily, 0x20 = one-time, 0x10 = snooze. Bit 7 marks the hourly chime on alarm 1 only | [DEC] |
| 0x16 | ALM_2 | R/W | Four 4-byte alarm records for alarms 2 to 5, same layout as ALM_1 | [DEC] |
| 0x2A | PROGRAM_TMR | R/W | Program timer setting. Layout not recovered | [DEC][?] |
| 0x39 | CURRENT_TIME_MANAGER | R/W/N | Single command byte: 0 = prepare, 1 = check, 2 = write, 3 = update connection interval, 4 = not need change, 5 = fail, 6 = forced time adjust, 7 = OS time adjust request. Used for kinds 13 and 14 instead of the direct time write | [DEC] |
| 0x3A | CONNECTION_PARAMETER_MANAGER | R/W | BLE connection parameter set. Read and written back on kinds 9 and 10. Layout not recovered | [DEC][?] |
| 0x3B | ADVERTISE_PARAMETER_MANAGER | R/W | BLE advertise parameter set. Read and written back on kinds 9 and 10. Layout not recovered | [DEC][?] |

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. [DEC] Invalid auto-reconnect hour or minute values get replaced with the default 00:30. [DEC]

The alarm records span two feature IDs in this family. The client reads 0x15 then 0x16 and concatenates them into one 20-byte value holding all five alarms. [DEC]

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | Enabled in this family. Read takes a unit byte after the feature ID. Byte layout not recovered | [DEC][?] |

When multiple-packed mode is active the handler reads the DST watch state through the packed reader and writes it back through the multiple-value creator. Otherwise it uses the single-channel read and the default creator. [DEC]

### Notification and sensor features

This family enables the notification manager and the sensor setting, which sets it apart from the other three families in this set. [DEC]

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x2F | SETTING_FOR_SENSOR | R/W | 5 bytes. Byte 4 holds the home and world sensor enable flags, bit 0 = home time, bit 1 = world time | [DEC] |
| 0x3D | NOTIFICATION_MANAGER | R/W/N | Command byte at 0. Commands include 0 = start by user, 1 = start by waking up, 16 = pause by data transfer, 32 = stop by set off, 48 = read settings | [DEC] |
| 0x40 | SETTING_FOR_RUN_MEASUREMENT | R/W | Layout not recovered | [DEC][?] |
| 0x42 | SETTING_FOR_NOTIFICATION_METHOD | R/W | Layout not recovered | [DEC][?] |
| 0x43 | SETTING_FOR_TARGET_VALUE | R/W | Layout not recovered | [DEC][?] |
| 0x45 | SETTING_FOR_USER_PROFILE | R/W | Minimum 6 bytes: unit flags at 0 (bit 2 = height imperial, bit 3 = weight imperial), height u16le at 1, weight u16le at 3 | [DEC] |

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

The capability flags gate out the countdown timer setting, heart rate, GPS map data, reminders, tide data, swim data, the exercise-profile feature 0x2D, stopwatch target time, mode customisation and city-name three-letter codes. [DEC] The location and radio information feature 0x24 is also disabled for this family. [DEC]

## Connect sequence

### New connection

The handler runs a message-driven state machine. Each step lists the action, the payload bytes and the marks. [DEC]

1. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC]
2. Enable the multiple-packed channel through its own CCC descriptor. This family enables that flag, so the write takes place. [DEC]
3. Read WATCH_NAME: write 23 to ALL_REQ. [DEC]
4. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
5. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
6. The family does not set the SMP pairing flag. The pairing-instead-of-link-loss-alert flag is set, which selects a pairing flow in place of the link loss alert on first connect. [DEC]
7. Write APP_INFO: message 22 followed by 10 identifier bytes and one OS byte with value 02. [DEC]
8. Read BLE_SETTINGS (write 11 to ALL_REQ), modify the 14-byte payload, write the message back. [DEC]
9. For kinds 9 and 10, read the advertise parameter manager (feature 0x3B) and the connection parameter manager (feature 0x3A), then write both back. Other kinds read MODULE_ID directly. [DEC]
10. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string. [DEC]
11. Read WATCH_COND: write 28 to ALL_REQ. Kinds 3 and 4 skip this read on the first pass and read it after the time write instead. [DEC]
12. Receive the usage-statistics transfer on DRSP category 0x05. A reset-pending flag finishes with commit. Kinds 9 and 10 finish with abort and the force flag set. Kinds 13 and 14 finish with abort and the force flag clear. Other kinds skip the transfer. [DEC]
13. Run the AirData sequence against bundled DST and firmware data. [DEC]
14. For kinds 13 and 14, write the time through the current time manager (feature 0x39) instead of the DST read. Other kinds read DST_WATCH_STATE, using the packed reader when multiple mode is active. [DEC]
15. Read DST_SETTING (write 1e) twice, write all values back unchanged. [DEC]
16. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3 and 4 use the no-wait-response variant. [DEC]
17. Kinds 9, 10 and 12 read WATCH_COND a second time after the time write. [DEC]
18. Kinds 3 and 4, and sessions flagged for disconnect-on-time-write, finish with a success-and-disconnect result. Other kinds finish the session. [DEC]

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

| Kind | Name | Trigger | Family 28 handling | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Pairing | first connect | full sequence | [DEC] |
| 1 | Reconnect | phone-initiated reconnect | full sequence | [DEC] |
| 2 | Find me | watch button | finish at once with find-me success | [DEC] |
| 3 | Automatic time | watch schedule | settings skipped, time write, disconnect | [DEC] |
| 4 | Get time | watch button | same handling as kind 3 | [DEC] |
| 5 | Return setting | settings return | BLE_SETTINGS read and write | [DEC] |
| 9 | Pairing, always-connect | first connect | advertise and connection parameter managers | [DEC] |
| 10 | Reconnect, always-connect | reconnect | advertise and connection parameter managers | [DEC] |
| 11 | Find me, always-connect | watch button | waits for the alert exchange | [DEC] |
| 12 | Get time, always-connect | watch button | post-settings entry, re-reads watch condition | [DEC] |
| 13 | Auto connect, releasing sleep | watch wakes from sleep | current time manager write | [DEC] |
| 14 | Auto connect, link loss | watch recovers from link loss | current time manager write | [DEC] |
| 128 | Reconnect after BLE update | BLE firmware update finished | AirData write directly | [DEC] |

The automatic-time schedule runs 4 times per day from the base time stored in BLE_SETTINGS offsets 11 and 12. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. [DEC] Hour bit 7 disables the schedule. [DEC]

Kinds 13 and 14 write the time through the current time manager feature 0x39 rather than the direct current-time feature 0x09. The managed time adjustment flow applies to always-connect models. [DEC]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 4 | Get time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | finish | [DEC] |
| 9 | Pairing, always-connect | accepted | advertise and connection parameter managers | finish | [DEC] |
| 10 | Reconnect, always-connect | accepted | advertise and connection parameter managers | finish | [DEC] |
| 12 | Get time, always-connect | rejected | post-settings entry | re-reads watch condition | [DEC] |
| 13 | Auto connect, releasing sleep | rejected | current time manager write | finish | [DEC] |
| 14 | Auto connect, link loss | rejected | current time manager write | finish | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | finish | [DEC] |

This family is an always-connect family. Kinds 9, 10, 12, 13 and 14 are the expected kinds on hardware rather than edge cases. [DEC][?]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Enabled | [DEC] |
| `isUseMultiple` | Enabled | [DEC] |
| `isPartTimeLink` | Enabled | [DEC] |
| `isPartTimeLinkAndAlwaysConnect` | Enabled | [DEC] |
| `getTimeAdjustmentCount` | 4 | [DEC] |
| `isEnableAlmSetting` | Enabled | [DEC] |
| `isUseOver2AlmSetting` | Enabled | [DEC] |
| `isEnableTmrSetting` | Disabled | [DEC] |
| `isEnableProgramTmrSetting` | Enabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Enabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the family index or against single model constants. Every flag in this family evaluates identically for both models except the watch software server number. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableProgramTmrSetting | Program timer feature 0x2A | [DEC] |
| isEnableRunMeasurementSetting | Run measurement feature 0x40 | [DEC] |
| isEnableNotificationMethodSetting | Notification method feature 0x42 | [DEC] |
| isEnableNotificationManager | Notification manager feature 0x3D | [DEC] |
| isEnableTargetValueSetting | Target value feature 0x43 | [DEC] |
| isEnableUserProfileSetting | User profile feature 0x45 | [DEC] |
| isUseReadAndWriteSettingForUserProfile | User profile read and write | [DEC] |
| isUseReadAndWriteSettingForSensor | Sensor setting feature 0x2F | [DEC] |
| isUseReadAndWriteCityName | City name feature 0x1F access | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isPartTimeLinkAndAlwaysConnect | Always-connect session model | [DEC] |
| isUseMultiple | Multiple-packed tunnelling variant | [DEC] |
| isUseNotificationManagerServer | Notification manager server | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isStartQW5641LogReceiveOnConnected | QW5641 log transfer on connect | [DEC] |
| isPairingInsteadOfLlsAl | Pairing flow replaces link loss alert | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |

### Disabled flags

Every flag below evaluates false for both family 28 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableTmrSetting |
| isEnableStwTargetTimeSetting | isEnableTimerNameSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableHeartRateMonitorSetting | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting |
| isEnableModeCustomize2Setting | isEnableModeCustomize3Setting | isEnableBTCustomDispSetting |
| isUseWT5City | isUseWT2City | isUseCityNameThreeLetterCode |
| isUseCityNameOnDstSettings | isUseLocationAndRadioInformation | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteTideData |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isUseDstWatchStateAutoDstRep | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| enableExtendConnectingServer | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
| isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress | isNoPairing |
| isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue |
| isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime | isNeedGetSerial |
| isSendAnalyticsForAWS | isUseNordicBleFirmAirData | isUseSwimFirmAirData |
| isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM |
| isUsePrimaryBattery | isNeedReadQxCodeOnConfig | isNeedCreateBond |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isHTDSTWatchStateAndDSTSettingWatch | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartDiveDataReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isUseCEPData | isUseLLEData |
| isUseLeapSecond | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isEnabledBatteryDataOnGoogleAnalytics | |

Two disabled flags deserve attention. The no-pairing flag is false for this family, which means the legacy pairing flow stays in the sequence. [DEC] The extended-connect-server flag is also false because the always-connect flag is set, which changes the connect handling path. [DEC]

### Flag values

| Method | GBA_900 | GBA_950 | Marks |
|---|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 255 (no threshold defined) | 255 | [DEC] |
| getCityListHistorySize | 6 cities | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 10, DRSP category 0x05, 102 bytes | same | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "5641" | "5737" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (Dialog DA14531) | "14531-03" | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | "03" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | same | [DEC] |

## Payload layouts

The recovered byte-level payload layouts for this family are listed inline in the feature and opcode table above. Layouts not recovered are noted in that table.

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. The message formats, command values and category assignments match the shared transport document. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 10 layout, 102 bytes | reset-pending connections commit, kinds 9 and 10 abort with force, kinds 13 and 14 abort without force | [DEC] |
| 0x00 | Split record, QW5641 variant | log receive on connect, finish behaviour not recovered | [DEC][?] |
| 0x11 | Exercise record, QW5641 variant | log receive on connect, finish behaviour not recovered | [DEC][?] |

The decompiled transfer catalogue defines two data types specific to this family: SPLIT_QW5641 on DRSP category 0x00 and EXERCISE_QW5641 on DRSP category 0x11. Both sit in the static type table with extended-timeout variants. [DEC] The family sets the QW5641-log-receive flag, which starts a log transfer on connect. [DEC] The exact trigger point and payload layout of these transfers are not recovered from the handler code. [?]

The handler second half contains no explicit exercise-record request in the paths reviewed. The log receive may run through a separate server component rather than the handler state machine. [DEC][?]

## Bond behaviour

The SMP pairing flag is disabled for both models. [DEC] The no-pairing flag is also disabled, which keeps the legacy pairing flow in the sequence. [DEC] The pairing-instead-of-link-loss-alert flag is enabled, so the first connect runs a pairing flow in place of the link loss alert. [DEC] The resulting bond behaviour on hardware is unconfirmed. [?]

Neither model sets the serial-number request flag. The handler requests the serial number after the module-ID read, but the disabled flag turns the request into a no-op. [DEC]

## Differences between models

| Aspect | GBA-900 | GBA-950 | Marks |
|---|---|---|---|
| Handler switch case | 110 | 111 | [DEC] |
| Watch software server number | 5641 | 5737 | [DEC] |
| All capability flags | identical | identical | [DEC] |
| DST data server number | 5501 | 5501 | [DEC] |
| BLE firmware folder | 14531-03 | 14531-03 | [DEC] |
| Usage-statistics version | 10 | 10 | [DEC] |

The watch software server number is the only flag value that splits the family. The decompiled code checks the GBA_950 model constant before the family-index comparison, so GBA-950 gets 5737 and GBA-900 gets 5641. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### [DEC] from decompiled artifacts

- Family index, model list, handler name and switch cases
- GATT service and characteristic UUIDs, including the multiple-packed endpoints
- All-features tunnelling rules, error format, timeouts
- Connect handshake sequence, both new-connect and reconnect paths
- Connection-kind dispatch including always-connect kinds 9 to 14
- Capability flags and their per-model values
- Notification manager, sensor setting and user profile features enabled
- Current time manager flow for kinds 13 and 14
- Advertise and connection parameter manager access for kinds 9 and 10
- Usage-statistics transfer category, version and size
- QW5641-specific split and exercise data types in the transfer catalogue
- AirData server model numbers for DST data, watch software and BLE firmware
- Watch software server number split between the two models

### [?] open questions

1. Advertised name and scan behaviour on real hardware.
2. MODULE_ID payload value per model.
3. WATCH_COND battery raw scale to percent mapping. No threshold is defined for this family.
4. SPLIT_QW5641 and EXERCISE_QW5641 payload layouts. The data types exist in the catalogue, the byte layouts are not recovered.
5. The trigger point and finish behaviour of the QW5641 log receive on connect.
6. CONNECTION_PARAMETER_MANAGER and ADVERTISE_PARAMETER_MANAGER payload layouts.
7. PROGRAM_TMR, SETTING_FOR_RUN_MEASUREMENT, SETTING_FOR_NOTIFICATION_METHOD, SETTING_FOR_TARGET_VALUE and NOTIFICATION_MANAGER payload layouts beyond byte 0.
8. CITY_NAME payload layout.
9. Usage-statistics version 10 payload layout. The 102-byte size is known, the field meanings are not recovered.
10. Pairing behaviour on hardware. The flag combination is unusual and needs a capture to settle.
11. Whether the always-connect kinds 9 to 14 behave on hardware as the handler expects.
