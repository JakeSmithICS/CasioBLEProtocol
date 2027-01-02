# QW5604 family protocol map

## Scope

`QW5604Handler` handles 4 device entries at family index 20. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `EQB_1000` | `EQB-1000` | 20 | 69 | [DEC] |
| `EQB_1100` | `EQB-1100` | 20 | 70 | [DEC] |
| `EQB_1200` | `EQB-1200` | 20 | 71 | [DEC] |
| `EQB_2000` | `EQB-2000` | 20 | 72 | [DEC] |

Family index 20 groups four models under the handler QW5604Handler, which extends the shared all-features handler base.

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The handler declares only the Casio watch features service as primary. [DEC] All feature access tunnels through two characteristics on that service because the all-features flag is enabled for this family. [DEC]

| Service | UUID | Evidence |
| --- | --- | --- |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | [DEC] |

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Read request, one class byte plus optional parameter bytes | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature writes and all feature notifications | [DEC] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed read requests, not used by this family | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed feature access, not used by this family | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | write with response, notify, indicate | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | W/N | Bulk transfer payload | [DEC] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | W | Notification channel, unused in this family | [DEC] |

A read writes the class byte to ALL_REQ, and the answer arrives on ALL_FEAT with the same class byte at index 0. A write sends class byte plus payload to ALL_FEAT, truncated to 20 bytes total. A notification whose class byte is 0xFF signals an error, with the status in payload byte 0. [DEC] Read and write waits in the tunnelling layer time out at 10 seconds. [DEC]

The transport is negotiated at discovery time: the client tunnels only when the watch exposes the ALL_FEAT characteristic. The model flag for all-features tunnelling is enabled for all four models, and the payload offsets that depend on that flag use the tunnelled layout. [DEC]

## Feature and opcode table

Payload offsets exclude the class byte. Operation uses R for read, W for write and N for notify. [DEC]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | Tunnelled offsets: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, interval mode u16le at 7, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Layout not recovered for this family | [?] |
| 0x15 | ALM_1 | R/W | Alarm record access flag enabled, layout not recovered for this family | [DEC][?] |
| 0x16 | ALM_2 | R/W | Second alarm record access, disabled for this family | [DEC] |
| 0x18 | TMR | R/W | Countdown timer access disabled for this family | [DEC] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic, 0x04 = automatic replace. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: watch number at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |

On connect, the client sets BLE_SETTINGS bytes 0 to 2 to 0x0A and byte 3 to 0x06. It clears bits 0x04 and 0x08 in byte 4. The bit 0x08 clear applies because the all-AirData-files flag is enabled for this family. A Qualcomm-specific phone variant writes 0x0F instead of 0x0A. [DEC] The connection interval bytes 5 to 8 stay unchanged because the read-connection-interval flag is enabled. [DEC] Invalid auto-reconnect hour or minute values (markers 0xFF and 0xFE) are replaced with the default 00:30. [DEC]

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R/W | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware u16le at 7, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes for this family, UTF-8, zero-padded. The read strips every zero byte | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as raw bytes, stored as a hex string. Read on every connect | [DEC] |
| 0x28 | WATCH_COND | R/N | Battery level raw at 0, temperature signed at 1, flash status bits at 2 (bit per flash sector, set means not erased), ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 = Bluetooth settings, bit 1 = home city DST, bit 2 = status change not permitted), lifelog status at 8 (bit 0) | [DEC] |

Other class identifiers exist in the shared client but no capability flag of this family enables them, and the connect sequence does not touch them. [DEC]

## Connect sequence

The handler runs a message-driven state machine shared with other all-features families. [DEC]

### New connection

1. The configuration starts. If the wait-on-first-write flag is set, the handler sleeps 2000 ms before the first write. [DEC]
2. Connection readiness check. When the phone-side wait-for-connection setting is active, the client reads the TX power level (00002a07 under 00001804) and retries every 3000 ms until the watch answers. Otherwise it proceeds at once. [DEC]
3. Enable ALL_FEAT notifications through descriptor 00002902-0000-1000-8000-00805f9b34fb, value 01 00. [DEC]
4. Enable the multiple-packed channel. This family disables that flag, so the step ends without a write. [DEC]
5. Read WATCH_NAME: write class 0x23 to ALL_REQ. [DEC]
6. Read BLE_FEATURES: write class 0x10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
7. A multi-connection policy check runs first and can reject the connection when another watch is already connected. [DEC]
8. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
9. The SMP pairing flag is disabled for this family, so no bond request occurs. The client sets the usage-statistics reset flag and writes APP_INFO: class 0x22 followed by 10 identifier bytes and one OS byte with value 02. [DEC]
10. Save the watch record with the read name, then enter the second half. [DEC]

### Reconnection

1. The configuration starts with the same optional 2000 ms wait and the same readiness check and CCC steps. [DEC]
2. Read APP_INFO (class 0x22) and compare the identifier against the stored value. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES for the connection kind. [DEC]
4. Run the pending-watch-settings write through the AirData channel. This step only acts on kind 5 with a pending limit time in the future, and otherwise returns immediately. [DEC]
5. If that write ran, re-read BLE_FEATURES. Kind 128 enters the second half directly. Other kinds write the stored watch name back (class 0x23) and then enter the second half. [DEC]

### Second half

1. Kinds 0, 1, 5, 9 and 10 read BLE_SETTINGS (class 0x11). Other kinds skip to the module ID step. Kind 128 runs the AirData update sequence first. [DEC]
2. Modify the BLE_SETTINGS payload as described in the feature and opcode table, then write it back. [DEC]
3. Read MODULE_ID (class 0x26). The serial-number request that follows is a no-op for this family because the serial flag is disabled. [DEC]
4. Read WATCH_COND (class 0x28). [DEC]
5. Run the usage-statistics transfer on DRSP category 0x05. New connections finish with commit. Kinds 0 and 1 finish with abort. Kind 3 finishes with abort and the once-a-day flag. Other kinds skip the transfer. [DEC]
6. Run the AirData update sequence. The sequence reads version information and the watch condition, compares the bundled DST data, watch software and BLE firmware versions against the watch, and writes the pieces that differ. Kind 128 enters the post-BLE-update path of the sequence. [DEC]
7. Read DST_WATCH_STATE (class 0x1D), then write the computed DST values: write the DST watch state, read DST_SETTING (class 0x1E) twice, write the computed DST settings back. City name access is disabled for this family. [DEC]
8. Write CURRENT_TIME: class 0x09 followed by the 10-byte time payload. Kinds 3 and 4 use the no-wait-response variant. [DEC]
9. Kinds 3 and 4 disconnect at once. Other kinds wait 1000 ms and then finish the session. Kind 3 records an automatic-adjustment history entry. [DEC]

## Connection kinds

| Kind | Meaning | Handling | Evidence |
| --- | --- | --- | --- |
| 2 | Find me | Session finishes at once with find-me success, no writes | [DEC] |
| 11 | Find me, not part-time | Dedicated task waits for a service-discovery-manager notification with command 1 | [DEC] |
| 6 | Reconnect, stopwatch | Dedicated task reads the stopwatch connection parameter (class 0x2B) and the stopwatch control (class 0x2C) | [DEC] |
| 7 | Location indicator | Dedicated task reads the location indicator (class 0x35) | [DEC] |
| 8 | Mission log | Second-half task with a BLE_SETTINGS read first | [DEC] |
| 17 | Fish log | Dedicated task runs the fish-data transfer | [DEC] |
| 128 | Reconnect after BLE update | AirData update sequence, then the second half | [DEC] |

No family 20 model exposes the stopwatch, location-indicator, mission-log or fish-log features, so kinds 6, 7, 8, 11 and 17 should not occur. [DEC][?]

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

The per-model capability flags in the decompiled artifacts evaluate against the model index. All four models share family index 20, so flags that compare the family index apply to all four. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isUseAllFeatures | All-features tunnelling transport, tunnelled payload offsets, 19-byte watch name | [DEC] |
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseAirDataAllFile | Full AirData file set, bit 0x08 cleared in BLE_SETTINGS byte 4 | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isNoPairing | No legacy pairing flow | [DEC] |
| isLimitedWatchName | Limited name handling | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |

### Disabled flags

Every flag below evaluates false for all four models. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isUseOver2AlmSetting | isEnableTmrSetting | isEnableStwTargetTimeSetting |
| isEnableProgramTmrSetting | isEnableExerciseSetting | isEnableTideData |
| isEnableReminderSetting | isEnableHeartRateMonitorSetting | isEnableNotificationManager |
| isEnableUserProfileSetting | isEnableModeCustomizeSetting | isUseWT5City |
| isUseWT2City | isUseReadAndWriteCityName | isUseLocationAndRadioInformation |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isUseNordicBleFirmAirData |
| isUseSwimFirmAirData | isUseMap | isUseSonyFirm |
| isUseCasioFirm | isUseLeapSecond | isSmpPairing |
| isNeedCreateBond | isPairingInsteadOfLlsAl | isNeedGetSerial |
| isSendAnalyticsForAWS | isUseDstWatchStateAutoDstRep | isUseCEPData |
| isUseLLEData | isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId |
| isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery | isNeedReadQxCodeOnConfig |
| isNeedPendingNotification | isUseSotbWatchSoft | isUseStmWatchSoft |
| isNeedCheckBatteryLevelBeforeUpdate | isHTDSTWatchStateAndDSTSettingWatch | isUseDisableMtuReqBitForBLEValue |
| isLegacyDefaultAutoReconnectTime | isUseShortReadTxPower | isTriggerEmailCheckFromWatch |
| isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress |
| isNeedCurrentTimeDiff | isCountUpConnectingPeriodValue | isUseShortConnectionInterval |
| isEnableHighPerformanceMode | isWriteCurrentTimeOnChangedCasioANotWReqNot | isStartQW3475LogReceiveOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isAlwaysNotifyAirDataStartReason |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | skipDEXSequence | |

### Flag values

| Method | Value for family 20 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 18 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 6, DRSP category 0x05, 241 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "5604" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14585-01" | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "01" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |

## Payload layouts

### Usage-statistics payload (category 0x05, version 6, 241 bytes)

Field offsets recovered from the decompiled parser. [DEC]

| Offset | Size | Field name in the parser |
| --- | --- | --- |
| 0 | 5 | Save time |
| 5 | 2 | Normal connection |
| 7 | 1 | Crown turn |
| 8 | 4 | Correct pulse output |
| 12 | 64 | Parukon level history |
| 76 | 2 | Correct mode |
| 78 | 1 | Battery log latest |
| 80 | 2 | Charge power log latest |
| 82 | 12 | Battery log every 2 hours history |
| 106 | 24 | Charge power log every 2 hours history |
| 130 | 18 | Battery log every 8 hours history |
| 166 | 36 | Charge power log every 8 hours history |
| 202 | 1 | Heavy load monitoring |
| 203 | 1 | Hand recovery |
| 206 | 4 | Auto time log |
| 210 | 30 | Get time log |

The byte-level encoding of each counter (BCD, binary, bitfield) is not recovered. [?]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. [DEC]

DRSP request packet, phone to watch, 5 bytes, write with response. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category |
| Length | 2 | 3 | Length u24le |

The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4, and unit u16le at 5 to 6. [DEC] CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the expected length arrives. [DEC] A two-byte CONVOY notification with bytes 03 00 cancels the transfer, and the receiver answers with a DRSP abort. [DEC] The receive timeout sits at 5 seconds, and the DRSP write timeout at 20 seconds. [DEC] Because this family uses the all-features transport, the receiver sends the end-transaction command when the expected byte count arrives, even for watch-driven transfer types. [DEC]

Phone-to-watch CONVOY writes carry a one-byte kind prefix. The value 0x05 marks a payload block. Start-state notifications from the watch use kind 0x00 with reason bytes: 1 = low battery, 2 = low temperature, 3 = flash not erased, 4 = busy, 7 = in preparation. [DEC]

### Categories this family uses

| Category | Data | Size | Finish behaviour | Evidence |
| --- | --- | --- | --- | --- |
| 0x05 | Usage statistics, version 6 layout | 241 bytes expected | new connections commit with command 4, reconnects abort with command 3 | [DEC] |
| 0x02 | DST rule data, phone to watch | bundled blocks | written by the AirData sequence when versions differ | [DEC] |
| AirData channels | Watch software and BLE firmware images, phone to watch | bundled files | written by the AirData sequence when versions differ | [DEC] |

The usage-statistics transfer uses a fixed expected size of 241 bytes rather than a watch-announced length. [DEC]

### AirData update channels

The AirData sequence can write three data classes to this family, each inside its own DRSP and CONVOY transaction. [DEC]

| Data class | Server model number | Server folder or file identifier | Evidence |
| --- | --- | --- | --- |
| DST data | "5501" | not applicable | [DEC] |
| Watch software | "5604" | not applicable | [DEC] |
| BLE firmware | not applicable | folder "14585-01", file "01" | [DEC] |

The all-AirData-files flag is enabled, so the sequence considers the full bundled file set rather than a subset. [DEC] The BLE-firmware-update flag is enabled for this family. [DEC] The exact transaction framing of the firmware channels (sector layout, confirmation commands) is not recovered. [?]

## Bond behaviour

The SMP pairing flag is disabled for all four models, so the new-connection flow never triggers a system bond request. The shared handler base contains a bond branch for SMP models, but this family never enters it. [DEC] The no-pairing flag is enabled, so the legacy pairing flow is skipped. [DEC] The create-bond flag is disabled. [DEC] The APP_INFO write at step 9 of the new-connection sequence acts as the pairing record: the watch stores the ten identifier bytes, and later reconnects compare them. [DEC]

Whether family 20 hardware requires or supports an OS-level bond is not verified. [?]

## Differences between models

The four models share one handler, one payload set and one capability set. The decompiled artifacts evaluate every capability flag identically for all four models, because every model-dependent check in the reviewed code compares the family index 20 rather than a single model constant. [DEC] The only model-dependent values are the advertised names. [DEC] No payload or sequence difference between the four models is present in the artifacts. [DEC] Whether the hardware differs is not verified. [?]

### Quirks

1. This family reads WATCH_COND on every connect, where the qw5519 family never reads it. The read feeds the AirData update decisions. [DEC]
2. This family runs the full AirData update sequence on every connect, where the qw5519 family runs no AirData sequence in the second half at all. [DEC]
3. The usage-statistics layout is version 6 with 241 bytes, distinct from version 1 used by the casioshb100 and qw5519 families. [DEC]
4. The battery threshold for firmware updates is 18 on the raw battery scale, the only model-specific battery value among the four families in this batch. [DEC]
5. The BLE firmware server identifier "14585-01" differs from the "14531-03" identifier used by later families. [DEC]
6. The usage-statistics transfer commits on new connections, which consumes the pending statistics on the watch. Reconnects abort the transfer instead. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### Open questions

1. Payload layouts for BASIC (0x13) and ALM_1 (0x15). The alarm flag is enabled, but no layout was recovered. [?]
2. The full BLE_FEATURES payload layout beyond the connection-kind byte. [?]
3. The byte-level encoding of the usage-statistics counters. [?]
4. The exact transaction framing of the AirData watch-software and BLE-firmware channels. [?]
5. Whether kinds 6, 7, 8, 11 and 17 can occur on family 20 hardware. [?]
6. Whether family 20 hardware requires or supports an OS-level bond. [?]
7. The WATCH_COND notification behaviour: the shared client dispatches watch-condition notifications, but the connect handler only reads the characteristic. [?]

- [DEC] Everything in this document: model list, handler routing, service and characteristic UUIDs, feature class identifiers, connection sequence, payload layouts, bulk transfer framing, capability flags, bond behaviour. Derived from the decompiled Casio software artifacts.
- [?] All hardware behaviour of this family, listed in the open questions above.
