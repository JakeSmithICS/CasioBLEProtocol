# QW3590 family protocol map

## Scope

Family index 36 covers one model, DW_GH5600, with advertised contain-name "DW-GH5600". The dispatch mapping routes switch case 138 to the handler QW3590Handler [DEC]. The handler extends the shared all-features base handler, so the first half of the connect sequence is common with families 14 and 37 and only the second half is family-specific [DEC].

Offset convention: feature message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

| Model enum | Advertised contain-name | Family index | Handler switch case | Marks |
|---|---|---|---|---|
| DW_GH5600 | DW-GH5600 | 36 | 138 | [DEC] |

The advertised name carries the prefix "CASIO " before the contain-name, giving "CASIO DW-GH5600" [DEC]. The model sits in the same hardware generation as the family 22 models GBD-H2000, DW-H5600, GM-H5600, GPR-H1000 and GBX-H5600: many capability flags list those models together with DW_GH5600 by name [DEC]. The model is an always-connect GPS watch with lifelog, swim and notification-manager support [DEC].

## GATT services and characteristics

The table lists the services and characteristics this family's connect flow touches. The full discovered database on a real watch is unverified [?].

| Service | Service UUID | Characteristic | Characteristic UUID | Direction | Marks |
|---|---|---|---|---|---|
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f | CURRENT_TIME | 00002a2b-0000-1000-8000-00805f9b34fb | phone to watch, write | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | written on ALL_FEAT and MULTIPLE_ALL_FEAT | value 01 00 enables notifications | phone to watch, write | [DEC] |

The multiple-packed flag is true for this model, so the multiple channel activates when its CCC is written and the negotiated MTU is at least 185 bytes [DEC].

### All-features tunnelling

The model flag for all-features tunnelling is set [DEC]. A read writes the opcode byte to ALL_REQ and the answer arrives as an ALL_FEAT notification with the same opcode at index 0. A write sends opcode plus payload to ALL_FEAT with at most 20 bytes total. A notification whose first byte is 0xFF signals an error with the status in byte 1. Requests are serialised on one queue with a 10 second timeout each [DEC]. The multiple-packed variant packs several class reads into one request on MULTIPLE_ALL_REQ: byte 0 holds the request count, then each entry holds a class byte followed by its option bytes, with a 0x00 placeholder when no option exists [DEC]. The same tunnel mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes, both other families [HW].

One pairing-related quirk exists in the CCC step: on Android 12 and later, models with the Nordic BLE firmware flag skip the ALL_FEAT CCC write unless the watch is already bonded [DEC]. This model carries that flag, so the skip applies to it [DEC].

## Feature and opcode table

Dir uses R for read, W for write and N for notify. Payload offsets exclude the opcode byte.

### Time and settings

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (1 = manual write from the connect flow) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | Alert bitfields at 0 to 2, value at 3, flags at 4, auto-reconnect hour at 11 (bit 7 set means disabled), auto-reconnect minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Layout shared with other all-features families, not decoded for this model [?] | [DEC][?] |
| 0x15 | ALM_1 | R/W | Alarm records, layout not decoded for this model [?] | [DEC][?] |
| 0x16 | ALM_2 | R/W | Alarm records, layout not decoded for this model [?] | [DEC][?] |
| 0x2A | SETTING_FOR_PROGRAM_TMR | R/W | Program timer, flag is true. Layout not decoded [?] | [DEC][?] |
| 0x39 | CURRENT_TIME_MANAGER | R/W | One command byte. Read on kinds 13 and 14 to run the always-connect time update | [DEC] |
| 0x44 | TIMER_NAME | R/W | Timer name, flag is true. Layout not decoded [?] | [DEC][?] |
| 0x3A | CONNECTION_PARAMETER_MANAGER | R/W | Connection parameters. On connect the client sets payload bytes 7 and 8 to 0xDC and 0x05, a supervision timeout of 1500 units or 15 seconds, unless a preference override applies | [DEC] |
| 0x3B | ADVERTISE_PARAMETER_MANAGER | R/W | Advertise parameters. Read and written back unchanged on kinds 9 and 10 unless a preference override applies | [DEC] |

On connect the client rewrites BLE_SETTINGS as follows [DEC]. The always-connect flag is true for this model, so the write skips payload bytes 0 to 3 and the auto-reconnect replacement. Payload byte 4 clears bit 0x04 and clears bit 0x08, because the all-file AirData flag is true and the MTU-request-disable flag is false. The connection-interval bytes stay unchanged because the read-connection-interval flag is true [DEC].

### World time and DST

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 | [DEC] |
| 0x1F | CITY_NAME | R/W | City name access flag is true. Layout not decoded here [?] | [DEC][?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | GPS position and radio data. Layout not decoded here [?] | [DEC][?] |

The DST layouts above match the shared all-features layout documented with hardware captures in the qw3552 family map (trrrst-watch project, F-B100W) [HW]. Whether this model's firmware uses the identical layout is unverified [?].

### Identity and status

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x10 | BLE_FEATURES | R | Bytes 0 to 6 opaque, byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (value 2). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes, UTF-8, zero-padded | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1 means data wanted), MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 | [DEC] |
| 0x2F | SETTING_FOR_SENSOR | R/W | Sensor setting access flag is true. Layout not decoded here [?] | [DEC][?] |
| 0x45 | SETTING_FOR_USER_PROFILE | R/W | User profile access flag is true. Layout not decoded here [?] | [DEC][?] |
| 0x3D | NOTIFICATION_MANAGER | R/W | Notification manager flag is true. Layout not decoded here [?] | [DEC][?] |
| 0x46 | SETTING_FOR_MARKING_NAVI_POINT | R/W | Marking navi point flag is true. Layout not decoded here [?] | [DEC][?] |

### Features this family does not use

The capability flags gate out the heart-rate monitor, tide data, swim data access, exercise profile, stopwatch target time, mode customisation, the schedule-timer server and the leap-second write [DEC]. The tide return step in the connect flow is present in the handler but is a no-op because the tide flag is false [DEC].

## Connect sequence

### First half, new connect

1. Service check on 26eb000d-b012-49a8-b1f8-394fb2032b0f [DEC].
2. Optional 2000 ms wait when the wait-on-first-write flag is set. When the connection layer reports a wait-for-connection state, the flow reads the tx power level instead and rechecks after 3000 ms [DEC].
3. Write the ALL_FEAT CCC with value 01 00, subject to the bonded-skip quirk above [DEC].
4. Write the MULTIPLE_ALL_FEAT CCC [DEC].
5. Read WATCH_NAME, opcode 0x23 [DEC].
6. Read BLE_FEATURES, opcode 0x10. The connection kind is payload byte 7 [DEC].
7. New connections accept kinds 0, 1, 9 and 10. Any other kind fails with a kind mismatch [DEC].
8. The SMP pairing flag is false for this model, so the flow sets the usage-statistics reset flag and writes APP_INFO directly: opcode 0x22 followed by 10 persistent random identifier bytes and one OS byte with value 0x02 [DEC]. A separate create-bond flag is true for this model and acts in the connection client layer rather than in this handler [DEC][?].
9. The watch name is saved only when the model is not an always-connect model. This model is always-connect, so the save is skipped [DEC].
10. Dispatch to the second half by kind [DEC].

### First half, reconnect

A registered watch takes a different first half [DEC].

1. Write both CCCs as above [DEC].
2. Read APP_INFO, opcode 0x22, and compare the identifier against the stored value. A mismatch deletes the watch record and aborts [DEC].
3. Read BLE_FEATURES for the connection kind [DEC]. A multi-connection restriction can downgrade the session to a time-adjust-only run, which sets the disconnect-on-write flag [DEC].
4. Run the AirData watch-setting check, which decides whether settings must return to the watch [DEC].
5. When a settings return is pending, read BLE_FEATURES again, then write WATCH_NAME with the stored name. Otherwise write WATCH_NAME directly. Kind 128 skips the name write [DEC].
6. Dispatch to the second half by kind [DEC].

### Second half, ordered steps

Kinds 0, 1, 5, 9 and 10 enter at step 1. Kinds 3 and 4 enter at step 3. Kind 128 enters at step 6 [DEC].

1. Read BLE_SETTINGS, opcode 0x11, modify the payload, write it back. The modifications for this model are listed in the feature table below [DEC].
2. Kinds 9 and 10 only: read ADVERTISE_PARAMETER_MANAGER, opcode 0x3B, write it back, then read CONNECTION_PARAMETER_MANAGER, opcode 0x3A, modify it and write it back [DEC].
3. Read MODULE_ID, opcode 0x26. The payload is stored as the module identifier hex string. The serial-number request that follows is a no-op because the serial flag is false [DEC].
4. Kinds 3 and 4 skip this step. All other kinds read WATCH_COND, opcode 0x28, and store the battery level from payload byte 0 [DEC].
5. Run the AirData update sequence against bundled DST and firmware data [DEC].
6. Kinds 13 and 14 only: read CURRENT_TIME_MANAGER, opcode 0x39, and run the always-connect time update through the time adjustment server. All other kinds read DST_WATCH_STATE, opcode 0x1D [DEC].
7. Write the DST watch state values back with the bundled city and DST data applied [DEC].
8. Write CURRENT_TIME, opcode 0x09, with the 10-byte time payload and reason byte 0x01. Kinds 3 and 4 use the no-wait-response variant, other kinds wait for the write response [DEC].
9. When a settings return is pending, run the return steps for rewrite-step-count data and tide data. Both are no-ops for this model because their flags are false [DEC].
10. When the disconnect-on-write flag is set, the session ends with a disconnect status. Otherwise kinds 9, 10, 12 and 128 read WATCH_COND a second time, and all other kinds finish [DEC].
11. The second WATCH_COND read finishes the session. Kind 128 then runs the service-discovery-manager finish step, which sets the pending-notification state for this model [DEC].

## Connection kinds

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second half entry | Session end | Marks |
|---|---|---|---|---|---|
| 0 | Pairing | accepted | step 1 | finish after time write | [DEC] |
| 1 | Reconnect | accepted | step 1 | finish after time write | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | step 3 | disconnect after time write | [DEC] |
| 4 | Get time | rejected | step 3 | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | step 1 | finish after time write | [DEC] |
| 9 | Pairing, no part-time link | accepted | step 1 with parameter managers | second WATCH_COND read | [DEC] |
| 10 | Reconnect, no part-time link | accepted | step 1 with parameter managers | second WATCH_COND read | [DEC] |
| 13 | GPS lifelog write | rejected | step 6 time update | finish | [DEC][?] |
| 14 | GPS lifelog write | rejected | step 6 time update | finish | [DEC][?] |
| 128 | Reconnect after BLE update | rejected | step 6 | second WATCH_COND read, then service-discovery finish | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks in the shared base handler [DEC]. Kinds 13 and 14 route to the always-connect time update in this handler, and the connection server layer writes GPS lifelog data for them because the lifelog write flag is true [DEC][?].

## Capability matrix

One model exists in this family, so each flag has a single evaluated value. All evaluations come from the per-model capability flags in the decompiled artifacts [DEC].

### Feature flags for settings

| Flag | Value | Marks |
|---|---|---|
| isEnableAlmSetting | true | [DEC] |
| isUseOver2AlmSetting | true | [DEC] |
| isEnableTmrSetting | false | [DEC] |
| isEnableStwTargetTimeSetting | false | [DEC] |
| isEnableProgramTmrSetting | true | [DEC] |
| isEnableTimerNameSetting | true | [DEC] |
| isEnableExerciseSetting | false | [DEC] |
| isEnableTideData | false | [DEC] |
| isEnableReminderSetting | false | [DEC] |
| isEnableRunModeFaceSetting | true | [DEC] |
| isEnableCustomAlertSetting | true | [DEC] |
| isEnableRunMeasurementSetting | true | [DEC] |
| isEnableHeartRateMonitorSetting | false | [DEC] |
| isEnableNotificationMethodSetting | true | [DEC] |
| isEnableNotificationManager | true | [DEC] |
| isEnableNotificationManagerLanguageSetting | true | [DEC] |
| isEnableNotificationManagerTextSizeSetting | true | [DEC] |
| isEnableTargetValueSetting | true | [DEC] |
| isEnableUserProfileSetting | true | [DEC] |
| isEnableMarkingNaviPointSetting | true | [DEC] |
| isEnableModeCustomizeSetting | false | [DEC] |
| isEnableModeCustomize2Setting | false | [DEC] |
| isEnableModeCustomize3Setting | false | [DEC] |
| isEnableBTCustomDispSetting | false | [DEC] |
| isUseReadAndWriteCityName | true | [DEC] |
| isUseReadAndWriteSettingForSensor | true | [DEC] |
| isUseReadAndWriteSettingForUserProfile | true | [DEC] |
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
| isUseLocationAndRadioInformationOnHighAccuracy | false | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | false | [DEC] |
| getTzLibDstIdConvertAddress | QW5501 address variant | [DEC] |

### Transport and connection flags

| Flag | Value | Marks |
|---|---|---|
| isUseAllFeatures | true | [DEC] |
| isUseMultiple | true | [DEC] |
| isPartTimeLink | true | [DEC] |
| isPartTimeLinkAndAlwaysConnect | true | [DEC] |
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
| enableExtendConnectingServer | false | [DEC] |
| isUseSTWOnExtendConnecting | false | [DEC] |
| isMoveHandOnChangeDay | false | [DEC] |
| isRequestConnectionPriorityOnConnect | false | [DEC] |
| isSpecialSupportForRandomAddress | false | [DEC] |
| isEnableHighPerformanceMode | false | [DEC] |
| isWorkSpeedServer | false | [DEC] |
| isEnableAppControl | false | [DEC] |
| isUseNotificationManagerServer | true | [DEC] |
| isUseScheduleTimerServer | false | [DEC] |
| isNeedCurrentTimeDiff | false | [DEC] |
| isUseDstWatchStateAutoDstRep | false | [DEC] |

The extended-connect server flag is false because the always-connect flag is true: the model stays connected and does not need the extended reconnect handling [DEC].

### Update and firmware flags

| Flag | Value | Marks |
|---|---|---|
| isUseAirDataAllFile | true | [DEC] |
| isUseWatchSoft | false | [DEC] |
| isUseSotbWatchSoft | true | [DEC] |
| isUseStmWatchSoft | true | [DEC] |
| isUseBleFirmAirData | false | [DEC] |
| isUseNordicBleFirmAirData | true | [DEC] |
| isUseSwimFirmAirData | true | [DEC] |
| isUseMap | true | [DEC] |
| isUseSonyFirm | true | [DEC] |
| isUseCasioFirm | false | [DEC] |
| isUseLeapSecond | false | [DEC] |
| isUseCEPData | false | [DEC] |
| isUseLLEData | true | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | false | [DEC] |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | false | [DEC] |
| isNeedCheckBatteryLevelBeforeUpdate | true | [DEC] |
| isCheckBatteryLevelOnUpdateROM | false | [DEC] |
| isNoCheckTemperatureOnAirDataSequence | false | [DEC] |
| isNoCheckAirDataVersionDstId | false | [DEC] |
| isAlwaysNotifyAirDataStartReason | true | [DEC] |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | false | [DEC] |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | true | [DEC] |
| isNothingToRewriteOnUpdateROM | true | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | true | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | false | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | true | [DEC] |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | false | [DEC] |
| isUsePrimaryBattery | false | [DEC] |
| isNeedReadQxCodeOnConfig | false | [DEC] |
| skipDEXSequence | false | [DEC] |

The model carries both watch-software channels, SOTB and STM, and the generic watch-software flag is false because the update flow selects between those two channels instead [DEC]. The Nordic BLE firmware channel replaces the Dialog BLE firmware channel used by most other models [DEC].

### Log and transfer flags

| Flag | Value | Marks |
|---|---|---|
| isUseGoogleAnalyticsData | true | [DEC] |
| isStartQW3475LogReceiveOnConnected | false | [DEC] |
| isStartQW3475WriteCEPDataOnConnected | false | [DEC] |
| isStartQW3515WriteLLEDataOnConnected | true | [DEC] |
| isStartQW5618LogReceiveOnConnected | false | [DEC] |
| isStartDiveDataReceiveOnConnected | false | [DEC] |
| isStartQW5641LogReceiveOnConnected | false | [DEC] |
| isStartQW3515LogReceiveOnConnected | true | [DEC] |
| isStartQW3599LogReceiveOnConnected | false | [DEC] |
| isClearCurrentWatchNotificationList | true | [DEC] |
| isNeedPendingNotification | true | [DEC] |
| isSendAnalyticsForAWS | false | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | true | [DEC] |
| isNeedGetSerial | false | [DEC] |

The lifelog flags route this model to the QW3515-generation log and lifelog receivers in the connection server layer, not in the handler message flow [DEC]. The pending-notification flag makes the service-discovery finish step set a disable-during-lifelog state [DEC].

### Bond flags

| Flag | Value | Marks |
|---|---|---|
| isSmpPairing | false | [DEC] |
| isNeedCreateBond | true | [DEC] |
| isPairingInsteadOfLlsAl | false | [DEC] |

### Flag values

| Method | Value for this model | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 4 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 3, DRSP category 0x05, expected size 272 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getSotbWatchSoftModelNumForAirDataServer | "3515" | [DEC] |
| getStmWatchSoftModelNumForAirDataServer | "3515" | [DEC] |
| getMapFileNameForAirDataServer | "2X" | [DEC] |
| getMapModelNumForAirDataServer | "3515" | [DEC] |
| getGpsLsiNameForAirDataServer | "5610f" | [DEC] |
| getSonyFirmFileNameForAirDataServer | "04" | [DEC] |
| getCasioFirmFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03-3475" | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | [DEC] |
| getNordicBleFirmModelNumForAirDataServer | "3515" | [DEC] |
| getSwimFirmVendorNameForAirDataServer | "bosch" | [DEC] |
| getSwimFirmModelNumForAirDataServer | "3515" | [DEC] |
| getServiceSize | -1, the default | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | false | [DEC] |

The generic watch-software model number falls through to the invalid fallback because the update flow uses the SOTB and STM table entries instead [DEC].

## Payload layouts

The DRSP request packet from the phone is 5 bytes: command at 0 (0 = start, 3 = abort, 4 = end and commit), category at 1, length u24le at 2 to 4 [DEC]. The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4 and unit u16le at 5 to 6 [DEC].

## Bulk transfers

Bulk data moves through the DRSP control characteristic 26eb0023-b012-49a8-b1f8-394fb2032b0f and the CONVOY data characteristic 26eb0024-b012-49a8-b1f8-394fb2032b0f [DEC].

CONVOY notifications carry raw payload blocks which the receiver concatenates until the announced length arrives [DEC]. A two-byte CONVOY notification with bytes 03 00 cancels the transfer [DEC]. The DRSP write timeout sits at 20 seconds [DEC]. Transfer types with the data-size-on-receive flag arrive XOR-inverted with a u16le length prefix in the first two bytes [DEC]. The same mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes [HW].

### Transfers this family runs

| Transfer | DRSP category | Direction | Marks |
|---|---|---|---|
| QW3515-generation lifelog | 0x2E sector format | watch to phone | [DEC][?] |
| GPS lifelog write on kinds 13 and 14 | not recovered [?] | phone to watch | [DEC][?] |

The usage-statistics type (version 3 layout, category 0x05, 272 bytes) exists in the transfer type table for this model, but the handler starts no such transfer in the connect flow [DEC][?].

The lifelog receive runs in the connection server layer when the watch-condition log-data status says data is waiting [DEC]. The QW3515 lifelog sector format uses a 7-byte DRSP packet with command, category 0x2E, sector identifier and total length u32le [DEC]. The sector payload layout is not recovered from the artifacts [?]. The dakk protocol notes document a related log format for the GBD-200, a different model in the same generation, but do not cover this model [HW][?]. No CRC polynomial is present in the decompiled Casio software artifacts for these transfers [?].

## Bond behaviour

The SMP pairing flag is false, so the handler first half writes APP_INFO directly without a bond request [DEC]. The separate create-bond flag is true for this model and acts in the connection client layer, which can trigger a system bond outside the handler flow [DEC][?]. The CCC skip quirk for Nordic-firmware models on Android 12 and later also applies, so the ALL_FEAT CCC write is skipped unless the watch is bonded [DEC]. Whether a real watch demands bonding at the system level is unverified [?].

## Differences between models

The family has one model, so there are no intra-family differences. Dispatch case 138 is the only case that selects QW3590Handler [DEC]. The model shares most of its capability profile with the family 22 models GBD-H2000, DW-H5600, GM-H5600, GPR-H1000 and GBX-H5600, but carries its own family index and handler [DEC].

## Verification status

**Hardware captures are needed for this family.** Most models here have no capture behind them yet. See [how to contribute](../../CONTRIBUTING.md) to verify this map on a real watch.

Verification marks: [DEC] from decompiled Casio software artifacts, [HW] verified on real hardware through community captures, [?] inferred or unverified. No community captures exist for this model. Where a shared mechanism was captured on another family's hardware, the citation names the project and the model.

[DEC] items: the model-to-family mapping, the dispatch case, the two-half connect sequence with all branch points, the BLE_SETTINGS rewrite bytes, the connection-parameter-manager rewrite bytes, the CURRENT_TIME payload, the APP_INFO payload, the WATCH_COND offsets, the VERSION_INFO offsets, every capability flag value, the update-server table entries, the CCC skip quirk.

[HW] items: none for this model. The all-features tunnel and the DRSP/CONVOY mechanism were captured on other families' hardware only (trrrst-watch on F-B100W, dakk protocol notes on GBD-200) [HW]. The DST_WATCH_STATE and DST_SETTING layouts were captured on F-B100W hardware and are cited from the qw3552 family map [HW].

[?] items: every payload layout marked not decoded above, the MODULE_ID value, the battery raw scale, the lifelog sector payload layout, the GPS lifelog write content, whether the usage-statistics transfer runs on this model, the exact behaviour of the create-bond flag in the connection client layer, and whether a real watch demands bonding.

### Open questions

1. The lifelog sector payload layout for category 0x2E is not recovered [?].
2. The BASIC (0x13), alarm (0x15, 0x16), program timer (0x2A), timer name (0x44), sensor (0x2F), user profile (0x45), notification manager (0x3D) and marking navi point (0x46) layouts are not decoded for this model [?].
3. The CURRENT_TIME_MANAGER (0x39) command byte values are not recovered [?].
4. The battery raw scale to percent mapping is unknown, with only the threshold value 4 known [?].
5. Whether kinds 13 and 14 occur on this model in practice is unconfirmed [?].
6. The CRC polynomial for CONVOY blocks is not present in the decompiled code [?].
