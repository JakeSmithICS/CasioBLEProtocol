# QW5713 family protocol map

## Scope

`QW5713Handler` handles 2 device entries at family index 31. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GWG_B1000` | `GWG-B1000` | 31 | 123 | [DEC] |
| `PRW_B1000` | `PRW-B1000` | 31 | 124 | [DEC] |

This handler runs the most complex second half of the four families in this set. It adds a mission-log read, an altitude transfer, a DEX block exchange, an altimeter correction and a mode-customise read on top of the shared sequence. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

All feature access tunnels through two characteristics on the primary service 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, one opcode byte | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel | [DEC] |

The tunnelling rules, error format, timeouts and CCC descriptor usage match the shared transport document. This family does not use the multiple-packed variant of the tunnelling. [DEC]

## Feature and opcode table

Operation uses R for read, W for write and N for notify.

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | See payload layouts | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | See payload layouts | [DEC] |
| 0x13 | BASIC | R/W | See payload layouts | [DEC] |
| 0x15 | ALM_1 | R/W | See payload layouts | [DEC] |
| 0x16 | ALM_2 | R/W | See payload layouts | [DEC] |
| 0x18 | TMR | R/W | See payload layouts | [DEC] |
| 0x59 | SETTING_FOR_MODE_CUSTOMIZE_3 | R/W | Third mode customise setting. Read on kinds 0, 1 and 5 after the DEX sequence. Layout not recovered | [DEC][?] |

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | See payload layouts | [DEC] |
| 0x1E | DST_SETTING | R/W | See payload layouts | [DEC] |
| 0x1F | CITY_NAME | R/W | Enabled in this family. Read takes a unit byte after the feature ID. Byte layout not recovered | [DEC][?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Enabled in this family with the high-accuracy variant. Read takes a unit byte after the feature ID. Byte layout not recovered | [DEC][?] |

The location-and-radio-information flag is enabled for this family through the family-index comparison. The high-accuracy variant flag is also enabled, which selects a higher-accuracy location source. [DEC] The handler reads this feature before writing DST_WATCH_STATE on models that set the ordering flag, but this family does not set that ordering flag. [DEC] The payload layout is not recovered. [?]

The WT5City flag is disabled for this family, so the DST state write uses the default creator rather than the five-city variant. [DEC]

### Sensor and mission features

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x2F | SETTING_FOR_SENSOR | R/W | See payload layouts | [DEC] |
| 0x36 | CORRECT_SENSOR | R/W/N | See payload layouts | [DEC] |
| 0x37 | MISSION_LOG | R/W | See payload layouts | [DEC] |

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | See payload layouts | [DEC] |
| 0x20 | VERSION_INFO | R | See payload layouts | [DEC] |
| 0x22 | APP_INFO | R/W | See payload layouts | [DEC] |
| 0x23 | WATCH_NAME | R/W | See payload layouts | [DEC] |
| 0x26 | MODULE_ID | R | See payload layouts | [DEC] |
| 0x28 | WATCH_COND | R/N | See payload layouts | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, GPS map data, reminders, the user-profile feature 0x45, the exercise-profile feature 0x2D, tide data, swim data, the program timer and the stopwatch target time. [DEC]

## Connect sequence

### New connection

The handler runs a message-driven state machine. Each step lists the action, the payload bytes and the marks. [DEC]

1. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC]
2. Enable the multiple-packed channel. This family disables that flag, so the step ends without a write. [DEC]
3. Read WATCH_NAME: write 23 to ALL_REQ. [DEC]
4. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
5. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
6. The family does not set the SMP pairing flag. No system bond flow runs at this point. [DEC]
7. Write APP_INFO: message 22 followed by 10 identifier bytes and one OS byte with value 02. [DEC]
8. Read BLE_SETTINGS (write 11 to ALL_REQ), modify the 14-byte payload, write the message back. Kind 8 skips the write-back and jumps to the AirData step. [DEC]
9. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string. [DEC]
10. Read WATCH_COND: write 28 to ALL_REQ. Battery and temperature arrive in this payload. [DEC]
11. Receive the usage-statistics transfer on DRSP category 0x05. A reset-pending flag finishes with commit. Kinds 0 and 1 finish with abort and the force flag set. Kind 3 finishes with abort and the force flag clear. Other kinds skip the transfer. [DEC]
12. Kind 4 branches to the altitude transfer. Other kinds read the mission log (feature 0x37). [DEC]
13. Kind 4 branches to the AirData write. Other kinds run the full AirData sequence. [DEC]
14. Read DST_WATCH_STATE (write 1d to ALL_REQ), read DST_SETTING (write 1e) twice, write all three values back unchanged. The state write uses the WT5City creator when that flag is set, otherwise the default creator. [DEC]
15. Kind 3 starts the altimeter correction and then enters the DEX sequence. Other kinds enter the DEX sequence directly. [DEC]
16. DEX sequence: request the DEX block, wait up to 5 seconds for a notification, write back any payload that arrives, then read mode customise 3 (feature 0x59) for kinds 0, 1 and 5. The PRW-B1000 model skips this sequence through its skip flag. [DEC]
17. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3, 4 and 8 use the no-wait-response variant. [DEC]
18. Kinds 3 and 4 disconnect at once with a success-and-disconnect result. Kind 8 finishes without the 1000 ms wait. Other kinds wait 1000 ms and then finish the session. [DEC]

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

| Kind | Name | Trigger | Family 31 handling | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Pairing | first connect | full sequence with DEX and mode customise 3 | [DEC] |
| 1 | Reconnect | phone-initiated reconnect | full sequence with DEX and mode customise 3 | [DEC] |
| 2 | Find me | watch button | finish at once with find-me success | [DEC] |
| 3 | Automatic time | watch schedule | altimeter correction, DEX sequence, time write, disconnect | [DEC] |
| 4 | Get time | watch button | altitude transfer, AirData write, time write, disconnect | [DEC] |
| 5 | Return setting | settings return | BLE_SETTINGS read and write, DEX and mode customise 3 | [DEC] |
| 8 | Mission log | watch mission log | BLE_SETTINGS read, write skipped, DEX skipped, time write | [DEC] |
| 9 | Pairing, no part-time link | first connect on non-part-time models | accepted like kind 0 | [DEC] |
| 10 | Reconnect, no part-time link | reconnect on non-part-time models | accepted like kind 1 | [DEC] |
| 128 | Reconnect after BLE update | BLE firmware update finished | AirData write directly | [DEC] |

The automatic-time schedule runs 4 times per day from the base time stored in BLE_SETTINGS offsets 11 and 12. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. [DEC] Hour bit 7 disables the schedule. [DEC]

Kind 8 is the mission-log kind. The shared dispatch routes it to a mission-log variant of the connect task, and this handler reads the mission log feature 0x37 on the kind-4 alternative path. [DEC] The exact mission-log session shape on family 31 hardware is unconfirmed. [?]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 4 | Get time | rejected | altitude transfer, AirData write | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 8 | Mission log | rejected | BLE_SETTINGS read, write skipped | finish without wait | [DEC] |
| 9 | Pairing, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | 1000 ms wait | [DEC] |

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Enabled | [DEC] |
| `isUseMultiple` | Disabled | [DEC] |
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

The per-model capability flags in the decompiled artifacts evaluate against the family index or against single model constants. Every flag in this family evaluates identically for both models except the DEX-sequence skip flag. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableTmrSetting | Countdown timer settings access | [DEC] |
| isEnableModeCustomize3Setting | Mode customise 3 feature 0x59 | [DEC] |
| isUseReadAndWriteSettingForSensor | Sensor setting feature 0x2F | [DEC] |
| isUseReadAndWriteCityName | City name feature 0x1F access | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isUseLocationAndRadioInformation | Location and radio feature 0x24 | [DEC] |
| isUseLocationAndRadioInformationOnHighAccuracy | High-accuracy location source | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |

### Enabled flags, one model only

| Flag | GWG_B1000 | PRW_B1000 | Effect | Marks |
|---|---|---|---|---|
| skipDEXSequence | false | true | Skips the DEX block exchange in the connect sequence | [DEC] |

### Disabled flags

Every flag below evaluates false for both family 31 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableTimerNameSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableBTCustomDispSetting | isUseWT5City | isUseWT2City |
| isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isUseDstWatchStateAutoDstRep | isPartTimeLinkAndAlwaysConnect | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime |
| isNeedGetSerial | isSendAnalyticsForAWS | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | isNeedPendingNotification |
| isHTDSTWatchStateAndDSTSettingWatch | isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected |
| isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isUseCEPData | isUseLLEData |
| isUseLeapSecond | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isEnabledBatteryDataOnGoogleAnalytics | |

One disabled flag deserves attention. The BLE firmware update channel flag is false for this family, yet the BLE firmware folder name method returns a valid folder for the family index. The folder lookup lists the family, but the feature gate that triggers the update check does not. [DEC] Whether the watch accepts a BLE firmware update through another path is unconfirmed. [?]

### Flag values

| Method | GWG_B1000 | PRW_B1000 | Marks |
|---|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 255 (no threshold defined) | 255 | [DEC] |
| getCityListHistorySize | 6 cities | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 14, DRSP category 0x05, 476 bytes | same | [DEC] |
| getDstIdModelNumForAirDataServer | "5713" | "5713" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "5713" | "5713" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (folder listed, feature gate disabled) | "14531-03" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5713 | same | [DEC] |

## Payload layouts

Payload offsets exclude the opcode byte. Layouts come from the shared feature catalogue except where this family differs. [DEC]

### Current time (class 0x09, write)

10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) [DEC]

### BLE settings (class 0x11, read and write)

14 bytes: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9 (0 = terminate, 3 = terminate and advertise again), availability confirmation at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 [DEC]

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. [DEC] Invalid auto-reconnect hour or minute values get replaced with the default 00:30. [DEC]

### Basic (class 0x13, read and write)

Mandatory header 2 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds) [DEC]

### Alarm 1 (class 0x15, read and write)

One 4-byte alarm record: flags, reserved, hour, minute. Flags: 0x40 = daily, 0x20 = one-time, 0x10 = snooze. Bit 7 marks the hourly chime on alarm 1 only [DEC]

### Alarms 2 to 5 (class 0x16, read and write)

Four 4-byte alarm records for alarms 2 to 5, same layout as ALM_1 [DEC]

The alarm records span two feature IDs in this family. The client reads 0x15 then 0x16 and concatenates them into one 20-byte value holding all five alarms. [DEC]

### Countdown timer (class 0x18, read and write)

Countdown timer, 15 payload bytes. Hours, minutes and seconds as binary bytes at offsets 0 to 2. State byte at offset 6, value 0xFC resets timer 1 [DEC]

### DST watch state (class 0x1D, read and write)

14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot [DEC]

### DST setting (class 0x1E, read and write)

6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots [DEC]

### Sensor setting (class 0x2F, read and write)

5 bytes. Byte 4 holds the home and world sensor enable flags, bit 0 = home time, bit 1 = world time [DEC]

### Correct sensor (class 0x36, read, write and notify)

Sensor correction command. Byte 0 holds the result code, byte 1 bit 0 marks the altimeter correction. Kind 3 starts this correction before the time write [DEC]

### Mission log (class 0x37, read and write)

Mission log command. Byte 0 holds the command ID: 0 = no function, 1 = start, 2 = continue, 3 = stop. Bytes 1 to 6 hold a BCD end date and time when present [DEC]

### BLE features (class 0x10, read)

Bytes 0 to 6 opaque. Byte 7 holds the connection kind [DEC]

### Version info (class 0x20, read)

DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 [DEC]

### App info (class 0x22, read and write)

11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier [DEC]

### Watch name (class 0x23, read and write)

UTF-8, zero-padded. The write path truncates to a model-specific length [DEC]

### Module ID (class 0x26, read)

Module identifier as a hex string [DEC]

### Watch condition (class 0x28, read and notify)

Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3, MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 [DEC]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. The message formats, command values and category assignments match the shared transport document. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 14 layout, 476 bytes | reset-pending connections commit, kinds 0 and 1 abort with force, kind 3 aborts without force | [DEC] |
| 0x19 | Altitude data | requested on kind 4 through the altitude transfer call | [DEC] |

The altitude transfer uses DRSP category 0x19, which the shared transport document lists as the altitude category. [DEC] The handler requests it on kind 4 connections after the usage-statistics step. [DEC] The payload layout of the altitude data is not recovered. [?]

The handler second half contains no exercise-record transfer on DRSP category 0x11 and no split-record transfer on category 0x00. [DEC] Whether the watch hardware still stores step or exercise data that a client could request is unconfirmed. [?]

## Bond behaviour

The SMP pairing flag is disabled for both models. The new-connection path skips the system bond flow entirely. [DEC] The no-legacy-pairing flag is enabled, so the older pairing flow also stays out of the sequence. [DEC] The resulting pairing behaviour on hardware is unconfirmed. [?]

Neither model sets the serial-number request flag. The handler requests the serial number after the module-ID read, but the disabled flag turns the request into a no-op. [DEC]

## Differences between models

| Aspect | GWG-B1000 | PRW-B1000 | Marks |
|---|---|---|---|
| Handler switch case | 123 | 124 | [DEC] |
| DEX sequence | runs | skipped | [DEC] |
| All other capability flags | identical | identical | [DEC] |
| Watch software server number | 5713 | 5713 | [DEC] |
| DST data server number | 5713 | 5713 | [DEC] |
| Usage-statistics version | 14 | 14 | [DEC] |

The DEX-sequence skip flag compares the PRW_B1000 model constant directly. The GWG-B1000 model runs the full DEX exchange, the PRW-B1000 model jumps past it. [DEC] The content and purpose of the DEX block are not recovered. [?]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### [DEC] from decompiled artifacts

- Family index, model list, handler name and switch cases
- GATT service and characteristic UUIDs
- All-features tunnelling rules, error format, timeouts
- Connect handshake sequence, both new-connect and reconnect paths
- Connection-kind dispatch including the kind 3 altimeter correction and kind 4 altitude transfer
- Capability flags and their per-model values
- Mission log feature 0x37 read in the second half
- DEX block exchange with 5-second timeout and payload write-back
- Mode customise 3 feature 0x59 read on kinds 0, 1 and 5
- Sensor setting and correct sensor features enabled
- Location and radio information with high-accuracy variant
- Usage-statistics transfer category, version and size
- AirData server model numbers for DST data and watch software
- DEX-sequence skip for PRW-B1000

### [?] open questions

1. Advertised name and scan behaviour on real hardware.
2. MODULE_ID payload value per model.
3. WATCH_COND battery raw scale to percent mapping. No threshold is defined for this family.
4. DEX block content and purpose. The request, 5-second timeout and write-back appear in code, the payload meaning is not recovered.
5. Altitude data payload layout on DRSP category 0x19.
6. Mission log feature 0x37 payload layout beyond the command byte.
7. SETTING_FOR_MODE_CUSTOMIZE_3 payload layout.
8. CORRECT_SENSOR payload layout beyond the result code and altimeter flag.
9. LOCATION_AND_RADIO_INFORMATION payload layout with the high-accuracy variant.
10. CITY_NAME payload layout.
11. Usage-statistics version 14 payload layout. The 476-byte size is known, the field meanings are not recovered.
12. Whether the BLE firmware update channel works on hardware despite the disabled feature gate.
13. Pairing behaviour on hardware. Both pairing flags are disabled, which leaves the bond flow undefined.
14. The mission-log session shape for kind 8 on family 31 hardware.
