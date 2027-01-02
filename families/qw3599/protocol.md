# QW3599 family protocol map

## Scope

Family index 37 covers one model, GWF_300, with advertised contain-name "GWF-300". The dispatch mapping routes switch case 139 to the handler QW3599Handler [DEC]. The handler extends the shared all-features base handler, so the first half of the connect sequence is common with families 14 and 36 and only the second half is family-specific [DEC].

Offset convention: feature message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

| Model enum | Advertised contain-name | Family index | Handler switch case | Marks |
|---|---|---|---|---|
| GWF_300 | GWF-300 | 37 | 139 | [DEC] |

The advertised name carries the prefix "CASIO " before the contain-name, giving "CASIO GWF-300" [DEC]. The model is a dive watch: the handler runs a dive-data transfer on the time-sync connection kinds, and the model carries its own log receiver flag and its own usage-statistics layout version [DEC].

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

The multiple-packed flag is true for this model, so the multiple channel activates when its CCC is written and the negotiated MTU is at least 185 bytes [DEC]. The handler reads the DST state through the multiple channel when it is active [DEC].

### All-features tunnelling

The model flag for all-features tunnelling is set [DEC]. A read writes the opcode byte to ALL_REQ and the answer arrives as an ALL_FEAT notification with the same opcode at index 0. A write sends opcode plus payload to ALL_FEAT with at most 20 bytes total. A notification whose first byte is 0xFF signals an error with the status in byte 1. Requests are serialised on one queue with a 10 second timeout each [DEC]. The multiple-packed variant packs several class reads into one request on MULTIPLE_ALL_REQ: byte 0 holds the request count, then each entry holds a class byte followed by its option bytes, with a 0x00 placeholder when no option exists [DEC]. The same tunnel mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes, both other families [HW].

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
| 0x18 | TMR | R/W | Countdown timer, flag is true. Layout not decoded [?] | [DEC][?] |

On connect the client rewrites BLE_SETTINGS as follows [DEC]. Payload bytes 0 to 2 are set to 0x0A, or to 0x0F when the Qualcomm BT5.0 correction applies. Payload byte 3 is set to 0x06. Payload byte 4 clears bit 0x04 and clears bit 0x08, because the all-file AirData flag is true and the MTU-request-disable flag is false. Invalid auto-reconnect hour or minute values at payload offsets 11 and 12 are replaced with the default 00:30, and the hour bit 7 acts as the schedule disable flag. The connection-interval bytes stay unchanged because the read-connection-interval flag is true [DEC].

### World time and DST

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5 | [DEC] |
| 0x1F | CITY_NAME | R/W | City name access flag is true, and the three-letter city code flag is true. Layout not decoded here [?] | [DEC][?] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Read before the DST state write when the multiple channel is active. Layout not decoded here [?] | [DEC][?] |

The DST layouts above match the shared all-features layout documented with hardware captures in the qw3552 family map (trrrst-watch project, F-B100W) [HW]. Whether this model's firmware uses the identical layout is unverified [?]. The timezone-library address variant for this model is the QW5713 variant rather than the QW5501 variant used by families 11, 14 and 36 [DEC].

### Identity and status

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x10 | BLE_FEATURES | R | Bytes 0 to 6 opaque, byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware at 7 and 8, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (value 2). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes, UTF-8, zero-padded | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1 means data wanted), MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 | [DEC] |

### Features this family does not use

The capability flags gate out the notification manager, heart rate, reminders, the user-profile feature 0x45, tide data, swim data, mode customisation, exercise profile, program timer, stopwatch target time, map data, GPS firmware and the leap-second write [DEC].

## Connect sequence

### First half, new connect

1. Service check on 26eb000d-b012-49a8-b1f8-394fb2032b0f [DEC].
2. Optional 2000 ms wait when the wait-on-first-write flag is set. When the connection layer reports a wait-for-connection state, the flow reads the tx power level instead and rechecks after 3000 ms [DEC].
3. Write the ALL_FEAT CCC with value 01 00 [DEC].
4. Write the MULTIPLE_ALL_FEAT CCC [DEC].
5. Read WATCH_NAME, opcode 0x23 [DEC].
6. Read BLE_FEATURES, opcode 0x10. The connection kind is payload byte 7 [DEC].
7. New connections accept kinds 0, 1, 9 and 10. Any other kind fails with a kind mismatch [DEC].
8. The SMP pairing flag is true for this model. When the watch is not bonded, the flow triggers the system bond flow at this point and waits for the bond result. A failed bond aborts the configuration [DEC].
9. When bonded, the flow sets the usage-statistics reset flag and writes APP_INFO: opcode 0x22 followed by 10 persistent random identifier bytes and one OS byte with value 0x02 [DEC].
10. The watch name is saved and the flow dispatches to the second half by kind [DEC].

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

1. Read BLE_SETTINGS, opcode 0x11, modify the payload, write it back. The modifications for this model are listed in the feature table below [DEC].
2. Read MODULE_ID, opcode 0x26. The payload is stored as the module identifier hex string. The serial-number request that follows is a no-op because the serial flag is false [DEC].
3. Read WATCH_COND, opcode 0x28 [DEC].
4. Run the usage-statistics transfer. A new connection finishes it with the end timeout type and force enabled. Reconnect kinds 0 and 1 abort it with force enabled. Kind 3 aborts it without force, which lets the once-per-day gate skip the transfer. Other kinds skip the transfer [DEC].
5. Run the AirData update sequence against bundled DST and firmware data [DEC].
6. Kinds 3 and 4 only: run the dive-data transfer, category 0x38, with the abort timeout type. Other kinds skip it [DEC].
7. Read the DST state. When the multiple channel is active, one packed request reads DST_WATCH_STATE (class 0x1D) plus LOCATION_AND_RADIO_INFORMATION (class 0x24) twice, the second read with option byte 0x01. Otherwise read DST_WATCH_STATE alone [DEC].
8. Write the DST watch state values back with the bundled city and DST data applied, using the QW3599 variant of the value builder [DEC].
9. Write CURRENT_TIME, opcode 0x09, with the 10-byte time payload and reason byte 0x01. Kinds 3 and 4 use the no-wait-response variant, other kinds wait for the write response [DEC].
10. Kinds 3 and 4 end the session with a disconnect status. Other kinds sleep 1000 ms and then finish [DEC].

## Connection kinds

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second half entry | Session end | Marks |
|---|---|---|---|---|---|
| 0 | Pairing | accepted with SMP bond | step 1 | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted with SMP bond | step 1 | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | step 2 | disconnect after time write | [DEC] |
| 4 | Get time | rejected | step 2 | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | step 1 | 1000 ms wait | [DEC] |
| 9 | Pairing, no part-time link | accepted with SMP bond | step 1 | 1000 ms wait | [DEC] |
| 10 | Reconnect, no part-time link | accepted with SMP bond | step 1 | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | step 5 | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks in the shared base handler. No capability flag for those features is set for this model, so these kinds should not occur [DEC][?].

## Capability matrix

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
| isUseReadAndWriteSettingForSensor | false | [DEC] |
| isUseReadAndWriteSettingForUserProfile | false | [DEC] |
| isUseReadAndWriteTideData | false | [DEC] |

### World time and location flags

| Flag | Value | Marks |
|---|---|---|
| isUseWT5City | false | [DEC] |
| isUseWT2City | false | [DEC] |
| isUseCityNameThreeLetterCode | true | [DEC] |
| isUseCityNameOnDstSettings | false | [DEC] |
| isUseLocationAndRadioInformation | true | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | true | [DEC] |
| isUseLocationAndRadioInformationOnHighAccuracy | false | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | false | [DEC] |
| getTzLibDstIdConvertAddress | QW5713 address variant | [DEC] |

### Transport and connection flags

| Flag | Value | Marks |
|---|---|---|
| isUseAllFeatures | true | [DEC] |
| isUseMultiple | true | [DEC] |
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
| isNeedCurrentTimeDiff | false | [DEC] |
| isUseDstWatchStateAutoDstRep | false | [DEC] |

### Update and firmware flags

| Flag | Value | Marks |
|---|---|---|
| isUseAirDataAllFile | true | [DEC] |
| isUseWatchSoft | true | [DEC] |
| isUseSotbWatchSoft | false | [DEC] |
| isUseStmWatchSoft | false | [DEC] |
| isUseBleFirmAirData | true | [DEC] |
| isUseNordicBleFirmAirData | false | [DEC] |
| isUseSwimFirmAirData | false | [DEC] |
| isUseMap | false | [DEC] |
| isUseSonyFirm | false | [DEC] |
| isUseCasioFirm | false | [DEC] |
| isUseLeapSecond | false | [DEC] |
| isUseCEPData | false | [DEC] |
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
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | true | [DEC] |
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
| isStartQW3599LogReceiveOnConnected | true | [DEC] |
| isClearCurrentWatchNotificationList | false | [DEC] |
| isNeedPendingNotification | false | [DEC] |
| isSendAnalyticsForAWS | false | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | true | [DEC] |
| isNeedGetSerial | false | [DEC] |

The QW3599 log receive flag routes this model to its own log receiver in the connection server layer on connect [DEC]. The dive receive flag is false even though the handler runs the dive-data transfer on kinds 3 and 4, so that transfer is driven by the handler rather than by the connection server layer [DEC][?].

### Bond flags

| Flag | Value | Marks |
|---|---|---|
| isSmpPairing | true | [DEC] |
| isNeedCreateBond | false | [DEC] |
| isPairingInsteadOfLlsAl | false | [DEC] |

### Flag values

| Method | Value for this model | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 22 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 20, DRSP category 0x05, expected size 216 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5713" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "3599" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (Dialog DA14531) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | [DEC] |
| getMapFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getMapModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getGpsLsiNameForAirDataServer | "0000a", the invalid-model fallback | [DEC] |
| getSonyFirmFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getCasioFirmFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getServiceSize | -1, the default | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | true | [DEC] |

The DST-state watch flag is true for this model. When a time write would change the home-city DST state, the time service refuses the write with status 4097 (need reconnect) and the configuration requests a reconnect instead of failing [DEC].

## Payload layouts

The DRSP request packet from the phone is 5 bytes: command at 0 (0 = start, 3 = abort, 4 = end and commit), category at 1, length u24le at 2 to 4 [DEC]. The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4 and unit u16le at 5 to 6 [DEC].

## Bulk transfers

Bulk data moves through the DRSP control characteristic 26eb0023-b012-49a8-b1f8-394fb2032b0f and the CONVOY data characteristic 26eb0024-b012-49a8-b1f8-394fb2032b0f [DEC].

CONVOY notifications carry raw payload blocks which the receiver concatenates until the announced length arrives [DEC]. A two-byte CONVOY notification with bytes 03 00 cancels the transfer [DEC]. The DRSP write timeout sits at 20 seconds [DEC]. The same mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes [HW]. No CRC check appears in the decompiled receive path for the transfer types this family uses [DEC][?].

### Transfers this family runs

| Transfer | DRSP category | When | Finish behaviour | Marks |
|---|---|---|---|---|
| Dive data, version 2 layout | 0x38 | kinds 3 and 4 only | abort timeout type, watch-driven length | [DEC] |
| Usage statistics, version 20 layout | 0x05 | after the WATCH_COND read | new connect: end timeout type with force, reconnect kinds 0 and 1: abort with force, kind 3: abort without force | [DEC] |
| QW3599 log receive | not recovered [?] | on connect, connection server layer | not recovered [?] | [DEC][?] |

The dive transfer uses the watch-driven mode: the type table entry carries an expected size of zero, so the phone sends a start with length zero and the watch announces the total length in the DRSP notification [DEC]. The dive payload layout is not recovered from the artifacts [?]. The usage-statistics transfer expects 216 bytes for this model's version 20 layout [DEC].

## Bond behaviour

The SMP pairing flag is true for this model, the only one of the four families in this batch with that flag set [DEC]. On a new connection with kinds 0, 1, 9 or 10, the flow reads BLE_FEATURES and then triggers the system bond flow when the watch is not bonded [DEC]. The configuration continues only after the bond succeeds, and a failed bond aborts it [DEC]. The bond result arrives as a bond-state message: bonded continues to the APP_INFO write, bond-none aborts [DEC]. Reconnects read APP_INFO and compare the stored identifier instead [DEC]. Whether the watch enforces bonding at the system level on every connection is unverified [?].

## Differences between models

The family has one model, so there are no intra-family differences. Dispatch case 139 is the only case that selects QW3599Handler [DEC]. The model shares its DST data server number 5713 and its timezone-library address variant with the GWG-B1000, GA-B010, GMW-BZ5000 and DW-BX6900 models in other families [DEC].

## Verification status

**Hardware captures are needed for this family.** Most models here have no capture behind them yet. See [how to contribute](../../CONTRIBUTING.md) to verify this map on a real watch.

Verification marks: [DEC] from decompiled Casio software artifacts, [HW] verified on real hardware through community captures, [?] inferred or unverified. No community captures exist for this model. Where a shared mechanism was captured on another family's hardware, the citation names the project and the model.

[DEC] items: the model-to-family mapping, the dispatch case, the two-half connect sequence with all branch points, the SMP bond step, the BLE_SETTINGS rewrite bytes, the CURRENT_TIME payload and its DST-state refusal path, the APP_INFO payload, the WATCH_COND offsets, the VERSION_INFO offsets, the multiple-packed DST read request bytes, every capability flag value, the update-server table entries, the transfer categories and timeout types.

[HW] items: none for this model. The all-features tunnel and the DRSP/CONVOY mechanism were captured on other families' hardware only (trrrst-watch on F-B100W, dakk protocol notes on GBD-200) [HW]. The DST_WATCH_STATE and DST_SETTING layouts were captured on F-B100W hardware and are cited from the qw3552 family map [HW].

[?] items: every payload layout marked not decoded above, the MODULE_ID value, the battery raw scale, the dive-data payload layout, the QW3599 log receive format, the usage-statistics version 20 payload layout, whether kinds 6, 7, 8, 11 and 17 can occur, and the exact bond enforcement behaviour of a real watch.

### Open questions

1. The dive-data (category 0x38) payload layout is not recovered [?].
2. The usage-statistics version 20 payload layout is not recovered [?].
3. The QW3599 log receive format in the connection server layer is not recovered [?].
4. The BASIC (0x13), alarm (0x15, 0x16), timer (0x18), city name (0x1F) and location-and-radio (0x24) layouts are not decoded for this model [?].
5. The battery raw scale to percent mapping is unknown, with only the threshold value 22 known [?].
6. The exact packed-read response format on MULTIPLE_ALL_FEAT is not decoded beyond the request side [?].
