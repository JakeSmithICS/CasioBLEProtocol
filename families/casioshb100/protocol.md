# CasioShb100 family protocol map

## Scope

`CasioShb100Handler` handles 4 device entries at family indices 7 and 8. [DEC]

The app’s All-Features flag is disabled for these entries. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `SHB_100` | `SHB-100` | 7 | 9 | [DEC] |
| `SHB_200` | `SHB-200` | 8 | 10 | [DEC] |
| `EQB_600` | `EQB-600` | 7 | 11 | [DEC] |
| `EQB_700` | `EQB-700` | 8 | 12 | [DEC] |

CasioShb100Handler extends the base configuration handler directly, not the all-features handler base used by later families. Its primary service list contains four services: the standard TX power service, the Casio current time service, the Casio immediate alert service and the Casio watch features service. [DEC]

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The watch features service carries every setting and identity characteristic. [DEC]

| Service | UUID | Evidence |
| --- | --- | --- |
| TX power (standard) | 00001804-0000-1000-8000-00805f9b34fb | [DEC] |
| Casio current time | 26eb0002-b012-49a8-b1f8-394fb2032b0f | [DEC] |
| Casio immediate alert | 26eb0005-b012-49a8-b1f8-394fb2032b0f | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | [DEC] |

Characteristics in the shared client under the watch features service unless noted. The connect sequence of this family touches only the watch name, BLE features, app information, setting for BLE, version information, DST watch state, DST setting, current time, local time information, alert level and TX power level characteristics. The remaining characteristics exist in the shared client code, but the capability flags of this family gate them off and the connect sequence never reads or writes them. [DEC]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| BLE features | 26eb000e-b012-49a8-b1f8-394fb2032b0f | R | Connection kind and watch capabilities | [DEC] |
| Setting for BLE | 26eb000f-b012-49a8-b1f8-394fb2032b0f | read, write, indicate | BLE behaviour settings | [DEC] |
| Setting for basic | 26eb0011-b012-49a8-b1f8-394fb2032b0f | R/W | Display and tone settings | [DEC] |
| Setting for ALM | 26eb0013-b012-49a8-b1f8-394fb2032b0f | R/W | Alarm records | [DEC] |
| Setting for TMR | 26eb0015-b012-49a8-b1f8-394fb2032b0f | R/W | Countdown timer | [DEC] |
| DST flag | 26eb0017-b012-49a8-b1f8-394fb2032b0f | R/W | DST rule flag | [DEC] |
| Setting for hand set | 26eb0020-b012-49a8-b1f8-394fb2032b0f | W/I | Hand movement commands | [DEC] |
| Setting for STW | 26eb0022-b012-49a8-b1f8-394fb2032b0f | R/W | Stopwatch settings | [DEC] |
| Data request SP (DRSP) | 26eb0023-b012-49a8-b1f8-394fb2032b0f | write, notify, indicate | Bulk transfer control | [DEC] |
| Convoy (CONVOY) | 26eb0024-b012-49a8-b1f8-394fb2032b0f | W/N | Bulk transfer payload | [DEC] |
| DST watch state | 26eb0025-b012-49a8-b1f8-394fb2032b0f | R/W | Home and world time state | [DEC] |
| DST setting | 26eb0026-b012-49a8-b1f8-394fb2032b0f | R/W | Per-city timezone and DST rule | [DEC] |
| City name | 26eb0027-b012-49a8-b1f8-394fb2032b0f | R/W | City name strings | [DEC] |
| Version information | 26eb0028-b012-49a8-b1f8-394fb2032b0f | R/W | Firmware and data versions | [DEC] |
| DST transaction | 26eb0029-b012-49a8-b1f8-394fb2032b0f | W | DST update transaction control | [DEC] |
| App information | 26eb002a-b012-49a8-b1f8-394fb2032b0f | R/W | Client identifier | [DEC] |
| Watch name | 26eb002b-b012-49a8-b1f8-394fb2032b0f | R/W | Advertised watch name | [DEC] |
| Current time | 00002a2b-0000-1000-8000-00805f9b34fb under 26eb0002 | W | Time synchronisation | [DEC] |
| Local time information | 00002a0f-0000-1000-8000-00805f9b34fb under 26eb0002 | W | Timezone and DST offsets | [DEC] |
| Alert level | 00002a06-0000-1000-8000-00805f9b34fb under 26eb0005 | N | Watch-to-phone find me | [DEC] |
| TX power level | 00002a07-0000-1000-8000-00805f9b34fb under 00001804 | R | Connection readiness check | [DEC] |

The all-features tunnelling characteristics 26eb002c (read request) and 26eb002d (all features) exist in the shared client code, but the model flag for all-features tunnelling is disabled for all four models of this family. [DEC] The transport is negotiated at discovery time: the client tunnels all feature access through 26eb002c and 26eb002d only when the watch exposes the all-features characteristic, and otherwise reads and writes the characteristics above directly. [DEC] Whether family 7 and 8 hardware exposes the tunnelling characteristics is not verified. [?]

## Feature and opcode table

When tunnelling is active, each characteristic is addressed by a one-byte class identifier written to 26eb002c for reads and prepended to writes on 26eb002d. The class identifiers for this family are listed in the table below. [DEC]

| Feature | ID | Operation |
| --- | --- | --- |
| BLE features | 0x10 | R |
| Setting for BLE | 0x11 | read, write, indicate |
| Setting for basic | 0x13 | R/W |
| Setting for ALM | 0x15 | R/W |
| Setting for TMR | 0x18 | R/W |
| Setting for hand set | 0x1A | W/I |
| Setting for STW | 0x1C | R/W |
| DST watch state | 0x1D | R/W |
| DST setting | 0x1E | R/W |
| City name | 0x1F | R/W |
| Version information | 0x20 | R/W |
| App information | 0x22 | R/W |
| Watch name | 0x23 | R/W |
| Current time | 0x09 | W |

## Connect sequence

The handler runs a message-driven state machine. Message codes below name the internal steps of the decompiled handler. [DEC]

### New connection

1. The configuration starts. If the wait-on-first-write flag is set, the handler sleeps 2000 ms before the first write. [DEC]
2. Read watch name from 26eb002b. [DEC]
3. Read BLE features from 26eb000e. Payload byte 7 holds the connection kind. [DEC]
4. A multi-connection policy check runs first. It can reject the connection when another watch is already connected. The policy depends on phone-side state, not on the watch. [DEC]
5. New connections accept kinds 0 (pairing) and 1 (reconnect) only. Any other kind aborts with a kind mismatch. [DEC]
6. Write app information to 26eb002a: 11 bytes, ten identifier bytes plus one OS byte with value 02. [DEC]
7. Save the watch record with the read name. The save is skipped only for part-time-link-and-always-connect models, which this family is not. [DEC]
8. Enter the second half. [DEC]

### Reconnection

1. The configuration starts with the same optional 2000 ms wait. [DEC]
2. Read app information from 26eb002a and compare the ten identifier bytes and the OS byte against the stored value. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE features for the connection kind. [DEC]
4. Write the stored watch name back to 26eb002b. [DEC]
5. Enter the second half. [DEC]

### Second half, connect session

1. Read setting for BLE from 26eb000f. [DEC]
2. Modify the payload as described in the BLE settings payload section, then write it back to 26eb000f. [DEC]
3. Run the usage-statistics transfer on DRSP category 0x05. New connections finish with commit. Reconnects finish with abort. Kind 3 finishes with abort and the once-a-day flag. Other kinds skip the transfer and read version information instead. [DEC]
4. Read version information from 26eb0028. [DEC]
5. Compare the DST version byte (payload offset 0) against the bundled DST data version. If they match, read the DST watch state. If they differ, write the bundled DST data as a CONVOY transfer on DRSP category 0x02, then write a one-byte version information payload holding the new DST version, then read the DST watch state. [DEC]
6. Read the DST watch state from 26eb0025. [DEC]
7. Write the computed DST values: write the DST watch state, read the DST setting twice (home and world slots), write the computed DST settings back. City name access is disabled for this family, so no city name reads or writes occur. [DEC]
8. Write the current time: 10-byte payload on 00002a2b under service 26eb0002, plus the 2-byte local time information on 00002a0f. Kinds 3 and 4 use a no-wait-response variant. [DEC]
9. Kinds 3 and 4 finish with disconnect at once. Other kinds wait 1000 ms and then finish the session. Kind 3 records an automatic-adjustment history entry. [DEC]

### Second half, kind 2 (find me)

1. Enable notifications on the alert level characteristic 00002a06 under the Casio immediate alert service 26eb0005 by writing 01 00 to its CCC descriptor 00002902-0000-1000-8000-00805f9b34fb. [DEC]
2. The session finishes with find-me success when the CCC write completes or when an alert level notification arrives from the watch. [DEC]

## Connection kinds

| Kind | Meaning | New connect | Reconnect | Session end | Evidence |
| --- | --- | --- | --- | --- | --- |
| 0 | Pairing | accepted | accepted | 1000 ms wait | [DEC] |
| 1 | Reconnect | accepted | accepted | 1000 ms wait | [DEC] |
| 2 | Find me | rejected | find-me task | immediate | [DEC] |
| 3 | Automatic time | rejected | full second half | disconnect after time write | [DEC] |
| 4 | Get time | rejected | full second half | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | second half via message 6 | 1000 ms wait | [DEC] |
| 9, 10 | Not-part-time variants | rejected | not special-cased | 1000 ms wait | [DEC] |
| 128 | Reconnect after BLE update | rejected | not special-cased | 1000 ms wait | [DEC] |

Kinds 6, 7, 8, 11, 12, 13, 14 and 17 select dedicated tasks in the shared handler base for stopwatch, location-indicator, mission-log, find-me and fish-log sessions. The CasioShb100Handler does not implement those tasks, so these kinds fall through to the default second-half path. Whether they can occur on family 7 and 8 hardware is unknown. [DEC][?]

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Disabled | [DEC] |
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
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the model index. Flags that compare the family index apply to all four models. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling, 20-byte name | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time setting-for-BLE rewrite | [DEC] |
| isUseDisableMtuReqBitForBLEValue | Bit 0x08 set in setting-for-BLE byte 4 | [DEC] |
| isUseShortReadTxPower | Short TX power read variant | [DEC] |
| isLegacyDefaultAutoReconnectTime | Default auto-reconnect time 05:00 | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |

### Disabled flags

Every flag below evaluates false for all four models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isUseAllFeatures | isEnableAlmSetting | isUseOver2AlmSetting |
| isEnableTmrSetting | isEnableStwTargetTimeSetting | isEnableProgramTmrSetting |
| isEnableExerciseSetting | isEnableTideData | isEnableReminderSetting |
| isEnableHeartRateMonitorSetting | isEnableNotificationManager | isEnableUserProfileSetting |
| isEnableModeCustomizeSetting | isUseWT5City | isUseWT2City |
| isUseReadAndWriteCityName | isUseLocationAndRadioInformation | isUseReadAndWriteSettingForSensor |
| isUseReadAndWriteSettingForUserProfile | isUseMultiple | isUseNotificationManagerServer |
| isUseScheduleTimerServer | isUseAirDataAllFile | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isUseMap |
| isUseSonyFirm | isUseCasioFirm | isUseLeapSecond |
| isSmpPairing | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isNeedGetSerial | isSendAnalyticsForAWS | isUseDstWatchStateAutoDstRep |
| isUseCEPData | isUseLLEData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedPendingNotification | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNeedCheckBatteryLevelBeforeUpdate | isHTDSTWatchStateAndDSTSettingWatch |
| isTriggerEmailCheckFromWatch | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isCountUpConnectingPeriodValue |
| isUseShortConnectionInterval | isEnableHighPerformanceMode | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isStartQW3475LogReceiveOnConnected | isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isAlwaysNotifyAirDataStartReason | isNeedCheckWatchSoftNotEraseBeforeUpdate | skipDEXSequence |

### Flag values

| Method | Value for families 7 and 8 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 255 (no model-specific threshold) | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 1, DRSP category 0x05, 102 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "0000" (no valid model number, the family predates the AirData DST channel) | [DEC] |
| getWatchSoftModelNumForAirDataServer | "0000" (no valid model number) | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00" (no BLE firmware folder) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |

The invalid model numbers for the AirData server mean the DST-data and firmware update channels have no server-side identity for this family. Whether the watch accepts the DST data write on hardware is not verified. [DEC][?]

## Payload layouts

Offset convention: payload offsets in tables are relative to the start of the characteristic value. Multi-byte integers are little-endian unless a table says otherwise.

### BLE features (26eb000e, read)

| Offset | Size | Meaning |
| --- | --- | --- |
| 7 | 1 | Connection kind, see the kind table |

Other bytes of this payload are not decoded in the reviewed code paths for this family. [?]

### BLE settings payload (26eb000f, read and write)

The layout uses the direct-access offsets because the all-features flag is disabled for this family. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 to 2 | 3 | Alert bitfields for call, mail and similar categories |
| 3 | 1 | Value byte |
| 4 | 1 | Flags: bit 0x04 cleared on connect, bit 0x08 set on connect for this family |
| 5 to 6 | 2 | Connection interval u16le in 1.25 ms units |
| 7 to 8 | 2 | Interval mode u16le: 1 = high performance, 4 = normal |
| 17 | 1 | Auto-reconnect hour: bits 0 to 6 hold the hour 0 to 23, bit 7 set means disabled |
| 18 | 1 | Auto-reconnect minute 0 to 59 |
| 19 | 1 | Connecting period |

On connect the client rewrites bytes 0 to 2 with the value 0x0A, byte 3 with 0x06, clears bit 0x04 in byte 4 and sets bit 0x08 in byte 4. A Qualcomm-specific phone variant writes 0x0F instead of 0x0A in bytes 0 to 2. [DEC] The connection interval bytes 5 to 8 stay unchanged for this family because the read-connection-interval flag is enabled. [DEC]

Invalid auto-reconnect values are replaced on connect. The markers 0xFF (invalid, enabled) and 0xFE (invalid, disabled) in the hour byte, and 0xFF or 0xFE in the minute byte, are replaced with the default. The default for this family is 05:00 because the legacy-default flag is enabled. [DEC]

### App information (26eb002a, read and write)

11 bytes: ten identifier bytes at offsets 0 to 9, OS byte at offset 10 with value 2 for Android. The identifier is generated once per client installation and stored. A reconnect read must match the stored identifier and the OS byte, otherwise the watch record is deleted. [DEC]

### Watch name (26eb002b, read and write)

Up to 20 bytes for this family, UTF-8, zero-padded. The write truncates or pads to exactly 20 bytes. The read strips every zero byte from the payload before decoding, not only trailing zeros. The accepted character range is 0x20 to 0x7E. [DEC]

### Version information (26eb0028, read and write)

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | DST data version |
| 1 | 1 | DST identifier |
| 2 | 1 | Protected watch software version |
| 3 | 1 | Rewritable watch software version |
| 4 | 1 | Map version |
| 5 | 1 | Timezone table version |
| 7 to 8 | 2 | Sony firmware version u16le |
| 9 | 1 | Casio firmware version |
| 12 | 1 | BLE firmware version |
| 13, 14 | 1 each | BLE additional information |
| 16 | 1 | Rewritable sub watch software version |
| 18 | 1 | Swim firmware version |

The connect sequence writes a one-byte payload holding only the DST version at offset 0 after a DST data update. [DEC]

### DST watch state (26eb0025, read and write)

14 bytes. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Home watch number |
| 1 | 1 | World watch number |
| 2 | 1 | Home DST state: bit 0 = DST on, bit 1 = automatic, bit 2 = automatic replace |
| 3 | 1 | World DST state, same bits |
| 4, 6, 8, 10, 12 | 2 each | City numbers u16le for five slots |

City value 0xFFFF marks an empty slot. The values 65531, 65532 and 65534 mark cleared slots and 65533 marks an unsupported city. [DEC] On connect the client writes the home city from the phone timezone, keeps the world city, and clears slots 3 to 5 to 0xFFFF. [DEC]

### DST setting (26eb0026, read and write)

6 bytes per slot. Two reads return the home and world slots. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Watch number (0 = home, 1 = world) |
| 1 to 2 | 2 | City number u16le |
| 3 | 1 | UTC offset in 15-minute units, signed |
| 4 | 1 | DST offset in 15-minute units |
| 5 | 1 | DST rule identifier |

### Current time (00002a2b under 26eb0002, write)

10 bytes. [DEC]

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 to 1 | 2 | Year u16le |
| 2 | 1 | Month 1 to 12 |
| 3 | 1 | Day |
| 4 | 1 | Hour |
| 5 | 1 | Minute |
| 6 | 1 | Second |
| 7 | 1 | Weekday, 1 = Monday to 7 = Sunday |
| 8 | 1 | Fraction, milliseconds x 256 / 1000 |
| 9 | 1 | Reason: 0 = none, 1 = manual, 4 = timezone change, 8 = DST |

The local time information characteristic 00002a0f takes 2 bytes: UTC offset divided by 15 at offset 0, DST offset divided by 15 at offset 1. [DEC]

### Usage-statistics payload (category 0x05, version 1, 102 bytes)

Field offsets recovered from the decompiled parser. [DEC] The semantic meaning of each counter is named by the parser. [DEC]

| Offset | Size | Field name in the parser |
| --- | --- | --- |
| 0 | 5 | Save time |
| 5 | 2 | Auto receive |
| 7 | 2 | Key time connection |
| 9 | 2 | Normal connection |
| 11 | 2 | Find me |
| 13 | 2 | Sleep |
| 15 | 1 | Swap city |
| 16 | 4 | Correct pulse output |
| 20 | 64 | Parukon level history |
| 84 | 2 | Correct mode |
| 86 | 1 | Crown turn |
| 87 | 12 | Battery log history |
| 99 | 1 | Battery log latest |
| 100 | 1 | Heavy load monitoring |
| 101 | 1 | Hand recovery |

The byte-level encoding of each counter (BCD, binary, bitfield) is not recovered. [?]

## Bulk transfers

Bulk data moves through the DRSP control characteristic 26eb0023 and the CONVOY data characteristic 26eb0024. [DEC]

DRSP request packet, phone to watch, 5 bytes, write with response. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category |
| Length | 2 | 3 | Length u24le |

The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4, and unit u16le at 5 to 6. [DEC] CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the announced or expected length arrives. [DEC] A two-byte CONVOY notification with bytes 03 00 cancels the transfer, and the receiver answers with a DRSP abort. [DEC] The receive timeout sits at 5 seconds and the DRSP write timeout at 20 seconds. [DEC]

### Categories this family uses

| Category | Data | Size | Finish behaviour | Evidence |
| --- | --- | --- | --- | --- |
| 0x05 | Usage statistics, version 1 layout | 102 bytes expected | new connections commit with command 4, reconnects abort with command 3 | [DEC] |
| 0x02 | DST rule data, phone to watch | bundled blocks | written when the DST version differs, followed by the version information write | [DEC] |

The usage-statistics transfer uses a fixed expected size of 102 bytes rather than a watch-announced length. The transfer completes when 102 bytes have been received. [DEC]

### DST data write (category 0x02)

The client sends the bundled DST rule blocks as CONVOY writes, each block at most 20 bytes, inside a DRSP start, data, end sequence with category 0x02. [DEC] The block framing inside CONVOY carries a one-byte kind prefix with value 0x05 for payload blocks. [DEC] The exact block segmentation of the bundled DST data is not recovered. [?]

## Bond behaviour

The SMP pairing flag is disabled for all four models, so the new-connection flow never triggers a system bond request. [DEC] The no-pairing flag is enabled, so the legacy pairing flow is skipped. [DEC] The create-bond flag is disabled. [DEC] The client-identifier write at step 6 of the new-connection sequence acts as the pairing record: the watch stores the ten identifier bytes, and later reconnects compare them. [DEC]

Whether family 7 and 8 hardware requires or supports an OS-level bond is not verified. [?]

## Differences between models

The four models share one handler, one payload set and one capability set. The decompiled artifacts evaluate every capability flag identically for all four models. [DEC] The only model-dependent values are the family index itself (7 for SHB-100 and EQB-600, 8 for SHB-200 and EQB-700) and the advertised name. [DEC] No payload or sequence difference between the four models is present in the artifacts. [DEC] Whether the hardware differs is not verified. [?]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### Quirks

1. The setting-for-BLE layout uses the direct-access offsets (hour at 17, minute at 18, period at 19) because the all-features flag is disabled. Families with the flag enabled use offsets 11, 12 and 13 for the same fields. [DEC]
2. The watch-name read strips every zero byte in the payload, including zeros inside the name, not only trailing padding. [DEC]
3. The default auto-reconnect time is 05:00 for this family, where later families default to 00:30. [DEC]
4. The usage-statistics transfer commits on new connections, which consumes the pending statistics on the watch. Reconnects abort the transfer instead. [DEC]
5. The AirData server model numbers evaluate to "0000" for this family, so the DST-data write has no valid server identity. [DEC]

### Open questions

1. Whether family 7 and 8 hardware exposes the all-features tunnelling characteristics 26eb002c and 26eb002d. The model flag says no, the transport code negotiates at discovery time. [?]
2. The full BLE-features payload layout beyond the connection-kind byte. [?]
3. The byte-level encoding of the usage-statistics counters. [?]
4. The exact CONVOY block segmentation of the DST data write. [?]
5. The setting-for-basic, setting-for-ALM, setting-for-TMR, DST-flag, setting-for-hand-set and setting-for-STW payload layouts. The characteristics exist in the shared client, but the connect sequence of this family does not read them and no layout was recovered for these models. [?]
6. Whether kinds 5, 9, 10 and 128 can occur on family 7 and 8 hardware, and what the watch expects in those sessions. [?]
7. Whether an OS-level bond is required or supported. [?]

- [DEC] Everything in this document: model list, handler routing, service and characteristic UUIDs, connection sequence, payload layouts, bulk transfer framing, capability flags, pairing behaviour. Derived from the decompiled Casio software artifacts.
- [?] All hardware behaviour of this family, listed in the open questions above.
