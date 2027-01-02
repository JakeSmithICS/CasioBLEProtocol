# QW5554 family protocol map

## Scope

`QW5554Handler` handles 5 device entries at family index 13. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GBA_800` | `GBA-800` | 13 | 36 | [DEC] |
| `BSA_B100` | `BSA-B100` | 13 | 37 | [DEC] |
| `GBD_800` | `GBD-800` | 13 | 38 | [DEC] |
| `GMA_B800` | `GMA-B800` | 13 | 39 | [DEC] |
| `GMD_B800` | `GMD-B800` | 13 | 40 | [DEC] |

Family 13 covers five watch models that share one BLE connection handler, `QW5554Handler`. [DEC]

All five models share family index 13 and the handler `QW5554Handler`. [DEC]
The phone matches advertised names by substring after stripping the prefix `CASIO `. [DEC]
The family tunnels every watch feature read and write through the all-features characteristics. [DEC]
The family is a part-time link family. The watch connects for one session, then disconnects. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

| Element | UUID or value | Evidence |
| --- | --- | --- |
| Primary service | `26eb000d-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| ALL_REQ (read request) | `26eb002c-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| ALL_FEAT (write and notify) | `26eb002d-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| Multiple ALL_REQ | `26eb002e-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| Multiple ALL_FEAT | `26eb002f-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| DRSP (bulk control) | `26eb0023-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| CONVOY (bulk data) | `26eb0024-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| NOTIFICATION | `26eb0030-b012-49a8-b1f8-394fb2032b0f` | [DEC] |
| CCC descriptor | `00002902-0000-1000-8000-00805f9b34fb`, write `01 00` | [DEC] |
| Tx Power service | `00001804-0000-1000-8000-00805f9b34fb` | [DEC] |
| Tx Power Level characteristic | `00002a07-0000-1000-8000-00805f9b34fb` | [DEC] |

A read writes the feature ID byte, plus an optional unit byte, to ALL_REQ. [DEC]
The response arrives as an ALL_FEAT notification with the same ID at byte 0. [DEC]
A write sends the feature ID byte followed by the payload to ALL_FEAT, at most 20 bytes total. [DEC]
An error arrives as a notification with ID byte `0xFF`. [DEC]
The first payload byte carries the status code. [DEC]
The tunnelling layer waits 10 s for a response and then reports status 6. [DEC]
Each configuration step also arms a failure timer of 20 s, or 10 s for short steps. [DEC]

## Feature and opcode table

Features touched by the connection sequence: [DEC]

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x09` | CURRENT_TIME | W | 10 bytes, see Payload layouts | [DEC] |
| `0x10` | BLE_FEATURES | R | connection kind at payload byte 7. Bytes 0 to 6 opaque | [DEC] |
| `0x11` | SETTING_FOR_BLE | R/W | see Payload layouts | [DEC] |
| `0x1D` | DST_WATCH_STATE | R/W | 14 bytes. Watch numbers at 0 to 1, DST state byte at 2 (bit 0 DST on, bit 1 DST auto), home city u16le at 4, world city u16le at 6, slots at 8, 10, 12 (`0xFFFF` when unused) | [DEC] |
| `0x1E` | DST_SETTING | R/W | 6 bytes. Unit at 0 (0 home, 1 world), city u16le at 1, UTC offset / 15 signed at 3, DST offset / 15 at 4, rule ID at 5 | [DEC] |
| `0x20` | VERSION_INFO | R | read by the AirData check. Byte semantics not recovered for this family | [DEC][?] |
| `0x22` | APP_INFO | R/W | 11 bytes. Identifier at 0 to 9, OS byte at 10 (`0x02`) | [DEC] |
| `0x23` | WATCH_NAME | R/W | up to 19 bytes UTF-8, zero padded. Read strips all zero bytes | [DEC] |
| `0x28` | WATCH_COND | R | read by the AirData check. Layout not recovered for this family | [DEC][?] |

Features gated by capability flags outside the connection sequence: [DEC]

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x13` | SETTING_FOR_BASIC | R/W | preserved across ROM updates. Screen gate unconfirmed. byte 0 bitmask: `0x01` 24-hour, `0x02` operation sound, `0x04` auto light, `0x10` power saving, `0x20` beep, `0x40` vibration. Byte 1 light seconds (3 or 6). Bytes 7 to 8 second city code u16le. Byte 9 second city DST offset (0 standard, 4 daylight). Byte 10 second city time zone | [DEC][?] |
| `0x15` | SETTING_FOR_ALM_1 | R/W | alarms enabled, split across two IDs. alarm 1, 4 bytes. Flags at 0 (bit 6 on, bit 5 one-time), byte 1 constant, hour at 2, minute at 3 | [DEC] |
| `0x16` | SETTING_FOR_ALM_2 | R/W | same gate. alarms 2 to 5, 16 bytes, same 4-byte record each | [DEC] |
| `0x18` | SETTING_FOR_TMR | R/W | countdown timer flag disabled. hour at 0, minute at 1, second at 2, state at 6 | [DEC] |
| `0x29` | SETTING_FOR_STW_TARGET_TIME | R/W | STW target time enabled. unit-slotted. Payload byte 0 = unit (0 or 1), then 16 bytes per unit | [DEC] |
| `0x2A` | SETTING_FOR_PROGRAM_TMR | R/W | program timer enabled. layout not recovered | [DEC][?] |
| `0x2D` | SETTING_FOR_EXERCISE | R/W | exercise setting enabled. layout not recovered for this family. Family 32 captures show BCD step goal, height and weight fields | [DEC][?][?] |

The alarm byte 1 constant reads `0x40` in family 32 captures [?]. It is unverified for family 13 [?].

## Connect sequence

### New connect handshake

This path runs when the watch is not yet stored on the phone. [DEC]

1. Service discovery completes. The sequence starts only if the primary service exists. [DEC]
2. If the connect carries the wait-on-first-write flag, the sequence sleeps 2000 ms before the first write. [DEC]
3. If the phone side waits for a connection result, it reads Tx Power Level and repeats the check after 3000 ms. [DEC]
4. Write `01 00` to the ALL_FEAT CCC descriptor to enable notifications. [DEC]
5. Write `01 00` to the multiple-all-features CCC descriptor when the watch exposes that characteristic. [DEC][?]
6. Read WATCH_NAME (`0x23`) by writing `[0x23]` to ALL_REQ. The response payload is the name with all zero bytes removed. [DEC]
7. Read BLE_FEATURES (`0x10`) by writing `[0x10]` to ALL_REQ. The connection kind is payload byte 7, unsigned. [DEC]
8. Kind gate. A new connect accepts only kinds 0, 1, 9 and 10. Any other kind fails with a kind-mismatch cause. [DEC]
9. A multi-connection restriction check can also fail the session when another watch is already connected. [DEC]
10. Write APP_INFO (`0x22`). The payload is 10 identifier bytes followed by OS byte `0x02`. [DEC]
11. The identifier comes from a persisted 20-hex-character random string parsed as hex pairs. [DEC]
12. The watch name and watch record are stored on the phone. This is skipped only for always-connect models. [DEC]
13. The sequence branches into the second half by connection kind. [DEC]

### Reconnect handshake

This path runs when the watch is already stored on the phone. [DEC]

1. Steps 1 to 5 of the new connect handshake run unchanged. [DEC]
2. Read APP_INFO (`0x22`). The read matches when the OS byte is `0x02` and the 10 identifier bytes equal the persisted identifier. [DEC]
3. A mismatch deletes the watch record and fails the session with an identifier-mismatch cause. [DEC]
4. Read BLE_FEATURES (`0x10`) and take the connection kind from payload byte 7. [DEC]
5. Run the watch-setting return check. It acts only on kind 5 and reports whether settings must go back to the watch. [DEC]
6. If the check requests a return, read BLE_FEATURES again before continuing. [DEC]
7. Write WATCH_NAME (`0x23`) with the stored name, at most 19 payload bytes for this family. [DEC]
8. Branch into the second half by connection kind. [DEC]

### Second half message chain

The second half is a message chain in which each completed step posts the next message. [DEC]

| Step | Trigger | Action | Mark |
|---|---|---|---|
| A | entry for kinds 0, 1, 5, 8, 9, 10 | read SETTING_FOR_BLE (`0x11`) | [DEC] |
| B | `0x11` read done | modify the payload and write it back to `0x11` | [DEC] |
| C | `0x11` write done, or direct entry for kinds 3 and 4 | analytics transfer branch | [DEC] |
| D | analytics done | kinds 0, 1, 3 run the exercise transfer (DRSP category `0x11`). Other kinds skip | [DEC] |
| E | exercise done or skipped, or direct entry for kind 128 | AirData update check, which reads `0x20` and `0x28` | [DEC] |
| F | AirData done | read DST_WATCH_STATE (`0x1D`) | [DEC] |
| G | `0x1D` read done | write `0x1D` back, read DST_SETTING (`0x1E`) twice, write `0x1E` units 0 and 1 | [DEC] |
| H | DST writes done | write CURRENT_TIME (`0x09`). Kinds 3 and 4 do not wait for the write response | [DEC] |
| I | time write done | kinds 3 and 4 finish with disconnect. Other kinds sleep 1000 ms and finish | [DEC] |

The SETTING_FOR_BLE modification at step B for this family: [DEC]

- Payload bytes 0 to 2 are set to 10, or 15 on phones that need the Qualcomm BT 5.0 correction. Byte 3 is set to 6. [DEC]
- Byte 4 bit 2 (iBeacon advertising) and bit 3 (disable-MTU-request) are cleared. [DEC]
- The auto-reconnect hour (payload byte 11) and minute (payload byte 12) are repaired when they read `0xFF` or `0xFE`. Defaults are hour 0 and minute 30. [DEC]
- A new connect always rewrites the hour byte. A reconnect only repairs the invalid markers. [DEC]
- Connection interval bytes (payload 5 to 8) are left unchanged because this family reads the interval instead of forcing it. [DEC]
- Every `0x11` write also shifts the auto-reconnect base time to avoid collisions with other stored watches. [DEC]

The analytics branch at step C: [DEC]

| Condition | Transfer |
|---|---|
| new connect (reset flag set) | category `0x05`, end-on-timeout (command `0x04`), forced |
| kinds 0 and 1 | category `0x05`, abort-on-timeout (command `0x03`), forced |
| kind 3 | category `0x05`, abort-on-timeout, skipped when already transferred today |
| all other kinds | no analytics transfer |

The DST write-back at step G: [DEC]

- The 14-byte `0x1D` payload is copied. Watch numbers at payload bytes 0 and 1 are set to 0 and 1. [DEC]
- The home city (u16le at payload 4) is replaced with the phone-side home city. The world city (payload 6) is kept. [DEC]
- Payload bytes 8, 10 and 12 are set to `0xFFFF`. [DEC]
- The DST state byte (payload 2) keeps bit 0 (DST on) and bit 1 (DST auto). This family does not use the bit 2 auto-replace variant. [DEC]
- DST_SETTING (`0x1E`) is then read twice (slot 0, slot 1) and written back for unit 0 (home) and unit 1 (world). [DEC]

## Connection kinds

The connection kind is BLE_FEATURES payload byte 7, read early in every session. [DEC]
It determines which second-half branch runs. [DEC]
A new connect accepts only kinds 0, 1, 9 and 10. All other kinds arrive through the reconnect path. [DEC]

| Kind | Name | New connect gate | Behaviour | Evidence |
| --- | --- | --- | --- | --- |
| 0 | pairing | accepted | full chain from step A. Analytics end-on-timeout. Exercise transfer | [DEC] |
| 1 | reconnect | accepted | full chain from step A. Analytics abort-on-timeout. Exercise transfer | [DEC] |
| 2 | find me | rejected | finishes immediately with the find-me result. No feature writes follow | [DEC] |
| 3 | automatic time | rejected | enters at step C. Analytics abort once per day. Exercise transfer. Time write without wait. Disconnect | [DEC] |
| 4 | get time | rejected | enters at step C. No analytics and no exercise. Time write without wait. Disconnect | [DEC] |
| 5 | return setting | rejected | watch-setting return check, then full chain from step A | [DEC] |
| 6 | STW reconnect | rejected | reads `0x2B`, writes back fixed bytes (16, 0, 32, 3, 48, 3, 0, 0, 88, 2), reads `0x2C`, finishes | [DEC] |
| 7 | location indicator | rejected | reads `0x35` and finishes. A preserved-location command rewrites the kind to -2 | [DEC] |
| 8 | mission log | rejected | enters at step A, then the standard chain | [DEC] |
| 9 | pairing, not part-time | accepted | full chain from step A. Not expected from this part-time family | [DEC][?] |
| 10 | reconnect, not part-time | accepted | full chain from step A. Not expected from this part-time family | [DEC][?] |
| 11 | find me, not part-time | rejected | waits for the service discovery manager setting message, then finishes | [DEC] |
| 17 | fish log | rejected | fish data transfer, then finishes. No fish capability exists in this family | [DEC][?] |
| 128 | reconnect after BLE update | rejected | enters at step E, then DST echo and time write | [DEC] |
| other | unknown | rejected | session fails with a kind-mismatch cause | [DEC] |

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
| `isEnableTmrSetting` | Disabled | [DEC] |
| `isEnableProgramTmrSetting` | Enabled | [DEC] |
| `isEnableExerciseSetting` | Enabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Enabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

Every row in both tables carries [DEC].

Enabled flags: [DEC]

| Flag | Effect |
|---|---|
| isEnableAlmSetting | alarm settings (`0x15`, `0x16`) |
| isUseOver2AlmSetting | splits alarms across `0x15` and `0x16` |
| isEnableExerciseSetting | exercise profile (`0x2D`) |
| isEnableProgramTmrSetting | program timer (`0x2A`) |
| isEnableStwTargetTimeSetting | STW target time (`0x29`) |
| isLimitedWatchName | 19-byte watch name limit |
| isNoCheckAirDataVersionDstId | skips the DST ID version check on AirData |
| isNoCheckTemperatureOnAirDataSequence | skips the temperature check on AirData |
| isNoPairing | suppresses auto-pairing during the `0x11` write |
| isPartTimeLink | part-time link session model |
| isSmpPairing | SMP bonding on new connect |
| isUseAirDataAllFile | all AirData file types |
| isUseAllFeatures | all-features tunnelling |
| isUseGoogleAnalyticsData | analytics data receive (category `0x05`) |
| isUseReadAndWriteSettingForBasicOnUpdateROM | preserves basic settings (`0x13`) across ROM updates |
| isUseReadConnectionInterval | reads the connection interval instead of forcing it |
| isUseSpecificateSettingForBLEValue | rewrites fixed `0x11` bytes on connect |
| isUseWatchSoft | watch software update channel |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | orders BLE firmware before watch software. No BLE firmware channel exists here |
| isEnabledBatteryDataOnGoogleAnalytics | true through the default branch |
| enableExtendConnectingServer | extended connecting server created |

Disabled flags: [DEC]

| Flag | Effect |
|---|---|
| isAlwaysNotifyAirDataStartReason | AirData start reason notification |
| isCheckBatteryLevelOnUpdateROM | battery level check on ROM update |
| isClearCurrentWatchNotificationList | notification list clear |
| isCountUpConnectingPeriodValue | connecting period counted up |
| isEnableAppControl | legacy control server |
| isEnableBTCustomDispSetting | BT custom display setting |
| isEnableCustomAlertSetting | custom alert setting |
| isEnableHeartRateMonitorSetting | heart rate monitor |
| isEnableHighPerformanceMode | high performance connection mode |
| isEnableMarkingNaviPointSetting | marking navi point setting |
| isEnableModeCustomizeSetting | mode customisation setting |
| isEnableModeCustomize2Setting | mode customisation 2 setting |
| isEnableModeCustomize3Setting | mode customisation 3 setting |
| isEnableNotificationManager | notification manager |
| isEnableNotificationManagerLanguageSetting | notification language setting |
| isEnableNotificationManagerTextSizeSetting | notification text size setting |
| isEnableNotificationMethodSetting | notification method setting |
| isEnableReminderSetting | reminder setting |
| isEnableRunMeasurementSetting | run measurement setting |
| isEnableRunModeFaceSetting | run mode face setting |
| isEnableTargetValueSetting | target value setting |
| isEnableTideData | tide data |
| isEnableTimerNameSetting | timer name setting |
| isEnableTmrSetting | countdown timer (`0x18`) |
| isEnableUserProfileSetting | user profile (`0x45`) |
| isHTDSTWatchStateAndDSTSettingWatch | home-time DST state variant |
| isLegacyDefaultAutoReconnectTime | legacy 05:00 auto-reconnect default |
| isMoveHandOnChangeDay | hand movement on day change |
| isNeedCheckBatteryLevelBeforeUpdate | battery check before update |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | flash erase check before watch software update |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | radio ID conversion for Hong Kong and Macau |
| isNeedCreateBond | bond creation outside the SMP flow |
| isNeedCurrentTimeDiff | time diff added to time writes |
| isNeedGetSerial | serial number read |
| isNeedPendingNotification | pending notification |
| isNeedReadQxCodeOnConfig | QX code read on config |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | step count rewrite on watch software update |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | last sector-end confirmation on DST update |
| isNothingToRewriteOnUpdateROM | nothing-to-rewrite shortcut on ROM update |
| isPairingInsteadOfLlsAl | pairing instead of link loss alert |
| isPartTimeLinkAndAlwaysConnect | always-connect variant |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | location read before DST write |
| isRequestConnectionPriorityOnConnect | connection priority request |
| isSendAnalyticsForAWS | analytics upload to cloud storage. This also forces isSendAWSFromUsageArea to false |
| isSpecialSupportForRandomAddress | random address support |
| isStartDiveDataReceiveOnConnected | dive data receive on connect |
| isStartQW3475LogReceiveOnConnected | log receive on connect, other module family |
| isStartQW3475WriteCEPDataOnConnected | CEP data write on connect, other module family |
| isStartQW3515LogReceiveOnConnected | log receive on connect, other module family |
| isStartQW3515WriteLLEDataOnConnected | LLE data write on connect, other module family |
| isStartQW3599LogReceiveOnConnected | log receive on connect, other module family |
| isStartQW5618LogReceiveOnConnected | log receive on connect, other module family |
| isStartQW5641LogReceiveOnConnected | log receive on connect, other module family |
| isTriggerEmailCheckFromWatch | email check trigger from the watch |
| isUseBleFirmAirData | BLE firmware AirData channel |
| isUseCEPData | CEP ephemeris data |
| isUseCasioFirm | Casio firmware channel |
| isUseCityNameOnDstSettings | city name on DST settings |
| isUseCityNameThreeLetterCode | three-letter city codes |
| isUseDisableMtuReqBitForBLEValue | sets the disable-MTU-request bit |
| isUseDstWatchStateAutoDstRep | DST auto-replace variant (state byte bit 2) |
| isUseLLEData | satellite ephemeris data |
| isUseLeapSecond | leap second information |
| isUseLocationAndRadioInformation | location and radio information (`0x24`) |
| isUseLocationAndRadioInformationOnHighAccuracy | high accuracy location mode |
| isUseMap | map data channel |
| isUseMultiple | multiple-packed all-features mode |
| isUseNordicBleFirmAirData | Nordic BLE firmware channel |
| isUseNotificationManagerServer | notification manager server |
| isUsePrimaryBattery | primary battery reporting |
| isUseReadAndWriteCityName | city name read and write (`0x1F`) |
| isUseReadAndWriteCityNameOnUpdateROM | city name preserved on ROM update |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | location data preserved on ROM update |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | BT custom display preserved on ROM update |
| isUseReadAndWriteSettingForSensor | sensor setting (`0x2F`) |
| isUseReadAndWriteSettingForUserProfile | user profile read and write |
| isUseReadAndWriteTideData | tide data read and write |
| isUseSTWOnExtendConnecting | STW on extended connecting |
| isUseScheduleTimerServer | schedule timer server |
| isUseShortConnectionInterval | short connection interval forced |
| isUseShortReadTxPower | short TxPower read |
| isUseSonyFirm | GPS chip firmware channel |
| isUseSotbWatchSoft | SOTB watch software variant |
| isUseStmWatchSoft | STM watch software variant |
| isUseSwimFirmAirData | swim firmware channel |
| isUseWT2City | world time 2 city variant |
| isUseWT5City | world time 5 city variant |
| isWorkSpeedServer | work speed server |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | time write on virtual server notification |
| skipDEXSequence | DEX sequence skip |

Related evaluated values: [DEC]

| Value | Result |
|---|---|
| time adjustment count | 4 per day, spaced 360 minutes from the base time |
| analytics data type | version 4, DRSP category `0x05`, expected size 28 bytes |
| DST data model number | 5501 |
| watch software model number | 5554 for GBA-800, BSA-B100 and GMA-B800. 3464 for GBD-800 and GMD-B800 |
| battery level thresholds | 255 (no threshold) for update checks |
| city list history size | 6 |

## Payload layouts

Payload offsets exclude the feature ID byte, so message byte = payload offset + 1. [DEC]
Multi-byte integers are little-endian unless stated. [DEC]

The CURRENT_TIME payload at step H is 10 bytes: [DEC]

| Payload offset | Size | Meaning |
| --- | --- | --- |
| 0 | 2 | year, little-endian |
| 2 | 1 | month, 1 to 12 |
| 3 | 1 | day of month |
| 4 | 1 | hour |
| 5 | 1 | minute |
| 6 | 1 | second |
| 7 | 1 | day of week, Monday 1 to Sunday 7 |
| 8 | 1 | fraction, milliseconds x 256 / 1000 |
| 9 | 1 | adjust reason, written as 1 by this sequence |

SETTING_FOR_BLE (`0x11`) payload layout: [DEC]

| Payload offset | Size | Meaning |
| --- | --- | --- |
| 0 to 2 | 3 | packed 2-bit alert action fields (0 display only, 1 sound, 2 vibration, 3 both) for call, mail, SNS, others, calendar, alarm. Connect overwrites with 10 or 15 |
| 3 | 1 | alarm and vibration field. Connect writes 6 |
| 4 | 1 | availability 2. Bit 2 iBeacon advertising, bit 3 disable-MTU-request. Connect clears both |
| 5 | 2 | connection interval LE16, units of 1.25 ms |
| 7 | 2 | slave latency LE16 |
| 9 | 1 | termination. 0 = terminate, 3 = terminate and advertise again |
| 10 | 1 | availability. Bit 6 confirmation, bit 7 confirmation data |
| 11 | 1 | auto-reconnect hour. Bits 0 to 6 hold the hour (0 to 23), bit 7 set means disabled. `0xFF` and `0xFE` are invalid markers |
| 12 | 1 | auto-reconnect minute (0 to 59), default 30 |
| 13 | 1 | connecting period, values 3, 5, 10, 60, 90, 120 |

## Bulk transfers

Exercise data receive uses DRSP category `0x11` and runs at step D for kinds 0, 1 and 3. [DEC]

1. Subscribe DRSP and CONVOY notifications with CCC `01 00` on `26eb0023-b012-49a8-b1f8-394fb2032b0f` and `26eb0024-b012-49a8-b1f8-394fb2032b0f`. [DEC]
2. Write the start transaction to DRSP. The packet is 5 bytes, command `0x00`, category `0x11`, length LE24 = 0. The watch announces the real length. [DEC]
3. The watch answers with a DRSP notification. Command is at byte 0, category at byte 1, total length LE24 at bytes 2 to 4, unit LE16 at bytes 5 to 6. [DEC]
4. Payload arrives as CONVOY notifications. The phone concatenates the blocks in arrival order. [DEC]
5. When the received byte count equals the announced length, the phone writes the end transaction (command `0x04`) and stores the data. [DEC]
6. On timeout the phone writes command `0x03` (abort) for this flow. A 2-byte CONVOY message `03 00` also cancels the transfer. [DEC]

Block encoding and CRC are unverified for this family. [?]
The phone-side receive path for category `0x11` applies no XOR transform and checks no CRC. Blocks are concatenated raw. [DEC]
The watch-side block encoding and any per-block CRC do not appear in the decompiled artifacts. [?]
Family 32 captures show a 400-byte step record for category `0x11` [?]. Whether family 13 uses the same record is unverified [?].
Exercise record layout for family 13 not recovered [?].

Analytics data receive uses DRSP category `0x05`, version 4, at step C. [DEC]

- The transport matches the exercise flow. The start packet carries expected length 28 (LE24). [DEC]
- A new connect uses end-on-timeout (command `0x04`), which clears the watch copy. Kinds 0, 1 and 3 use abort-on-timeout (command `0x03`). [DEC]
- Kind 3 transfers at most once per day. [DEC]
- The cloud upload path is gated off for this family by capability flags. [DEC]
- Analytics version 4 payload layout not recovered [?].

The AirData write flow runs at step E. [DEC]

- It reads VERSION_INFO (`0x20`) and WATCH_COND (`0x28`) and compares them with bundled data. [DEC]
- It writes DST city data (model number 5501) and watch software (model 5554 or 3464 by model) when the watch version is older. [DEC]
- It reads program timer (`0x2A`) and exercise setting (`0x2D`) before a watch software update and writes them back after. [DEC]
- No BLE firmware, map, GPS chip firmware or swim firmware channels exist for this family. [DEC]

The watch-setting return flow runs on kind 5 reconnects before the second half. [DEC]
It executes the AirData sequence against the watch settings and reports whether settings must be returned. [DEC]
The exact DRSP category bytes for this flow are not recovered. [?]

## Bond behaviour

SMP bonding runs because the family sets the SMP pairing flag. The phone starts Android bonding when not bonded. A bond failure ends the session. [DEC]

The family sets both the no-pairing flag and the SMP pairing flag. The no-pairing flag only suppresses auto-pairing during the `0x11` write, while SMP bonding runs on new connect. [DEC]

The capability matrix lists the bonding flags for all five models.

## Differences between models

Every capability flag evaluates identically for all five models, because the model comparisons use the family index. [DEC]

GBD-800 and GMD-B800 use watch software model number 3464 while GBA-800, BSA-B100 and GMA-B800 use 5554, despite sharing one handler. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

Every claim on this page comes from decompiled Casio software artifacts [DEC] unless marked [?] or [?].
No hardware capture was reviewed for these five models, so no family-13 layout carries [?].
Captures from other families appear only as cross-family references and are marked as such.

Family-13 hardware verification is outstanding for the exercise record, analytics payload, DRSP start packet, and `0x20`/`0x28` layouts [?].

### Quirks

- The decompiled DRSP write methods show an array clear directly after packet construction. Captures on other families show real command bytes on the wire, so treat the constructed layout as authoritative and verify on family-13 hardware. [?]
- The watch name input filter accepts only printable ASCII (0x20 to 0x7E) and limits the name to 19 bytes. [DEC]
- Auto-reconnect defaults are 00:30 with four adjustments per day (00:30, 06:30, 12:30, 18:30). The write path shifts the base to avoid collisions with other stored watches. [DEC]
- Battery level and temperature checks on update are disabled for this family. [DEC]

### Open questions

- The multiple-all-features CCC write runs only when the watch exposes those characteristics. Presence on family-13 watches is unconfirmed. [?]
- Kinds 9 to 14 and 17 belong to always-connect or specialised models. This part-time family is not expected to produce them. [?]
- The analytics payload (28 bytes, version 4) and the exercise record layout are not recovered from the decompiled artifacts. [?]
