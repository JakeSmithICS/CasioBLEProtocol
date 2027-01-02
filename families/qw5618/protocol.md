# QW5618 family protocol map

## Scope

`QW5618Handler` handles 4 device entries at family index 23. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `ECB_10` | `ECB-10` | 23 | 88 | [DEC] |
| `ECB_20` | `ECB-20` | 23 | 89 | [DEC] |
| `ECB_30` | `ECB-30` | 23 | 90 | [DEC] |
| `ECB_40` | `ECB-40` | 23 | 91 | [DEC] |

The family adds packed multiple feature access, connection and advertise parameter writes, an always-connect time adjustment handshake, schedule timer uploads and lap log downloads on top of the shared sequence.

The handler extends UseAllFeaturesModelHandlerBase and adds its own second half.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The configuration handler requires the Casio Watch Features Service to be present. [DEC]

| Service | UUID | Role | Evidence |
| --- | --- | --- | --- |
| Casio Watch Features Service | 26eb000d-b012-49a8-b1f8-394fb2032b0f | Primary service, all feature access | [DEC] |
| Casio Current Time Service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time write target, tunnelled as class 0x09 | [DEC] |

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Single read request | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Single feature writes and notifications | [DEC] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed read requests | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed writes and notifications | [DEC] |
| Data Request SP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| Convoy | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | phone to watch, write | Enables notifications and indications | [DEC] |

### Tunnels and packed mode

Single tunnelling works as in family 10: a read writes the class byte to 26eb002c without response and the answer arrives on 26eb002d, a write sends class byte plus payload to 26eb002d with response, truncated to 20 bytes total, and a notification with class byte 0xFF signals an error with the status in the first payload byte. Requests are serialised with a 10 second timeout each. [DEC]

Packed mode packs several feature accesses into one request. The read request value is a count byte followed by one class byte plus optional parameter bytes per entry, written to 26eb002e with response. The write request value is a count byte followed by one entry per feature, each entry holding a length u16le, the class byte and the value bytes, written to 26eb002f without response. The length covers the class byte plus the value. Responses arrive as notifications on 26eb002f in the same entry format, and an entry with class byte 0xFF carries an error status and the original class in its value bytes, the exact byte positions not fully recovered. [DEC][?]

Packed mode activates only when three conditions hold together: the CCC on 26eb002f is enabled, the watch reports an MTU of at least 185 in the watch condition payload bytes 4 and 5, and the family flag isUseMultiple is true. That flag is true for family 23. When any condition fails, every packed request falls back to one single request per entry. [DEC]

## Feature and opcode table

Payload offsets exclude the class byte. Operation uses R for read, W for write and N for notify.

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7, fraction at 8, reason at 9 (0 none, 1 manual, 4 timezone change, 8 DST) | [DEC][HW: F-B100W] |
| 0x10 | BLE_FEATURES | R | Byte 7 holds the connection kind | [DEC][HW: GBD-200] |
| 0x11 | BLE_SETTINGS | R/W | Layout in Payload layouts | [DEC] |
| 0x13 | BASIC | R/W | Flags at 0, light duration at 1, second city code u16le at 7, DST offset at 9, timezone at 10 | [DEC] |
| 0x15 | SETTING_FOR_ALM_1 | R/W | First alarm block, 4 bytes. Read together with 0x16 because the over-2-alarm flag is true | [DEC] |
| 0x16 | SETTING_FOR_ALM_2 | R/W | Second alarm block, 16 bytes. The two blocks concatenate into one 20-byte value | [DEC] |
| 0x18 | SETTING_FOR_TMR | R/W | Timer setting. Layout not recovered | [DEC][?] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes, layout in Payload layouts | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes, layout in Payload layouts. Two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | Read per unit byte, written back after the DST settings. Layout not recovered | [DEC][?] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android) | [DEC] |
| 0x23 | WATCH_NAME | R/W | UTF-8, zero padded, truncated to 19 bytes on write | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier, stored as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery raw at 0, temperature signed at 1, flash status at 2, ephemeris request at 3, MTU u16le at 4, log data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 Bluetooth settings, bit 1 home city DST, bit 2 status change not permitted), lifelog status at 8 | [DEC] |
| 0x39 | CURRENT_TIME_MANAGER | R/W/N | One command byte per access, layout in the always-connect handshake under Connect sequence | [DEC] |
| 0x3A | CONNECTION_PARAMETER_MANAGER | R/W | Command byte at 0, minimum interval u16le at 1, maximum interval u16le at 3, latency u16le at 5, supervision timeout u16le at 7 | [DEC] |
| 0x3B | ADVERTISE_PARAMETER_MANAGER | R/W | Advertise parameter fields, modified only through stored preference overrides. Layout not recovered | [DEC][?] |
| 0x3C | SETTING_FOR_SCHEDULE_TIMER | W | 12 bytes, layout in Payload layouts | [DEC] |
| 0x47 | SERVICE_DISCOVERY_MANAGER | N | Watch notifies a command byte: 1 ends the session, 2 requests pairing handling | [DEC] |
| 0x49 | CONNECTION_CHECK | N/W | Watch notifies 0, the client writes back 1 | [DEC] |
| 0x20 | VERSION_INFORMATION | R | Version bytes used by the AirData sequence, offsets as in family 10 | [DEC] |

The alarm settings, over-2-alarm and timer settings flags are all true for this family, so the alarm read concatenates class 0x15 and class 0x16 into one 20-byte value and the timer feature is offered. [DEC]

## Connect sequence

### New connection, first half

1. Service check. The Casio Watch Features Service must exist. [DEC]
2. If the connection follows a Bluetooth state change, sleep 2000 ms. If the client is still waiting for a connection result, read the TX power level and retry after 3000 ms. Otherwise enable notifications on All Features 26eb002d, CCC value 01 00. [DEC]
3. Enable notifications on Multiple All Features 26eb002f, CCC value 01 00, when the watch exposes that characteristic. [DEC]
4. Read WATCH_NAME, class 0x23. [DEC]
5. Read BLE_FEATURES, class 0x10. Payload byte 7 holds the connection kind. [DEC]
6. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
7. The family flag isSmpPairing is false, so no bond flow runs. The usage statistics reset flag is set and APP_INFO is written, class 0x22: 11 bytes, ten identifier bytes followed by the OS byte 02. [DEC]
8. The watch name is set on the watch record but not saved, because the always-connect flag is true for this family. The second half starts. [DEC]

### New connection, second half

Entry depends on the kind. Kinds 0, 1, 5, 9 and 10 start with a BLE_SETTINGS read. Kind 128 starts with the AirData write. Any other kind enters at step 2 below. [DEC]

1. Read BLE_SETTINGS, class 0x11. Modify and write back. The modification for this family clears bits 0x04 and 0x08 of byte 4 only, because the always-connect flag skips the alert byte overwrites and the part-time flag skips the auto reconnect replacement. The write path still recalculates the auto reconnect hour and minute at offsets 11 and 12 to avoid collisions with other registered watches. [DEC]
2. Kinds 9 and 10 read ADVERTISE_PARAMETER_MANAGER, class 0x3B, modify it with stored preference overrides and write it back. All other kinds skip to step 5. [DEC]
3. Read CONNECTION_PARAMETER_MANAGER, class 0x3A. [DEC]
4. Modify and write back CONNECTION_PARAMETER_MANAGER. The modification sets byte 7 to DC and byte 8 to 05, a supervision timeout field of 1500 in 10 ms units, then applies stored preference overrides for the command byte, the interval fields, the latency field and the timeout field. [DEC]
5. Read MODULE_ID, class 0x26. The payload is stored as a hex string. The serial number request is a no-op for this family because the flag isNeedGetSerial is false. [DEC]
6. Read WATCH_COND, class 0x28. [DEC]
7. Run the usage statistics transfer when the kind calls for it, on DRSP category 0x05 with the version 7 layout and an expected size of 34 bytes. A new connection sets the reset flag and commits the transfer with the end command. On a reconnection, kinds 9 and 10 abort with the once-a-day check bypassed, kinds 13 and 14 abort with the once-a-day check applied so the transfer is skipped when it already ran today, and all other kinds skip the transfer entirely. [DEC]
8. Run the AirData sequence against the bundled DST, watch software and BLE firmware data. [DEC]
9. Kinds 13 and 14 run the always-connect time adjustment handshake on CURRENT_TIME_MANAGER, class 0x39, described below, and complete through message 203. All other kinds continue at step 10. [DEC]
10. Read the DST watch state values. When packed mode is active, one packed read request fetches class 0x1D plus class 0x1E twice. When packed mode is inactive, the single DST_WATCH_STATE read is used instead. [DEC]
11. Write the DST values back. In packed mode one packed write request carries the 14-byte DST watch state plus both 6-byte DST setting slots. The home slot is rebuilt from the bundled city data and the world slot preserves the read value. City names are then read per unit and written back because the city name flag is true for this family. In single mode the same values are written one access at a time. [DEC]
12. Write CURRENT_TIME, class 0x09, with the 10-byte time payload and reason byte 01. Kinds 3 and 4 use the no-wait variant, which synthesises the completion 1000 ms after the write. [DEC]
13. The time write completion does not finish the session. Kinds 9, 10 and 12 read WATCH_COND once more, and that second read result is ignored by the handler. Every kind then waits for the watch to send the service discovery manager command 1. [DEC]
14. On the service discovery manager command 1, the session finishes. The disconnect-on-time-write flag records the kind as -3 with a success-and-disconnect cause. Kinds 3 and 4 finish with success-and-disconnect. All other kinds sleep 1000 ms and then finish. When the disconnect-on-time-write flag is set, the session instead finishes right after the time write with the kind recorded as -3. [DEC]

### Reconnection, first half

1. The same service check, wait loop and CCC writes as the new connection. [DEC]
2. Read APP_INFO, class 0x22. The identifier bytes and OS byte must match the stored values. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES, class 0x10, for the connection kind. A restriction result of time-adjustment-only sets the disconnect-on-time-write flag. [DEC]
4. Run the AirData watch setting write, which acts only on kind 5 with a pending setting change inside its time limit. [DEC]
5. Write WATCH_NAME back with the stored name, class 0x23, and enter the second half. Kind 128 enters directly at the AirData write. [DEC]

### Always-connect time adjustment handshake

Kinds 13 and 14 use the current time manager characteristic ffffff39-0000-1000-8000-00805f9b34fb, class 0x39, instead of the plain current time write. [DEC]

1. Read CURRENT_TIME_MANAGER, class 0x39. The response is one command byte. [DEC]
2. The always-connect time adjustment server runs its update sequence. The server exists only for always-connect models, which includes this family. [DEC]
3. The watch can notify command bytes on the same class: 0 requests a time update, 2 requests an update after a cancel check, 4 triggers a timezone and DST change check, 5 aborts the wait. [DEC]
4. For command 4 the client checks whether the timezone or DST changed and reads the watch condition modified flags. Without a change it writes command 4 back and reports cannot-update. With the status-change-not-permitted flag set it writes command 7 back and reports cannot-update. Otherwise it runs the update. [DEC]
5. The current time manager write is one command byte, write type no response, tunnelled as class 0x39. [DEC]
6. The update completes with result success, fail or cannot-update. Success and cannot-update complete the handshake and continue the session at the completion step. [DEC]

The internal update sequence of the always-connect server, including any hand movement, is not recovered here. [?]

## Connection kinds

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | BLE_SETTINGS read and write | SDM command 1, then 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | SDM command 1, then 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find me success | immediate | [DEC] |
| 3 | Automatic time | rejected | module ID read | SDM command 1 with success-and-disconnect | [DEC] |
| 4 | Get time | rejected | module ID read | SDM command 1 with success-and-disconnect | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | SDM command 1, then 1000 ms wait | [DEC] |
| 9 | Pairing, no part time link | accepted | advertise parameter write, then module ID | watch condition re-read, then SDM command 1 with 1000 ms wait | [DEC] |
| 10 | Reconnect, no part time link | accepted | advertise parameter write, then module ID | watch condition re-read, then SDM command 1 with 1000 ms wait | [DEC] |
| 12 | Get time, no part time link | rejected | module ID read | watch condition re-read, then SDM command 1 with 1000 ms wait | [DEC] |
| 13 | Auto connect, releasing sleep | rejected | module ID read | time manager handshake, then SDM command 1 with 1000 ms wait | [DEC] |
| 14 | Auto connect, link loss | rejected | module ID read | time manager handshake, then SDM command 1 with 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | SDM command 1, then 1000 ms wait | [DEC] |

When the disconnect-on-time-write flag is set, the session ends right after the time write with the kind recorded as -3 and a success-and-disconnect cause, without waiting for the service discovery manager command. That flag is set when a reconnection restriction check returns time-adjustment-only. [DEC]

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

All four entries have family index 23. The client flag table gives their app values. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature classes | [DEC] |
| isEnableTmrSetting | Timer settings access | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isPartTimeLinkAndAlwaysConnect | Always-connect behaviour, no name save on new connect | [DEC] |
| isUseMultiple | Packed multiple feature access | [DEC] |
| isUseScheduleTimerServer | Schedule timer upload after connect | [DEC] |
| isStartQW5618LogReceiveOnConnected | Lap log receive after connect and on watch condition change | [DEC] |
| isNoPairing | No legacy pairing task | [DEC] |
| isLimitedWatchName | Limited name handling | [DEC] |
| isUseGoogleAnalyticsData | Usage statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isUseReadAndWriteCityName | City name read and write in the DST flow | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery data rides in usage statistics, default true | [DEC] |

### Disabled flags

Every flag below evaluates false for all four family 23 models. [DEC]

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
| isUseWT2City | isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings |
| isUseLocationAndRadioInformation | isReadLocationAndRadioInformationBeforeWriteDstWatchState | isUseLocationAndRadioInformationOnHighAccuracy |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep | isUseNotificationManagerServer |
| isEnableHighPerformanceMode | isUseShortConnectionInterval | isTriggerEmailCheckFromWatch |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | enableExtendConnectingServer | isUseSTWOnExtendConnecting |
| isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress |
| isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue | isCountUpConnectingPeriodValue |
| isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime | isNeedGetSerial |
| isSendAnalyticsForAWS | isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected |
| isStartQW3515WriteLLEDataOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isUseCEPData | isUseLLEData | isUseLeapSecond |
| isUseMap | isUseSonyFirm | isUseCasioFirm |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isHTDSTWatchStateAndDSTSettingWatch | |

Two disabled flags deserve attention. isWriteCurrentTimeOnChangedCasioANotWReqNot is false, so the virtual server request notification never triggers a current time write for this family. The time write happens only in the handler sequence. [DEC] enableExtendConnectingServer is false because the always-connect flag suppresses it, so the extended connecting server is not created. [DEC]

### Flag values

| Method | Value for family 23 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 255, no battery threshold applies | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage statistics version 7, DRSP category 0x05, expected size 34 | [DEC] |
| getDstIdModelNumForAirDataServer | 5501 | [DEC] |
| getWatchSoftModelNumForAirDataServer | 5618 | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | 14531-03 | [DEC] |
| getBleFirmFileNameIdForAirDataServer | 03 | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |
| getLimitedWatchNameLength | 19 bytes, the tunnelled limit | [DEC] |
| getServiceSize | -1, the default service size | [DEC] |
| getMapFileNameForAirDataServer, getMapModelNumForAirDataServer | "00" and "0000", the map channel is disabled | [DEC] |
| getGpsLsiNameForAirDataServer, getSonyFirmFileNameForAirDataServer, getCasioFirmFileNameForAirDataServer | "0000a", "00" and "00", those channels are disabled | [DEC] |
| getSotbWatchSoftModelNumForAirDataServer, getStmWatchSoftModelNumForAirDataServer, getNordicBleFirmModelNumForAirDataServer, getSwimFirmModelNumForAirDataServer, getSwimFirmVendorNameForAirDataServer | "0000", those channels are disabled | [DEC] |

The flag isSendAWSFromUsageArea combines isSendAnalyticsForAWS with a stored area preference and is false for this family because the base flag is false. [DEC]

### AirData channels

| Channel | Family 23 value | Marks |
|---|---|---|
| DST and city data model number | 5501 | [DEC] |
| Watch software model number | 5618 | [DEC] |
| BLE firmware folder and file | 14531-03, file 03 | [DEC] |
| Map, Sony firmware, Casio firmware | none, the flags are false | [DEC] |
| Leap second data | none, the flag is false | [DEC] |

The update channels enabled for this family are DST data, watch software and BLE firmware. The BLE firmware update runs before the watch software write because the ordering flag is true. [DEC]

## Payload layouts

Offset convention: message arrays carry the feature class byte at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

### BLE_SETTINGS payload

Same layout as family 10, with auto reconnect hour at offset 11, minute at 12 and connecting period at 13. The connect modification for this family clears bits 0x04 and 0x08 of byte 4 and leaves every other byte to the generic write path. [DEC]

### DST_WATCH_STATE payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Home time watch number |
| 1 | 1 | World time watch number |
| 2 | 1 | Home DST state: bit 0 DST on, bit 1 automatic, bit 2 automatic replace |
| 3 | 1 | World DST state, same bits |
| 4 | 2 | Home city number u16le |
| 6 | 2 | World city number u16le |
| 8 | 6 | Three further city slots u16le, 0xFFFF marks an empty slot |

The write-back sets the watch numbers to 0 and 1, takes the home city from the bundled city data, preserves the world city, sets the three further slots to 0xFFFF and adjusts the DST state bits. [DEC]

### DST_SETTING payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Unit: 0 home time, 1 world time |
| 1 | 2 | City number u16le |
| 3 | 1 | UTC offset in 15 minute units, signed |
| 4 | 1 | DST offset in 15 minute units |
| 5 | 1 | DST rule identifier |

The home slot is rebuilt from the bundled city data on connect. The world slot preserves the read value with its unit byte set to 1. [DEC]

### SCHEDULE_TIMER payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Command byte, 1 for the post-connect upload |
| 1 | 1 | Schedule slot number, 1 to 5 |
| 2 | 5 | Start time as BCD bytes: year mod 100, month, day, hour, minute. 0xFF filled when empty |
| 7 | 5 | End time as BCD bytes, same order. 0xFF filled when empty |

Up to five slots are written in sequence after the configuration finishes, for kinds 9, 10, 13 and 14. [DEC]

## Bulk transfers

Bulk data moves through Data Request SP 26eb0023 and Convoy 26eb0024 with the same framing as family 10: a 5-byte phone request holding command, category and length u24le, watch notifications holding command, category, total length u24le and unit u16le, raw Convoy blocks concatenated until the announced length arrives, and a two-byte 03 00 Convoy notification cancelling the transfer. [DEC] The mechanism is confirmed on family 32 hardware by the trrrst-watch project and on family 22 hardware by the dakk protocol notes. [HW: GBD-200][HW: F-B100W]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 7 layout, expected size 34 | new connections commit, kinds 9 and 10 abort forced, kinds 13 and 14 abort once a day, other kinds skip | [DEC] |
| 0x00 | Lap log, watch driven length, extended timeout | abort after receive, runs only when the watch condition log data status is 1 or 2 | [DEC] |

The lap log transfer starts after the configuration finishes, gated on the watch condition log data status byte. For kinds 9, 10, 13 and 14 the schedule timer upload runs first and the lap log receive follows the schedule updated callback. A watch condition change notification after the configuration also triggers the lap log receive. [DEC]

Both payload layouts are not recovered from the reviewed code. [?]

The DRSP write timeout is 20 seconds. The lap log type resets its transfer timeout per received block because it carries the extended timeout flag. [DEC]

Convoy blocks arrive as notifications and are concatenated in arrival order while the receiver counts bytes against the expected or announced length. [DEC] No CRC check and no XOR transform apply to the categories this family uses in the reviewed receive path. Those transforms belong to data types with the receive-data-size flag, which neither category here carries. [DEC]

## Bond behaviour

No bonding runs in the configuration flow. The family flag isSmpPairing is false, so the new connection first half skips the bond branch. The family flag isNoPairing is true, so the generic pairing task after a settings write is skipped. [DEC] The service discovery manager command 2 makes the client write the mild alert level to the link loss characteristic rather than bond, because the pairing-instead-of-link-loss flag is false. [DEC]

The always-connect flag changes one behavioural detail: on a new connection the watch name is set on the record but the record is not saved at that point, and a service discovery manager command 1 causes the record to be saved. [DEC]

Whether family 23 watches bond at the system level outside the configuration flow is not recovered. [?]

## Differences between models

No protocol differences exist between ECB_10, ECB_20, ECB_30 and ECB_40. All four share model index 23, the same handler, the same dispatch behaviour and identical capability flag values. The only differences are the advertised contain-names and the dispatch case numbers 88 to 91. [DEC] Any hardware difference between the four models, for example schedule timer support or log memory size, is not visible in the reviewed code. [?]

Compared with family 10, the family 23 handler adds the advertise and connection parameter writes for kinds 9 and 10, the watch condition read before the usage statistics transfer, the packed multiple DST access, the always-connect time adjustment handshake for kinds 13 and 14, the service discovery manager driven session end, the schedule timer upload and the lap log receive. Family 10 performs none of these steps. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] All content: handler structure, tunnelling and packed transport, connect sequence, feature classes, payload layouts, bulk transfer framing, AirData channels, capability flags, pairing behaviour. Derived from the decompiled Casio software artifacts.
- [?] Watch side behaviour of every step. The usage statistics version 7 payload layout. The lap log payload layout. The city name payload layout. The advertise parameter manager layout. The internal sequence of the always-connect time adjustment server. The exact byte positions of packed mode error entries. Whether all four models expose the packed characteristics and report an MTU of at least 185.

### Quirks

1. The session ends on a watch notification rather than a client step in every case except the disconnect-on-time-write flag. The service discovery manager command 1 finishes the session, and the handler keeps waiting for it after the time write. Family 10 finishes directly at the time write completion instead. [DEC]
2. The usage statistics transfer is skipped entirely for kinds other than new connections, 9, 10, 13 and 14. Family 10 runs the transfer on every connection. [DEC]
3. The watch condition is read twice for kinds 9, 10 and 12, but the second read result is ignored by the handler. Its purpose is not recovered. [DEC][?]
4. The leap second write that family 10 performs is skipped for this family because the flag is false. [DEC]
5. The connection parameter write sets the supervision timeout field to DC 05, 1500 in 10 ms units, before applying any stored preference overrides. [DEC]
6. The watch name record is not saved on a new connection for this family, unlike family 10. [DEC]

### Open questions

1. The usage statistics version 7 payload layout, 34 bytes expected. [?]
2. The lap log payload layout and its record structure on DRSP category 0x00. [?]
3. The schedule timer event source: which calendar entries become the five uploaded slots. [?]
4. The city name payload layout and its unit numbering. [?]
5. The advertise parameter manager field layout beyond the preference overrides. [?]
6. The full always-connect time update sequence inside the time adjustment server. [?]
7. The MODULE_ID payload value per model. [?]
8. Whether ECB-20, ECB-30 and ECB-40 hardware behaves identically to ECB-10 on the wire. [?]
