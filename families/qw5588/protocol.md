# QW5588 family protocol map

## Scope

`QW5588Handler` handles 2 device entries at family index 18. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GWR_B1000` | `GWR-B1000` | 18 | 62 | [DEC] |
| `OCW_T200` | `OCW-T200` | 18 | 63 | [DEC] |

Shared transport, feature catalogue and connection-kind reference live in ../docs/. This file covers only what the family handler adds on top of those shared layers.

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

Payload offsets exclude the opcode byte. Operation uses R for read, W for write and N for notify. Layouts come from the shared feature catalogue except where this family differs. [DEC]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | 14 bytes: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, slave latency u16le at 7, termination at 9 (0 = terminate, 3 = terminate and advertise again), availability confirmation at 10, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Mandatory header 2 bytes: flags at 0 (0x01 = 24-hour display, 0x02 = button tone, 0x04 = auto light, 0x10 = power saving, 0x20 = beep, 0x40 = vibration), light duration at 1 (3 or 6 seconds). World-time models append a second city block at bytes 7 to 10 | [DEC] |
| 0x15 | ALM_1 | R/W | One 4-byte alarm record: flags, reserved, hour, minute. Flags: 0x40 = daily, 0x20 = one-time, 0x10 = snooze. Bit 7 marks the hourly chime on alarm 1 only | [DEC] |
| 0x18 | TMR | R/W | Countdown timer, 15 payload bytes. Hours, minutes and seconds as binary bytes at offsets 0 to 2. State byte at offset 6, value 0xFC resets timer 1 | [DEC] |

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 10, byte 3 with 6, and clears bits 0x04 and 0x08 in byte 4. [DEC] Invalid auto-reconnect hour or minute values get replaced with the default 00:30. [DEC]

The alarm setting flag compares the model constant GWR_B1000 directly rather than the family index. GWR-B1000 enables alarm settings, OCW-T200 does not. [DEC] The timer setting flag uses the same model-constant comparison. GWR-B1000 enables the countdown timer setting, OCW-T200 does not. [DEC] Whether the watch hardware still exposes these features on OCW-T200 regardless of the flag is unconfirmed. [?]

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Enabled in this family. Read takes a unit byte after the feature ID: 0 = home time, 1 = world time 1, 2 = world time 2. Byte layout not recovered | [DEC][?] |

The location-and-radio flag is enabled for this family through the family-index comparison. The handler reads this feature before writing DST_WATCH_STATE, which matches the flag that orders the location read before the DST state write. [DEC] The payload layout is not recovered from the decompiled artifacts. [?]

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

The capability flags gate out the notification manager, call and SMS alerts, heart rate, GPS map data, reminders, the user-profile feature 0x45, the exercise-profile feature 0x2D, city-name access, tide data, swim data and mode customisation. [DEC] The stopwatch target time and program timer flags are also disabled. [DEC]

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
8. Read BLE_SETTINGS (write 11 to ALL_REQ), modify the 14-byte payload, write the message back. The feature table lists the changed bytes. [DEC]
9. Read MODULE_ID: write 26 to ALL_REQ. The payload holds the module identifier as a hex string. [DEC]
10. Read WATCH_COND: write 28 to ALL_REQ. Battery and temperature arrive in this payload. [DEC]
11. The handler checks the watch condition value. Battery level at least 18 on the raw scale, or temperature at least 0 degrees, marks the condition as enabled. A disabled condition skips the usage-statistics transfer and the AirData sequence. [DEC]
12. Receive the usage-statistics transfer on DRSP category 0x05. A reset-pending flag finishes with commit. Kinds 0 and 1 finish with abort and the force flag set. Kind 3 finishes with abort and the force flag clear. Other kinds skip the transfer. [DEC]
13. Run the AirData sequence against bundled DST and firmware data. [DEC]
14. Read DST_WATCH_STATE (write 1d to ALL_REQ), read DST_SETTING (write 1e) twice, write all three values back unchanged. [DEC]
15. Write CURRENT_TIME: message 09 followed by the 10-byte time payload with reason byte 01. Kinds 3 and 4 use the no-wait-response variant. [DEC]
16. Kinds 3 and 4 disconnect at once with a success-and-disconnect result. Other kinds wait 1000 ms and then finish the session. [DEC]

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

| Kind | Name | Trigger | Family 18 handling | Evidence |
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

This family is a part-time link family and does not set the always-connect flag. Kinds 9 through 14 belong to always-connect models and should not occur on family 18 hardware. [DEC][?]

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

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared dispatch. No family 18 model exposes those features, so these kinds should not occur. [DEC][?]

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
| `isEnableAlmSetting` | Enabled for `GWR-B1000`. Disabled for the other entries | [DEC] |
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Enabled for `GWR-B1000`. Disabled for the other entries | [DEC] |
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

The per-model capability flags in the decompiled artifacts evaluate against the family index or against single model constants. Flags that compare the family index apply to both models. Flags that compare one model constant apply to that model only. [DEC]

### Enabled flags, both models

| Flag | Effect | Marks |
|---|---|---|
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isUseLocationAndRadioInformation | Location and radio feature 0x24 | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | Location read precedes DST state write | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | Location data rewritten on firmware update | [DEC] |

### Enabled flags, one model only

| Flag | GWR_B1000 | OCW_T200 | Effect | Marks |
|---|---|---|---|---|
| isEnableAlmSetting | true | false | Alarm settings access | [DEC] |
| isEnableTmrSetting | true | false | Countdown timer settings access | [DEC] |
| isNeedGetSerial | false | true | Serial number request after module ID | [DEC] |
| isSendAnalyticsForAWS | false | true | Usage statistics sent to the AWS endpoint | [DEC] |

The alarm and timer flags compare the model constant GWR_B1000 with an equality check, not a family-index check. OCW-T200 shares the family index but fails the equality check. [DEC]

### Disabled flags

Every flag below evaluates false for both family 18 models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isUseOver2AlmSetting |
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableTimerNameSetting |
| isEnableExerciseSetting | isEnableTideData | isEnableReminderSetting |
| isEnableRunModeFaceSetting | isEnableCustomAlertSetting | isEnableRunMeasurementSetting |
| isEnableHeartRateMonitorSetting | isEnableNotificationMethodSetting | isEnableNotificationManager |
| isEnableNotificationManagerLanguageSetting | isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting |
| isEnableUserProfileSetting | isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting |
| isEnableModeCustomize2Setting | isEnableModeCustomize3Setting | isEnableBTCustomDispSetting |
| isUseWT5City | isUseWT2City | isUseCityNameThreeLetterCode |
| isUseCityNameOnDstSettings | isUseReadAndWriteCityName | isUseLocationAndRadioInformationOnHighAccuracy |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isPartTimeLinkAndAlwaysConnect | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime |
| isUseBleFirmAirData | isUseNordicBleFirmAirData | isUseSwimFirmAirData |
| isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM |
| isUsePrimaryBattery | isNeedReadQxCodeOnConfig | isNeedCreateBond |
| isPairingInsteadOfLlsAl | isSmpPairing | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate |
| skipDEXSequence | isNeedPendingNotification | isHTDSTWatchStateAndDSTSettingWatch |
| isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isUseCEPData | isUseLLEData | isUseLeapSecond |
| isUseMap | isUseSonyFirm | isUseCasioFirm |
| isEnabledBatteryDataOnGoogleAnalytics | isUseDstWatchStateAutoDstRep | |

### Flag values

| Method | GWR_B1000 | OCW_T200 | Marks |
|---|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | 4 automatic time sessions per day | [DEC] |
| getBatteryM1Level | 18 on the raw battery scale | 18 on the raw battery scale | [DEC] |
| getCityListHistorySize | 6 cities | 6 cities | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 3, DRSP category 0x05, 272 bytes | same | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "5588" | "5588" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00" (no BLE firmware channel) | "00-00" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | same | [DEC] |

## Payload layouts

Offset convention: message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

Byte-level payload layouts for each feature appear inline in the feature and opcode table.

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. The message formats, command values and category assignments match the shared transport document. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 3 layout, 272 bytes | reset-pending connections commit, kinds 0 and 1 abort with force, kind 3 aborts without force | [DEC] |

The handler second half contains no exercise-record transfer on DRSP category 0x11 and no split-record transfer on category 0x00. Those transfers appear in the family 32 handler but not in this one. [DEC] Whether the watch hardware still stores step or exercise data that a client could request is unconfirmed. [?]

The usage-statistics transfer runs only when the watch-condition check passes. The check reads battery level and temperature from the WATCH_COND payload and requires battery at least 18 or temperature at least 0. [DEC]

## Bond behaviour

The SMP pairing flag is disabled for both models. The new-connection path skips the system bond flow entirely. [DEC] The no-legacy-pairing flag is enabled, so the older pairing flow also stays out of the sequence. [DEC] The resulting pairing behaviour on hardware is unconfirmed. [?]

## Differences between models

| Aspect | GWR-B1000 | OCW-T200 | Marks |
|---|---|---|---|
| Handler switch case | 62 | 63 | [DEC] |
| Alarm settings flag | enabled | disabled | [DEC] |
| Countdown timer flag | enabled | disabled | [DEC] |
| Serial number request | no | yes | [DEC] |
| AWS usage-statistics upload | no | yes | [DEC] |
| Watch software server number | 5588 | 5588 | [DEC] |
| Battery threshold, raw scale | 18 | 18 | [DEC] |

Both models share the family index, so every family-index comparison evaluates identically for both. The differences above come from flags that compare the model constant directly. [DEC]

The OCW-T200 model sets the serial-number request flag. After the module-ID read the handler requests the watch serial number. The GWR-B1000 model does not set this flag and skips the request. [DEC] The serial number payload layout is not recovered. [?]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### [DEC] from decompiled artifacts

- Family index, model list, handler name and switch cases
- GATT service and characteristic UUIDs
- All-features tunnelling rules, error format, timeouts
- Connect handshake sequence, both new-connect and reconnect paths
- Connection-kind dispatch and branch behaviour
- Capability flags and their per-model values
- Usage-statistics transfer category, version and size
- Watch-condition battery and temperature check with threshold 18
- AirData server model numbers for DST data and watch software
- Absence of the exercise and split record transfers in the handler second half

### [?] open questions

1. Advertised name and scan behaviour on real hardware.
2. MODULE_ID payload value per model.
3. WATCH_COND battery raw scale to percent mapping. The threshold 18 is known, the full scale is not.
4. LOCATION_AND_RADIO_INFORMATION payload layout. The feature is enabled but the byte layout is not recovered.
5. Whether OCW-T200 hardware exposes alarm and timer features despite the disabled capability flags.
6. Usage-statistics version 3 payload layout. The 272-byte size is known, the field meanings are not recovered.
7. Whether connection kinds 6, 7, 8, 11 and 17 can occur on family 18 hardware.
8. BASIC payload bytes beyond the mandatory 2-byte header. The second city block applies to world-time models, and whether these models use it is unconfirmed.
9. Pairing behaviour on hardware. Both pairing flags are disabled, which leaves the bond flow undefined.
10. Whether the watch stores step or exercise data reachable through DRSP category 0x11 even though the handler never requests it.
