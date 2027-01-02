# QW5594 family protocol map

## Scope

`QW5594Handler` handles 5 device entries at family index 17. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GMC_B100` | `GMC-B100` | 17 | 57 | [DEC] |
| `GG_B100` | `GG-B100` | 17 | 58 | [DEC] |
| `GG_B100X` | `GG-B100X` | 17 | 59 | [DEC] |
| `PRT_B50` | `PRT-B50` | 17 | 60 | [DEC] |
| `GR_B200` | `GR-B200` | 17 | 61 | [DEC] |

Five models share family index 17 and one connection handler, QW5594Handler, reached by dispatch cases 57 to 61. [DEC]

The model lookup strips a CASIO prefix from the advertised name and then matches the contain-names above. [DEC] The exact advertised strings for these five models are unverified. [?]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

All feature access tunnels through the watch features service 26eb000d-b012-49a8-b1f8-394fb2032b0f. A read writes the feature ID byte to ALL_REQ (26eb002c) and receives the response as a notification on ALL_FEAT (26eb002d) with the same first byte. A write sends the feature ID plus payload to ALL_FEAT, capped at 20 bytes total. An error arrives as a notification that starts with 0xFF followed by a status byte. Each tunnelled request waits up to 10 seconds. [DEC]

## Feature and opcode table

This family reads or writes 15 feature IDs through the All Features tunnel and runs three bulk transfer categories. No community captures exist for this family, so every layout in this document is [DEC] or [?]. [DEC]

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | Second half step 13 | [DEC] |
| 0x10 | BLE_FEATURES | R | Kind read, both halves | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | Second half step 1 | [DEC] |
| 0x1D | DST_WATCH_STATE | R/W | Second half steps 7, 8 | [DEC] |
| 0x1E | DST_SETTING | R/W | Second half steps 9, 10 | [DEC] |
| 0x1F | CITY_NAME | R/W | Second half step 10 | [DEC] |
| 0x20 | VERSION_INFO | R | Second half step 6 | [DEC] |
| 0x22 | APP_INFO | R/W | First half | [DEC] |
| 0x23 | WATCH_NAME | R/W | First half | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | W | Second half step 10 | [DEC] |
| 0x28 | WATCH_COND | R | Second half step 6 | [DEC] |
| 0x2F | SETTING_FOR_SENSOR | R/W | Second half step 10 | [DEC] |
| 0x36 | CORRECT_SENSOR | W | Second half step 12 | [DEC] |
| 0x37 | MISSION_LOG | R | Second half step 3 | [DEC] |
| 0x38 | MODE_CUSTOMISE | R | Second half step 11 | [DEC] |

## Connect sequence

The handshake runs in two halves around the connection kind read. The first half reads BLE_FEATURES payload byte 7 and branches on the kind. The second half runs the kind-specific sequence. [DEC]

### New connect handshake

This half runs when the watch is not yet registered. [DEC]

1. Service discovery confirms the watch features service is present. [DEC]
2. When a wait-for-connection gate is armed, the phone reads the Tx Power Level characteristic and retries after 3 seconds. Otherwise this step is skipped. [DEC]
3. The phone writes 01 00 to the CCC descriptor of ALL_FEAT to enable notifications. [DEC]
4. The phone writes 01 00 to the CCC descriptor of the Multiple All Features characteristic. This write is cancelled client-side for this family because the multiple mode flag is disabled. [DEC]
5. Read WATCH_NAME: write 23 to ALL_REQ. The response payload is the name in UTF-8 with zero bytes stripped. [DEC]
6. Read BLE_FEATURES: write 10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
7. New connect accepts kinds 0, 1, 9 and 10. Any other kind fails the session with a kind mismatch. [DEC]
8. Write APP_INFO: send 22, the 10-byte identifier and the OS byte 02 to ALL_FEAT. [DEC]
9. The phone stores the watch name and registration, then starts the second half. [DEC]

### Reconnect handshake

This half runs when the watch is already registered. [DEC]

1. Steps 3 and 4 of the new connect handshake run unchanged. [DEC]
2. Read APP_INFO: write 22 to ALL_REQ. The response must match the stored identifier and OS byte 02. A mismatch deletes the registration and fails the session. [DEC]
3. Read BLE_FEATURES as in step 6 of the new connect handshake. [DEC]
4. The phone runs the AirData watch-setting check for the kind, then writes the stored WATCH_NAME back. When the check changed settings, the phone re-reads BLE_FEATURES first. Kind 128 skips the name write. [DEC]
5. The phone starts the second half. [DEC]

### Second half sequence

Kind 2 ends the session here with a find-me success result and runs no further steps. Kinds 6, 7, 11 and 17 branch to their own short tasks. All other kinds run the steps below. [DEC]

1. Kinds 0, 1, 5, 8, 9 and 10 read BLE_SETTINGS (write 11 to ALL_REQ), modify the payload and write it back to ALL_FEAT. Kind 128 skips to step 6. Kinds 3 and 4 skip to step 2. [DEC]
2. Analytics branch. A new connect runs the analytics transfer with end-on-timeout. Reconnect kinds 0 and 1 run it with abort-on-timeout. Kind 3 runs it with abort-on-timeout at most once per day. All other kinds skip the transfer. [DEC]
3. Kind 4 skips to step 6. All other kinds read MISSION_LOG: write 37 to ALL_REQ. [DEC]
4. Kind 4 skips to step 6. All other kinds run the altitude transfer on DRSP category 0x19 with abort-on-timeout. [DEC]
5. Kind 4 skips to step 6. All other kinds run the exercise transfer on DRSP category 0x11 with abort-on-timeout. [DEC]
6. The phone runs the AirData update: read VERSION_INFO (write 20 to ALL_REQ), read WATCH_COND (write 28 to ALL_REQ), then write DST city data and watch software when versions differ. Kind 128 runs a reconnect-after-update finish process first. [DEC]
7. Read DST_WATCH_STATE: write 1D to ALL_REQ. The response payload is 14 bytes. [DEC]
8. Modify and write back DST_WATCH_STATE: send 1D plus the 14-byte payload to ALL_FEAT. [DEC]
9. Read DST_SETTING twice: write 1E to ALL_REQ two times, one slot per read. [DEC]
10. Write the DST_SETTING slots back, then run the city name, location and radio information, and sensor setting steps. [DEC]
11. Kinds 0, 1 and 5 read the mode customise feature: write 38 to ALL_REQ. All other kinds skip. [DEC]
12. Kind 3 runs the altimeter correction on CORRECT_SENSOR (feature 36). All other kinds skip. [DEC]
13. Write CURRENT_TIME with the 10-byte payload given in Payload layouts. Kinds 3, 4 and 8 write without waiting for the response. All other kinds wait. [DEC]
14. Finish. Kinds 3 and 4 end with a success-and-disconnect result and skip the final wait. Kind 8 also skips the wait. All other kinds wait 1000 ms first. Kind 3 records an auto-connect history entry. [DEC]

The connect write in step 1 forces BLE_SETTINGS bytes 0 to 2 to 0x0A and byte 3 to 0x06, clears byte 4 bits 0x04 and 0x08, replaces invalid auto-reconnect sentinels 0xFF and 0xFE with the defaults hour 0 and minute 30, and moves the auto-reconnect time to avoid collisions with other registered watches. [DEC]

The DST write in step 8 sets watch numbers 0 and 1, writes the home city number at payload offset 4 and the world city number at offset 6, fills offsets 8 to 13 with 0xFFFF, and updates the DST state byte at offset 2 from the home city rule. [DEC]

Step 10 runs the city name read and write, the location and radio information write in high-accuracy form, and the sensor setting read and write, because this family sets those flags. City names are excluded from the watch software update path for this family. [DEC]

Kind flows through the steps follow. Steps 11 and 12 are conditional and skip for kinds outside their branch. All flows come from the decompiled handler. [DEC]

| Kind | Steps run |
|---|---|
| 0, 1 new connect | 1 to 14, analytics with end-on-timeout |
| 0, 1 reconnect | 1 to 14, analytics with abort-on-timeout |
| 3 | 2 to 10, 12 to 14 |
| 4 | 2, 6 to 10, 13, 14 |
| 5 | 1 to 14 |
| 8 | 1 to 10, 13, 14, no finish wait |
| 9, 10 | 1 to 14 |
| 128 | 6 to 10, 13, 14 |

## Connection kinds

The connection kind is BLE_FEATURES payload byte 7, read in the first half of every session. [DEC]

| Kind | Common name | Behaviour in this family | Evidence |
| --- | --- | --- | --- |
| 0 | Pairing [?] | Accepted on new connect only. Full sequence, analytics end-on-timeout, time write with wait | [DEC] |
| 1 | Reconnect [?] | Full sequence, analytics abort-on-timeout, time write with wait | [DEC] |
| 2 | Find me [DEC] | Session ends after the first half with a find-me success result. No second half steps | [DEC] |
| 3 | Automatic time adjustment [?] | Analytics once per day, mission log, altitude, exercise, AirData, DST echo, altimeter correction, time write without wait, disconnect | [DEC] |
| 4 | Get time [?] | Skips mission log, altitude and exercise. AirData, DST echo, time write without wait, disconnect | [DEC] |
| 5 | Return setting [DEC] | Full sequence. The AirData watch-setting write runs only for this kind and only inside a limit window | [DEC] |
| 6 | Stopwatch connection [?] | Branches to a stopwatch task that reads and writes the stopwatch connection parameter. Occurrence on this family unverified | [?] |
| 7 | Location indicator [?] | Branches to a location indicator task. Occurrence unverified | [?] |
| 8 | Mission log reconnect [?] | BLE settings read and write, then the standard second half, time write without wait, no finish wait | [DEC] |
| 9 | Undetermined [?] | Accepted on new connect. Full sequence | [DEC] |
| 10 | Undetermined [?] | Accepted on new connect. Full sequence | [DEC] |
| 11 | Find me, not part-time [?] | Branches to a wait task. Occurrence unverified | [?] |
| 13, 14 | Automatic connect, not part-time [?] | Referenced by the AirData update gating | [?] |
| 17 | Fish log [?] | Branches to a fish data transfer. This family has no fish capability | [?] |
| 128 | Reconnect after BLE update [DEC] | AirData reconnect finish process, then DST echo and time write with wait. This family has no BLE firmware channel | [DEC] |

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
| `isEnableExerciseSetting` | Enabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled for `GMC-B100`. Enabled for the other entries | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The flags evaluate per model index, so a condition that compares the family index matches all five models and a condition that compares one model matches only that model. Two flags differ inside the family. Flag names are the capability identifiers used in the decompiled artifacts. [DEC]

### Enabled capabilities

| Flag | Effect for this family | Mark |
|---|---|---|
| isUseAllFeatures | All feature access tunnels through ALL_REQ and ALL_FEAT | [DEC] |
| isPartTimeLink | Part-time link behaviour | [DEC] |
| isNoPairing | Skips the pairing wait after the settings write | [DEC] |
| isLimitedWatchName | Watch name writes limited to 19 bytes | [DEC] |
| isUseReadConnectionInterval | Keeps the watch connection interval unchanged on the connect write | [DEC] |
| isUseSpecificateSettingForBLEValue | Forces BLE settings bytes 0 to 3 on the connect write | [DEC] |
| isUseGoogleAnalyticsData | Analytics transfer runs in the second half | [DEC] |
| isUseAirDataAllFile | Full AirData file set, BLE settings byte 4 bit 0x08 cleared | [DEC] |
| isUseWatchSoft | Watch software update channel enabled, model number 5594 or 5744 | [DEC] |
| isEnableAlmSetting | Alarm setting supported | [DEC] |
| isUseOver2AlmSetting | Alarm setting spans two features | [DEC] |
| isEnableTmrSetting | Timer setting supported | [DEC] |
| isEnableExerciseSetting | Exercise profile setting supported | [DEC] |
| isEnableModeCustomizeSetting | Mode customise read (feature 0x38) on kinds 0, 1 and 5 | [DEC] |
| isUseReadAndWriteCityName | City name read and write in the DST sequence | [DEC] |
| isUseLocationAndRadioInformation | Location and radio information written in the DST sequence | [DEC] |
| isUseLocationAndRadioInformationOnHighAccuracy | High-accuracy variant of that write | [DEC] |
| isUseReadAndWriteSettingForSensor | Sensor setting read and write in the DST sequence | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic setting rewritten on watch software update | [DEC] |
| enableExtendConnectingServer | Extended connecting server enabled | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | Set, but moot because this family has no BLE firmware channel | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery data included in analytics, default branch | [DEC] |

### Per-model differences

| Flag or value | GMC-B100 | GG-B100 | GG-B100X | PRT-B50 | GR-B200 | Mark |
|---|---|---|---|---|---|---|
| isSmpPairing | disabled | enabled | enabled | enabled | enabled | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | disabled | disabled | enabled | disabled | disabled | [DEC] |
| Watch software model number | 5594 | 5594 | 5744 | 5594 | 5594 | [DEC] |

### Scalar values

| Value | Result | Mark |
|---|---|---|
| Time adjustment count | 4 per day | [DEC] |
| City list history size | 6 | [DEC] |
| Analytics data type | DRSP category 0x05, fixed 28-byte payload | [DEC] |
| DST data model number | 5501 | [DEC] |
| Battery level thresholds | 255, no battery check on update | [DEC] |
| Watch name write length | 19 bytes | [DEC] |

### Disabled capabilities

All flags below evaluate to disabled for all five models. [DEC]

| Flags | Area |
|---|---|
| isEnableNotificationManager, isEnableNotificationManagerLanguageSetting, isEnableNotificationManagerTextSizeSetting, isEnableNotificationMethodSetting, isUseNotificationManagerServer, isEnableCustomAlertSetting, isTriggerEmailCheckFromWatch | Notification and alert features |
| isEnableHeartRateMonitorSetting, isEnableRunModeFaceSetting, isEnableRunMeasurementSetting, isEnableTargetValueSetting, isEnableUserProfileSetting, isUseReadAndWriteSettingForUserProfile, isEnableMarkingNaviPointSetting | Health and sport sensors |
| isEnableStwTargetTimeSetting, isEnableProgramTmrSetting, isEnableTimerNameSetting | Stopwatch and program timer settings |
| isEnableTideData, isUseReadAndWriteTideData, isEnableReminderSetting | Tide and reminder features |
| isEnableModeCustomize2Setting, isEnableModeCustomize3Setting, isEnableBTCustomDispSetting, isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | Further mode customise variants |
| isUseWT5City, isUseWT2City, isUseCityNameThreeLetterCode, isUseCityNameOnDstSettings, isUseReadAndWriteCityNameOnUpdateROM | World time and city name variants |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState, isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau, isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | Location and radio variants |
| isUseBleFirmAirData, isUseNordicBleFirmAirData, isUseSwimFirmAirData, isUseSotbWatchSoft, isUseStmWatchSoft, isUseCasioFirm, isUseSonyFirm, isUseMap, isUseLeapSecond, isUseLLEData, isUseCEPData | Firmware and map channels |
| isStartQW3475LogReceiveOnConnected, isStartQW3475WriteCEPDataOnConnected, isStartQW3515LogReceiveOnConnected, isStartQW3515WriteLLEDataOnConnected, isStartQW5618LogReceiveOnConnected, isStartQW5641LogReceiveOnConnected, isStartQW3599LogReceiveOnConnected, isStartDiveDataReceiveOnConnected, isClearCurrentWatchNotificationList, isNeedPendingNotification | Log receivers on connect |
| isCheckBatteryLevelOnUpdateROM, isNeedCheckBatteryLevelBeforeUpdate, isNeedCheckWatchSoftNotEraseBeforeUpdate, isNoCheckTemperatureOnAirDataSequence, isNoCheckAirDataVersionDstId, isAlwaysNotifyAirDataStartReason, isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft, isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo, isNothingToRewriteOnUpdateROM, isUsePrimaryBattery, isNeedReadQxCodeOnConfig, isNeedGetSerial | Update checks |
| isPartTimeLinkAndAlwaysConnect, isUseMultiple, isEnableHighPerformanceMode, isUseShortConnectionInterval, isUseShortReadTxPower, isCountUpConnectingPeriodValue, isUseDisableMtuReqBitForBLEValue, isLegacyDefaultAutoReconnectTime, isMoveHandOnChangeDay, isUseSTWOnExtendConnecting, isRequestConnectionPriorityOnConnect, isSpecialSupportForRandomAddress, isWriteCurrentTimeOnChangedCasioANotWReqNot, isNeedCurrentTimeDiff, isWorkSpeedServer, isEnableAppControl, isNeedCreateBond, isPairingInsteadOfLlsAl, skipDEXSequence | Connection behaviour |
| isSendAnalyticsForAWS, isSendAWSFromUsageArea | Analytics upload |
| isUseDstWatchStateAutoDstRep | DST auto repair |

## Payload layouts

Payload offsets in this document count from the first byte after the feature ID. The message byte is the payload offset plus one. Multi-byte integers are little-endian unless stated otherwise.

### Current time payload

CURRENT_TIME is written on the current time characteristic 00002a2b-0000-1000-8000-00805f9b34fb under the Casio current time service 26eb0002-b012-49a8-b1f8-394fb2032b0f, tunnelled as feature 0x09. The payload is 10 bytes. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 2 | Year, little-endian |
| 2 | 1 | Month, 1 to 12 |
| 3 | 1 | Day of month |
| 4 | 1 | Hour |
| 5 | 1 | Minute |
| 6 | 1 | Second |
| 7 | 1 | Day of week, Monday 1 to Sunday 7 |
| 8 | 1 | Fraction, milliseconds times 256 divided by 1000 |
| 9 | 1 | Reason, 1 for every write in this family |

All rows [DEC]. The time value is computed in the time zone of the home city, with the DST offset added when the home city rule says summer time. [DEC]

### BLE settings payload

BLE_SETTINGS is read and written in second half step 1. The offsets below apply to All Features models, which includes this family. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Alert bits: 0-1 other, 2-3 mail, 6-7 call. Forced to 0x0A on the connect write |
| 1 | 1 | Alert bits: 6-7 calendar. Forced to 0x0A on the connect write |
| 2 | 1 | Alert bits: 4-5 SNS. Forced to 0x0A on the connect write |
| 3 | 1 | Bits 0-3 vibration pattern, bits 4-7 alarm alert. Forced to 0x06 on the connect write |
| 4 | 1 | Bits 0x04 and 0x08 cleared on the connect write. Bit 0x40 set disables the alert animation |
| 5 | 2 | Connection interval, little-endian, in units of 1.25 ms |
| 7 | 2 | Connection mode, little-endian: 1 high performance, 4 normal |
| 9 | 1 | Termination behaviour. Related write paths set 0 for disconnect and 3 for reconnect |
| 10 | 1 | Bit 0x40 availability confirmation enable, bit 0x80 availability confirmation data |
| 11 | 1 | Auto-reconnect hour in bits 0-6. Bit 0x80 set disables auto-reconnect |
| 12 | 1 | Auto-reconnect minute, 0 to 59 |
| 13 | 1 | Connecting period |

All rows [DEC]. The auto-reconnect schedule runs 4 times per day for this family, spaced 6 hours apart from the base time, so the default 00:30 gives 00:30, 06:30, 12:30 and 18:30. [DEC]

### DST watch state payload

DST_WATCH_STATE carries 14 bytes. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Watch number, set to 0 on the connect write |
| 1 | 1 | Watch number, set to 1 on the connect write |
| 2 | 1 | DST state: bit 0x01 DST on, bit 0x02 auto, bit 0x04 auto repair |
| 4 | 2 | Home city number, little-endian |
| 6 | 2 | World city number, little-endian |
| 8 | 6 | Three further city slots, each set to 0xFFFF on the connect write |

All rows [DEC]. The auto repair bit is never set for this family because its flag is disabled. [DEC]

### Identity payloads

APP_INFO carries 11 bytes: offsets 0 to 9 hold the stored identifier and offset 10 holds the OS byte 0x02. A read response must match the stored identifier. [DEC]

WATCH_NAME carries UTF-8 bytes. Reads strip all zero bytes. Writes are truncated to 19 bytes for All Features models. [DEC]

BLE_FEATURES payload byte 7 holds the connection kind. Payload bytes 0 to 6 are not decoded for this family. [DEC] [?]

### Opaque features

These features are read or written by this family, but their payload layouts are not recovered from the decompiled artifacts. [?]

| ID | Name | Access in this family | Evidence |
| --- | --- | --- | --- |
| 0x1E | DST_SETTING | Read twice, one slot per read, then written back per slot | [?] |
| 0x1F | CITY_NAME | Read with a unit byte argument, written during step 10 | [?] |
| 0x20 | VERSION_INFO | Read during the AirData update | [?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | Written during step 10 in high-accuracy form | [?] |
| 0x28 | WATCH_COND | Read during the AirData update | [?] |
| 0x2F | SETTING_FOR_SENSOR | Read and written during step 10 | [?] |
| 0x36 | CORRECT_SENSOR | Altimeter correction value on kind 3. The value builder is missing from the decompiled output | [?] |
| 0x37 | MISSION_LOG | Read on every kind except 4 | [?] |
| 0x38 | MODE_CUSTOMISE | Read on kinds 0, 1 and 5 | [?] |

Family 32 hardware captures assign battery level to WATCH_COND byte 0 and temperature to byte 1, and 6-byte slots to DST_SETTING [?] family 32. Those assignments do not verify this family, and the layouts remain unrecovered [?].

## Bulk transfers

Three bulk transfers run in the second half, each over the DRSP characteristic 26eb0023-b012-49a8-b1f8-394fb2032b0f and the CONVOY characteristic 26eb0024-b012-49a8-b1f8-394fb2032b0f. Both CCC descriptors are enabled around a transfer. [DEC]

### DRSP packet formats

Phone to watch write, 5 bytes. All rows [DEC].

| Byte | Meaning |
| --- | --- |
| 0 | Command: 0 start, 3 abort, 4 end and commit |
| 1 | Category |
| 2 to 4 | Length, little-endian 24 bit |

Watch to phone notification. All rows [DEC].

| Byte | Meaning |
| --- | --- |
| 0 | Command: 0 start, 3 abort, 4 end |
| 1 | Category |
| 2 to 4 | Total length, little-endian 24 bit |
| 5 to 6 | Unit, little-endian 16 bit |

The decompiled write path shows a zero fill after the packet is constructed, which would erase the packet. The intended layout is the constructed array above. Treat the fill as a decompilation artifact. [?]

### Exercise transfer

The exercise transfer runs on DRSP category 0x11 in second half step 5. [DEC]

1. The phone writes 00 11 00 00 00 to DRSP to start the transaction. [DEC]
2. The watch notifies DRSP with command 0, category 0x11 and the total length in bytes 2 to 4. [DEC]
3. The watch sends the payload as CONVOY notifications. The phone concatenates them raw. [DEC]
4. When the received count equals the announced length, the phone writes 04 11 00 00 00 to commit and end the transaction. [DEC]
5. A timeout writes 03 11 00 00 00 to abort instead. [DEC]
6. A two-byte CONVOY notification 03 00 cancels the transfer, and the phone answers with a DRSP abort. [DEC]
7. Each DRSP write waits up to 20 seconds for completion. [DEC]

The exercise record layout is not recovered for this family [?]. Family 32 captures show a 400-byte step record on the same category, which does not verify this family [?] family 32.

### Altitude and analytics transfers

The altitude transfer runs on category 0x19 with the same packet shapes and abort-on-timeout. Its payload layout is not recovered. [DEC] [?]

The analytics transfer runs on category 0x05 with a fixed 28-byte payload for this family. The phone starts with length 28, the watch returns 28 bytes over CONVOY, and the phone ends with command 4 or aborts with command 3 according to the branch in second half step 2. [DEC]

These three types concatenate CONVOY payloads raw. The XOR 0xFF inversion with a two-byte length prefix applies only to transfer types that carry the use-data-size flag, and no type in this family carries it. No CRC check appears in the decompiled receive path for these types. [DEC]

## Bond behaviour

The phone checks the pairing flag for kinds 0, 1, 9 and 10. When the flag is set and the watch is not bonded, the phone starts system bonding and waits for the bond result. [DEC]

The capability matrix lists the SMP pairing flag for each model and the no-pairing and create-bond flags for the family.

## Differences between models

Watch software uses model number 5594 for four models and 5744 for GG-B100X. DST city data uses model number 5501 for all five. [DEC]

GMC-B100 does not set the SMP pairing flag while all four siblings do, so new connect on GMC-B100 skips system bonding. [DEC] Whether GMC-B100 watches bond at all is unverified. [?]

GG-B100X uses watch software model number 5744 instead of 5594 and sets the home-time DST watch state flag, which changes the current time write path for that model. [DEC]

The capability matrix lists the two flags that differ inside the family and their per-model values.

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

No hardware capture was reviewed for any model in this family, so every layout remains unverified on real hardware [?].

### Quirks

- The connect write forces BLE settings bytes 0 to 2 to 0x0A and byte 3 to 0x06, while alert accessors also address bytes 0 to 3. How alert settings survive this write is undetermined. [DEC] [?]
- City names are read and written in the connect DST sequence but are explicitly excluded from the watch software update path for this family. [DEC]
- The Multiple All Features CCC write is cancelled client-side because the multiple mode flag is disabled. [DEC]
- The decompiled DRSP write path contains a zero fill after packet construction. It is treated as a decompilation artifact. [?]

### Open questions

- The altimeter correction value builder is missing from the decompiled output, so the CORRECT_SENSOR payload bytes are unknown [?].
- Payload layouts for DST_SETTING slots, CITY_NAME, LOCATION_AND_RADIO_INFORMATION, SETTING_FOR_SENSOR, MISSION_LOG, MODE_CUSTOMISE, VERSION_INFO and WATCH_COND are not recovered for this family [?].
- The exercise record layout on category 0x11 is not recovered for this family [?].
- Kinds 9, 10, 11, 13, 14 and 17 have no determined meaning for this family. [?]
- Whether kind 2 raises a phone alert through the Casio immediate alert service on this family is unverified. [?]
