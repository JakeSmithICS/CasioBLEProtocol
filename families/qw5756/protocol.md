# QW5756 family protocol map

## Scope

`QW5756Handler` handles 5 device entries at family index 35. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GWR_B3000` | `GWR-B3000` | 35 | 133 | [DEC] |
| `EQW_B1000` | `EQW-B1000` | 35 | 134 | [DEC] |
| `OCW_P3000` | `OCW-P3000` | 35 | 135 | [DEC] |
| `GST_W1000` | `GST-W1000` | 35 | 136 | [DEC] |
| `MRG_B3000` | `MRG-B3000` | 35 | 137 | [DEC] |

The watch-soft model number is 5756 for all five models. The DST data model number is 5501. The BLE firmware folder is 14531-03 with file id 03. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The primary service is the Casio watch features service, UUID 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC]

All feature access tunnels through the all-features characteristics on this family, because the all-features flag is enabled for every model. The multiple-packed variant is disabled for every model. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, one class byte plus optional parameter | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| DATA_REQUEST_SP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel | [DEC] |

A read writes the bare class byte to READ_REQUEST_FOR_ALL_FEATURES with write-no-response, and the answer arrives as a notification on ALL_FEATURES with the same class byte at index 0. A write sends class byte plus payload to ALL_FEATURES with write-with-response, at most 20 bytes total. A notification whose class byte is 0xFF signals an error. Each tunnelled call times out after 10 seconds. [DEC]

The CCC descriptor 00002902-0000-1000-8000-00805f9b34fb enables notifications on ALL_FEATURES. The enable value is 01 00. [DEC]

Additional services used during the session:

| Service | UUID | Purpose | Evidence |
| --- | --- | --- | --- |
| Casio current time service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time write, class 0x09 tunnels here | [DEC] |
| Casio immediate alert service | 26eb0005-b012-49a8-b1f8-394fb2032b0f | Find-me alert from watch, class 0x0A | [DEC] |
| Tx power service | 00001804-0000-1000-8000-00805f9b34fb | Tx power level read during wait loop | [DEC] |

## Feature and opcode table

Operation uses R for read, W for write and N for notify.

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | See payload layouts | [DEC] |
| 0x11 | SETTING_FOR_BLE | R/W | See payload layouts | [DEC] |
| 0x13 | SETTING_FOR_BASIC | R/W | See payload layouts | [DEC] |
| 0x15 | SETTING_FOR_ALM_1 | R/W | See payload layouts | [DEC] |
| 0x18 | SETTING_FOR_TMR | R/W | Countdown timer setting. Layout not recovered | [DEC][?] |

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | See payload layouts | [DEC] |
| 0x1E | DST_SETTING | R/W | See payload layouts | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Location and radio data. Layout not recovered | [DEC][?] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |

The location-and-radio-information flag is enabled for all five models, and the read-before-DST-write flag is also enabled. The handler reads location and radio information before writing DST watch state. [DEC]

The HT-DST-watch-state flag is enabled for all five models, which selects a variant of the DST watch state handling where the home-time DST state and the DST setting share one watch-side store. [DEC]

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | See payload layouts | [DEC] |
| 0x20 | VERSION_INFORMATION | R | See payload layouts | [DEC] |
| 0x22 | APP_INFO | R/W | See payload layouts | [DEC] |
| 0x23 | WATCH_NAME | R/W | See payload layouts | [DEC] |
| 0x26 | MODULE_ID | R | See payload layouts | [DEC] |
| 0x28 | WATCH_CONDITION | R/N | See payload layouts | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, reminders, the user-profile feature, city-name access, tide data, exercise profile, stopwatch target time, program timer, and mode customisation. [DEC]

## Connect sequence

The handler runs a message-driven state machine split into a shared first half and a family-specific second half. [DEC]

### First half, new connect

The watch is not yet registered on the phone. [DEC]

1. The primary service check passes, then configuration starts. If the phone Bluetooth stack was recently restarted, the handler sleeps 2000 ms before the first write. [DEC]
2. Wait-for-connection loop. When the phone side waits for the watch, the handler reads the standard Tx Power Level characteristic and retries every 3000 ms. Otherwise it writes the ALL_FEATURES CCC descriptor 01 00 to enable notifications. [DEC]
3. Write MULTIPLE_ALL_FEATURES CCC descriptor. This family disables multiple-packed mode, so the write is skipped and the sequence continues at once. [DEC]
4. Read WATCH_NAME, class 0x23. [DEC]
5. Read BLE_FEATURES, class 0x10. The connection kind is payload byte 7. [DEC]
6. Kind gate. Only kinds 0, 1, 9 and 10 are accepted on a new connect. Any other kind fails with a kind-mismatch cause. [DEC]
7. SMP pairing is enabled for all five models. An unbonded watch triggers the system bond flow at this point. A bonded watch continues at once. [DEC]
8. After bonding or on a bonded watch, the handler sets the reset-analytics flag and writes APP_INFO, class 0x22, with 10 identifier bytes and OS byte 02. [DEC]
9. The APP_INFO write completes. The handler stores the read watch name, saves the watch info, and starts the second half. [DEC]

### First half, reconnect

The watch is already registered on the phone. [DEC]

1. The same wait loop and CCC writes run as on a new connect. [DEC]
2. Read APP_INFO, class 0x22. If the stored app identifier does not match the watch value, the handler deletes the watch info and fails with an app-info-mismatch cause. [DEC]
3. Read BLE_FEATURES, class 0x10, and store the connection kind. [DEC]
4. The handler runs the return-setting check over AirData. If the watch returned settings, it re-reads BLE_FEATURES. Otherwise it writes WATCH_NAME, class 0x23, with the stored name. [DEC]
5. The handler starts the second half. [DEC]

Kind 128 skips the name write and enters the AirData update directly. [DEC]

### Second half

1. Read SETTING_FOR_BLE, class 0x11. [DEC]
2. Modify the value and write it back to class 0x11. The alert-byte rewrite runs on this family. The auto-reconnect time is adjusted to avoid collisions with other paired watches. [DEC]
3. Read MODULE_ID, class 0x26. [DEC]
4. The handler stores the module ID payload as a hex string when it differs from the stored value, requests the serial number, then reads WATCH_CONDITION, class 0x28. [DEC]
5. Watch condition gate. The payload must arrive as a byte array, otherwise the session fails. The sequence then branches for the usage-statistics transfer as described in the bulk transfer section. [DEC]
6. Usage-data transfer over DRSP and CONVOY, category 0x05. [DEC]
7. Write AirData, which checks firmware and DST data versions. [DEC]
8. Read DST_WATCH_STATE, class 0x1D. The multiple-packed reader is not used on this family. [DEC]
9. Write the DST watch state values back. [DEC]
10. Write CURRENT_TIME, class 0x09. Kinds 3 and 4 use a variant that does not wait for the write response. [DEC]
11. Kinds 3 and 4 end with a success-and-disconnect cause. Other kinds wait 1000 ms and then finish the session. [DEC]

## Connection kinds

The connection kind is payload byte 7 of BLE_FEATURES, class 0x10, read early in every connection. [DEC]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | SETTING_FOR_BLE read and write | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | SETTING_FOR_BLE read and write | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 4 | Get time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | SETTING_FOR_BLE read and write | 1000 ms wait | [DEC] |
| 9 | Pairing, no part-time link | accepted | SETTING_FOR_BLE read and write | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted | SETTING_FOR_BLE read and write | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared base class. No family 35 model exposes those features, so these kinds should not occur. [DEC][?]

Kinds 12, 13 and 14 exist in the decompiled constants but have no branch in the QW5756Handler second-half task. [DEC][?]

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
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Enabled | [DEC] |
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
| `isSmpPairing` | Enabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the family index. All five models share family index 35, so every flag that compares the family index applies uniformly across the family. [DEC]

### Enabled flags for all five models

| Flag | Effect | Marks |
|---|---|---|
| isSmpPairing | SMP pairing during first connect | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE settings rewrite | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isEnableTmrSetting | Timer settings access | [DEC] |
| isUseLocationAndRadioInformation | Location and radio data access | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | Read location before DST write | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | HT DST state and DST setting share one store | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |

### Disabled flags for all five models

| Flag | Flag | Flag |
|---|---|---|
| isUseMultiple | isPartTimeLinkAndAlwaysConnect | isEnableAppControl |
| isWorkSpeedServer | isUseOver2AlmSetting | isEnableTideData |
| isEnableReminderSetting | isEnableRunModeFaceSetting | isEnableCustomAlertSetting |
| isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting |
| isEnableNotificationManager | isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting |
| isEnableTargetValueSetting | isEnableUserProfileSetting | isEnableMarkingNaviPointSetting |
| isEnableModeCustomizeSetting | isEnableModeCustomize2Setting | isEnableModeCustomize3Setting |
| isEnableBTCustomDispSetting | isEnableExerciseSetting | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableTimerNameSetting | isUseWT5City |
| isUseWT2City | isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings |
| isUseReadAndWriteCityName | isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isUseNotificationManagerServer | isUseScheduleTimerServer |
| isEnableHighPerformanceMode | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
| isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff |
| isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue | isUseShortReadTxPower |
| isLegacyDefaultAutoReconnectTime | isUseCEPData | isUseLLEData |
| isUseLeapSecond | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isUseNordicBleFirmAirData | isUseSwimFirmAirData |
| isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM |
| isUsePrimaryBattery | isNeedReadQxCodeOnConfig | isNeedCreateBond |
| isPairingInsteadOfLlsAl | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isClearCurrentWatchNotificationList | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isStartDiveDataReceiveOnConnected | isSendAnalyticsForAWS | isSendAWSFromUsageArea |

### Flags that differ between models

| Flag | GWR-B3000 | EQW-B1000 | OCW-P3000 | GST-W1000 | MRG-B3000 | Marks |
|---|---|---|---|---|---|---|
| isNeedGetSerial | false | false | false | false | true | [DEC] |

The serial-number flag is the only capability flag that splits the family. MRG-B3000 matches through an explicit model constant. The other four models do not match. [DEC]

### Flag values

| Method | Value for all five models | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 255 (no model-specific threshold) | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-data version 19, 314 bytes, DRSP category 0x05 | [DEC] |
| getDstIdModelNumForAirDataServer | 5501 | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | 14531-03 (Dialog DA14531) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | 03 | [DEC] |
| getWatchSoftModelNumForAirDataServer | 5756 | [DEC] |
| getTzLibDstIdConvertAddress | QW5501 | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | battery byte -5 to 45 | [DEC] |

All five models match the family 35 index comparison in every value method, so the values are uniform across the family. [DEC]

## Payload layouts

Payload offsets exclude the class byte.

### Current time (class 0x09, write)

10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) [DEC]

### BLE settings (class 0x11, read and write)

14 bytes on this family. Alert bitfields at 0 to 2, value at 3, availability 2 at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9, availability at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 [DEC]

On connect, the client rewrites SETTING_FOR_BLE bytes 0 to 2 with the value 10, byte 3 with 6, and clears bit 0x04 in byte 4. A Qualcomm-specific variant writes 15 instead of 10. The rewrite runs on this family because the part-time-link-and-always-connect flag is disabled. [DEC]

Invalid auto-reconnect hour or minute values (0xFF or 0xFE) get replaced with the default 00:30. The default hour is 0 and the default minute is 30 on this family, because the legacy-default flag is disabled. [DEC]

### Basic settings (class 0x13, read and write)

Flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds), second city code u16le at 7, DST offset at 9, time zone at 10 [DEC]

### Alarm 1 (class 0x15, read and write)

One 4-byte alarm record: flags, 0x40, hour, minute. Flags: 0x40 = daily, 0x20 = one-time [DEC]

### DST watch state (class 0x1D, read and write)

14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic full, 0x04 = automatic replace. City value 0xFFFF marks an empty slot [DEC]

### DST setting (class 0x1E, read and write)

6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 [DEC]

### BLE features (class 0x10, read)

Bytes 0 to 5 hold the watch MAC address in reverse order. Byte 7 holds the connection kind [DEC]

### Version information (class 0x20, read)

DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 [DEC]

### App info (class 0x22, read and write)

11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier [DEC]

### Watch name (class 0x23, read and write)

Up to 19 bytes, UTF-8, zero-padded [DEC]

### Module ID (class 0x26, read)

Module identifier as a hex string [DEC]

### Watch condition (class 0x28, read and notify)

Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 = Bluetooth settings, bit 1 = home city DST, bit 2 = status change not permitted), lifelog status at 8 [DEC]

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
| 0x05 | Usage statistics, version 19 layout | 314 bytes | new connections commit, reconnects abort | [DEC] |

The usage-statistics transfer uses version 19 with a fixed expected size of 314 bytes. Because the size is fixed and positive, the phone drives the transfer. [DEC]

The timeout behaviour depends on the kind and the reset-analytics flag. A new connect sets the reset-analytics flag after bonding, so the transfer uses the end timeout type with force, and a timeout sends the end command. Kinds 0 and 1 on a reconnect use the abort timeout type with force. Kind 3 uses abort without force, which skips the transfer when it already ran on the same day. Other kinds skip the transfer entirely. [DEC]

No exercise, lifelog, dive or operation-log receive runs on connect for this family. Every log-receive-on-connect flag is disabled. [DEC]

## Bond behaviour

SMP pairing is enabled for all five models. A new connect on an unbonded watch triggers the system bond flow before the APP_INFO write. A bonded watch skips the bond flow and continues at once. [DEC]

The no-pairing flag is also enabled, which disables the legacy pairing flow that older families use. [DEC]

The part-time-link-and-always-connect flag is disabled, so the watch uses part-time link sessions rather than an always-connect relationship. The extended-connecting-server flag is enabled as a consequence. [DEC]

The serial-number request runs after the module-ID read on every full connect. The request is a no-op for GWR-B3000, EQW-B1000, OCW-P3000 and GST-W1000 because the serial flag is disabled for those models. The request performs a real serial read for MRG-B3000. [DEC]

## Differences between models

The five models are identical in every protocol respect except the serial-number flag. [DEC]

| Aspect | GWR-B3000 | EQW-B1000 | OCW-P3000 | GST-W1000 | MRG-B3000 |
|---|---|---|---|---|---|
| Switch case | 133 | 134 | 135 | 136 | 137 |
| Serial number read | no | no | no | no | yes |

All other capability flags, payload layouts, handshake steps and transfer behaviours are shared across the family. [DEC]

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
- The bulk transfer packet formats and the usage-data category size
- The watch-soft model number, BLE firmware folder and file IDs, DST data model number
- The pairing and bonding behaviour including the SMP bond flow

### [?] not recovered or unverified

1. Payload layout for SETTING_FOR_TMR (class 0x18). The timer settings flag is enabled for all five models, but no layout is recovered. [?]
2. Payload layout for LOCATION_AND_RADIO_INFORMATION (class 0x24). The feature is enabled and read before the DST write, but the format is not recovered. [?]
3. Usage-statistics payload content for version 19. The expected size of 314 bytes is known from the decompiled data-type table, but the field layout inside the payload is parsed in native code and is not recovered. [?]
4. MODULE_ID payload value per model. Expected to read 5756, unconfirmed on hardware. [?]
5. Whether kinds 6, 7, 8, 11 and 17 can occur on family 35 hardware. [?]
6. Whether kinds 12, 13 and 14 can occur on family 35 hardware. The constants exist but the handler has no branch for them. [?]
7. The CRC polynomial for convoy log blocks on families that apply a CRC check. This family does not apply a CRC to the usage-data transfer, but other transfer types may. [?]
8. WATCH_CONDITION battery raw scale to percent mapping. No model-specific threshold exists for this family, and the full scale is not recovered. [?]
9. The meaning of the HT-DST-watch-state flag at the byte level. The flag is enabled, but the wire-format difference from the standard DST handling is not recovered. [?]
