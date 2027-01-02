# QW5623_5624 family protocol map

## Scope

`QW5623_5624Handler` handles 5 device entries at family indices 24 and 25. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GWF_A1000` | `GWF-A1000` | 24 | 92 | [DEC] |
| `OCW_P2000` | `OCW-P2000` | 25 | 93 | [DEC] |
| `MRG_B2000` | `MRG-B2000` | 25 | 94 | [DEC] |
| `MTG_B2000` | `MTG-B2000` | 25 | 95 | [DEC] |
| `MRG_BF1000` | `MRG-BF1000` | 25 | 96 | [DEC] |

The watch-soft model numbers split the family. GWF-A1000 uses 5623. OCW-P2000 and MRG-B2000 use 5624. MTG-B2000 and MRG-BF1000 use 5636. The DST data model number is 5501 for all five. The BLE firmware folder is 14531-03 with file id 03 for all five. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The primary service is the Casio watch features service, UUID 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC]

All feature access tunnels through the all-features characteristics on this family, because the all-features flag is enabled for every model. The multiple-packed variant is also enabled for every model. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, one class byte plus optional parameter | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed read request for multiple classes | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed feature writes and notifications | [DEC] |
| DATA_REQUEST_SP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel | [DEC] |

A read writes the bare class byte to READ_REQUEST_FOR_ALL_FEATURES with write-no-response, and the answer arrives as a notification on ALL_FEATURES with the same class byte at index 0. A write sends class byte plus payload to ALL_FEATURES with write-with-response, at most 20 bytes total. A notification whose class byte is 0xFF signals an error. Each tunnelled call times out after 10 seconds. [DEC]

The CCC descriptor 00002902-0000-1000-8000-00805f9b34fb enables notifications on ALL_FEATURES and MULTIPLE_ALL_FEATURES. The enable value is 01 00. [DEC]

Additional services used during the session:

| Service | UUID | Purpose | Evidence |
| --- | --- | --- | --- |
| Casio current time service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time write, class 0x09 tunnels here | [DEC] |
| Casio immediate alert service | 26eb0005-b012-49a8-b1f8-394fb2032b0f | Find-me alert from watch, class 0x0A | [DEC] |
| Tx power service | 00001804-0000-1000-8000-00805f9b34fb | Tx power level read during wait loop | [DEC] |

## Feature and opcode table

Payload offsets exclude the class byte. Operation uses R for read, W for write and N for notify.

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | SETTING_FOR_BLE | R/W | 14 bytes on this family. Alert bitfields at 0 to 2, value at 3, availability 2 at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9, availability at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | SETTING_FOR_BASIC | R/W | Flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds), second city code u16le at 7, DST offset at 9, time zone at 10 | [DEC] |
| 0x15 | SETTING_FOR_ALM_1 | R/W | One 4-byte alarm record: flags, 0x40, hour, minute. Flags: 0x40 = daily, 0x20 = one-time | [DEC] |
| 0x18 | SETTING_FOR_TMR | R/W | Countdown timer setting. Layout not recovered | [DEC][?] |

On connect, the client rewrites SETTING_FOR_BLE bytes 0 to 2 with the value 10, byte 3 with 6, and clears bit 0x04 in byte 4. A Qualcomm-specific variant writes 15 instead of 10. The rewrite is skipped on models with the part-time-link-and-always-connect flag, which covers all five models in this family. [DEC]

Invalid auto-reconnect hour or minute values (0xFF or 0xFE) get replaced with the default 00:30. The default hour is 0 and the default minute is 30 on this family, because the legacy-default flag is disabled. [DEC]

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic full, 0x04 = automatic replace. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Location and radio data. Layout not recovered | [DEC][?] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |

The location-and-radio-information flag is enabled for all five models, and the read-before-DST-write flag is also enabled. The handler reads location and radio information before writing DST watch state. [DEC]

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Bytes 0 to 5 hold the watch MAC address in reverse order. Byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFORMATION | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | Up to 19 bytes, UTF-8, zero-padded | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_CONDITION | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 = Bluetooth settings, bit 1 = home city DST, bit 2 = status change not permitted), lifelog status at 8 | [DEC] |
| 0x3A | CONNECTION_PARAMETER_MANAGER | R/W | Connection parameter block. Layout not recovered | [DEC][?] |
| 0x3B | ADVERTISE_PARAMETER_MANAGER | R/W | Advertise parameter block. Layout not recovered | [DEC][?] |
| 0x47 | SERVICE_DISCOVERY_MANAGER | N | Watch signals session completion with command byte 1 | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, reminders, the user-profile feature, city-name access, tide data, exercise profile, stopwatch target time, program timer, and mode customisation. [DEC]

## Connect sequence

The handler runs a message-driven state machine split into a shared first half and a family-specific second half. [DEC]

### First half, new connect

The watch is not yet registered on the phone. [DEC]

1. The primary service check passes, then configuration starts. If the phone Bluetooth stack was recently restarted, the handler sleeps 2000 ms before the first write. [DEC]
2. Wait-for-connection loop. When the phone side waits for the watch, the handler reads the standard Tx Power Level characteristic and retries every 3000 ms. Otherwise it writes the ALL_FEATURES CCC descriptor 01 00 to enable notifications. [DEC]
3. Write MULTIPLE_ALL_FEATURES CCC descriptor 01 00 to enable packed notifications. This family enables multiple-packed mode, so this write runs. [DEC]
4. Read WATCH_NAME, class 0x23. [DEC]
5. Read BLE_FEATURES, class 0x10. The connection kind is payload byte 7. [DEC]
6. Kind gate. Only kinds 0, 1, 9 and 10 are accepted on a new connect. Any other kind fails with a kind-mismatch cause. [DEC]
7. SMP pairing is disabled for all five models, so no bond is created at this point. The handler sets the reset-analytics flag and writes APP_INFO, class 0x22, with 10 identifier bytes and OS byte 02. [DEC]
8. The APP_INFO write completes. The handler stores the read watch name, saves the watch info, and starts the second half. [DEC]

### First half, reconnect

The watch is already registered on the phone. [DEC]

1. The same wait loop and CCC writes run as on a new connect. [DEC]
2. Read APP_INFO, class 0x22. If the stored app identifier does not match the watch value, the handler deletes the watch info and fails with an app-info-mismatch cause. [DEC]
3. Read BLE_FEATURES, class 0x10, and store the connection kind. [DEC]
4. The handler runs the return-setting check over AirData. If the watch returned settings, it re-reads BLE_FEATURES. Otherwise it writes WATCH_NAME, class 0x23, with the stored name. [DEC]
5. The handler starts the second half. [DEC]

Kind 128 skips the name write and enters the AirData update directly. [DEC]

### Second half, kinds 0, 1, 5, 9 and 10

1. Read SETTING_FOR_BLE, class 0x11. [DEC]
2. Modify the value and write it back to class 0x11. The part-time-link-and-always-connect flag skips the alert-byte rewrite on this family, but the auto-reconnect time is still adjusted to avoid collisions with other paired watches. [DEC]
3. For kinds 9 and 10, read ADVERTISE_PARAMETER_MANAGER, class 0x3B, modify and write it back, then read CONNECTION_PARAMETER_MANAGER, class 0x3A, modify and write it back, then read MODULE_ID. For other kinds, read MODULE_ID, class 0x26, directly. [DEC]
4. The handler stores the module ID payload as a hex string when it differs from the stored value, requests the serial number, then reads WATCH_CONDITION, class 0x28. [DEC]
5. Watch condition gate. On the first read, the sequence branches for the usage-statistics transfer as described in the bulk transfer section. [DEC]
6. Usage-data transfer over DRSP and CONVOY, category 0x05. [DEC]
7. Write AirData, which checks firmware and DST data versions. [DEC]
8. Read DST watch state. Because the multiple-packed flag is enabled, the handler uses the packed reader that reads DST_WATCH_STATE, DST_SETTING and related classes in one pass, then writes the values back. [DEC]
9. Write CURRENT_TIME, class 0x09. Kinds 3 and 4 use a variant that does not wait for the write response. [DEC]
10. For kinds 9, 10 and 12, re-read WATCH_CONDITION after the time write. [DEC]
11. The watch signals completion through the service discovery manager notification, command byte 1. The handler then finishes the session. [DEC]

### Second half, kinds 13 and 14

Kinds 13 and 14 (auto-connect from sleep or link loss, not part-time) take a different path at step 8. Instead of the DST read, the handler runs the current-time-manager time update, which reads CURRENT_TIME_MANAGER class 0x39 and performs the time adjustment through the always-connect time server. The completion message then routes back through the kind 0 path. [DEC]

## Connection kinds

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | SETTING_FOR_BLE read and write | service discovery notification | [DEC] |
| 1 | Reconnect | accepted | SETTING_FOR_BLE read and write | service discovery notification | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 4 | Get time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | SETTING_FOR_BLE read and write | service discovery notification | [DEC] |
| 9 | Pairing, no part-time link | accepted | advertise and connection parameter read-write | service discovery notification | [DEC] |
| 10 | Reconnect, no part-time link | accepted | advertise and connection parameter read-write | service discovery notification | [DEC] |
| 12 | Get time, no part-time link | rejected | MODULE_ID read | re-reads WATCH_CONDITION after time write | [DEC] |
| 13 | Auto-connect releasing sleep | rejected | current-time-manager update | routes through kind 0 path | [DEC] |
| 14 | Auto-connect link loss | rejected | current-time-manager update | routes through kind 0 path | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | service discovery notification | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared base class. No family 24 or 25 model exposes those features, so these kinds should not occur. [DEC][?]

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
| `isEnableAlmSetting` | Disabled for `OCW-P2000`. Enabled for the other entries | [DEC] |
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Disabled for `OCW-P2000`. Enabled for the other entries | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Enabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the family index. Flags that compare the family index apply to all models sharing that index. Flags that compare one model constant apply to that model only. [DEC]

### Enabled flags for all five models

| Flag | Effect | Marks |
|---|---|---|
| isPartTimeLink | Part-time link session model | [DEC] |
| isPartTimeLinkAndAlwaysConnect | Always-connect behaviour, skips alert-byte rewrite | [DEC] |
| isUseMultiple | Multiple-packed all-features transport | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE settings rewrite path | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseLocationAndRadioInformation | Location and radio data access | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | Read location before DST write | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |

### Disabled flags for all five models

| Flag | Flag | Flag |
|---|---|---|
| isSmpPairing | isEnableAppControl | isWorkSpeedServer |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableModeCustomize3Setting | isEnableBTCustomDispSetting | isEnableExerciseSetting |
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableTimerNameSetting |
| isUseOver2AlmSetting | isUseWT5City | isUseWT2City |
| isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings | isUseReadAndWriteCityName |
| isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor |
| isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM |
| isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime |
| isUseCEPData | isUseLLEData | isUseLeapSecond |
| isUseMap | isUseSonyFirm | isUseCasioFirm |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isUseSotbWatchSoft | isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate |
| isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence | isNeedPendingNotification |
| isHTDSTWatchStateAndDSTSettingWatch | isClearCurrentWatchNotificationList | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| enableExtendConnectingServer | isSendAWSFromUsageArea | |

### Flags that differ between models

| Flag | GWF-A1000 | OCW-P2000 | MRG-B2000 | MTG-B2000 | MRG-BF1000 | Marks |
|---|---|---|---|---|---|---|
| isEnableAlmSetting | true | false | true | true | true | [DEC] |
| isEnableTmrSetting | true | false | true | true | true | [DEC] |
| isNeedGetSerial | false | true | true | false | false | [DEC] |
| isSendAnalyticsForAWS | false | true | true | true | true | [DEC] |
| isStartDiveDataReceiveOnConnected | true | true | false | false | true | [DEC] |

The alarm and timer settings flags use a mix of family-index comparison and explicit model comparison. GWF-A1000 matches through the family 24 index comparison. MRG-B2000, MTG-B2000 and MRG-BF1000 match through explicit model constants. OCW-P2000 matches neither, so both flags are false for that model alone. [DEC]

The dive-data-receive flag covers GWF-A1000 through the family 24 index comparison, and OCW-P2000 and MRG-BF1000 through explicit model constants. MRG-B2000 and MTG-B2000 do not match. [DEC]

### Flag values

| Method | GWF-A1000 | OCW-P2000 | MRG-B2000 | MTG-B2000 | MRG-BF1000 | Marks |
|---|---|---|---|---|---|---|
| getTimeAdjustmentCount | 4 | 4 | 4 | 4 | 4 | [DEC] |
| getBatteryM1Level | 18 | 18 | 18 | 18 | 18 | [DEC] |
| getCityListHistorySize | 6 | 6 | 6 | 6 | 6 | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | 255 | 255 | 255 | 255 | [DEC] |
| getGoogleAnalyticsDataType | version 3, 272 bytes | version 8, 452 bytes | version 8, 452 bytes | version 8, 452 bytes | version 8, 452 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | 5501 | 5501 | 5501 | 5501 | 5501 | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | 14531-03 | 14531-03 | 14531-03 | 14531-03 | 14531-03 | [DEC] |
| getBleFirmFileNameIdForAirDataServer | 03 | 03 | 03 | 03 | 03 | [DEC] |
| getWatchSoftModelNumForAirDataServer | 5623 | 5624 | 5624 | 5636 | 5636 | [DEC] |
| getTzLibDstIdConvertAddress | QW5501 | QW5501 | QW5501 | QW5501 | QW5501 | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | battery byte 74 to 174 | battery byte -5 to 45 | battery byte -5 to 45 | battery byte -5 to 45 | battery byte -5 to 45 | [DEC] |

GWF-A1000 falls through to the default usage-data version 3 because no explicit branch matches family index 24 in the version selection method. The four family 25 models all match the OCW-P2000 index comparison and receive version 8. [DEC]

The watch-soft model number method checks explicit model constants for MTG-B2000 and MRG-BF1000 before the family 25 index comparison, so those two models receive 5636 while OCW-P2000 and MRG-B2000 receive 5624. [DEC]

## Payload layouts

The recovered byte-level payload layouts for this family are listed inline in the feature and opcode table above. Layouts not recovered are noted in that table.

## Bulk transfers

Bulk data moves through the DATA_REQUEST_SP control characteristic and the CONVOY data characteristic. [DEC]

DRSP request packet, phone to watch, 5 bytes. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category, see the table below |
| Length | 2 | 3 | Length little-endian 24-bit, zero on start for watch-driven transfers |

The DRSP notification packet from the watch carries command at 0, category at 1, total length little-endian 24-bit at 2 to 4, and unit little-endian 16-bit at 5 to 6. [DEC] CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the announced length arrives. [DEC]

### Categories this family uses

| Category | Data | Expected size | Finish behaviour | Evidence |
| --- | --- | --- | --- | --- |
| 0x05 | Usage statistics | 272 bytes on GWF-A1000, 452 bytes on family 25 models | new connections commit, reconnects abort | [DEC] |
| 0x22 (34) | Dive data | not recovered | abort on timeout | [DEC][?] |

The usage-statistics transfer uses the version selected by the model. GWF-A1000 uses version 3 with a fixed expected size of 272 bytes. The four family 25 models use version 8 with a fixed expected size of 452 bytes. Because the size is fixed and positive, the phone drives the transfer. [DEC]

The timeout behaviour depends on the kind and the reset-analytics flag. A new connect sets the reset-analytics flag, so the transfer uses the end timeout type with force, and a timeout sends the end command. Kinds 9 and 10 use the abort timeout type with force. Kinds 13 and 14 use abort without force, which skips the transfer when it already ran on the same day. Other reconnect kinds skip the transfer entirely. [DEC]

The dive-data receive runs on connect for GWF-A1000, OCW-P2000 and MRG-BF1000 only, gated by the dive-data flag. It uses DRSP category 0x22 (decimal 34). The payload layout is not recovered. [DEC][?]

No exercise, lifelog or operation-log receive runs on connect for this family. Every log-receive-on-connect flag except dive data is disabled. [DEC]

## Bond behaviour

SMP pairing is disabled for all five models. The no-pairing flag is also enabled. A new connect does not trigger the system bond flow. [DEC]

The part-time-link-and-always-connect flag is enabled for all five models, which means the watch maintains an always-connect relationship rather than a part-time link. The extended-connecting-server flag is disabled as a consequence. [DEC]

The serial-number request runs after the module-ID read on every full connect. The request is a no-op for GWF-A1000, MTG-B2000 and MRG-BF1000 because the serial flag is disabled for those models. The request performs a real serial read for OCW-P2000 and MRG-B2000. [DEC]

## Differences between models

| Aspect | GWF-A1000 | OCW-P2000 | MRG-B2000 | MTG-B2000 | MRG-BF1000 |
|---|---|---|---|---|---|
| Family index | 24 | 25 | 25 | 25 | 25 |
| Switch case | 92 | 93 | 94 | 95 | 96 |
| Watch-soft model number | 5623 | 5624 | 5624 | 5636 | 5636 |
| Usage-data version | 3 (272 bytes) | 8 (452 bytes) | 8 (452 bytes) | 8 (452 bytes) | 8 (452 bytes) |
| Alarm settings | yes | no | yes | yes | yes |
| Timer settings | yes | no | yes | yes | yes |
| Serial number read | no | yes | yes | no | no |
| AWS analytics send | no | yes | yes | yes | yes |
| Dive data on connect | yes | yes | no | no | yes |
| Battery data range in usage stats | 74 to 174 | -5 to 45 | -5 to 45 | -5 to 45 | -5 to 45 |

All differences above are [DEC].

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### [DEC] derived from decompiled artifacts

- All GATT UUIDs and the characteristic table
- The full connect handshake sequence for both new connect and reconnect
- The second-half message flow including all kind branches
- Every capability flag value in the matrix
- The feature class table and payload layouts for CURRENT_TIME, SETTING_FOR_BLE, SETTING_FOR_BASIC, DST_WATCH_STATE, DST_SETTING, BLE_FEATURES, VERSION_INFORMATION, APP_INFO, WATCH_NAME, MODULE_ID and WATCH_CONDITION
- The bulk transfer packet formats and the usage-data category sizes
- The watch-soft model numbers, BLE firmware folder and file IDs, DST data model number
- The pairing and bonding behaviour

### [?] not recovered or unverified

1. Payload layout for SETTING_FOR_TMR (class 0x18). The timer settings flag is enabled for four of the five models, but no layout is recovered. [?]
2. Payload layout for CONNECTION_PARAMETER_MANAGER (class 0x3A) and ADVERTISE_PARAMETER_MANAGER (class 0x3B). Both are read and written on kinds 9 and 10, but the block format is not recovered. [?]
3. Payload layout for LOCATION_AND_RADIO_INFORMATION (class 0x24). The feature is enabled and read before the DST write, but the format is not recovered. [?]
4. Usage-statistics payload content for versions 3 and 8. The expected sizes are known from the decompiled data-type table, but the field layout inside the payload is parsed in non-Java code and is not recovered. [?]
5. Dive-data payload layout for category 0x22. The transfer runs on three models, but the record format is not recovered. [?]
6. MODULE_ID payload value per model. Expected to read the module number (5623, 5624 or 5636), unconfirmed on hardware. [?]
7. Whether kinds 6, 7, 8, 11 and 17 can occur on family 24 or 25 hardware. [?]
8. The CRC polynomial for convoy log blocks on families that apply a CRC check. This family does not apply a CRC to the usage-data transfer, but other transfer types may. [?]
9. WATCH_CONDITION battery raw scale to percent mapping. The threshold 18 is known, the full scale is not. [?]
