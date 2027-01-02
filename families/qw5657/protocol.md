# QW5657 family protocol map

## Scope

`QW5657Handler` handles 12 device entries at family index 27. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GST_B400` | `GST-B400` | 27 | 98 | [DEC] |
| `GST_B500` | `GST-B500` | 27 | 99 | [DEC] |
| `ECB_S100` | `ECB-S100` | 27 | 100 | [DEC] |
| `MSG_B100` | `MSG-B100` | 27 | 101 | [DEC] |
| `GA_B2100` | `GA-B2100` | 27 | 102 | [DEC] |
| `ECB_2000` | `ECB-2000` | 27 | 103 | [DEC] |
| `ECB_2300` | `ECB-2300` | 27 | 104 | [DEC] |
| `GM_B2100` | `GM-B2100` | 27 | 105 | [DEC] |
| `ECB_2200` | `ECB-2200` | 27 | 106 | [DEC] |
| `GST_B600` | `GST-B600` | 27 | 107 | [DEC] |
| `GBM_2100` | `GBM-2100` | 27 | 108 | [DEC] |
| `PRJ_B001` | `PRJ-B001` | 27 | 109 | [DEC] |

The watch-soft model number is 5657, the DST data model number is 5501, and the BLE firmware folder is 14531-03 with file id 03. [DEC]

All feature reads and writes travel through All Features tunnelling on this family, because the all-features flag is enabled. [DEC] [?]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The primary GATT service is the Casio watch features service, UUID 26eb000d-b012-49a8-b1f8-394fb2032b0f. [DEC] [?]

| Name | UUID | Role | Evidence |
| --- | --- | --- | --- |
| Casio watch features service | 26eb000d-b012-49a8-b1f8-394fb2032b0f | Primary GATT service for all feature access | [DEC] [?] |
| Read-request characteristic | 26eb002c-b012-49a8-b1f8-394fb2032b0f | Read requests, one class id plus optional parameter byte, write-no-response | [DEC] [?] |
| All-features characteristic | 26eb002d-b012-49a8-b1f8-394fb2032b0f | Feature writes with write-with-response, at most 20 bytes total, and all feature notifications | [DEC] [?] |
| Data-request characteristic | 26eb0023-b012-49a8-b1f8-394fb2032b0f | Usage-data transfer control (DRSP) | [DEC] [?] |
| Convoy characteristic | 26eb0024-b012-49a8-b1f8-394fb2032b0f | Usage-data transfer payload notifications (CONVOY) | [DEC] [?] |
| Tx Power Level characteristic | 00002a07 | Wait-for-connection read, retried every 3000 ms | [DEC] |

A read writes the one-byte class id, plus an optional parameter byte, to the read-request characteristic 26eb002c with write-no-response. The answer arrives as a notification on the all-features characteristic 26eb002d with the class id as first byte. A write sends the class id followed by the payload, at most 20 bytes total, to 26eb002d with write-with-response. An error arrives as a notification whose class byte is 0xFF. Each tunnelled call times out after 10 seconds. [DEC] [?]

## Feature and opcode table

Direction markers: R read, W write.

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | See payload layouts | [DEC] |
| 0x10 | BLE_FEATURES | R | See payload layouts | [DEC] |
| 0x11 | SETTING_FOR_BLE | R/W | See the layout table below [DEC] | [DEC] |
| 0x13 | BASIC | R/W | See payload layouts | [DEC] |
| 0x15 | SETTING_FOR_ALM_1 | R/W | See payload layouts | [DEC] |
| 0x16 | SETTING_FOR_ALM_2 | R/W | See payload layouts | [DEC] |
| 0x18 | SETTING_FOR_TMR | R/W | Countdown timer setting, read and written at settings time [DEC] [?] | [DEC] |
| 0x1D | DST_WATCH_STATE | R/W | See payload layouts | [DEC] |
| 0x1E | DST_SETTING | R/W | See payload layouts | [DEC] |
| 0x1F | CITY_NAME | R/W | See payload layouts | [DEC] |
| 0x20 | VERSION_INFORMATION | R | See payload layouts | [DEC] |
| 0x22 | APP_INFO | R/W | See payload layouts | [DEC] |
| 0x23 | WATCH_NAME | R/W | See payload layouts | [DEC] |
| 0x26 | MODULE_ID | R | See payload layouts | [DEC] |
| 0x28 | WATCH_CONDITION | R | See the layout table below [DEC] | [DEC] |

## Connect sequence

### First half, new connect

The watch is not yet registered on the phone.

1. The primary service check passes, then configuration starts. If the phone Bluetooth stack was recently restarted, the handler sleeps 2000 ms before the first write. [DEC]
2. Wait-for-connection loop. When the phone side waits for the watch, the handler reads the standard Tx Power Level characteristic 00002a07 and retries every 3000 ms. Otherwise it writes the all-features CCC descriptor 01 00 to enable notifications. [DEC]
3. Write all-features CCC enable completes. The multiple-packed CCC write is skipped for this family because multiple-packed mode is disabled, and the sequence continues at once. [DEC]
4. Read WATCH_NAME, class 0x23. [DEC]
5. Read BLE_FEATURES, class 0x10. The connection kind is payload byte 7. [DEC]
6. Kind gate. Only kinds 0, 1, 9 and 10 are accepted on a new connect. Any other kind fails with a kind-mismatch cause. [DEC]
7. SMP pairing is disabled for this family, so no bond is created. The handler sets the reset-analytics flag and writes APP_INFO, class 0x22. [DEC]
8. The APP_INFO write completes. The handler stores the read watch name, saves the watch info, and starts the second half. [DEC]

### First half, reconnect

The watch is already registered on the phone.

1. The same wait loop and CCC writes run as on a new connect. [DEC]
2. Read APP_INFO, class 0x22. If the stored app id does not match the watch value, the handler deletes the watch info and fails with an app-info-mismatch cause. [DEC]
3. Read BLE_FEATURES, class 0x10, and store the connection kind. [DEC]
4. The handler runs the return-setting check over AirData. If the watch returned settings, it re-reads BLE_FEATURES. Otherwise it writes WATCH_NAME, class 0x23, with the stored name. [DEC]
5. The handler starts the second half. [DEC]

### Second half, kinds 0, 1, 5, 9 and 10

1. Read SETTING_FOR_BLE, class 0x11. [DEC]
2. Modify the value as described in the payload layouts section, then write it back to class 0x11. [DEC]
3. Read MODULE_ID, class 0x26. The handler stores the payload as a hex string when it differs from the stored value. [DEC]
4. The handler requests the serial number, which is a no-op for this family, then reads WATCH_CONDITION, class 0x28. [DEC]
5. Watch condition gate. The sequence continues only when the battery level is at least 18 or the temperature is at least 0 degrees. [DEC]
6. Usage-data transfer over DRSP and CONVOY, category 0x05. The branch depends on the kind and the reset-analytics flag, as described in the bulk transfer section. [DEC]
7. Write AirData, which checks firmware and DST data versions. This step runs only when the watch condition gate passed. [DEC]
8. Read DST_WATCH_STATE, class 0x1D. [DEC]
9. Write back the modified DST_WATCH_STATE, read DST_SETTING class 0x1E twice, write both slots back, then read and write CITY_NAME class 0x1F. [DEC]
10. Write CURRENT_TIME, class 0x09, with reason byte 1. Kinds 3 and 4 use a variant that does not wait for the write response. [DEC]
11. Kinds 3 and 4 end with a success-and-disconnect cause. Kind 3 also records an auto-connect history entry. The handler then finishes. [DEC]

## Connection kinds

The kind byte is payload byte 7 of BLE_FEATURES, class 0x10, read early in every connection. It selects the session flow. [DEC]

| Kind | Name | What this family does |
| --- | --- | --- |
| 0 | Pairing | Full sequence. New connect sets the reset-analytics flag, usage-data transfer uses the end timeout with force [DEC] |
| 1 | Reconnect | Full sequence. Usage-data transfer uses abort with force [DEC] |
| 2 | Find me | Finish at once with a find-me success cause [DEC] |
| 3 | Automatic time | Usage-data transfer uses abort without force, time write uses the no-wait variant, ends with success-and-disconnect, records auto-connect history [DEC] |
| 4 | Get time | Time write uses the no-wait variant, ends with success-and-disconnect [DEC] |
| 5 | Return setting | Full sequence starting at the setting read [DEC] |
| 6 | Reconnect stopwatch | Diverts to the stopwatch sub-task [DEC] |
| 7 | Reconnect location indicator | Diverts to the location indicator sub-task [DEC] |
| 8 | Reconnect mission log | Diverts to the mission log sub-task [DEC] |
| 9 | Pairing not part-time | Accepted on new connect, full sequence [DEC] |
| 10 | Reconnect not part-time | Accepted on new connect, full sequence [DEC] |
| 11 | Find me not part-time | Diverts to the find-me not part-time sub-task [DEC] |
| 17 | Reconnect fish log | Diverts to the fish log sub-task [DEC] |
| 128 | Reconnect after BLE update | Skips to the AirData write, then DST and time steps [DEC] |

Kind 128 skips the setting, module, condition and usage-data steps. It writes AirData first, then runs the DST and time steps. Kind 2 finishes at once with a find-me success cause. Kinds 6, 7, 8, 11 and 17 divert to their own sub-tasks for stopwatch, location indicator, mission log, find-me not part-time, and fish log. [DEC]

Kinds 12, 13, 14 and -3 exist in the decompiled constants but have no branch in this family handler. [DEC] [?]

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
| `isEnableReminderSetting` | Disabled for `ECB-S100`, `ECB-2000`, `ECB-2300`, `PRJ-B001`. Enabled for the other entries | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

Each flag below is evaluated for family index 27 from the decompiled capability flags. The family matches every flag that keys on the family index, because the comparison uses the index, not the individual model. [DEC]

Enabled flags. [DEC]

| Flag | Value |
|---|---|
| isEnableAlmSetting | true |
| isUseOver2AlmSetting | true |
| isEnableTmrSetting | true |
| isUseReadAndWriteCityName | true |
| isUseReadAndWriteSettingForBasicOnUpdateROM | true |
| isUseReadAndWriteCityNameOnUpdateROM | true |
| isPartTimeLink | true |
| isUseReadConnectionInterval | true |
| enableExtendConnectingServer | true |
| isNoPairing | true |
| isLimitedWatchName | true |
| isUseGoogleAnalyticsData | true |
| isUseSpecificateSettingForBLEValue | true |
| isUseAllFeatures | true |
| isUseAirDataAllFile | true |
| isUseBleFirmAirData | true |
| isCheckBatteryLevelOnUpdateROM | true |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | true |

Disabled flags. [DEC]

| Flag | Value |
|---|---|
| isSmpPairing | false |
| isNeedGetSerial | false |
| isSendAnalyticsForAWS | false |
| isUseMultiple | false |
| isPartTimeLinkAndAlwaysConnect | false |
| isEnableExerciseSetting | false |
| isEnableStwTargetTimeSetting | false |
| isEnableProgramTmrSetting | false |
| isEnableTimerNameSetting | false |
| isEnableTideData | false |
| isUseWT5City | false |
| isUseWT2City | false |
| isUseCityNameThreeLetterCode | false |
| isUseCityNameOnDstSettings | false |
| isUseLocationAndRadioInformation | false |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | false |
| isUseLocationAndRadioInformationOnHighAccuracy | false |
| isUseReadAndWriteSettingForSensor | false |
| isUseReadAndWriteSettingForUserProfile | false |
| isUseReadAndWriteTideData | false |
| isUseDstWatchStateAutoDstRep | false |
| isUseCEPData | false |
| isUseLLEData | false |
| isUseLeapSecond | false |
| isUseMap | false |
| isUseSonyFirm | false |
| isUseCasioFirm | false |
| isUseNordicBleFirmAirData | false |
| isUseSwimFirmAirData | false |
| isUsePrimaryBattery | false |
| isUseNotificationManagerServer | false |
| isUseScheduleTimerServer | false |
| isEnableNotificationManager | false |
| isEnableNotificationMethodSetting | false |
| isEnableHeartRateMonitorSetting | false |
| isEnableUserProfileSetting | false |
| isEnableTargetValueSetting | false |
| isEnableRunModeFaceSetting | false |
| isEnableCustomAlertSetting | false |
| isEnableRunMeasurementSetting | false |
| isEnableMarkingNaviPointSetting | false |
| isEnableModeCustomizeSetting | false |
| isEnableModeCustomize2Setting | false |
| isEnableModeCustomize3Setting | false |
| isEnableBTCustomDispSetting | false |
| isNeedCreateBond | false |
| isPairingInsteadOfLlsAl | false |
| isLegacyDefaultAutoReconnectTime | false |
| isUseDisableMtuReqBitForBLEValue | false |
| isNeedReadQxCodeOnConfig | false |
| isWorkSpeedServer | false |
| isEnableAppControl | false |
| isEnableHighPerformanceMode | false |
| isUseShortConnectionInterval | false |
| isTriggerEmailCheckFromWatch | false |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | false |
| isUseSTWOnExtendConnecting | false |
| isMoveHandOnChangeDay | false |
| isRequestConnectionPriorityOnConnect | false |
| isSpecialSupportForRandomAddress | false |
| isNeedCurrentTimeDiff | false |
| isCountUpConnectingPeriodValue | false |
| isUseShortReadTxPower | false |
| isNoCheckTemperatureOnAirDataSequence | false |
| isNoCheckAirDataVersionDstId | false |
| isAlwaysNotifyAirDataStartReason | false |
| isNothingToRewriteOnUpdateROM | false |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | false |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | false |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | false |
| isNeedCheckBatteryLevelBeforeUpdate | false |
| isUseSotbWatchSoft | false |
| isUseStmWatchSoft | false |
| isClearCurrentWatchNotificationList | false |
| isStartQW3475LogReceiveOnConnected | false |
| isStartQW3515LogReceiveOnConnected | false |
| isStartQW5618LogReceiveOnConnected | false |
| isStartQW5641LogReceiveOnConnected | false |
| isStartQW3599LogReceiveOnConnected | false |
| isStartDiveDataReceiveOnConnected | false |
| isStartQW3475WriteCEPDataOnConnected | false |
| isStartQW3515WriteLLEDataOnConnected | false |

Flags with a value other than a plain boolean. [DEC]

| Flag | Value |
|---|---|
| isEnableReminderSetting | true, except false on ECB-S100, ECB-2000, ECB-2300 and PRJ-B001 |
| getTimeAdjustmentCount | 4 |
| getCityListHistorySize | 6 |
| getBatteryLevelOnUpdateROM | 19 |
| getBatteryM1Level | 255 |
| getGoogleAnalyticsDataType | usage-data version 9 |
| isEnabledBatteryDataOnGoogleAnalytics | true when the battery byte is between -5 and 45 |
| getServiceSize | -1 (not set) |

## Payload layouts

Payload offsets below exclude the class id byte.

### Current time (class 0x09, write)

10 bytes: year LE16 at 0-1, month at 2, day at 3, hour at 4, minute at 5, second at 6, day of week at 7 (Mon=1 to Sun=7), fraction at 8 (ms x 256 / 1000), reason at 9 (1 = manual) [DEC] [?]

### BLE features (class 0x10, read)

Byte 7 holds the connection kind. Bytes 0-6 are opaque to the handler [DEC] [?]

### BLE settings (class 0x11, read and write)

SETTING_FOR_BLE, class 0x11, uses the all-features offsets on this family. The handler rewrites parts of the value before writing it back. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0-2 | 3 | Alert bitfields for call, mail, calendar, SNS, alarm, others. The handler sets all three to 10, or to 15 when a Qualcomm BT 5.0 correction applies [DEC] |
| 3 | 1 | Set to 6 by the handler [DEC] |
| 4 | 1 | Availability 2. The handler clears bit 2 (iBeacon advertise) and bit 3 (disable MTU request), because the all-file AirData flag is enabled [DEC] |
| 5-6 | 2 | Connection interval, LE16, in units of 1.25 ms [DEC] |
| 7-8 | 2 | Slave latency, LE16. 1 = high performance (300 ms), 4 = normal [DEC] |
| 9 | 1 | Termination request. 0 = terminate, 3 = terminate and advertise again [DEC] |
| 10 | 1 | Availability. Bit 6 = confirmation enable, bit 7 = confirmation data [DEC] |
| 11 | 1 | Auto-reconnect hour. Bit 7 set means disabled, bits 0-6 hold the hour. Default 0 [DEC] |
| 12 | 1 | Auto-reconnect minute. Default 30 [DEC] |
| 13 | 1 | Connecting period [DEC] |

An hour byte of 0xFF or 0xFE marks an invalid value. On a new connect the handler replaces it with the default and sets the enable bit from the invalid marker. A minute byte of 0xFF or 0xFE is replaced with the default 30. [DEC]

### Basic (class 0x13, read and write)

Byte 0 bitmasks: 0x01 24-hour, 0x02 operation sound, 0x04 auto light, 0x10 power saving, 0x20 beep, 0x40 vibration. Byte 1 holds light duration in seconds (3 or 6). Second city code u16le at 7-8, DST offset at 9, time zone at 10 [DEC]

### Alarm 1 (class 0x15, read and write)

Alarm 1 of 5, 4 bytes: flags, 0x40, hour, minute. Flags: 0x40 daily, 0x20 one-time [DEC]

### Alarms 2 to 5 (class 0x16, read and write)

Alarms 2 to 5, same 4-byte record each [DEC]

### DST watch state (class 0x1D, read and write)

14 bytes: watch number HT at 0, WT at 1, DST state HT at 2, WT at 3 (bit 0 DST on, bit 1 auto full, bit 2 auto rep), city numbers u16le at 4, 6, 8, 10, 12 (0xFFFF = empty) [DEC]

### DST setting (class 0x1E, read and write)

6 bytes per slot: watch number at 0, city number u16le at 1-2, time zone divided by 15 at 3, DST offset divided by 15 at 4, DST rule id at 5. Read twice for the two slots [DEC]

### City name (class 0x1F, read and write)

Read takes a unit parameter byte (0 = home, 1 to 5 = world cities). Write sends the name bytes [DEC]

### Version information (class 0x20, read)

Read during the AirData step. Offsets: 0 DST version, 1 DST id, 2 protected watch soft, 3 rewritable watch soft, 4 map, 5 TZ DST table, 7-8 Sony firm, 9 Casio firm, 12 BLE firmware version, 13-14 BLE additional info, 16 sub watch soft, 18 swim firm [DEC]

### App info (class 0x22, read and write)

11 bytes: 10-byte random app id persisted on the phone, plus OS byte at 10 (2 = Android). A read must match the persisted id [DEC]

### Watch name (class 0x23, read and write)

Up to 19 bytes UTF-8, zero padded, printable characters 0x20 to 0x7E only [DEC]

### Module ID (class 0x26, read)

Payload interpreted as a hex string [DEC]

### Watch condition (class 0x28, read)

WATCH_CONDITION, class 0x28, layout. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Battery level, unsigned [DEC] |
| 1 | 1 | Temperature, signed [DEC] |
| 2 | 1 | Flash status bitfield [DEC] |
| 3 | 1 | Ephemeris data request when equal to 1 [DEC] |
| 4-5 | 2 | MTU size, LE16 [DEC] |
| 6 | 1 | Log data status. Values 1 or 2 mean log data waits [DEC] |
| 7 | 1 | Modified flags: bit 0 Bluetooth settings, bit 1 home city DST, bit 2 watch status not permitted [DEC] |
| 8 | 1 | Lifelog data status, bit 0 [DEC] |

## Bulk transfers

The only bulk transfer in the connect sequence is the usage-data receive. It uses the data-request characteristic 26eb0023 and the convoy characteristic 26eb0024, both on the watch features service. [DEC] [?]

The family uses DRSP category 0x05 with a fixed expected size of 172 bytes, usage-data version 9. Because the size is fixed and positive, the phone drives the transfer. The phone writes a 5-byte data-request packet: command byte, category byte, then the length as LE24. Commands are 0 for start, 3 for abort and 4 for end or commit. [DEC]

The watch sends the payload as convoy notifications. The receiver concatenates them until 172 bytes arrive, then the phone writes the end command. This transfer type applies no XOR encoding and no CRC check. [DEC]

The timeout behaviour depends on the kind. A new connect uses the end timeout type, so a timeout sends the end command. Kinds 0 and 1 use the abort timeout type with force, so a timeout sends the abort command. Kind 3 uses abort without force, which skips the transfer when it already ran on the same day. Other kinds skip the transfer. [DEC]

No lifelog or log receive runs on connect for this family. Every log-receive-on-connect flag is disabled. [DEC]

Other families encode log blocks with XOR 0xFF and append a CRC-16 computed by a native library, low byte first, over the decoded payload. That path does not run on this family. The CRC polynomial is not present in the decompiled artifacts. [DEC] [?]

## Bond behaviour

SMP pairing is disabled, so the watch does not bond on a new connect. The no-pairing flag is also enabled. [DEC]

## Differences between models

The reminder setting flag is enabled for most of the family but disabled on four models: ECB-S100, ECB-2000, ECB-2300 and PRJ-B001. Code that gates on the family index alone will get this wrong for those four models. [DEC]

Every other capability flag evaluates identically for the twelve models, because the flag comparisons key on the family index rather than the individual model. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### Quirks

The handler calls the serial-number request on every full connect, but the serial flag is disabled for this family, so the call returns without doing anything. [DEC]

The watch condition gate skips the usage-data transfer and the AirData write when the battery level is below 18 and the temperature is below 0 degrees. [DEC]

The exercise profile, class 0x2D, is disabled for this family, unlike sibling family 32. Step or activity data therefore has no settings profile here. [DEC]

The battery threshold for a ROM update is 19, and the ROM-update battery check flag is enabled. [DEC]

### Open questions

Open questions. [?]

1. No hardware capture was reviewed for any family 27 model. Every layout above rests on decompiled artifacts alone and needs verification on a real watch.
2. The usage-data payload content, the 172 bytes of category 0x05, is parsed in native code and its field layout is not recovered. [?]
3. The CRC-16 polynomial for convoy log blocks is inside a native library and is not recovered from the decompiled artifacts. [?]
4. Whether kind 8 mission log and kind 17 fish log occur on family 27 hardware is undetermined, because the sub-tasks exist in the shared base but no family 27 capture confirms them. [?]
5. The MODULE_ID payload value for each model, expected to read 5657, is unverified on hardware. [?]
