# QW5603 family protocol map

## Scope

`QW5603Handler` handles 8 device entries at family indices 19 and 21. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `OCW_S5000` | `OCW-S5000` | 19 | 64 | [DEC] |
| `OCW_B1200` | `OCW-B1200` | 19 | 65 | [DEC] |
| `OCW_S6000` | `OCW-S6000` | 19 | 66 | [DEC] |
| `OCW_T5000` | `OCW-T5000` | 19 | 67 | [DEC] |
| `OCW_S7000` | `OCW-S7000` | 19 | 68 | [DEC] |
| `OCW_B1300` | `OCW-B1300` | 21 | 73 | [DEC] |
| `OCW_B1400` | `OCW-B1400` | 21 | 74 | [DEC] |
| `OCW_S400` | `OCW-S400` | 21 | 75 | [DEC] |

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The handshake runs over the All Features tunnel on service 26eb000d-b012-49a8-b1f8-394fb2032b0f [DEC][HW: GBD-200][HW: F-B100W].

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Request a feature | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature values | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | GATT write and notification | Bulk control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | GATT write and notification | Bulk data | [DEC] |

Transport rules [DEC][HW: GBD-200][HW: F-B100W]:

- Read: write the feature ID plus an optional unit byte to characteristic 26eb002c without response. The answer arrives as a notification on 26eb002d with the feature ID as first byte.
- Write: write the feature ID followed by the payload to 26eb002d with response. At most 20 bytes total.
- Error: a notification with first byte 0xFF carries the status in the second byte.
- Requests run on a single queue with a 10 s timeout each.

Bulk transfers use characteristic 26eb0023 (DRSP) for control and 26eb0024 (CONVOY) for data [DEC][HW: GBD-200][HW: F-B100W].

## Feature and opcode table

Eleven feature IDs carry the connect sequence, plus two bulk-transfer characteristics [DEC]. Payload offsets exclude the feature ID byte.

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year LE16 at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, day of week at 7 (Monday 1 to Sunday 7), fractions at 8 (milliseconds times 256 divided by 1000), reason at 9 (1 manual, 4 time zone change, 8 DST) [DEC]. Same layout captured on family 32 [HW: F-B100W]. Family 22 captures encode day of week as Sunday 0 to Saturday 6 [HW: GBD-200][?] | [DEC] |
| 0x10 | BLE_FEATURES | R | Byte 7 connection kind, bytes 0 to 6 opaque [DEC]. The F-B100W implementation decodes payload bytes 0 to 5 as a MAC address [HW: F-B100W] | [DEC] |
| 0x11 | SETTING_FOR_BLE | R/W | Bitfield layout in the payload layouts section [DEC] | [DEC] |
| 0x20 | VERSION_INFORMATION | R | Read during the AirData check [DEC]. See the shared VERSION_INFO entry for app fields. Wire coverage on these models remains open [?] | [DEC] |
| 0x22 | APP_INFORMATION | R/W | 11 bytes: identifier at 0 to 9, OS byte at 10 (2 = Android). A read must match the persisted identifier [DEC][HW: GBD-200] | [DEC] |
| 0x23 | WATCH_NAME | R/W | UTF-8, zero padded, 19 bytes maximum on All Features models [DEC][HW: F-B100W] | [DEC] |
| 0x26 | MODULE_ID | R | Payload interpreted as a hex string [DEC]. Expected values unverified [?] | [DEC] |
| 0x28 | WATCH_COND | R/N | Byte 0 battery raw, 1 temperature signed, 2 flash status bits, 3 ephemeris request, 4 to 5 MTU LE16, 6 log data status, 7 modified flags, 8 lifelog status [DEC]. Battery and temperature confirmed on family 32 [HW: F-B100W] | [DEC] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: watch numbers at 0 and 1, DST state at 2 (bit 0 DST on, bit 1 auto), home city LE16 at 4, world city LE16 at 6, slots at 8, 10 and 12 set to 0xFFFF [DEC]. Similar layout captured on family 32 [HW: F-B100W] | [DEC] |
| 0x1E | DST_SETTING | R/W | Read twice for two slots, then written back, possibly adjusted [DEC]. Slot layout from family 32: unit, city LE16, UTC offset divided by 15, DST offset divided by 15, rule ID [HW: F-B100W][?] | [DEC] |
| 0x24 | LOCATION_AND_RADIO_INFORMATION | R/W | Read with unit option bytes 0 and 1 before the DST write, written back after [DEC]. Payload layout not recovered [?] | [DEC] |

## Connect sequence

New connect, phone initiated [DEC]:

1. Check that the watch features service exists during discovery.
2. Wait 2000 ms when the wait-on-first-write flag is set.
3. When wait-for-connection is enabled, read the TX power level (service 0x1804, characteristic 0x2A07) and retry after 3000 ms. Otherwise write CCC 01 00 to enable notifications on 26eb002d [DEC].
4. Write CCC 01 00 on the multiple-all-features characteristic 26eb002f when the watch exposes it. The step is skipped when the characteristic is absent, and multiple mode stays disabled for this family either way [DEC][?].
5. Read WATCH_NAME 0x23.
6. Read BLE_FEATURES 0x10. Payload byte 7 holds the connection kind [DEC].
7. Gate the kind: a new connect accepts only kinds 0, 1, 9 and 10. Other kinds fail with a kind mismatch. A preference-gated multi-connection check can also reject the connection.
8. Take the pairing branch: the SMP pairing flag is false for all eight models, so no system bond is created. The analytics reset flag is set and APP_INFO is written. Models with the flag true would create a system bond here instead.
9. Write APP_INFO 0x22 with 11 bytes: a persisted random 10-byte identifier plus OS byte 0x02 [DEC].
10. Save the watch info and start the second half.

Reconnect with a registered watch [DEC]:

1. Run steps 1 to 4 of the new connect.
2. Read APP_INFO 0x22 and compare it with the persisted identifier and OS byte. A mismatch deletes the watch info and fails the session.
3. Read BLE_FEATURES 0x10 for the kind.
4. Run the multi-connection check. A time-adjust-only result sets a disconnect flag that this handler never reads.
5. Run the AirData watch-setting write-back. It acts only on kind 5.
6. Re-read BLE_FEATURES 0x10 when a return-setting write happened.
7. Write WATCH_NAME 0x23 with the stored name.
8. Start the second half.

Second half entry by kind [DEC]:

| Kind | Entry action |
|---|---|
| 0, 1, 5, 9, 10 | Read SETTING_FOR_BLE 0x11 first |
| 128 | Run the AirData write first |
| 3, 4, others | Skip to the module ID read |
| 2 | Finish at once with find-me success |
| 11 | Find-me variant that waits for a service discovery signal |
| 6 | Stopwatch branch: read 0x2B, write it back, read 0x2C |
| 7 | Location indicator branch: read 0x35 |
| 8 | Mission log branch after the setting read |
| 17 | Fish log transfer on DRSP category 37 |

Second half ordered steps [DEC]:

1. Kinds 0, 1, 5, 9, 10 only: read SETTING_FOR_BLE 0x11, modify it, write it back. Bytes 0 to 2 become 15, or 10 without the Qualcomm correction path [?]. Byte 3 becomes 6. Byte 4 clears bits 0x04 and 0x08. The auto-reconnect hour at payload byte 11 defaults to 0 with bit 7 as the disabled flag, and invalid markers 0xFF and 0xFE are replaced. The minute at byte 12 defaults to 30. Connection interval fields stay unchanged.
2. Read MODULE_ID 0x26. A changed value updates the stored info and clears the serial number.
3. Fetch the serial number with an HTTPS POST to a Casio server carrying the encrypted module ID, not over BLE. This runs only on OCW-S5000, OCW-S6000, OCW-T5000 and OCW-S7000.
4. Read WATCH_COND 0x28.
5. Run the analytics bulk transfer, branched by kind. A new connect commits with an end-of-transaction timeout. Kinds 0 and 1 abort on timeout with force. Kind 3 aborts and skips when a transfer already ran today. Other kinds skip the transfer.
6. Run the AirData update check. It reads VERSION_INFO 0x20 and WATCH_COND 0x28, then writes DST data, watch soft or BLE firmware when server versions are newer.
7. Read DST_WATCH_STATE 0x1D.
8. Write the DST values: read LOCATION_AND_RADIO_INFORMATION 0x24 units 0 and 1, write 0x1D, read DST_SETTING 0x1E twice, write both slots back, then write the two 0x24 values back.
9. Write CURRENT_TIME 0x09 with reason byte 1. Kinds 3 and 4 use a no-wait variant that continues 1000 ms after the write without waiting for confirmation.
10. Finish: kinds 3 and 4 end with success-and-disconnect. Other kinds wait 1000 ms, update stored data, and finish.

## Connection kinds

The kind byte sits at payload byte 7 of BLE_FEATURES 0x10 and steers the session [DEC][HW: F-B100W].

| Kind | Meaning | New connect | Action in this family |
| --- | --- | --- | --- |
| 0 | Pairing | accepted | Full sequence with setting rewrite, analytics commit [DEC] |
| 1 | Reconnect | accepted | Full sequence, analytics abort [DEC] |
| 2 | Find me | rejected | Finish at once with find-me success [DEC] |
| 3 | Automatic time | rejected | Skip the setting read, analytics abort once per day, time write without wait, disconnect [DEC] |
| 4 | Get time | rejected | Skip the setting read, no analytics, time write without wait, disconnect [DEC] |
| 5 | Return setting | rejected | Setting rewrite plus watch-setting write-back on categories 12 and 13 [DEC] |
| 6 | Stopwatch reconnect | rejected | Stopwatch branch on features 0x2B and 0x2C [DEC] |
| 7 | Location indicator | rejected | Read feature 0x35 [DEC] |
| 8 | Mission log | rejected | Mission log branch [DEC] |
| 9 | Pairing, not part-time | accepted | Same as kind 0 [DEC] |
| 10 | Reconnect, not part-time | accepted | Same as kind 1 [DEC] |
| 11 | Find me, not part-time | rejected | Wait for a service discovery signal [DEC] |
| 17 | Fish log | rejected | Fish log transfer on category 37 [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write first [DEC] |

Kinds 12, 13 and 14 exist as constants but have no branch in this handler. They fall through to the default second half, which skips the setting read [DEC][?].

- Kinds 9 and 10 are accepted on new connect although this family is part-time link [DEC][?].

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
| `isEnableAlmSetting` | Disabled | [DEC] |
| `isUseOver2AlmSetting` | Disabled | [DEC] |
| `isEnableTmrSetting` | Disabled | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled for `OCW-B1200`. Enabled for the other entries | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

Every capability flag was evaluated for family indices 19 and 21. Most flags are false for this family [DEC].

Flags named isEqualsModel(X) compare the family index, so one model name covers its whole family. Exact model comparisons create the per-model differences listed below [DEC].

Enabled flags [DEC]:

| Flag | Family 19 | Family 21 |
|---|---|---|
| isUseAllFeatures | true | true |
| isPartTimeLink | true | true |
| isUseReadConnectionInterval | true | true |
| isUseSpecificateSettingForBLEValue | true | true |
| isNoPairing | true | true |
| isLimitedWatchName | true | true |
| isUseGoogleAnalyticsData | true | true |
| isUseAirDataAllFile | true | true |
| isUseLocationAndRadioInformation | true | true |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | true | true |
| isUseReadAndWriteSettingForBasicOnUpdateROM | true | true |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | true | true |
| isUseWatchSoft | true | true |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | true | true |
| enableExtendConnectingServer | true | true |

Per-model differences [DEC]:

| Flag | OCW-S5000 | OCW-B1200 | OCW-S6000 | OCW-T5000 | OCW-S7000 | OCW-B1300 | OCW-B1400 | OCW-S400 |
|---|---|---|---|---|---|---|---|---|
| isNeedGetSerial | true | false | true | true | true | false | false | false |
| isSendAnalyticsForAWS | true | true | true | true | true | false | false | true |
| isUseBleFirmAirData | true | true | true | true | true | true | false | false |
| isUseDstWatchStateAutoDstRep | true | false | true | true | true | true | true | true |

Numeric getters [DEC]:

| Getter | Family 19 | Family 21 |
|---|---|---|
| getTimeAdjustmentCount | 4 | 4 |
| getCityListHistorySize | 6 | 6 |
| getBatteryM1Level | 18 | 18 |
| getBatteryLevelOnUpdateROM | 255 | 255 |
| getServiceSize | -1 | -1 |
| getGoogleAnalyticsDataType | version 3, category 5, 272 bytes | same |
| isEnabledBatteryDataOnGoogleAnalytics | byte range 74 to 174 | same |
| getDstIdModelNumForAirDataServer | 5501 | 5501 |

Disabled flags, false for all eight models [DEC]:

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableAlmSetting |
| isUseOver2AlmSetting | isEnableTmrSetting | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableTimerNameSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableModeCustomize3Setting | isEnableBTCustomDispSetting | isUseWT5City |
| isUseWT2City | isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings |
| isUseReadAndWriteCityName | isUseLocationAndRadioInformationOnHighAccuracy | isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseReadAndWriteTideData |
| isUseReadAndWriteCityNameOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | isNothingToRewriteOnUpdateROM |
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
| isUseSonyFirm | isUseCasioFirm | isUseNordicBleFirmAirData |
| isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId |
| isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery | isNeedReadQxCodeOnConfig |
| isUseSotbWatchSoft | isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate |
| isNeedCheckBatteryLevelBeforeUpdate | skipDEXSequence | isNeedPendingNotification |
| isHTDSTWatchStateAndDSTSettingWatch | | |

Family-index comparison shapes every flag. isEqualsModel(X) compares family indices, so a flag named after one model covers its whole family, and only exact model comparisons create per-model differences [DEC].

- Alarm, timer, exercise and notification setting flags are all false for this family, so those features are absent from the connect sequence [DEC].

## Payload layouts

SETTING_FOR_BLE 0x11 byte layout [DEC]:

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Call alert bits 6 to 7, mail alert bits 2 to 3, others alert bits 0 to 1 |
| 1 | 1 | Calendar alert bits 6 to 7 |
| 2 | 1 | SNS alert bits 4 to 5 |
| 3 | 1 | Vibration pattern bits 0 to 3, alarm sound bits 4 to 7 |
| 4 | 1 | Bit 6 animation (cleared means enabled), bit 3 disable MTU request, bit 2 iBeacon advert |
| 5 to 6 | 2 | Connection interval LE16 in 1.25 ms units |
| 7 to 8 | 2 | Slave latency LE16 |
| 9 | 1 | Termination: 0 terminate, 3 terminate and advertise again |
| 10 | 1 | Availability flags, bits 0x40 and 0x80 |
| 11 | 1 | Auto-reconnect hour, bit 7 set means disabled |
| 12 | 1 | Auto-reconnect minute |
| 13 | 1 | Connecting period |

Alert values are 0 display only, 1 sound, 2 vibration, 3 both [DEC]. Offsets 11 to 13 match family 32 captures [HW: F-B100W].

- Day-of-week encoding conflicts between sources. Decompiled code writes Monday 1 to Sunday 7, family 32 captures agree, and family 22 captures show Sunday 0 to Saturday 6 [DEC][HW: GBD-200][HW: F-B100W][?].
- The LOCATION_AND_RADIO_INFORMATION 0x24 payload layout is not recovered [?].

## Bulk transfers

The only bulk receive in the connect sequence is the analytics transfer on DRSP category 5 [DEC].

Analytics receive flow [DEC]:

1. Run a live check, then write a 5-byte DRSP packet to characteristic 26eb0023: command 0x00, category 0x05, length LE24. The length is fixed at 272 bytes (0x110) for this family.
2. The watch streams CONVOY notifications on 26eb0024. The payloads are concatenated until 272 bytes arrive.
3. Write command 0x04 with the same category and length to commit, or command 0x03 to abort. A 5 s timeout task writes 0x03 or 0x04 depending on the configured timeout type.
4. A two-byte CONVOY payload of 0x03 0x00 cancels the transfer.

The 5-byte DRSP packet format is confirmed by captures on sibling families [HW: GBD-200][HW: F-B100W]. This receive path applies no XOR encoding and no CRC [DEC].

AirData write path [DEC]:

- Categories: DST data 11 (0x0B), watch soft 1, BLE firmware 26 (0x1A).
- Each block is XOR-encoded with 0xFF, then a CRC-16 is appended low byte first, computed over the encoded bytes by a native library. The polynomial is not visible in the decompiled code [?].
- Blocks are chunked to the negotiated MTU and written to CONVOY.
- DRSP commands: 0 start, 2 restart transaction, 3 abort, 4 end, 5 request same data, 6 restart sector, 7 sector end confirm, 8 sector fail confirm, 9 all data confirm.

Kind 5 return-setting uses DRSP categories 12 (read watch setting) and 13 (write watch setting) with a one-hour rewrite limit [DEC].

No lifelog, exercise or step-log receive runs on connect for this family. Every log-receive-on-connect flag is false [DEC]. Sibling captures show XOR-0xFF CONVOY payloads with a LE16 length prefix for step data on family 22, and plain concatenation on family 32 [HW: GBD-200][HW: F-B100W][?].

- The analytics transfer commits on every new connect and only peeks on reconnect. Its payload contents are unknown [DEC][?].
- The decompiled DRSP packet builder shows an array-fill artifact. The 5-byte format rests on sibling-family captures [DEC][HW: GBD-200][HW: F-B100W][?].
- The CRC-16 polynomial for CONVOY blocks lives in a native library and is not recovered [?].
- Analytics upload to a cloud endpoint is gated by a usage-area preference and a data-size check [DEC].

## Bond behaviour

- The SMP pairing flag is false and the no-pairing flag is true, so a new connect writes APP_INFO without a system bond [DEC]. Whether these watches enforce bonding at OS level is unverified [?].

## Differences between models

Update server identifiers per model [DEC]:

| Model | Watch soft number | DST data number | BLE firmware folder |
|---|---|---|---|
| OCW-S5000, OCW-B1200, OCW-S6000, OCW-T5000 | 5603 | 5501 | 14585-01, file 01 |
| OCW-S7000 | 5701 | 5501 | 14585-01, file 01 |
| OCW-B1300, OCW-B1400 | 5597 | 5501 | undefined, returns 00-00 [?] |
| OCW-S400 | 5728 | 5501 | 14585-01, file 01 |

**OCW-B1300 sets the BLE firmware update flag while its firmware folder is undefined, and OCW-S400 maps to a firmware folder while its update flag is false [DEC][?].**

- OCW-B1200 is the only model in the family without the automatic DST reply flag [DEC].

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- The battery raw scale to percent mapping is unknown. The low-battery threshold for this family is 18 [DEC][?].
- Expected MODULE_ID values per model are unverified [?].
- Hardware captures for OCW-S5000 covering the full handshake are needed. [?]

Hardware captures of the category 5 transfer on OCW-S5000 are needed. [?]
