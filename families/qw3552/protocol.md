# QW3552 family protocol map

## Scope

Protocol family 32, connection handler QW3552Handler. Five watch models share one handler and near-identical payloads.

Offset convention: message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

Family index 32 groups five models under the handler QW3552Handler. The model enum assigns every member the same family index, and the handler factory routes all five to one implementation. [DEC]

| Model | Advertised contain-name | Family index | Handler switch case | Marks |
|---|---|---|---|---|
| GD_B500 | GD-B500 | 32 | 125 | [DEC] |
| ABL_100WE | ABL-100WE | 32 | 126 | [DEC] |
| GMD_B300 | GMD-B300 | 32 | 127 | [DEC] |
| WS_B1000 | WS-B1000 | 32 | 128 | [DEC] |
| F_B100W | F-B100W | 32 | 129 | [DEC][HW] |

The advertised name carries the prefix "CASIO " before the contain-name, for example "CASIO F-B100W". [DEC][HW]

## GATT services and characteristics

All feature access tunnels through two characteristics on the primary service 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC][HW]

| Characteristic | UUID | Direction | Role | Marks |
|---|---|---|---|---|
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Read request, one opcode byte | [DEC][HW] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | both directions | Feature writes and all feature notifications | [DEC][HW] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC][HW] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC][HW] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel, unused in this family | [DEC] |

A read writes the bare opcode to ALL_REQ, and the answer arrives on ALL_FEAT with the same opcode at index 0. A write sends opcode plus payload to ALL_FEAT. A notification whose first byte is 0xFF signals an error. [DEC][HW] Read timeouts sit at 10 seconds. [DEC] This family does not use the multiple-packed variant of the tunnelling. [DEC]

## Feature and opcode table

Payload offsets exclude the opcode byte. Dir uses R for read, W for write and N for notify.

### Time and settings

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC][HW] |
| 0x11 | BLE_SETTINGS | R/W | 14 bytes: alert bitfields at 0 to 2, value at 3, flags at 4, termination at 9 (0 = terminate, 3 = terminate and advertise again), auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC][HW] |
| 0x13 | BASIC | R/W | 11 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds), date order at 3, language at 4 | [DEC][HW] |
| 0x15 | ALM_1 | R/W | One 4-byte alarm record: flags, 0x40, hour, minute. Flags: 0x40 = daily, 0x60 = one-time, 0x50 = snooze. Bit 7 marks the hourly chime | [DEC][HW] |
| 0x16 | ALM_2 | R/W | Four 4-byte alarm records for alarms 2 to 5, same layout as ALM_1 | [DEC][HW] |
| 0x18 | TMR | R/W | Countdown timer, 14 payload bytes. Hours, minutes and seconds as binary bytes at offsets 0 to 2 | [HW] |
| 0x2D | EXERCISE | R/W | Profile, 9 payload bytes. Byte 0 reserved. Step goal BCD little-endian 4 bytes at 1 to 4, height BCD little-endian XOR 0xFF 2 bytes at 5 to 6, weight with the same encoding at 7 to 8 | [DEC][HW] |

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. A Qualcomm-specific variant writes 15 instead of 10. [DEC] A captured watch holds 0f 0f 0f 06 in those bytes. [HW] Invalid auto-reconnect hour or minute values get replaced with the default 00:30. [DEC][HW]

The BASIC bits for button tone, auto light and power saving read active-low in community captures, while the 24-hour bit reads active-high. [HW]

### World time and DST

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC][HW] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC][HW] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |

A DST state bit 0x04 (automatic replace) exists in the artifacts, but the family flag for automatic DST replace is disabled. [DEC]

### Identity and status

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x10 | BLE_FEATURES | R | Bytes 0 to 5 hold the watch MAC address in reverse order. Byte 7 holds the connection kind | [DEC][HW] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC][HW] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes, UTF-8, zero-padded | [DEC][HW] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 = Bluetooth settings, bit 1 = home city DST, bit 2 = status change not permitted), lifelog status at 8 | [DEC][HW] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, GPS and radio, reminders, the user-profile feature 0x45, city-name access, tide data, swim data and mode customisation. [DEC] The exercise profile uses feature 0x2D in this family instead of the user-profile feature. [DEC][HW]

## Connect sequence

### New connection

The handler runs a message-driven state machine. Each step lists the action, the payload bytes and the marks. [DEC]

1. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC][HW]
2. Enable the multiple-packed channel. This family disables that flag, so the step ends without a write. [DEC]
3. Read WATCH_NAME: write 23 to ALL_REQ. [DEC][HW]
4. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC][HW]
5. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
6. The family sets the SMP pairing flag. An unbonded watch triggers the system bond flow at this point. [DEC][HW]
7. Write APP_INFO: message 22 followed by 10 identifier bytes and one OS byte with value 02. [DEC]
8. Read BLE_SETTINGS (write 11 to ALL_REQ), modify the 14-byte payload, write the message back. The feature table lists the changed bytes. [DEC][HW]
9. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string. [DEC]
10. Read WATCH_COND: write 28 to ALL_REQ. Battery and temperature arrive in this payload. [DEC][HW]
11. Receive the usage-statistics transfer on DRSP category 0x05. New connections finish with commit. Reconnect kinds 0, 1, 3 and 4 finish with abort, and other kinds skip the transfer. [DEC]
12. Run the AirData sequence against bundled DST and firmware data. [DEC]
13. Read DST_WATCH_STATE (write 1d to ALL_REQ), read DST_SETTING (write 1e) twice, write all three values back unchanged. [DEC][HW]
14. For kinds 0, 1, 3 and 4, receive the exercise record on DRSP category 0x11. [DEC][HW]
15. Receive the split record on DRSP category 0x00. [DEC]
16. Request the DEX block. The watch pushes it as a notification, and a 77-byte payload gets written back. [DEC]
17. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3 and 4 use the no-wait-response variant. [DEC][HW]
18. Kinds 3 and 4 disconnect at once. Other kinds wait 1000 ms and then finish the session. [DEC]

### Reconnection

A registered watch takes a shorter first half before the shared second half. [DEC]

1. Enable ALL_FEAT notifications as above. [DEC]
2. Read APP_INFO (write 22 to ALL_REQ) and compare the identifier against the stored value. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES for the connection kind. [DEC][HW]
4. Run the AirData watch-setting write. A pending setting change flags a return-setting update. [DEC]
5. Write WATCH_NAME back with the stored name. [DEC]
6. Enter the shared second half at step 8 of the new connection sequence. [DEC]

Kind 128 skips the name write and enters the AirData update directly. [DEC]

### Session end

Community captures end a session by writing BLE_SETTINGS with the termination byte (payload offset 9) set to 0, then waiting up to 5 seconds for the watch to disconnect. [HW] A captured session holds the value 1 in that byte while connected. [HW] The decompiled connect handler finishes without this write in the paths reviewed. [DEC] Whether a later layer writes the termination byte is unconfirmed. [?]

## Connection kinds

The connection kind arrives in BLE_FEATURES payload byte 7 on every connection. It selects the session shape before any other step. [DEC][HW]

| Kind | Name | Trigger | Family 32 handling | Marks |
|---|---|---|---|---|
| 0 | Pairing | first connect | full sequence with SMP bond | [DEC][HW] |
| 1 | Reconnect | phone-initiated reconnect | full sequence | [DEC][HW] |
| 2 | Find me | watch button | finish at once with find-me success, phone sounds the alert | [DEC][HW] |
| 3 | Automatic time | watch schedule | settings skipped, time write, disconnect | [DEC][HW] |
| 4 | Get time | watch button | same handling as kind 3 | [DEC][HW] |
| 5 | Return setting | settings return | BLE_SETTINGS read and write, no exercise transfer | [DEC] |
| 9 | Pairing, no part-time link | first connect on non-part-time models | accepted like kind 0 | [DEC] |
| 10 | Reconnect, no part-time link | reconnect on non-part-time models | accepted like kind 1 | [DEC] |
| 128 | Reconnect after BLE update | BLE firmware update finished | AirData write directly | [DEC] |

The automatic-time schedule runs 4 times per day from the base time stored in BLE_SETTINGS offsets 11 and 12. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. [DEC][HW] Hour bit 7 disables the schedule. [DEC][HW]

For find me, the watch-to-phone alert also arrives on the Casio immediate alert service 26eb0005-b012-49a8-b1f8-394fb2032b0f with the alert level characteristic 00002a06-0000-1000-8000-00805f9b34fb, value 2 for high alert. [DEC][HW] Community captures see an ALL_FEAT notification with opcode 0x0A and sub-byte 2 for the start of ringing. [HW] The phone-to-watch direction uses the standard immediate alert service 00001802-0000-1000-8000-00805f9b34fb with the same alert level characteristic, write value 2. [DEC]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second half entry | Session end | Marks |
|---|---|---|---|---|---|
| 0 | Pairing | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC][HW] |
| 3 | Automatic time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC][HW] |
| 4 | Get time | rejected | MODULE_ID read, settings skipped | disconnect after time write | [DEC][HW] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 9 | Pairing, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions. No family 32 model exposes those features, so these kinds should not occur. [DEC][?]

## Capability matrix

The per-model capability flags in the decompiled artifacts evaluate against the family index. Flags that compare the family index apply to all five models. Flags that compare one model constant apply to that model only. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableStwTargetTimeSetting | Stopwatch target time feature 0x29 | [DEC] |
| isEnableProgramTmrSetting | Program timer feature 0x2A | [DEC] |
| isEnableExerciseSetting | Exercise profile feature 0x2D | [DEC][HW] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isSmpPairing | SMP pairing during first connect | [DEC][HW] |
| isUseAllFeatures | All-features tunnelling transport | [DEC][HW] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery level rides in usage statistics | [DEC] |

### Disabled flags

Every flag below evaluates false for all five family 32 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableTmrSetting |
| isEnableTimerNameSetting | isEnableTideData | isEnableReminderSetting |
| isEnableRunModeFaceSetting | isEnableCustomAlertSetting | isEnableRunMeasurementSetting |
| isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting | isEnableNotificationManager |
| isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting |
| isEnableUserProfileSetting | isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting |
| isEnableModeCustomize2Setting | isEnableModeCustomize3Setting | isEnableBTCustomDispSetting |
| isUseWT5City | isUseWT2City | isUseCityNameThreeLetterCode |
| isUseCityNameOnDstSettings | isUseReadAndWriteCityName | isUseLocationAndRadioInformation |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep | isPartTimeLinkAndAlwaysConnect |
| isUseMultiple | isUseNotificationManagerServer | isUseScheduleTimerServer |
| isEnableHighPerformanceMode | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | isUseSTWOnExtendConnecting | isMoveHandOnChangeDay |
| isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff |
| isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue | isUseShortReadTxPower |
| isLegacyDefaultAutoReconnectTime | isNeedGetSerial | isSendAnalyticsForAWS |
| isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isUseCEPData | isUseLLEData | isUseLeapSecond |
| isUseMap | isUseSonyFirm | isUseCasioFirm |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isUseSotbWatchSoft | isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate |
| isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence | isNeedPendingNotification |
| isHTDSTWatchStateAndDSTSettingWatch | isSendAWSFromUsageArea | |

Two disabled flags deserve attention. isEnableTmrSetting is false, yet community captures read and write the timer feature 0x18 on the F-B100W. [DEC][HW] isNoCheckTemperatureOnAirDataSequence is false, so the AirData sequence does check the battery temperature. [DEC]

### Flag values

| Method | Value for family 32 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC][HW] |
| getBatteryM1Level | 28 on the raw battery scale | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 15, DRSP category 0x05 | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (Dialog DA14531) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "3565" for ABL_100WE and F_B100W, "3552" for GD_B500, GMD_B300 and WS_B1000 | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |

## Payload layouts

DRSP request packet, phone to watch, 5 bytes. [DEC][HW]

| Field | Offset | Size | Meaning |
|---|---|---|---|
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category, see the table below |
| Length | 2 | 3 | Length little-endian 24-bit, zero on start for watch-driven transfers |

The DRSP notification packet from the watch carries command at 0, category at 1, total length little-endian 24-bit at 2 to 4, and unit little-endian 16-bit at 5 to 6. [DEC]

### Step record layout (category 0x11, 400 bytes)

Community captures on the F-B100W decoded this layout. [HW]

| Offset | Size | Meaning |
|---|---|---|
| 0 | 6 | BCD timestamp: year minus 2000, month, day, hour, minute, second, one byte each |
| 6 | 240 | 24 hourly blocks of 10 bytes: five u16le step buckets per hour, sentinel 0xFFFE means no data |
| 246 | 48 | Hourly distance, one u16le per hour, sentinel 0xFFFE |
| 294 | 24 | No decoded meaning yet. [?] |
| 318 | 56 | Seven daily records of 8 bytes: steps u32le at +0, distance u32le at +4, sentinel 0xFFFFFFFE, day index = days ago 1 to 7 |
| 374 | 4 | Current day steps u32le |
| 378 | 4 | Current day distance u32le |
| 382 | 10 | Current five u16le step buckets |
| 392 | 8 | No decoded meaning yet. [?] |

The hour label for block h computes as (current hour - h - 1 + 48) mod 24. [HW]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. [DEC][HW]

CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the announced length arrives. [DEC][HW] A two-byte CONVOY notification with bytes 03 00 cancels the transfer. [DEC] Transfer timeouts sit at 5 seconds, reset per block for extended types, and the DRSP write timeout sits at 20 seconds. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Marks |
|---|---|---|---|
| 0x11 | Exercise and step record | cmd 4 commits and consumes watch history, cmd 3 aborts and preserves history | [DEC][HW] |
| 0x00 | Split record | same command pair, extended timeout | [DEC] |
| 0x05 | Usage statistics, version 15 layout | new connections commit, reconnects abort | [DEC] |

The exercise transfer uses the watch-driven mode: the phone sends a start with length zero, the watch announces the total length, then data blocks follow. [DEC][HW] The decompiled receive path applies no XOR transform and no CRC check to category 0x11 in this family, and a captured record measures exactly 400 bytes with no trailing checksum. [DEC][HW] Those transforms belong to other families and their log formats.

## Bond behaviour

The family sets the SMP pairing flag. An unbonded watch triggers the system bond flow during the new connection sequence. [DEC][HW] The isNoPairing flag is enabled, and isNeedCreateBond and isPairingInsteadOfLlsAl are disabled for all five models. [DEC]

## Differences between models

The watch-software update model number splits the family. ABL-100WE and F-B100W use the server number 3565, while GD-B500, GMD-B300 and WS-B1000 use 3552. The decompiled code checks the two former models before the family-index comparison. [DEC]

Hardware captures exist for the F-B100W only. Statements about the other four models rest on decompiled artifacts alone. [?]

## Verification status

**Hardware captures are needed for this family.** Most models here have no capture behind them yet. See [how to contribute](../../CONTRIBUTING.md) to verify this map on a real watch.

Verification marks: [HW] verified on real hardware through community captures, [DEC] from decompiled Casio software artifacts, [?] inferred or unverified. Community captures cover the F-B100W only, so [HW] statements about other models need re-verification.

### Quirks

1. The countdown-timer settings flag is disabled for this family, yet community captures read and write the timer feature 0x18 on the F-B100W. The flag gates the settings screen, not the feature itself. [DEC][HW]
2. The handler requests the watch serial number after the module-ID read, but the serial flag is disabled for this family, so the request does nothing. [DEC]
3. The usage-statistics transfer runs on every new connection and commits, which consumes the pending statistics on the watch. Reconnects abort the transfer instead. [DEC]
4. Kind 3 and kind 4 pass different flag values to the usage-statistics abort. The meaning of that flag is not recovered. [DEC][?]
5. The DEX block write accepts exactly 77 bytes. Shorter or longer payloads get skipped. [DEC]
6. The battery threshold for firmware updates is 28 on the raw battery scale. [DEC]
7. Community captures request an MTU of 512, and the watch reports its MTU in WATCH_COND bytes 4 and 5. [HW][DEC]

### Open questions

1. MODULE_ID (0x26) payload value per model. Documentation lists module 3589 for the F-B100W, unconfirmed on hardware. [?]
2. WATCH_COND battery raw scale to percent mapping. The threshold 28 is known, the full scale is not. [?]
3. Payload layouts for stopwatch target time (0x29) and program timer (0x2A). Both flags are enabled, no layout recovered. [?]
4. Step record bytes 294 to 317 and 392 to 399 have no decoded meaning. [?]
5. DEX block content and purpose. The 77-byte write appears in code, not in hardware captures. [?]
6. Whether kinds 6, 7, 8, 11 and 17 can occur on family 32 hardware. [?]
7. Exercise record behaviour on GD-B500, ABL-100WE, GMD-B300 and WS-B1000. Community captures cover the F-B100W only. [?]
8. Whether VERSION_INFO bytes 3 and 12 change after watch-software and BLE firmware updates. The update channels exist, the byte behaviour is unconfirmed. [DEC][?]
