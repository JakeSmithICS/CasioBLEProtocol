# QW3459_5536 family protocol map

## Scope

`QW3459_5536Handler` handles 15 device entries at family indices 15 and 16. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GMW_B5000` | `GMW-B5000` | 15 | 42 | [DEC] |
| `GW_B5600` | `GW-B5600` | 15 | 43 | [DEC] |
| `MRG_B5000` | `MRG-B5000` | 15 | 44 | [DEC] |
| `GMW_B5000_SHARP` | `GMW-B5000#` | 15 | 45 | [DEC] |
| `GW_B5600_SHARP` | `GW-B5600#` | 15 | 46 | [DEC] |
| `MRG_B5000_SHARP` | `MRG-B5000#` | 15 | 47 | [DEC] |
| `TRN_50` | `TRN-50` | 15 | 48 | [DEC] |
| `GCW_B5000` | `GCW-B5000` | 15 | 49 | [DEC] |
| `PRJ_BW002` | `PRJ-BW002` | 15 | 56 | [DEC] |
| `GR_B100` | `GR-B100` | 16 | 50 | [DEC] |
| `ECB_800` | `ECB-800` | 16 | 51 | [DEC] |
| `ECB_900` | `ECB-900` | 16 | 52 | [DEC] |
| `ECB_950` | `ECB-950` | 16 | 53 | [DEC] |
| `GST_B200` | `GST-B200` | 16 | 54 | [DEC] |
| `GST_B300` | `GST-B300` | 16 | 55 | [DEC] |

Two family indices group fifteen models under the handler QW3459_5536Handler. The model enum assigns family index 15 to nine models and family index 16 to six models, and the handler factory routes all fifteen to one implementation. [DEC]

The handler name combines two watch-soft model numbers, 3459 for family 15 and 5536 for GR-B100. [DEC] The advertised name carries the prefix "CASIO " before the contain-name. [DEC] The watch-soft model number selects the firmware package during updates and splits the family into six groups. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

All feature access tunnels through two characteristics on the primary service 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, opcode byte plus optional unit byte | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel, unused in this family | [DEC] |

A read writes the opcode to ALL_REQ with write type no-response, and the answer arrives as an ALL_FEAT notification with the same opcode at index 0. [DEC] A write sends opcode plus payload to ALL_FEAT with write type default, truncated to 20 bytes total. [DEC] A notification whose first byte is 0xFF signals an error, and the next byte holds the status code. [DEC] Read timeouts sit at 10 seconds, and requests run on one serialised queue. [DEC] This family does not use the multiple-packed variant of the tunnelling. [DEC]

## Feature and opcode table

Payload offsets exclude the opcode byte. Operation uses R for read, W for write and N for notify. No layout in this family has hardware verification. [DEC][?]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (1 = manual, 4 and 8 exist as constants) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | Alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9 (0 = terminate, 3 = terminate and advertise again), availability at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | 11 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = operation sound, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds), second city code u16le at 7, second city DST offset at 9 (0 = standard, 4 = daylight), second city time zone at 10. Mandatory length 2 bytes | [DEC] |
| 0x15 | ALM_1 | R/W | One 4-byte alarm record: flags at 0 (0x40 = on, 0x20 = one-time), byte 1 not parsed in the reviewed artifacts, hour at 2, minute at 3. Family 15 only | [DEC][?] |
| 0x16 | ALM_2 | R/W | Four 4-byte alarm records for alarms 2 to 5, same layout as ALM_1. Family 15 only | [DEC] |
| 0x18 | TMR | R/W | Countdown timer: hour at 0, minute at 1, second at 2, state at 6. Full length not recovered | [DEC][?] |
| 0x30 | REMINDER_NAME | R/W | Family 15 only. Layout not recovered | [?] |
| 0x31 | SETTING_FOR_REMINDER | R/W | Family 15 only. Read takes a unit option byte. Layout not recovered | [?] |

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes per block: watch number slot A at 0, slot B at 1, DST state A at 2, DST state B at 3, city numbers u16le at 4 and 6, further slots at 8, 10 and 12 (0xFFFF marks an empty slot). State bits: 0x01 = DST on, 0x02 = automatic, 0x04 = automatic replace variant. Family 16 reads one block (home plus one world city). Family 15 reads three blocks (home plus five world cities, watch numbers 0 to 5) | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 to 5 = world cities), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Family 16 reads two slots, family 15 reads six | [DEC] |
| 0x1F | CITY_NAME | R/W | 19 bytes: unit at 0, UTF-8 name bytes at 1 to 18, zero-padded. Read takes a unit option byte | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Family 15 only. Read and write take a watch-number unit byte. Payload layout not recovered | [?] |

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Byte 7 holds the connection kind. Bytes 0 to 6 carry no parsed meaning in the reviewed artifacts | [DEC][?] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier and OS byte | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes, UTF-8, zero-padded. The read answer strips all zero bytes | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0) | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, call and SMS alerts, heart rate, the exercise profile 0x2D, the user-profile feature 0x45, stopwatch target time 0x29, program timer 0x2A, tide data, swim data, mode customisation and the multiple-packed tunnelling. [DEC] Family 16 also gates out alarms, reminders, location and radio information and the five-city world time. [DEC]

## Connect sequence

### New connection

The handler runs a message-driven state machine. A watch without a stored record takes this path. [DEC]

1. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC]
2. Enable the multiple-packed channel. This family disables that flag, so the step ends without a write. [DEC]
3. Read WATCH_NAME: write 23 to ALL_REQ. The answer strips all zero bytes. [DEC]
4. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
5. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
6. No bond flow runs. The family sets the SMP pairing flag false and the no-pairing flag true. [DEC]
7. Write APP_INFO: message 22 followed by 10 identifier bytes and one OS byte with value 02. This step also sets the analytics-reset flag. [DEC]
8. Store the watch record with the read name, then enter the shared second half. [DEC]

A configuration preference can insert a TxPower read before step 1 and retry the descriptor write after 3000 ms. The default state of that preference is not recovered. [DEC][?]

### Reconnection

A watch with a stored record takes this first half before the shared second half. [DEC]

1. Enable ALL_FEAT notifications as above. [DEC]
2. Read APP_INFO (write 22 to ALL_REQ) and compare the 10 identifier bytes and the OS byte against the stored values. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES for the connection kind. [DEC]
4. Run the AirData watch-setting write. Only kind 5 can trigger it, and a time guard limits it to once per hour. Other kinds return at once. [DEC]
5. Write WATCH_NAME back with the stored name. [DEC]
6. Enter the shared second half. [DEC]

Kind 128 skips the name write and enters the AirData update directly. [DEC] If the watch-setting write reports a pending change, the client re-reads BLE_FEATURES once before the name write. [DEC]

### Shared second half

Both paths converge on one task, and the connection kind selects the entry point. [DEC]

1. Kinds 0, 1, 5, 9 and 10 read BLE_SETTINGS (write 11 to ALL_REQ), modify the payload and write it back. All other kinds skip this step. [DEC]
2. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string, and a changed value clears the stored serial number. [DEC]
3. Request the serial number. Only MRG-B5000 enables this flag, and the serial arrives from a remote service rather than over BLE. [DEC][?]
4. Run the usage-statistics transfer branch. New connections run category 0x05 with end-on-timeout. Reconnects with kinds 0 and 1 run with abort-on-timeout. Kind 3 runs with abort-on-timeout and a once-per-day guard. All other kinds skip the transfer. [DEC]
5. Run the AirData update sequence. It reads VERSION_INFO (write 20 to ALL_REQ) and WATCH_COND (write 28), compares them against bundled data and can write DST data or watch software. [DEC]
6. Read DST_WATCH_STATE: write 1d to ALL_REQ. [DEC]
7. Write the DST values back. Family 15 reads two more state blocks, six location and radio values, six DST_SETTING slots and six city names, then writes all of them back. Family 16 writes the single state block back, reads DST_SETTING twice, writes both slots back, then reads and writes two city names. [DEC]
8. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3 and 4 use the no-wait variant, which finishes through a 1000 ms timer instead of the write response. [DEC]
9. Kinds 3 and 4 finish with a disconnect request. Other kinds wait 1000 ms, update the connection history and finish the session. [DEC]

## Connection kinds

The connection kind arrives in BLE_FEATURES payload byte 7 on every connection. It selects the session shape before any other step. [DEC]

| Kind | Name | Trigger | Family handling | Evidence |
| --- | --- | --- | --- | --- |
| 0 | Pairing | first connect | full sequence without bond flow | [DEC] |
| 1 | Reconnect | phone-initiated reconnect | full sequence | [DEC] |
| 2 | Find me | watch button | finish at once with find-me success, the phone-side alert runs outside the configuration handler | [DEC][?] |
| 3 | Automatic time | watch schedule | settings skipped, time write, disconnect | [DEC] |
| 4 | Get time | watch button | same handling as kind 3 | [DEC] |
| 5 | Return setting | settings return | BLE_SETTINGS read and write, watch-setting write can run | [DEC] |
| 9 | Pairing, no part-time link | first connect on non-part-time models | accepted like kind 0, should not occur here | [DEC][?] |
| 10 | Reconnect, no part-time link | reconnect on non-part-time models | accepted like kind 1, should not occur here | [DEC][?] |
| 128 | Reconnect after BLE update | BLE firmware update finished | AirData update directly | [DEC] |

The automatic-time schedule runs 4 times per day from the base time stored in BLE_SETTINGS offsets 11 and 12. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. [DEC] Hour bit 7 disables the schedule. [DEC] Kinds 11 to 14 and 17 exist as constants for non-part-time and log sessions, and no model in this family should produce them. [DEC][?]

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
| 128 | Reconnect after BLE update | rejected | AirData update directly | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions. No model in this family exposes those features, so these kinds should not occur. [DEC][?]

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
| `isEnableAlmSetting` | Disabled for `GR-B100`, `ECB-800`, `ECB-900`, `ECB-950`, `GST-B200`, `GST-B300`. Enabled for the other entries | [DEC] |
| `isUseOver2AlmSetting` | Disabled for `GR-B100`, `ECB-800`, `ECB-900`, `ECB-950`, `GST-B200`, `GST-B300`. Enabled for the other entries | [DEC] |
| `isEnableTmrSetting` | Enabled | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled for `GR-B100`, `ECB-800`, `ECB-900`, `ECB-950`, `GST-B200`, `GST-B300`. Enabled for the other entries | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled for `GR-B100`, `ECB-800`, `ECB-900`, `ECB-950`, `GST-B200`, `GST-B300`. Enabled for the other entries | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

### Enabled flags, all fifteen models

| Flag | Effect | Marks |
|---|---|---|
| isPartTimeLink | Part-time link session model | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isUseReadConnectionInterval | Connection interval lives in BLE_SETTINGS | [DEC] |
| isLimitedWatchName | 19-byte watch name limit | [DEC] |
| isEnableTmrSetting | Countdown timer settings access | [DEC] |
| isUseReadAndWriteCityName | City-name read and write during DST sync | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |

### Enabled flags, family 15 only

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableReminderSetting | Reminder settings access | [DEC] |
| isUseWT5City | Five world-time city slots | [DEC] |
| isUseLocationAndRadioInformation | Location and radio feature 0x24 during DST sync | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | Radio identifier conversion for Hong Kong and Macau | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | Location and radio values rewritten on firmware update | [DEC] |

### Per-model flags

| Flag | Models | Effect | Marks |
|---|---|---|---|
| isNeedGetSerial | MRG_B5000 only | Serial number request after the module-ID read | [DEC] |
| isSendAnalyticsForAWS | MRG_B5000, MRG_B5000_SHARP | Analytics upload to a remote server in supported regions | [DEC] |
| isSendAWSFromUsageArea | same two models, gated by a region preference | Combines the region preference with the flag above | [DEC] |
| isGshock | GMW_B5000, GW_B5600, GMW_B5000_SHARP, GW_B5600_SHARP, GCW_B5000, GR_B100, GST_B200, GST_B300 | Selects the default button function set by name prefix | [DEC] |

### Disabled flags

Every flag below evaluates false for all fifteen models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableExerciseSetting |
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableTimerNameSetting |
| isEnableTideData | isEnableCustomAlertSetting | isEnableRunMeasurementSetting |
| isEnableRunModeFaceSetting | isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting |
| isEnableNotificationManager | isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting |
| isEnableTargetValueSetting | isEnableUserProfileSetting | isEnableMarkingNaviPointSetting |
| isEnableModeCustomizeSetting | isEnableModeCustomize2Setting | isEnableModeCustomize3Setting |
| isEnableBTCustomDispSetting | isUseWT2City | isUseCityNameThreeLetterCode |
| isUseCityNameOnDstSettings | isUseLocationAndRadioInformationOnHighAccuracy | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep |
| isPartTimeLinkAndAlwaysConnect | isUseMultiple | isUseNotificationManagerServer |
| isUseScheduleTimerServer | isEnableHighPerformanceMode | isUseShortConnectionInterval |
| isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot | isUseSTWOnExtendConnecting |
| isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress |
| isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue |
| isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime | isSmpPairing |
| isNeedCreateBond | isPairingInsteadOfLlsAl | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected |
| isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList | isUseCEPData |
| isUseLLEData | isUseLeapSecond | isUseMap |
| isUseSonyFirm | isUseCasioFirm | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId |
| isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery | isNeedReadQxCodeOnConfig |
| isNeedPendingNotification | isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate |
| isHTDSTWatchStateAndDSTSettingWatch | | |

Two disabled flags deserve attention. isSmpPairing is false, so first connect runs without a system bond flow, and the no-pairing flag is true at the same time. [DEC] isHTDSTWatchStateAndDSTSettingWatch is false, so the current-time write never refuses on a DST state mismatch in this family. [DEC]

### Flag values

| Method | Value for this family | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 18 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 (no battery gate on update) | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 5, DRSP category 0x05, 171 bytes. MRG_B5000 and MRG_B5000_SHARP use the variant with watch status data | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | See Differences between models | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00" (no BLE firmware package) | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |
| getServiceSize | -1 (no extended service size) | [DEC] |

## Payload layouts

Offset convention: message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. A Qualcomm-specific variant writes 15 instead of 10. [DEC] Invalid auto-reconnect hour or minute values (0xFF or 0xFE) get replaced with the default 00:30, and the write shifts the base time to avoid collisions with other stored watches. [DEC] The alarm read and write span two feature IDs only when the over-2-alarm flag is set, which holds for family 15. [DEC]

The DST write-back on connect modifies the state blocks rather than echoing them. It sets the watch numbers, replaces the home city with the phone-side city, preserves the world city numbers and fills unused slots with 0xFFFF. [DEC] The automatic-replace state bit 0x04 exists in the artifacts, but the family flag for automatic DST replace is disabled. [DEC]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. [DEC]

DRSP request packet, phone to watch, 5 bytes. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 = start, 2 = restart transaction, 3 = abort, 4 = end, 5 = request same data, 6 = restart sector, 7 = sector end confirmation, 8 = sector fail confirmation, 9 = all data confirmation |
| Category | 1 | 1 | Transfer category, see the table below |
| Length | 2 | 3 | Length little-endian 24-bit |

A 7-byte variant appends a unit little-endian 16-bit at offsets 5 and 6, and a 9-byte variant carries length and unit as 32-bit values. [DEC] CONVOY notifications carry payload blocks, and the receiver concatenates them until the expected length arrives. [DEC] A two-byte CONVOY notification with bytes 03 00 cancels the transfer. [DEC] The transfer timeout sits at 5 seconds and the DRSP write timeout at 20 seconds. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, 171-byte fixed payload | normal completion writes command 4. Timeout writes command 3 or 4 per the requested type | [DEC] |
| 0x02 | DST data write during AirData updates | sector-based write with per-block CRC | [DEC][?] |
| 0x0C and 0x0D | Read and write watch setting | kind 5 returns settings through feature writes, not DRSP, in the reviewed path | [DEC][?] |

The usage-statistics transfer runs phone-driven. The phone writes the start command with length 171, the watch streams CONVOY blocks, and the phone writes the end command when 171 bytes have arrived. [DEC] New connections request end-on-timeout, which commits pending data on the watch, while reconnects request abort-on-timeout, which preserves it. The commit and preserve semantics rest on the command names and need hardware confirmation. [DEC][?]

The receive path applies no XOR transform and no CRC check to category 0x05 in this family. The XOR-0xFF decode in the shared receiver applies only to transfer types that carry the use-data-size flag, and the analytics type does not set it. [DEC] Whether the watch applies a transform on its side is not recovered. [?]

AirData writes to the watch use a different encoding. Each block of up to 256 bytes gets every byte XOR-0xFF inverted, then a CRC-16 appended little-endian, computed over the encoded bytes. [DEC] The CRC runs in a native library, so the polynomial is not visible in the decompiled artifacts. [DEC][?] Blocks then split into MTU-sized CONVOY writes with sector confirmation commands. [DEC]

## Bond behaviour

No bond flow runs for this family. The SMP pairing flag is false and the no-pairing flag is true for all fifteen models, so the APP_INFO write follows the connection-kind read directly on first connect [DEC]. The create-bond flag and the pairing-instead-of-link-loss flag also evaluate false for all fifteen models [DEC].

## Differences between models

1. The handler name combines two watch-soft model numbers, 3459 and 5536, because one handler covers two family indices. [DEC]
2. The AirData watch software number varies by model. The Android app selects these numbers. [DEC]

   | AirData number | Model entries |
   | --- | --- |
   | 3459 | GMW-B5000 |
   | 3461 | GW-B5600, MRG-B5000 |
   | 3539 | GMW-B5000#, GW-B5600#, MRG-B5000#, TRN-50, GCW-B5000, PRJ-BW002 |
   | 5536 | GR-B100 |
   | 5537 | ECB-800 |
   | 5582 | ECB-900, ECB-950, GST-B200, GST-B300 |
3. Family 15 and family 16 differ in world-time depth. Family 15 syncs six city slots with location and radio values, family 16 syncs two slots without them. [DEC]
4. Only MRG-B5000 requests a serial number, and the serial comes from a remote service rather than from the watch over BLE. [DEC][?]
5. MRG-B5000 and MRG-B5000_SHARP select an analytics layout variant with watch status data and can upload the payload to a remote server in supported regions. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### Quirks

1. First connect runs without any bond flow. The SMP pairing flag is false and the no-pairing flag is true, so the APP_INFO write follows the kind read directly. [DEC]
2. The usage-statistics transfer commits on new connections and aborts on reconnect timeouts, so a first pair can clear pending statistics on the watch. [DEC][?]
3. The BLE_SETTINGS write shifts the auto-reconnect base time to avoid collisions with other stored watches, so the written hour and minute can differ from the read values. [DEC]
4. New connections accept only kinds 0, 1, 9 and 10. A watch-initiated kind on an unregistered watch aborts with a kind mismatch. [DEC]

### Open questions

1. Every payload layout lacks hardware verification. No community captures exist for any of the fifteen models. [?]
2. BLE_FEATURES bytes 0 to 6 carry no parsed meaning in the reviewed artifacts. [?]
3. Payload layouts for REMINDER_NAME (0x30), SETTING_FOR_REMINDER (0x31) and LOCATION_AND_RADIO_INFORMATION (0x24) are not recovered. [?]
4. The full length of the TMR payload and the meaning of ALM byte 1 are not recovered. [?]
5. Whether the watch applies an XOR transform or CRC to analytics CONVOY blocks on its side. [?]
6. The CRC-16 polynomial for AirData writes lives in a native library and is not recovered. [?]
7. The content layout of the 171-byte analytics payload is not decoded in the reviewed artifacts. [?]
8. Whether kinds 6, 7, 8, 11 to 14 and 17 can occur on this family's hardware. [?]
9. The WATCH_COND battery raw scale to percent mapping. The update threshold is 18, the full scale is not. [?]
10. Whether VERSION_INFO bytes 3 and 12 change after watch-software updates. The update channel exists, the byte behaviour is unconfirmed. [DEC][?]
