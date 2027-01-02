# QW3509 family protocol map

## Scope

`QW3509Handler` handles 4 device entries at family index 30. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `DW_B5600` | `DW-B5600` | 30 | 119 | [DEC] |
| `GA_B001` | `GA-B001` | 30 | 120 | [DEC] |
| `G_B001` | `G-B001` | 30 | 121 | [DEC] |
| `ECB_S10` | `ECB-S10` | 30 | 122 | [DEC] |

Family index 30 groups four models under the handler QW3509Handler, which extends the shared all-features handler base.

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

The transport is negotiated at discovery time: the client tunnels only when the watch exposes the ALL_FEAT characteristic. The model flag for all-features tunnelling is enabled for all four models, and the payload offsets that depend on that flag use the [Tt]unnelled layout. [DEC]

## Feature and opcode table

Payload offsets exclude the class byte. Operation uses R for read, W for write and N for notify. [DEC]

### Time and settings

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| 0x09 | CURRENT_TIME | W | 10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (0 = none, 1 = manual, 4 = timezone change, 8 = DST) | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | [Tt]unnelled offsets: alert bitfields at 0 to 2, value at 3, flags at 4, connection interval u16le at 5, interval mode u16le at 7, auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12, connecting period at 13 | [DEC] |
| 0x13 | BASIC | R/W | Layout not recovered for this family | [?] |
| 0x15 | ALM_1 | R/W | First alarm record, 4 bytes per record in the shared client | [DEC][?] |
| 0x16 | ALM_2 | R/W | Remaining alarm records. The over-2-alarm flag is enabled, so the client merges the ALM_1 and ALM_2 reads into one alarm list | [DEC] |
| 0x18 | TMR | R/W | Countdown timer access flag enabled, layout not recovered for this family | [DEC][?] |
| 0x1D | DST_WATCH_STATE | R/W | 14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic, 0x04 = automatic replace. City value 0xFFFF marks an empty slot | [DEC] |
| 0x1E | DST_SETTING | R/W | 6 bytes: watch number at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots | [DEC] |
| 0x1F | CITY_NAME | R/W | City name strings. The city-name access flag is enabled for this family, so the connect sequence reads and writes city names around the DST settings | [DEC] |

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
2. Modify the BLE_SETTINGS payload as described in the payload layouts section, then write it back. [DEC]
3. Read MODULE_ID (class 0x26). The serial-number request that follows is a no-op for this family because the serial flag is disabled. [DEC]
4. Read WATCH_COND (class 0x28). The handler stores the payload and evaluates a watch-condition gate: the rest of the sequence runs only when the raw battery level is at least 18 or the temperature is at least 0 degrees. When the gate fails, the session jumps to the DST watch state read and skips the usage-statistics transfer and the AirData sequence. [DEC]
5. Run the usage-statistics transfer on DRSP category 0x05 when the gate passed. New connections finish with commit. Kinds 0, 1 and 4 finish with abort. Kind 3 finishes with abort and the once-a-day flag. Other kinds skip the transfer. [DEC]
6. Run the AirData update sequence when the gate passed. The sequence reads version information and the watch condition, compares the bundled DST data and watch software versions against the watch, and writes the pieces that differ. Kind 128 enters the post-BLE-update path of the sequence. [DEC]
7. Read DST_WATCH_STATE (class 0x1D), then write the computed DST values: write the DST watch state, read DST_SETTING (class 0x1E) twice, write the computed DST settings back, then read CITY_NAME (class 0x1F) for the home and world slots and write the computed city names back. The city-name step runs because the city-name access flag is enabled for this family. [DEC]
8. Request the DEX data block. The request notifies the phone-side data layer, which answers asynchronously with a data block. The handler waits up to 5000 ms for the block. [DEC]
9. Write the DEX data block when one arrived and its length is exactly 77 bytes. The write runs as a DRSP transaction on category 0x28 with CONVOY payload blocks. A missing block or a wrong length skips the write. [DEC]
10. Write CURRENT_TIME: class 0x09 followed by the 10-byte time payload. Kinds 3 and 4 use the no-wait-response variant. [DEC]
11. Kinds 3 and 4 disconnect at once. Other kinds wait 1000 ms and then finish the session. Kind 3 records an automatic-adjustment history entry. [DEC]

## Connection kinds

The connection kind is payload byte 7 of BLE_FEATURES, class 0x10 [DEC]. New connections accept kinds 0, 1, 9 and 10, and any other kind aborts with a kind mismatch [DEC]. Kinds 3 and 4 disconnect at once after the time write, and other kinds wait 1000 ms and then finish the session [DEC].

### Special kinds

| Kind | Meaning | Handling | Evidence |
| --- | --- | --- | --- |
| 2 | Find me | Session finishes at once with find-me success, no writes | [DEC] |
| 11 | Find me, not part-time | Dedicated task waits for a service-discovery-manager notification with command 1 | [DEC] |
| 6 | Reconnect, stopwatch | Dedicated task reads the stopwatch connection parameter (class 0x2B) and the stopwatch control (class 0x2C) | [DEC] |
| 7 | Location indicator | Dedicated task reads the location indicator (class 0x35) | [DEC] |
| 8 | Mission log | Second-half task with a BLE_SETTINGS read first | [DEC] |
| 17 | Fish log | Dedicated task runs the fish-data transfer | [DEC] |
| 128 | Reconnect after BLE update | AirData update sequence, then the second half | [DEC] |

No family 30 model exposes the stopwatch, location-indicator, mission-log or fish-log features, so kinds 6, 7, 8, 11 and 17 should not occur. [DEC][?]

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
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The per-model capability flags in the decompiled artifacts evaluate against the model index. All four models share family index 30, so flags that compare the family index apply to all four. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isUseAllFeatures | All-features tunnelling transport, [Tt]unnelled payload offsets, 19-byte watch name | [DEC] |
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two class identifiers, ALM_1 and ALM_2 reads merge | [DEC] |
| isEnableTmrSetting | Countdown timer settings access | [DEC] |
| isUseReadAndWriteCityName | City name reads and writes in the DST sequence | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City names rewritten on firmware update | [DEC] |
| isUseAirDataAllFile | Full AirData file set, bit 0x08 cleared in BLE_SETTINGS byte 4 | [DEC] |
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
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableExerciseSetting |
| isEnableTideData | isEnableReminderSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationManager | isEnableUserProfileSetting | isEnableModeCustomizeSetting |
| isUseWT5City | isUseWT2City | isUseLocationAndRadioInformation |
| isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile | isUseMultiple |
| isUseNotificationManagerServer | isUseScheduleTimerServer | isUseBleFirmAirData |
| isUseNordicBleFirmAirData | isUseSwimFirmAirData | isUseMap |
| isUseSonyFirm | isUseCasioFirm | isUseLeapSecond |
| isSmpPairing | isNeedCreateBond | isPairingInsteadOfLlsAl |
| isNeedGetSerial | isSendAnalyticsForAWS | isUseDstWatchStateAutoDstRep |
| isUseCEPData | isUseLLEData | isNoCheckTemperatureOnAirDataSequence |
| isNoCheckAirDataVersionDstId | isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery |
| isNeedReadQxCodeOnConfig | isNeedPendingNotification | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNeedCheckBatteryLevelBeforeUpdate | isHTDSTWatchStateAndDSTSettingWatch |
| isUseDisableMtuReqBitForBLEValue | isLegacyDefaultAutoReconnectTime | isUseShortReadTxPower |
| isTriggerEmailCheckFromWatch | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isCountUpConnectingPeriodValue |
| isUseShortConnectionInterval | isEnableHighPerformanceMode | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isStartQW3475LogReceiveOnConnected | isStartQW5618LogReceiveOnConnected | isStartDiveDataReceiveOnConnected |
| isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected | isStartQW3599LogReceiveOnConnected |
| isClearCurrentWatchNotificationList | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isAlwaysNotifyAirDataStartReason | isNeedCheckWatchSoftNotEraseBeforeUpdate | skipDEXSequence |

### Flag values

| Method | Value for family 30 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 255 (no model-specific threshold) | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 12, DRSP category 0x05, 76 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "3509" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5501 | [DEC] |

## Payload layouts

Offset convention: message arrays carry the feature class byte at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

On connect, the client sets BLE_SETTINGS bytes 0 to 2 to 0x0A and byte 3 to 0x06. It clears bits 0x04 and 0x08 in byte 4. The bit 0x08 clear applies because the all-AirData-files flag is enabled for this family. A Qualcomm-specific phone variant writes 0x0F instead of 0x0A. [DEC] The connection interval bytes 5 to 8 stay unchanged because the read-connection-interval flag is enabled. [DEC] Invalid auto-reconnect hour or minute values (markers 0xFF and 0xFE) are replaced with the default 00:30. [DEC]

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

| Category | Data | Size | Operation | Evidence |
| --- | --- | --- | --- | --- |
| 0x05 | Usage statistics, version 12 layout | 76 bytes expected | watch to phone | [DEC] |
| 0x02 | DST rule data | bundled blocks | phone to watch | [DEC] |
| 0x28 | DEX data block | exactly 77 bytes accepted | phone to watch | [DEC] |
| AirData channels | Watch software image | bundled files | phone to watch | [DEC] |

### Usage-statistics payload (category 0x05, version 12, 76 bytes)

The payload has two repeated sections followed by single logs. Section A holds 24 entries of 2 bytes each at offsets 0 to 47. Section B holds 7 entries of 2 bytes each at offsets 48 to 61. The DEX logs follow at offsets 62 to 75. [DEC]

| Offset | Size | Field name in the parser |
| --- | --- | --- |
| 0, stride 2, 24 entries | 1 per entry | BLE system log (byte 0 of each section A entry) |
| 1, stride 2, 24 entries | 1 per entry | Heavy load operation log (byte 1 of each section A entry) |
| 48, stride 2, 7 entries | 1 per entry | BLE auto-time trial log (byte 0 of each section B entry) |
| 49, stride 2, 7 entries | 1 per entry | Daily log reserved (byte 1 of each section B entry) |
| 62 | 2 | DEX key-switch count log |
| 64 | 1 | DEX key count log, Bluetooth mode |
| 65 | 1 | DEX key count log, DEX mode |
| 66 | 1 | DEX key count log, world time mode |
| 67 | 1 | DEX key count log, stopwatch mode |
| 68 | 1 | DEX key count log, timer mode |
| 69 | 1 | DEX key count log, alarm mode |
| 70 | 4 | DEX BLE stopwatch count log |
| 74 | 2 | DEX key mode shift log |

The byte-level encoding of each counter is not recovered. [?]

### DEX data write (category 0x28)

The DEX block originates on the phone side, not on the watch. The connect handler notifies the data layer, the data layer supplies the block, and the handler writes it back to the watch. [DEC] The write accepts exactly 77 bytes. Shorter or longer blocks are skipped. [DEC]

The write runs as a DRSP transaction on category 0x28 (decimal 40): a start command with the total length followed by CONVOY payload blocks of kind 0x05 sized to the negotiated MTU with 400 ms gaps between blocks, and an end command when all data is sent. A timeout or a watch start-state rejection aborts the transaction with command 3. [DEC] The watch answers the start with a start-state notification: start state 0 means accepted, and the reason bytes list why a rejection happened. [DEC]

The content and purpose of the 77-byte DEX block are not recovered. [?]

## Bond behaviour

The SMP pairing flag is disabled for all four models, so the new-connection flow never triggers a system bond request. The shared handler base contains a bond branch for SMP models, but this family never enters it. [DEC] The no-pairing flag is enabled, so the legacy pairing flow is skipped. [DEC] The create-bond flag is disabled. [DEC] The APP_INFO write at step 9 of the new-connection sequence acts as the pairing record: the watch stores the ten identifier bytes, and later reconnects compare them. [DEC]

Whether family 30 hardware requires or supports an OS-level bond is not verified. [?]

## Differences between models

The four models share one handler, one payload set and one capability set. The decompiled artifacts evaluate every capability flag identically for all four models, because every model-dependent check in the reviewed code compares the family index 30 rather than a single model constant. [DEC] The only model-dependent values are the advertised names. [DEC] No payload or sequence difference between the four models is present in the artifacts. [DEC] Whether the hardware differs is not verified. [?]

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

- [DEC] Everything in this document: model list, handler routing, service and characteristic UUIDs, feature class identifiers, connection sequence, payload layouts, bulk transfer framing, capability flags, bond behaviour. Derived from the decompiled Casio software artifacts.
- [?] All hardware behaviour of this family, listed in the open questions below.

### Quirks

1. The watch-condition gate can skip the usage-statistics transfer and the AirData sequence entirely when the battery raw level is below 18 and the temperature is below 0 degrees. The session still reads the DST watch state and writes the time. [DEC]
2. Kind 4 joins kinds 0 and 1 in the usage-statistics abort branch for this family, where the other families in this batch abort only for kinds 0 and 1. [DEC]
3. The BLE firmware update flag is disabled for this family even though the BLE firmware server folder and file identifiers evaluate to valid values ("14531-03" and "03"). The identifiers are unreachable in the connect sequence. [DEC]
4. This family is the only one in this batch with the city-name access flag enabled, so its DST sequence reads and writes city names around the DST settings. [DEC]
5. This family is the only one in this batch that runs the DEX data sequence on connect. [DEC]
6. The usage-statistics layout is version 12 with 76 bytes, the smallest of the four families in this batch. [DEC]
7. The DEX write accepts exactly 77 bytes. Other lengths are skipped without an error. [DEC]

### Open questions

1. Payload layouts for BASIC (0x13), ALM_1 (0x15), ALM_2 (0x16) and TMR (0x18). The alarm and timer flags are enabled, but no layouts were recovered. [?]
2. The full BLE_FEATURES payload layout beyond the connection-kind byte. [?]
3. The byte-level encoding of the usage-statistics counters. [?]
4. The content and purpose of the 77-byte DEX block, and which phone-side service supplies it. [?]
5. The city-name payload layout for class 0x1F on this family. [?]
6. The exact transaction framing of the AirData watch-software channel. [?]
7. Whether kinds 6, 7, 8, 11 and 17 can occur on family 30 hardware. [?]
8. Whether family 30 hardware requires or supports an OS-level bond. [?]
9. The behaviour of the watch-condition gate on hardware: whether a real watch ever reports values that fail the gate. [?]
