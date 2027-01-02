# QW3452 family protocol map

## Scope

`QW3452Handler` handles 1 device entry at family index 14. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GPR_B1000` | `GPR-B1000` | 14 | 41 | [DEC] |

The handler extends the shared all-features base handler, so the first half of the connect sequence is common with families 36 and 37 and only the second half is family-specific [DEC].

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The table lists the services and characteristics this family's connect flow touches. The full discovered database on a real watch is unverified [?].

| Service | Service UUID | Characteristic | UUID | Operation | Evidence |
| --- | --- | --- | --- | --- | --- |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f | CURRENT_TIME | 00002a2b-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| Tx power | 00001804-0000-1000-8000-00805f9b34fb | Tx power level | 00002a07-0000-1000-8000-00805f9b34fb | read, wait-for-connection path only | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | written on ALL_FEAT and MULTIPLE_ALL_FEAT | value 01 00 enables notifications | phone to watch, write | [DEC] |

The multiple-packed channel exists in the GATT tables but this model's multiple flag is false, so the flow writes its CCC only when the watch exposes the characteristic and never packs multiple classes into one request [DEC][?].

### All-features tunnelling

The model flag for all-features tunnelling is set [DEC]. A read writes the opcode byte to ALL_REQ and the answer arrives as an ALL_FEAT notification with the same opcode at index 0. A write sends opcode plus payload to ALL_FEAT with at most 20 bytes total. A notification whose first byte is 0xFF signals an error with the status in byte 1. Requests are serialised on one queue with a 10 second timeout each [DEC]. The same tunnel mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes, both other families [HW: F-B100W][HW: GBD-200].

## Feature and opcode table

Operation uses R for read, W for write and N for notify. Payload offsets exclude the opcode byte.

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (1 = manual write from the connect flow) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | Alert bitfields at 0 to 2, value at 3, flags at 4, auto-reconnect hour at 11 (bit 7 set means disabled), auto-reconnect minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Layout shared with other all-features families, not decoded for this model [?] | [DEC][?] |
| 0x15 | ALM_1 | R/W | Alarm records, layout shared with other families, not decoded for this model [?] | [DEC][?] |
| 0x16 | ALM_2 | R/W | Alarm records, layout shared with other families, not decoded for this model [?] | [DEC][?] |
| 0x18 | TMR | R/W | Countdown timer, layout not decoded for this model [?] | [DEC][?] |
| 0x25 | LEAP_SECOND_INFORMATION | W | 6 bytes: current leap second at 0, next leap second at 1, next update year u16le at 2, next update month at 4, next update day at 5. Values come from bundled AirData | [DEC] |

### World time and DST

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 | [DEC] |
| 0x1F | CITY_NAME | R/W | City name access flag is true for this model. Layout not decoded here [?] | [DEC][?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | GPS position and radio data. High-accuracy flag is true for this model. Layout not decoded here [?] | [DEC][?] |

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Bytes 0 to 6 opaque, byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (value 2). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes, UTF-8, zero-padded | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1 means data wanted), MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 | [DEC] |
| 0x2F | SETTING_FOR_SENSOR | R/W | Sensor setting access flag is true for this model. Layout not decoded here [?] | [DEC][?] |

### Features this family does not use

The capability flags gate out the notification manager, heart rate, reminders, the user-profile feature 0x45, tide data, swim data, mode customisation, exercise profile, program timer, stopwatch target time and the multiple-packed transport [DEC].

## Connect sequence

### First half, new connect

1. Service check on 26eb000d-b012-49a8-b1f8-394fb2032b0f [DEC].
2. Optional 2000 ms wait when the wait-on-first-write flag is set. When the connection layer reports a wait-for-connection state, the flow reads the tx power level instead and rechecks after 3000 ms [DEC].
3. Write the ALL_FEAT CCC with value 01 00 [DEC].
4. Write the MULTIPLE_ALL_FEAT CCC. The step completes without a write when the watch lacks the characteristic [DEC].
5. Read WATCH_NAME, opcode 0x23 [DEC].
6. Read BLE_FEATURES, opcode 0x10. The connection kind is payload byte 7 [DEC].
7. New connections accept kinds 0, 1, 9 and 10. Any other kind fails with a kind mismatch [DEC].
8. The SMP pairing flag is false for this model, so the flow sets the usage-statistics reset flag and writes APP_INFO directly: opcode 0x22 followed by 10 persistent random identifier bytes and one OS byte with value 0x02 [DEC].
9. The watch name is saved and the flow dispatches to the second half by kind [DEC].

### First half, reconnect

A registered watch takes a different first half [DEC].

1. Write both CCCs as above [DEC].
2. Read APP_INFO, opcode 0x22, and compare the identifier against the stored value. A mismatch deletes the watch record and aborts [DEC].
3. Read BLE_FEATURES for the connection kind [DEC].
4. Run the AirData watch-setting check, which decides whether settings must return to the watch [DEC].
5. When a settings return is pending, read BLE_FEATURES again, then write WATCH_NAME with the stored name. Otherwise write WATCH_NAME directly. Kind 128 skips the name write [DEC].
6. Dispatch to the second half by kind [DEC].

### Second half, ordered steps

Kinds 0, 1, 5, 9 and 10 enter at step 1. Kinds 3 and 4 enter at step 2. Kind 128 enters at step 5 [DEC].

1. Read BLE_SETTINGS, opcode 0x11, modify the payload, write it back. The modifications for this model are listed in the payload layouts section below [DEC].
2. Read MODULE_ID, opcode 0x26. The payload is stored as the module identifier hex string. The serial-number request that follows is a no-op because the serial flag is false [DEC].
3. Kinds 0, 1 and 5 only: read WATCH_COND, opcode 0x28, and store the battery level from payload byte 0. All other kinds skip to step 5 [DEC].
4. When the data-transmit-on-connection setting is on, run the log and point memory transfer. Otherwise skip [DEC].
5. Run the AirData update sequence against bundled DST and firmware data [DEC].
6. Kind 3 only: write the CEP ephemeris data, then run the log and point memory transfer without force [DEC].
7. Write LEAP_SECOND_INFORMATION, opcode 0x25. The flag is true for this model, so the write happens on every path that reaches this step [DEC].
8. Read DST_WATCH_STATE, opcode 0x1D, then write the DST watch state values back with the bundled city and DST data applied [DEC].
9. Write CURRENT_TIME, opcode 0x09, with the 10-byte time payload and reason byte 0x01. Kinds 3 and 4 use the no-wait-response variant, other kinds wait for the write response [DEC].
10. Kinds 3 and 4 end the session with a disconnect status. Other kinds sleep 1000 ms and then finish [DEC].

## Connection kinds

The connection kind is payload byte 7 of BLE_FEATURES, opcode 0x10 [DEC]. New connections accept kinds 0, 1, 9 and 10, and any other kind fails with a kind mismatch [DEC].

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second-half entry | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | step 1 | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | step 1 | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | step 2 | disconnect after time write | [DEC] |
| 4 | Get time | rejected | step 2 | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | step 1 | 1000 ms wait | [DEC] |
| 9 | Pairing, no part-time link | accepted | step 1 | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted | step 1 | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | step 5 | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared base handler. No capability flag for those features is set for this model, so these kinds should not occur [DEC][?].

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
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Enabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

One model exists in this family, so each flag has a single evaluated value. All evaluations come from the per-model capability flags in the decompiled artifacts [DEC].

### Feature flags for settings

| Flag | Value | Marks |
|---|---|---|
| isEnableAlmSetting | true | [DEC] |
| isUseOver2AlmSetting | true | [DEC] |
| isEnableTmrSetting | true | [DEC] |
| isEnableStwTargetTimeSetting | false | [DEC] |
| isEnableProgramTmrSetting | false | [DEC] |
| isEnableTimerNameSetting | false | [DEC] |
| isEnableExerciseSetting | false | [DEC] |
| isEnableTideData | false | [DEC] |
| isEnableReminderSetting | false | [DEC] |
| isEnableRunModeFaceSetting | false | [DEC] |
| isEnableCustomAlertSetting | false | [DEC] |
| isEnableRunMeasurementSetting | false | [DEC] |
| isEnableHeartRateMonitorSetting | false | [DEC] |
| isEnableNotificationMethodSetting | false | [DEC] |
| isEnableNotificationManager | false | [DEC] |
| isEnableNotificationManagerLanguageSetting | false | [DEC] |
| isEnableNotificationManagerTextSizeSetting | false | [DEC] |
| isEnableTargetValueSetting | false | [DEC] |
| isEnableUserProfileSetting | false | [DEC] |
| isEnableMarkingNaviPointSetting | false | [DEC] |
| isEnableModeCustomizeSetting | false | [DEC] |
| isEnableModeCustomize2Setting | false | [DEC] |
| isEnableModeCustomize3Setting | false | [DEC] |
| isEnableBTCustomDispSetting | false | [DEC] |
| isUseReadAndWriteCityName | true | [DEC] |
| isUseReadAndWriteSettingForSensor | true | [DEC] |
| isUseReadAndWriteSettingForUserProfile | false | [DEC] |
| isUseReadAndWriteTideData | false | [DEC] |

### World time and location flags

| Flag | Value | Marks |
|---|---|---|
| isUseWT5City | false | [DEC] |
| isUseWT2City | false | [DEC] |
| isUseCityNameThreeLetterCode | false | [DEC] |
| isUseCityNameOnDstSettings | false | [DEC] |
| isUseLocationAndRadioInformation | true | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | false | [DEC] |
| isUseLocationAndRadioInformationOnHighAccuracy | true | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | false | [DEC] |
| getTzLibDstIdConvertAddress | QW5501 address variant | [DEC] |

### Transport and connection flags

| Flag | Value | Marks |
|---|---|---|
| isUseAllFeatures | true | [DEC] |
| isUseMultiple | false | [DEC] |
| isPartTimeLink | true | [DEC] |
| isPartTimeLinkAndAlwaysConnect | false | [DEC] |
| isNoPairing | true | [DEC] |
| isLimitedWatchName | true | [DEC] |
| isUseReadConnectionInterval | true | [DEC] |
| isUseShortConnectionInterval | false | [DEC] |
| isUseSpecificateSettingForBLEValue | true | [DEC] |
| isUseDisableMtuReqBitForBLEValue | false | [DEC] |
| isLegacyDefaultAutoReconnectTime | false | [DEC] |
| isCountUpConnectingPeriodValue | false | [DEC] |
| isUseShortReadTxPower | false | [DEC] |
| isTriggerEmailCheckFromWatch | false | [DEC] |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | false | [DEC] |
| enableExtendConnectingServer | true | [DEC] |
| isUseSTWOnExtendConnecting | false | [DEC] |
| isMoveHandOnChangeDay | false | [DEC] |
| isRequestConnectionPriorityOnConnect | false | [DEC] |
| isSpecialSupportForRandomAddress | false | [DEC] |
| isEnableHighPerformanceMode | false | [DEC] |
| isWorkSpeedServer | false | [DEC] |
| isEnableAppControl | false | [DEC] |
| isUseNotificationManagerServer | false | [DEC] |
| isUseScheduleTimerServer | false | [DEC] |
| isNeedCurrentTimeDiff | true | [DEC] |
| isUseDstWatchStateAutoDstRep | false | [DEC] |

The current-time-diff flag is true for this model alone among the four families in this batch. It adds a stored time correction offset to time writes [DEC][?].

### Update and firmware flags

| Flag | Value | Marks |
|---|---|---|
| isUseAirDataAllFile | true | [DEC] |
| isUseWatchSoft | true | [DEC] |
| isUseSotbWatchSoft | false | [DEC] |
| isUseStmWatchSoft | false | [DEC] |
| isUseBleFirmAirData | false | [DEC] |
| isUseNordicBleFirmAirData | false | [DEC] |
| isUseSwimFirmAirData | false | [DEC] |
| isUseMap | true | [DEC] |
| isUseSonyFirm | true | [DEC] |
| isUseCasioFirm | true | [DEC] |
| isUseLeapSecond | true | [DEC] |
| isUseCEPData | true | [DEC] |
| isUseLLEData | false | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | true | [DEC] |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | false | [DEC] |
| isNeedCheckBatteryLevelBeforeUpdate | false | [DEC] |
| isCheckBatteryLevelOnUpdateROM | false | [DEC] |
| isNoCheckTemperatureOnAirDataSequence | false | [DEC] |
| isNoCheckAirDataVersionDstId | false | [DEC] |
| isAlwaysNotifyAirDataStartReason | false | [DEC] |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | false | [DEC] |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | false | [DEC] |
| isNothingToRewriteOnUpdateROM | false | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | true | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | false | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | true | [DEC] |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | false | [DEC] |
| isUsePrimaryBattery | false | [DEC] |
| isNeedReadQxCodeOnConfig | false | [DEC] |
| skipDEXSequence | false | [DEC] |

### Log and transfer flags

| Flag | Value | Marks |
|---|---|---|
| isUseGoogleAnalyticsData | true | [DEC] |
| isStartQW3475LogReceiveOnConnected | false | [DEC] |
| isStartQW3475WriteCEPDataOnConnected | false | [DEC] |
| isStartQW3515WriteLLEDataOnConnected | false | [DEC] |
| isStartQW5618LogReceiveOnConnected | false | [DEC] |
| isStartDiveDataReceiveOnConnected | false | [DEC] |
| isStartQW5641LogReceiveOnConnected | false | [DEC] |
| isStartQW3515LogReceiveOnConnected | false | [DEC] |
| isStartQW3599LogReceiveOnConnected | false | [DEC] |
| isClearCurrentWatchNotificationList | false | [DEC] |
| isNeedPendingNotification | false | [DEC] |
| isSendAnalyticsForAWS | false | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | true | [DEC] |
| isNeedGetSerial | false | [DEC] |

### Bond flags

| Flag | Value | Marks |
|---|---|---|
| isSmpPairing | false | [DEC] |
| isNeedCreateBond | false | [DEC] |
| isPairingInsteadOfLlsAl | false | [DEC] |

### Flag values

| Method | Value for this model | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 5 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 3, DRSP category 0x05, expected size 272 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "3452" | [DEC] |
| getMapFileNameForAirDataServer | "2X" | [DEC] |
| getMapModelNumForAirDataServer | "3452" | [DEC] |
| getGpsLsiNameForAirDataServer | "5603f" | [DEC] |
| getSonyFirmFileNameForAirDataServer | "02" | [DEC] |
| getCasioFirmFileNameForAirDataServer | "02" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00", the invalid-model fallback | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getServiceSize | -1, the default | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | false | [DEC] |

## Payload layouts

Offset convention: feature message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

On connect the client rewrites BLE_SETTINGS as follows [DEC]. Payload bytes 0 to 2 are set to 0x0A, or to 0x0F when the Qualcomm BT5.0 correction applies. Payload byte 3 is set to 0x06. Payload byte 4 clears bit 0x04 and clears bit 0x08, because the all-file AirData flag is true and the MTU-request-disable flag is false. Invalid auto-reconnect hour or minute values at payload offsets 11 and 12 are replaced with the default 00:30, and the hour bit 7 acts as the schedule disable flag. The connection-interval bytes stay unchanged because the read-connection-interval flag is true [DEC].

The DST layouts in the feature and opcode table match the shared all-features layout documented with hardware captures in the qw3552 family map (trrrst-watch project, F-B100W) [HW: F-B100W]. Whether this model's firmware uses the identical layout is unverified [?].

## Bulk transfers

Bulk data moves through the DRSP control characteristic 26eb0023-b012-49a8-b1f8-394fb2032b0f and the CONVOY data characteristic 26eb0024-b012-49a8-b1f8-394fb2032b0f [DEC].

The DRSP request packet from the phone is 5 bytes: command at 0 (0 = start, 3 = abort, 4 = end and commit), category at 1, length u24le at 2 to 4 [DEC]. The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4 and unit u16le at 5 to 6 [DEC]. CONVOY notifications carry raw payload blocks which the receiver concatenates until the announced length arrives [DEC]. A two-byte CONVOY notification with bytes 03 00 cancels the transfer [DEC]. The DRSP write timeout sits at 20 seconds [DEC]. The same mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes [HW: F-B100W][HW: GBD-200]. No CRC check appears in the decompiled receive path for the transfer types this family uses [DEC][?].

### Transfers this family runs

| Transfer | DRSP category | When | Evidence |
| --- | --- | --- | --- |
| Log and point memory | not recovered [?] | after the WATCH_COND read when the data-transmit setting is on, and after the CEP write on kind 3 | [DEC][?] |
| CEP ephemeris data | not recovered [?] | kind 3 only, phone to watch direction | [DEC][?] |
| Usage statistics, version 3 layout | 0x05 | type exists in the table but this handler starts no transfer [?] | [DEC][?] |

The CEP write goes phone to watch through the data writer with bundled ephemeris files [DEC]. The log and point memory receive runs once per day at most when not forced, and the setting gate can disable it [DEC]. Neither payload layout is recovered from the artifacts [?].

## Bond behaviour

All bonding flags evaluate false for this model: no SMP pairing request, no bond creation, no pairing-instead-of-link-loss behaviour [DEC]. The first half writes APP_INFO directly after the connection-kind read [DEC]. Whether a real watch demands bonding at the system level is unverified [?].

## Differences between models

The family has one model, so there are no intra-family differences. Dispatch case 41 is the only case that selects QW3452Handler [DEC]. The closest relatives by capability profile are the family 22 GPS models, which share the map, GPS firmware and leap second flags but use a different handler [DEC].

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

[?] items: every payload layout marked not decoded above, the MODULE_ID value, the battery raw scale, the log and point memory transfer category and layout, the CEP data category and content, whether the usage-statistics transfer ever runs on this model, whether kinds 6, 7, 8, 11 and 17 can occur, and whether a real watch demands bonding.

### Open questions

1. The BASIC (0x13), ALM_1 (0x15), ALM_2 (0x16) and TMR (0x18) payload layouts are not decoded for this model [?].
2. The CITY_NAME (0x1F), LOCATION_AND_RADIO_INFORMATION (0x24) and SETTING_FOR_SENSOR (0x2F) layouts are not decoded here [?].
3. The log and point memory transfer category and payload layout are not recovered [?].
4. The CEP ephemeris data category and file content are not recovered [?].
5. The current-time-diff flag adds a correction offset to time writes, but the offset source and size are not recovered [?].
6. The battery raw scale to percent mapping is unknown, with only the threshold value 5 known [?].
