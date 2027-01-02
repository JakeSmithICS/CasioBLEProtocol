# QW5501 family protocol map

## Scope

`QW5501Handler` handles 3 device entries at family index 10. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GPW_2000` | `GPW-2000`, `GPW-G2000` | 10 | 17 | [DEC] |
| `MRG_G2000` | `MRG-G2000` | 10 | 18 | [DEC] |
| `OCW_G2000` | `OCW-G2000` | 10 | 19 | [DEC] |

All feature access tunnels through two characteristics on the Casio Watch Features Service.

The handler extends UseAllFeaturesModelHandlerBase, which implements the shared first half of the connect sequence, and adds its own second half.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The configuration handler requires the Casio Watch Features Service to be present. A missing service aborts the session before any write. [DEC]

| Service | UUID | Role | Evidence |
| --- | --- | --- | --- |
| Casio Watch Features Service | 26eb000d-b012-49a8-b1f8-394fb2032b0f | Primary service, all feature access | [DEC] |
| Casio Current Time Service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | Current time write target, tunnelled as class 0x09 | [DEC] |

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, class byte plus optional parameter bytes | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed read requests, inactive for this family | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed writes and notifications, inactive for this family | [DEC] |
| Data Request SP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| Convoy | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| Notification | 26eb0030-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Notification channel, unused by this handler | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | phone to watch, write | Enables notifications and indications | [DEC] |

The tunnelling server is attached when the watch exposes the All Features characteristic, and every remote service object then routes its feature access through it. Family 10 models are expected to expose it because the family flag isUseAllFeatures is true. [DEC]

### Tunnels and packed mode

A read writes the class byte plus optional parameter bytes to 26eb002c without response. The answer arrives as a notification on 26eb002d carrying the same class byte at index 0. A write sends the class byte plus payload to 26eb002d with response, truncated to 20 bytes total. A notification whose class byte is 0xFF signals an error, and the first payload byte carries the status. Requests are serialised through a single thread queue with a 10 second timeout each. [DEC] The same tunnelling format is confirmed on family 22 hardware by the dakk protocol notes and on family 32 hardware by the trrrst-watch project. [HW: GBD-200][HW: F-B100W]

The packed multiple variant activates only when its CCC is enabled, the watch reports an MTU of at least 185 in the watch condition payload, and the family flag isUseMultiple is true. That flag is false for family 10, so packed requests fall back to one single request per feature even if the characteristics exist. [DEC]

## Feature and opcode table

Payload offsets exclude the class byte. Operation uses R for read, W for write and N for notify.

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 Monday to 7 Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 none, 1 manual, 4 timezone change, 8 DST) | [DEC][HW: F-B100W] |
| 0x10 | BLE_FEATURES | R | Byte 7 holds the connection kind. Other bytes not decoded here | [DEC][HW: GBD-200] |
| 0x11 | BLE_SETTINGS | R/W | Layout in Payload layouts | [DEC] |
| 0x13 | BASIC | R/W | Flags at 0 (0x01 24 hour, 0x02 operation sound, 0x04 auto light, 0x10 power saving, 0x20 beep, 0x40 vibration), light duration at 1 (3 or 6 seconds), second city code u16le at 7, second city DST offset at 9, second city timezone at 10 | [DEC] |
| 0x15 | SETTING_FOR_ALM_1 | R/W | Alarm records. Read as a single class for this family because the over-2-alarm flag is false | [DEC] |
| 0x16 | SETTING_FOR_ALM_2 | R/W | Second alarm block, used only when the over-2-alarm flag is true. False for this family | [DEC] |
| 0x18 | SETTING_FOR_TMR | R/W | Timer setting. Layout not recovered | [DEC][?] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes, layout in Payload layouts | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes, layout in Payload layouts. Two reads return the two slots | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | UTF-8, zero padded, truncated to 19 bytes on write. Reads strip all zero bytes | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | W | Written in the connect flow with values created from the bundled city data, one home time value and one world time value. A pre-read occurs only for models with the read-before-write flag, which is false here. Layout not recovered | [DEC][?] |
| 0x25 | LEAP_SECOND_INFORMATION | W | 6 bytes: current leap second, next leap second, next update year u16le, month, day | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier, stored as a hex string | [DEC][HW: GBD-200] |
| 0x28 | WATCH_COND | R/N | Battery raw at 0, temperature signed at 1, flash status at 2, ephemeris request at 3, MTU u16le at 4, log data status at 6 (1 or 2 means data waiting), modified flags at 7, lifelog status at 8 | [DEC] |
| 0x20 | VERSION_INFORMATION | R | DST version at 0, DST id at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware u16le at 7, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x47 | SERVICE_DISCOVERY_MANAGER | N | Watch notifies a command byte: 1 ends the session, 2 requests pairing handling | [DEC] |
| 0x49 | CONNECTION_CHECK | N/W | Watch notifies 0, the client writes back 1 | [DEC] |

The alarm and timer settings flags are enabled for GPW_2000 and MRG_G2000 and disabled for OCW_G2000. The flags gate the settings screens, not the feature access itself. [DEC]

## Connect sequence

### New connection, first half

1. Service check. The Casio Watch Features Service must exist. [DEC]
2. If the connection follows a Bluetooth state change, sleep 2000 ms. If the client is still waiting for a connection result, read the TX power level characteristic 00002a07 in service 00001804 and retry after 3000 ms. Otherwise enable notifications on All Features 26eb002d, CCC value 01 00. [DEC]
3. Enable notifications on Multiple All Features 26eb002f, CCC value 01 00, but only when the watch exposes that characteristic. The step is skipped otherwise. [DEC]
4. Read WATCH_NAME, class 0x23. [DEC]
5. Read BLE_FEATURES, class 0x10. Payload byte 7 holds the connection kind. [DEC]
6. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. A multi connection restriction check can also abort the session or mark it as time adjustment only. [DEC]
7. The family flag isSmpPairing is false, so no bond flow runs. The usage statistics reset flag is set and APP_INFO is written, class 0x22: 11 bytes, ten identifier bytes followed by the OS byte 02. The identifier is a random value persisted on first use. [DEC]
8. The watch name is stored and the second half starts. [DEC]

### New connection, second half

Entry depends on the kind. Kinds 0, 1, 5, 9 and 10 start with a BLE_SETTINGS read. Kind 128 starts with the AirData write. Any other kind enters at the module ID read. [DEC]

1. Read BLE_SETTINGS, class 0x11. Modify the value and write it back, class 0x11. The modification for this family is described in Payload layouts. [DEC]
2. Read MODULE_ID, class 0x26. The payload is stored as a hex string. [DEC]
3. Request the watch serial number when the model flag isNeedGetSerial is true. That flag holds for MRG_G2000 and OCW_G2000 and not for GPW_2000. The serial request runs outside the BLE configuration flow and delays the session finish until it completes. [DEC]
4. Run the usage statistics transfer on DRSP category 0x05. New connections finish with commit, reconnections with abort. The family data type is usage statistics version 2 with an expected size of 242 bytes and an accepted size of 241. [DEC]
5. Run the AirData sequence against the bundled DST, watch software, map and firmware data. [DEC]
6. Write LEAP_SECOND_INFORMATION, class 0x25: 6 bytes holding the current leap second, the next leap second, the next update year u16le, month and day, taken from the bundled leap second data. The family flag isUseLeapSecond is true, so the write runs. [DEC]
7. Read DST_WATCH_STATE, class 0x1D. [DEC]
8. Build the write-back values and write them. The flow writes the 14-byte DST watch state first, reads the two DST setting slots, then writes both slots back: the home slot rebuilt from the bundled city data and the world slot preserving the read value. Because the family flag isUseLocationAndRadioInformation is true, the client also creates two location and radio information values from the city data, class 0x24, and writes them after the DST settings. No location and radio information read precedes the DST watch state write for this family, because the read-before-write flag is false. [DEC]
9. Write CURRENT_TIME, class 0x09, with the 10-byte time payload and reason byte 01. Kinds 3 and 4 use the no-wait variant, which synthesises the completion 1000 ms after the write instead of waiting for the watch response. [DEC]
10. Kinds 3 and 4 end the session with a success-and-disconnect cause. Other kinds sleep 1000 ms and then finish. Kind 3 additionally records an auto connect history entry. [DEC]

### Reconnection, first half

1. The same service check, wait loop and CCC writes as the new connection. [DEC]
2. Read APP_INFO, class 0x22. The ten identifier bytes and the OS byte must match the stored values. A mismatch deletes the watch record and aborts the session. [DEC]
3. Read BLE_FEATURES, class 0x10, for the connection kind. [DEC]
4. Run the AirData watch setting write. It acts only on kind 5 and only when a pending setting change is within its time limit. [DEC]
5. Write WATCH_NAME back with the stored name, class 0x23, and enter the second half. Kind 128 enters the second half directly at the AirData write. A pending return setting update re-reads BLE_FEATURES instead. [DEC]

## Connection kinds

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find me success | immediate | [DEC] |
| 3 | Automatic time | rejected | module ID read, full second half | disconnect after time write | [DEC] |
| 4 | Get time | rejected | module ID read, full second half | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 9 | Pairing, no part time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part time link | accepted | BLE_SETTINGS read and write | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location indicator, mission log, find me and fish log sessions in the base class. No family 10 model exposes those features, so these kinds should not occur. [DEC][?]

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
| `isEnableAlmSetting` | Disabled for `OCW-G2000`. Enabled for the other entries | [DEC] |
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Disabled for `OCW-G2000`. Enabled for the other entries | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags evaluate against the model index and, for some flags, the exact model constant. All three family 10 models share index 10, so index based flags give the same value for all three. [DEC]

### Enabled flags

| Flag | GPW_2000 | MRG_G2000 | OCW_G2000 | Marks |
|---|---|---|---|---|
| isEnableAlmSetting | true | true | false | [DEC] |
| isEnableTmrSetting | true | true | false | [DEC] |
| isNeedGetSerial | false | true | true | [DEC] |
| isSendAnalyticsForAWS | false | true | true | [DEC] |
| isPartTimeLink | true | true | true | [DEC] |
| isNoPairing | true | true | true | [DEC] |
| isLimitedWatchName | true | true | true | [DEC] |
| isUseGoogleAnalyticsData | true | true | true | [DEC] |
| isUseSpecificateSettingForBLEValue | true | true | true | [DEC] |
| isUseAllFeatures | true | true | true | [DEC] |
| isUseReadConnectionInterval | true | true | true | [DEC] |
| isUseAirDataAllFile | true | true | true | [DEC] |
| isUseLeapSecond | true | true | true | [DEC] |
| isUseMap | true | true | true | [DEC] |
| isUseSonyFirm | true | true | true | [DEC] |
| isUseCasioFirm | true | true | true | [DEC] |
| isUseLocationAndRadioInformation | true | true | true | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | true | true | true | [DEC] |
| isUseWatchSoft | true | true | true | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | true | true | true | [DEC] |
| enableExtendConnectingServer | true | true | true | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | true | true | true | [DEC] |

### Disabled flags

Every flag below evaluates false for all three family 10 models. [DEC]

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
| isUseCityNameOnDstSettings | isUseReadAndWriteCityName | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isUseLocationAndRadioInformationOnHighAccuracy | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteSettingForBasicOnUpdateROM | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM |
| isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
| isUseDstWatchStateAutoDstRep | isPartTimeLinkAndAlwaysConnect | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isEnableHighPerformanceMode |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime |
| isStartQW3475LogReceiveOnConnected | isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isUseCEPData | isUseLLEData | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isSmpPairing | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence |
| isNeedPendingNotification | isHTDSTWatchStateAndDSTSettingWatch | |

### Flag values

| Method | Value for family 10 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 7 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage statistics version 2, DRSP category 0x05, expected size 242 | [DEC] |
| getDstIdModelNumForAirDataServer | 5501 | [DEC] |
| getWatchSoftModelNumForAirDataServer | 5501 | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | 00-00, no BLE firmware channel | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |
| getLimitedWatchNameLength | 19 bytes, the tunnelled limit | [DEC] |
| getServiceSize | -1, the default service size | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00", no BLE firmware channel | [DEC] |
| getMapFileNameForAirDataServer, getMapModelNumForAirDataServer | "2X" and "5501", the map channel values listed in AirData channels | [DEC] |
| getGpsLsiNameForAirDataServer | "5603f" | [DEC] |
| getSonyFirmFileNameForAirDataServer, getCasioFirmFileNameForAirDataServer | "01" and "01" | [DEC] |
| getSotbWatchSoftModelNumForAirDataServer, getStmWatchSoftModelNumForAirDataServer, getNordicBleFirmModelNumForAirDataServer, getSwimFirmModelNumForAirDataServer, getSwimFirmVendorNameForAirDataServer | "0000", those channels are disabled | [DEC] |

The flag isSendAWSFromUsageArea combines isSendAnalyticsForAWS with a stored area preference. It follows the per-model values of isSendAnalyticsForAWS above, so it can hold for MRG_G2000 and OCW_G2000 and not for GPW_2000. [DEC]

The four daily automatic time sessions sit at the base time stored in BLE_SETTINGS offsets 11 and 12 plus 0, 6, 12 and 18 hours. The default base is 00:30, which gives 00:30, 06:30, 12:30 and 18:30. Hour bit 7 disables the schedule. [DEC] The same schedule behaviour is confirmed on family 32 hardware by the trrrst-watch project. [HW: F-B100W]

### AirData channels

The AirData sequence compares the version information read from the watch against bundled data and writes updates over the same tunnelling and bulk channels. [DEC]

| Channel | Family 10 value | Marks |
|---|---|---|
| DST and city data model number | 5501 | [DEC] |
| Watch software model number | 5501 | [DEC] |
| Map file name and model number | 2X, 5501 | [DEC] |
| GPS LSI name | 5603f | [DEC] |
| Sony firmware file name | 01 | [DEC] |
| Casio firmware file name | 01 | [DEC] |
| BLE firmware folder and file | none, the BLE firmware flag is false | [DEC] |
| Leap second data | written, the flag is true | [DEC] |

The update channels enabled for this family are DST data, watch software, leap second data, map data, Sony firmware and Casio firmware. BLE firmware, Nordic BLE firmware, swim firmware and the SOTB and STM watch software variants are disabled by their flags. [DEC]

## Payload layouts

Offset convention: message arrays carry the feature class byte at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

### BLE_SETTINGS payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Alert bitfield: bits 0 to 1 other alerts, bits 2 to 3 mail, bits 6 to 7 calls |
| 1 | 1 | Alert bitfield: bits 6 to 7 calendar |
| 2 | 1 | Alert bitfield: bits 4 to 5 SNS |
| 3 | 1 | Low nibble vibration pattern, high nibble alarm pattern |
| 4 | 1 | Flags, bit 0x04 and bit 0x08 among them |
| 5 | 2 | Connection interval u16le in 1.25 ms units |
| 7 | 2 | Slave latency u16le |
| 9 | 1 | Termination: 0 disconnect, 3 disconnect and advertise |
| 10 | 1 | Bit 0x40 availability confirmation enable, bit 0x80 confirmation data |
| 11 | 1 | Auto reconnect hour, bit 7 set means disabled |
| 12 | 1 | Auto reconnect minute |
| 13 | 1 | Connecting period |

The connect modification for family 10: bytes 0 to 2 are overwritten with 15 when the Qualcomm correction applies and 10 otherwise, byte 3 is overwritten with 6, bit 0x04 of byte 4 is cleared, and bit 0x08 of byte 4 is cleared because the full AirData file set flag is true. The reviewed build returns true from the Qualcomm correction check unconditionally, so the value 15 applies in that build. Invalid auto reconnect hour or minute values are replaced with the default 00:30, hour byte 0xFF meaning invalid and enabled, 0xFE meaning invalid and disabled. The write path also shifts the auto reconnect time to avoid collisions with other registered watches, spreading the four daily sessions evenly. [DEC] A captured family 32 watch holds 0F 0F 0F 06 in bytes 0 to 3, consistent with the correction variant. [HW: F-B100W]

The connection interval and slave latency fields stay unchanged for this family because the read-connection-interval flag is true. [DEC]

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

The connect write-back sets the watch numbers to 0 and 1, takes the home city from the bundled city data, preserves the world city, sets the three further slots to 0xFFFF, and adjusts the DST state bits. The automatic replace bit 0x04 exists in the code but the family flag for it is false. [DEC]

### DST_SETTING payload

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Unit: 0 home time, 1 world time |
| 1 | 2 | City number u16le |
| 3 | 1 | UTC offset in 15 minute units, signed |
| 4 | 1 | DST offset in 15 minute units |
| 5 | 1 | DST rule identifier |

## Bulk transfers

Bulk data moves through the Data Request SP control characteristic 26eb0023 and the Convoy data characteristic 26eb0024. [DEC] The mechanism is confirmed on family 32 hardware by the trrrst-watch project and on family 22 hardware by the dakk protocol notes. [HW: GBD-200][HW: F-B100W]

DRSP request packet, phone to watch, 5 bytes, write type no response. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 start, 3 abort, 4 end and commit |
| Category | 1 | 1 | Transfer category |
| Length | 2 | 3 | Length u24le, the expected data size for phone driven types |

The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4 and unit u16le at 5 to 6. [DEC] Convoy notifications carry raw payload blocks, and the receiver concatenates them until the announced or expected length arrives. A two-byte Convoy notification with bytes 03 00 cancels the transfer and makes the phone write the abort command. [DEC] The DRSP write timeout is 20 seconds. [DEC]

Three write methods in the decompiled listing show a fill-with-zero call placed after the packet array is constructed, which would zero the packet if executed as shown. The field construction indicates the intended formats above. The discrepancy is not resolved. [DEC][?]

### Categories this family uses

| Category | Data | Finish behaviour | Evidence |
| --- | --- | --- | --- |
| 0x05 | Usage statistics, version 2 layout, expected size 242, accepted size 241 | new connections commit with command 4, reconnections abort with command 3 | [DEC] |

The usage statistics type has a fixed expected size, so the phone drives the transfer: the start packet carries the length 242 as F2 00 00. Types with a zero expected size are watch driven and announce their length in the DRSP start notification. [DEC]

The usage statistics payload layout is not recovered from the reviewed code. [?]

Convoy blocks arrive as notifications and are concatenated in arrival order while the receiver counts bytes against the expected length. [DEC] No CRC check and no XOR transform apply to the usage statistics category in the reviewed receive path. Those transforms belong to data types with the receive-data-size flag, which this family does not use. [DEC]

## Bond behaviour

No bonding runs in the configuration flow. The family flag isSmpPairing is false, so the new connection first half skips the bond branch and writes APP_INFO directly. The family flag isNoPairing is true, so the generic pairing task after a settings write is skipped as well. [DEC] The service discovery manager command 2 would trigger a bond request only for models with the pairing-instead-of-link-loss flag, which is false here, so the client writes the mild alert level to the link loss characteristic instead. [DEC]

Whether family 10 watches bond at the system level outside the configuration flow is not recovered. [?]

## Differences between models

| Difference | GPW_2000 | MRG_G2000 | OCW_G2000 | Marks |
|---|---|---|---|---|
| Advertised names | GPW-2000, GPW-G2000 | MRG-G2000 | OCW-G2000 | [DEC] |
| Dispatch case | 17 | 18 | 19 | [DEC] |
| Alarm settings flag | true | true | false | [DEC] |
| Timer settings flag | true | true | false | [DEC] |
| Serial number request | false | true | true | [DEC] |
| Analytics upload flag | false | true | true | [DEC] |

All other flags, the connect sequence and every payload layout are identical across the three models. [DEC] The GPW-2000 name pair means one model answers to two advertised names. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] All content: handler structure, tunnelling transport, connect sequence, feature classes, payload layouts, bulk transfer framing, AirData channels, capability flags, pairing behaviour. Derived from the decompiled Casio software artifacts.
- [?] Watch side behaviour of every step. The usage statistics version 2 payload layout. The location and radio information payload layout. The timer setting payload layout. The alarm record layout for this family. Whether kinds 6, 7, 8, 11 and 17 can occur on family 10 hardware.

### Quirks

1. The current time write tunnels as class 0x09 through the All Features characteristic even though it semantically belongs to the Casio Current Time Service. Without the tunnelling server the same write would go to the standard current time characteristic 00002a2b in service 26eb0002. [DEC]
2. The serial number request runs outside the BLE configuration flow but blocks the session finish until it completes, and only for MRG_G2000 and OCW_G2000. [DEC]
3. The usage statistics transfer commits on new connections, which consumes the pending statistics on the watch, and aborts on reconnections. [DEC]
4. The leap second write is skipped entirely for families without the flag, but runs for every family 10 model. [DEC]
5. The location and radio information write follows the DST setting writes for this family, with both unit values created by the client from the bundled city data rather than read from the watch. [DEC]

### Open questions

1. The usage statistics version 2 payload layout, 242 bytes expected. [?]
2. The location and radio information payload layout and the meaning of its two units. [?]
3. The alarm record and timer setting payload layouts for this family. [?]
4. The MODULE_ID payload value per model. [?]
5. Whether the watch exposes the packed multiple characteristics and what MTU it reports. [?]
6. Whether VERSION_INFO bytes 3 and 12 change after watch software updates. The update channels exist, the byte behaviour is unconfirmed. [DEC][?]
