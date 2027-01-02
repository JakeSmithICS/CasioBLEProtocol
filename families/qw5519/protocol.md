# QW5519 family protocol map

## Scope

`QW5519Handler` handles 4 device entries at family index 9. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `EQB_501` | `EQB-501` | 9 | 13 | [DEC] |
| `EQB_800` | `EQB-800` | 9 | 14 | [DEC] |
| `EQB_900` | `EQB-900` | 9 | 15 | [DEC] |
| `GST_B100` | `GST-B100` | 9 | 16 | [DEC] |

The factory passes false to the constructor for EQB-501 and true for the other three models. [DEC]

Family index 9 groups four models under the handler QW5519Handler, which extends the shared all-features handler base.

The constructor argument that controls the module ID read differs per switch case: case 13 passes false, cases 14 to 16 pass true. [DEC]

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
| 0x18 | TMR | R/W | Countdown timer access enabled for GST-B100 only, layout not recovered | [DEC][?] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic, 0x04 = automatic replace. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: watch number at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | Not used in this family. The city-name access flag is disabled | [DEC] |

On connect, the client rewrites BLE_SETTINGS bytes 0 to 2 with the value 0x0A, byte 3 with 0x06, and clears bit 0x04 in byte 4. Bit 0x08 in byte 4 stays unchanged for this family, because neither the disable-MTU-request flag nor the all-AirData-files flag is enabled. A Qualcomm-specific phone variant writes 0x0F instead of 0x0A. [DEC] The connection interval bytes 5 to 8 stay unchanged because the read-connection-interval flag is enabled. [DEC] Invalid auto-reconnect hour or minute values (markers 0xFF and 0xFE) are replaced with the default 00:30. [DEC]

### Identity and status

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x10 | BLE_FEATURES | R | Byte 7 holds the connection kind | [DEC] |
| 0x20 | VERSION_INFO | R/W | DST data version at 0, DST identifier at 1, protected watch software at 2, rewritable watch software at 3, map at 4, timezone table at 5, Sony firmware u16le at 7, Casio firmware at 9, BLE firmware version at 12, BLE additional info at 13 and 14, sub watch software at 16, swim firmware at 18 | [DEC] |
| 0x22 | APP_INFO | R/W | 11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier | [DEC] |
| 0x23 | WATCH_NAME | R/W | 19 bytes for this family, UTF-8, zero-padded. The read strips every zero byte | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as raw bytes, stored as a hex string. Read on connect for EQB-800, EQB-900 and GST-B100 only | [DEC] |
| 0x28 | WATCH_COND | R/N | Not read by this handler. Layout recovered from the shared client: battery raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3, MTU u16le at 4, log-data status at 6, modified flags at 7, lifelog status at 8 | [DEC] |

Other class identifiers exist in the shared client (stopwatch 0x1C, hand set 0x1A, exercise 0x2D, location and radio 0x24, and others) but no capability flag of this family enables them, and the connect sequence does not touch them. [DEC]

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
4. This handler overrides the shared reconnect step that writes pending watch settings through the AirData channel. The override skips that write entirely. [DEC]
5. Kind 128 enters the second half directly. Other kinds write the stored watch name back (class 0x23) and then enter the second half. [DEC]

### Second half

1. Kinds 0, 1, 5, 9 and 10 read BLE_SETTINGS (class 0x11). Other kinds skip to the module ID step. Kind 128 makes the shared base class run the AirData update sequence first, but the second-half task of this handler has no handler for the AirData completion message, so a kind-128 session would stall at that point. Kind 128 should not occur for this family because the BLE firmware update channel is disabled. [DEC]
2. Modify the BLE_SETTINGS payload as described in the feature table, then write it back. [DEC]
3. Read MODULE_ID (class 0x26) for EQB-800, EQB-900 and GST-B100. EQB-501 skips this read. The serial-number request that follows is a no-op for this family because the serial flag is disabled. [DEC]
4. Run the usage-statistics transfer on DRSP category 0x05. New connections finish with commit. Kinds 0 and 1 finish with abort. Kind 3 finishes with abort and the once-a-day flag. Other kinds skip the transfer and read version information instead. [DEC]
5. Read VERSION_INFO (class 0x20). [DEC]
6. Compare the DST version byte (payload offset 0) against the bundled DST data version. If they match, read the DST watch state. If they differ, write the bundled DST data as a CONVOY transfer on DRSP category 0x02, then write a one-byte version information payload holding the new DST version, then read the DST watch state. [DEC]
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
| 128 | Reconnect after BLE update | Base class runs the AirData update sequence, then the session stalls because this handler has no completion handler for it. Should not occur, the BLE firmware channel is disabled | [DEC] |

No family 9 model exposes the stopwatch, location-indicator, mission-log or fish-log features, so kinds 6, 7, 8, 11 and 17 should not occur. [DEC][?]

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
| `isEnableTmrSetting` | Enabled for `GST-B100`. Disabled for the other entries | [DEC] |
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

The per-model capability flags in the decompiled artifacts evaluate against the model index. All four models share family index 9, so flags that compare the family index apply to all four. Flags that compare one model constant apply to that model only. [DEC]

### Enabled flags

| Flag | Applies to | Effect | Marks |
|---|---|---|---|
| isUseAllFeatures | all four | All-features tunnelling transport, tunnelled payload offsets, 19-byte watch name | [DEC] |
| isEnableAlmSetting | all four | Alarm settings access | [DEC] |
| isEnableTmrSetting | GST-B100 only | Countdown timer settings access | [DEC] |
| isTriggerEmailCheckFromWatch | EQB-501 only | Watch can trigger a mail check | [DEC] |
| isPartTimeLink | all four | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | all four | Connection interval bytes stay unchanged on connect | [DEC] |
| enableExtendConnectingServer | all four | Extended connect handling | [DEC] |
| isNoPairing | all four | No legacy pairing flow | [DEC] |
| isLimitedWatchName | all four | Limited name handling | [DEC] |
| isUseGoogleAnalyticsData | all four | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | all four | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | all four | BLE firmware updates before watch software | [DEC] |
| isUseWatchSoft | EQB-501, EQB-800, EQB-900 | Watch software update channel. Disabled for GST-B100 | [DEC] |

### Disabled flags

Every flag below evaluates false for all four models unless the enabled table says otherwise. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isUseOver2AlmSetting | isEnableStwTargetTimeSetting | isEnableProgramTmrSetting |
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
| isUseDisableMtuReqBitForBLEValue | isLegacyDefaultAutoReconnectTime | isUseShortReadTxPower |
| isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect | isSpecialSupportForRandomAddress |
| isNeedCurrentTimeDiff | isCountUpConnectingPeriodValue | isUseShortConnectionInterval |
| isEnableHighPerformanceMode | isWriteCurrentTimeOnChangedCasioANotWReqNot | isStartQW3475LogReceiveOnConnected |
| isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected |
| isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | isAlwaysNotifyAirDataStartReason |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | skipDEXSequence | |

### Flag values

| Method | Value for family 9 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 255 (no model-specific threshold) | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 1, DRSP category 0x05, 102 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "0000" (no valid model number) | [DEC] |
| getWatchSoftModelNumForAirDataServer | "0000" (no valid model number) | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00" (no BLE firmware folder) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |

## Payload layouts

Offset convention: message arrays carry the feature class byte at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

The payload field offsets match the version 1 layout documented in the casioshb100 family map: save time at 0, connection counters at 5 to 14, swap city at 15, pulse output at 16, parukon level history at 20, correct mode at 84, crown turn at 86, battery logs at 87 and 99, heavy load monitoring at 100, hand recovery at 101. [DEC] The byte-level encoding of each counter is not recovered. [?]

Per-feature payload layouts appear inline in the feature and opcode table.

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. [DEC]

DRSP request packet, phone to watch, 5 bytes, write with response. [DEC]

| Field | Offset | Size | Meaning |
| --- | --- | --- | --- |
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category |
| Length | 2 | 3 | Length u24le |

The DRSP notification from the watch carries command at 0, category at 1, total length u24le at 2 to 4, and unit u16le at 5 to 6. [DEC] CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the expected length arrives. [DEC] A two-byte CONVOY notification with bytes 03 00 cancels the transfer, and the receiver answers with a DRSP abort. [DEC] The receive timeout sits at 5 seconds, and the DRSP write timeout at 20 seconds. [DEC] Because this family uses the all-features transport, the receiver sends the end-transaction command when the expected byte count arrives, even for watch-driven transfer types. [DEC]

### Categories this family uses

| Category | Data | Size | Finish behaviour | Evidence |
| --- | --- | --- | --- | --- |
| 0x05 | Usage statistics, version 1 layout | 102 bytes expected | new connections commit with command 4, reconnects abort with command 3 | [DEC] |
| 0x02 | DST rule data, phone to watch | bundled blocks | written when the DST version differs, followed by the version information write | [DEC] |

The usage-statistics transfer uses a fixed expected size of 102 bytes rather than a watch-announced length. [DEC]

Phone-to-watch CONVOY writes carry a one-byte kind prefix. The value 0x05 marks a payload block. Start-state notifications from the watch use kind 0x00 with reason bytes: 1 = low battery, 2 = low temperature, 3 = flash not erased, 4 = busy, 7 = in preparation. [DEC]

## Bond behaviour

The SMP pairing flag is disabled for all four models, so the new-connection flow never triggers a system bond request. The shared handler base contains a bond branch for SMP models, but this family never enters it. [DEC] The no-pairing flag is enabled, so the legacy pairing flow is skipped. [DEC] The create-bond flag is disabled. [DEC] The APP_INFO write at step 9 of the new-connection sequence acts as the pairing record: the watch stores the ten identifier bytes, and later reconnects compare them. [DEC]

Whether family 9 hardware requires or supports an OS-level bond is not verified. [?]

## Differences between models

| Model | Module ID read on connect | Timer settings flag | Watch-software update channel | Mail check trigger | Marks |
|---|---|---|---|---|---|
| EQB-501 | no | disabled | enabled | enabled | [DEC] |
| EQB-800 | yes | disabled | enabled | disabled | [DEC] |
| EQB-900 | yes | disabled | enabled | disabled | [DEC] |
| GST-B100 | yes | enabled | disabled | disabled | [DEC] |

All other capability flags and payload layouts are identical across the four models in the artifacts. [DEC] Whether the hardware differs further is not verified. [?]

1. The module ID read is skipped for EQB-501 only, through a constructor argument that depends on the handler switch case, not on a capability flag. [DEC]
2. The watch-software update channel is disabled for GST-B100 by an explicit model exception, while the BLE-firmware update channel is disabled for all four models. [DEC]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] Everything in this document: model list, handler routing, service and characteristic UUIDs, feature class identifiers, connection sequence, payload layouts, bulk transfer framing, capability flags, bond behaviour. Derived from the decompiled Casio software artifacts.
- [?] All hardware behaviour of this family, listed in the open questions below.

### Quirks

1. The usage-statistics version for this family is version 1, the same layout as the earlier casioshb100 family, because the version selection compares model indices and family 9 falls before the first version boundary. [DEC]
2. The AirData server model numbers evaluate to "0000" for this family, so the DST-data write has no valid server identity. [DEC]
3. The reconnect path skips the pending-watch-settings write that other all-features families run, through a handler override. [DEC]
4. The second-half task of this handler has no handler for the AirData completion message, so a kind-128 session would stall after the AirData sequence. Kind 128 presupposes a BLE firmware update, and that channel is disabled for this family. [DEC]

### Open questions

1. Payload layouts for BASIC (0x13), ALM_1 (0x15) and TMR (0x18) on this family. The alarm flag is enabled for all four models and the timer flag for GST-B100, but no layout was recovered. [?]
2. The full BLE_FEATURES payload layout beyond the connection-kind byte. [?]
3. The byte-level encoding of the usage-statistics counters. [?]
4. Whether kinds 6, 7, 8, 11 and 17 can occur on family 9 hardware. [?]
5. Whether family 9 hardware requires or supports an OS-level bond. [?]
6. The exact CONVOY block segmentation of the DST data write. [?]
7. Whether the watch accepts the DST data write given the invalid AirData model number. [?]
