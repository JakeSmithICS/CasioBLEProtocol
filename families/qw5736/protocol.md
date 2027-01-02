# QW5736 family protocol map

Protocol family 33, connection handler QW5736Handler. One watch model, GA-B010, sits in this family. Every statement below derives from the decompiled Casio software artifacts unless marked otherwise.

Verification marks: [DEC] from the decompiled Casio software artifacts, [HW] confirmed by hardware captures or community projects, [?] not recovered or needs hardware verification. No community project covers the GA-B010, so this map carries no [HW] marks. Community captures exist for the F-B100W (family qw3552) and the GBD-200 (family qw3475) only.

Offset convention: feature payloads travel with the feature class byte at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

## Scope

Family index 33 groups one model under the handler QW5736Handler. The handler factory routes dispatch case 130 to this handler. [DEC]

| Model | Advertised contain-name | Family index | Handler switch case | Marks |
|---|---|---|---|---|
| GA_B010 | GA-B010 | 33 | 130 | [DEC] |

The advertised name carries the prefix "CASIO " before the contain-name, for example "CASIO GA-B010". [DEC]

## GATT services and characteristics

The handler requires one primary service, the Casio Watch Features service 26eb000d-b012-49a8-b1f8-394fb2032b0f. The configuration fails if that service is missing. [DEC] All feature access tunnels through two characteristics on that service. [DEC]

| Name | UUID | Direction | Role | Marks |
|---|---|---|---|---|
| Casio Watch Features service | 26eb000d-b012-49a8-b1f8-394fb2032b0f | primary service | Required service for this handler | [DEC] |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Read request, one class byte plus optional parameter bytes | [DEC] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | both directions | Feature writes and all feature notifications | [DEC] |
| MULTIPLE_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | Packed multi-feature read request, unused by this family | [DEC] |
| MULTIPLE_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | both directions | Packed multi-feature channel, CCC write is attempted and skipped when absent | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer control | [DEC] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | both directions | Bulk transfer payload | [DEC] |
| Casio Current Time service | 26eb0002-b012-49a8-b1f8-394fb2032b0f | service | Current time source, reached through the tunnel on this family | [DEC] |
| CURRENT_TIME | 00002a2b-0000-1000-8000-00805f9b34fb | phone to watch, write | Time payload characteristic, tunnelled as class 0x09 | [DEC] |
| Tx Power service | 00001804-0000-1000-8000-00805f9b34fb | service | Optional wait-for-connection check | [DEC] |
| TX_POWER_LEVEL | 00002a07-0000-1000-8000-00805f9b34fb | read | Read when the client waits for connection | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | phone to watch, write | Notification enable, value 01 00 | [DEC] |

The artifacts define further characteristics on the Watch Features service under the base 26ebXXXX-b012-49a8-b1f8-394fb2032b0f, for example BLE_FEATURES 26eb000e, BLE_SETTINGS 26eb000f, DST_WATCH_STATE 26eb0025, DST_SETTING 26eb0026, CITY_NAME 26eb0027, VERSION_INFORMATION 26eb0028, APP_INFORMATION 26eb002a and WATCH_NAME 26eb002b. On this family the client does not address them directly. Every access goes through the tunnel classes listed in the feature table. [DEC]

A read writes the bare class byte to ALL_REQ, and the answer arrives as an ALL_FEAT notification with the same class byte at index 0 followed by the payload. A write sends class byte plus payload to ALL_FEAT, capped at 20 bytes total. A notification whose first byte is 0xFF signals an error, and the following byte carries the status. Read and write waits time out at 10 seconds. [DEC]

The packed multi-feature channel stays disabled for this family. The model flag for multiple access is false, so the connect sequence attempts the MULTIPLE_FEAT CCC write, the client finds no multiple server, and the step completes without a write. [DEC]

## Feature and opcode table

Dir uses R for read, W for write and N for notify.

### Time and settings

| ID | Name | Dir | Notes | Marks |
|---|---|---|---|---|
| 0x09 | CURRENT_TIME | W | | [DEC] |
| 0x11 | BLE_SETTINGS | R/W | | [DEC] |
| 0x13 | BASIC | R/W | Not read during connect on this handler. Flag-gated settings access exists | [DEC][?] |
| 0x15 | ALM_1 | R/W | Not read during connect on this handler. Alarm settings flag is enabled | [DEC][?] |
| 0x16 | ALM_2 | R/W | Not read during connect on this handler. The over-two-alarm flag is enabled, so alarm records span two feature IDs | [DEC][?] |
| 0x18 | TMR | R/W | Not read during connect on this handler. Timer settings flag is enabled | [DEC][?] |
| 0x2D | EXERCISE | R/W | Not read during connect on this handler. Exercise settings flag is enabled | [DEC][?] |

### World time and DST

| ID | Name | Dir | Notes | Marks |
|---|---|---|---|---|
| 0x1D | DST_WATCH_STATE | R/W | | [DEC] |
| 0x1E | DST_SETTING | R/W | | [DEC] |
| 0x1F | CITY_NAME | R/W | Read and written during the DST write sequence because the city-name flag is enabled. Layout not recovered | [DEC][?] |

The location-and-radio-information flag is disabled for this model, so the DST write sequence skips that feature, and the sensor-settings flag is disabled as well. [DEC]

### Identity and status

| ID | Name | Dir | Notes | Marks |
|---|---|---|---|---|
| 0x10 | BLE_FEATURES | R | | [DEC] |
| 0x22 | APP_INFO | R/W | | [DEC] |
| 0x23 | WATCH_NAME | R/W | | [DEC] |
| 0x26 | MODULE_ID | R | | [DEC] |
| 0x28 | WATCH_COND | R | | [DEC] |

## Connect sequence

The handler runs a message-driven state machine. Message 999 aborts the session with a failure cause. Step waits time out at 20 seconds, short waits at 10 seconds. [DEC]

### New connection

1. After service discovery the client checks the primary service list, then starts the configuration. [DEC]
2. If the client waits for connection, it reads TX_POWER_LEVEL and retries every 3000 ms until the read succeeds. Otherwise it writes the ALL_FEAT CCC descriptor with value 01 00. [DEC]
3. It writes the MULTIPLE_FEAT CCC descriptor. This family has no multiple server, so the step ends without a write. [DEC]
4. Read WATCH_NAME: write 0x23 to ALL_REQ. The answer arrives on ALL_FEAT as 0x23 followed by the UTF-8 name bytes, zero padded. [DEC]
5. Read BLE_FEATURES: write 0x10 to ALL_REQ. Payload byte 7 holds the connection kind. [DEC]
6. New connections accept kinds 0, 1, 9 and 10. Any other kind aborts with a kind mismatch. [DEC]
7. The model sets the SMP pairing flag. An unbonded watch triggers the system bond flow at this point, with PIN bytes 00 and a 60 second timeout. A bonded watch continues at step 8. [DEC]
8. Write APP_INFO: 0x22 followed by 10 identifier bytes and one OS byte with value 02, written to ALL_FEAT. [DEC]
9. The client stores the read watch name and enters the second half. [DEC]

### Reconnection

A registered watch takes a different first half before the shared second half. [DEC]

1. Enable ALL_FEAT notifications as above, then attempt the MULTIPLE_FEAT CCC write as above. [DEC]
2. Read APP_INFO: write 0x22 to ALL_REQ. The client compares the 10 identifier bytes and the OS byte against the stored value. A mismatch deletes the watch record and aborts. [DEC]
3. Read BLE_FEATURES for the connection kind as above. [DEC]
4. Run the AirData watch-setting write. A pending setting change flags a return-setting update and the client reads BLE_FEATURES again. [DEC]
5. Write WATCH_NAME back with the stored name: 0x23 followed by the name bytes to ALL_FEAT. [DEC]
6. Enter the shared second half. Kind 128 skips the name write and enters the AirData update directly. [DEC]

### Second half, all connection kinds

Kinds 0, 1, 5, 9 and 10 enter at step 1. Kinds 3 and 4 enter at step 2. Kind 128 enters at step 8. [DEC]

1. Read BLE_SETTINGS: write 0x11 to ALL_REQ. The client modifies the payload and writes it back as 0x11 plus the modified bytes to ALL_FEAT. The feature table lists the changed bytes. [DEC]
2. Read MODULE_ID: write 0x26 to ALL_REQ. The client stores the payload as a hex string and requests the watch serial number, which does nothing because the serial flag is disabled for this model. [DEC]
3. Read WATCH_COND: write 0x28 to ALL_REQ. The client evaluates the watch-condition gate on the payload. [DEC]
4. The gate passes when the raw battery level is at least 18 or the signed temperature is at least 0. When the gate fails, the usage-statistics transfer and the AirData sequence are skipped. [DEC]
5. Receive the usage-statistics transfer on DRSP category 0x05 when the gate passes. After a new pairing the transfer runs with the end-and-commit timeout type. On reconnects of kinds 0 and 1 it runs with the abort timeout type, and kind 3 runs with abort plus the once-a-day guard. Other kinds skip the transfer. [DEC]
6. Request the DEX block. The watch pushes it as a notification, and the client waits up to 5000 ms. A payload of exactly 77 bytes gets written back over DRSP category 0x28 and CONVOY. Shorter or longer payloads are skipped. The notification channel for the DEX block is not recovered. [DEC][?]
7. Receive the lifelog record on DRSP category 0x11 with the watch-driven mode. [DEC]
8. Run the AirData sequence against bundled DST and firmware data when the gate passes. [DEC]
9. Read DST_WATCH_STATE: write 0x1D to ALL_REQ. The client builds new values and writes them back. The write sequence reads DST_SETTING (0x1E) twice, writes both slots, then handles city names where the flags allow. [DEC]
10. Write CURRENT_TIME: 0x09 followed by the 10-byte time payload with reason byte 01, written to ALL_FEAT. Kinds 3 and 4 use the no-wait-response variant, which proceeds after 1000 ms without waiting for the write confirmation. [DEC]
11. Kinds 3 and 4 disconnect at once with a success-and-disconnect cause. Other kinds finish the session. [DEC]

## Connection kinds

The connection kind is payload byte 7 of the BLE_FEATURES read (class 0x10). [DEC]

### Branch behaviour by connection kind

| Kind | Meaning | New connect | Second half entry | Session end | Marks |
|---|---|---|---|---|---|
| 0 | Pairing | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 1 | Reconnect | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 2 | Find me | rejected | finishes at once with find-me success | immediate | [DEC] |
| 3 | Automatic time | rejected | MODULE_ID read | disconnect after time write | [DEC] |
| 4 | Get time | rejected | MODULE_ID read | disconnect after time write | [DEC] |
| 5 | Return setting | rejected | BLE_SETTINGS read and write | finish | [DEC] |
| 9 | Pairing, no part-time link | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 10 | Reconnect, no part-time link | accepted | BLE_SETTINGS read and write | finish | [DEC] |
| 128 | Reconnect after BLE update | rejected | AirData write directly | finish | [DEC] |

Kinds 6, 7, 8, 11 and 17 select dedicated tasks for stopwatch, location-indicator, mission-log, find-me and fish-log sessions in the shared base class. No family 33 feature flag exposes those features, so these kinds should not occur on this model. [DEC][?]

## Capability matrix

The per-model capability flags in the decompiled artifacts evaluate against the family index and the model constant. The family has one model, so each flag has one value. [DEC]

### Enabled flags

| Flag | Effect | Marks |
|---|---|---|
| isEnableAlmSetting | Alarm settings access | [DEC] |
| isUseOver2AlmSetting | Alarm records span two feature IDs | [DEC] |
| isEnableTmrSetting | Timer settings access | [DEC] |
| isEnableExerciseSetting | Exercise profile feature 0x2D | [DEC] |
| isPartTimeLink | Part-time link session model | [DEC] |
| isUseReadConnectionInterval | Connection interval bytes stay unchanged on connect | [DEC] |
| enableExtendConnectingServer | Extended connect handling | [DEC] |
| isNoPairing | No legacy pairing flow after the settings write | [DEC] |
| isLimitedWatchName | Limited name handling for unpaired watches | [DEC] |
| isUseGoogleAnalyticsData | Usage-statistics transfer on connect | [DEC] |
| isUseSpecificateSettingForBLEValue | Connect-time BLE_SETTINGS rewrite | [DEC] |
| isUseAllFeatures | All-features tunnelling transport | [DEC] |
| isUseAirDataAllFile | Full AirData file set | [DEC] |
| isSmpPairing | SMP pairing during first connect | [DEC] |
| isUseReadAndWriteCityName | City name read and write in the DST sequence | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | City name rewritten on firmware update | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | Basic settings rewritten on firmware update | [DEC] |
| isUseBleFirmAirData | BLE firmware update channel | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | BLE firmware updates before watch software | [DEC] |
| isUseWatchSoft | Watch software update channel | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | DST mismatch at time write forces a reconnect | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | Battery level rides in usage statistics | [DEC] |

### Disabled flags

Every flag below evaluates false for GA-B010. [DEC]

| Flag | Flag | Flag |
|---|---|---|
| isWorkSpeedServer | isEnableAppControl | isEnableHighPerformanceMode |
| isEnableStwTargetTimeSetting | isEnableProgramTmrSetting | isEnableTimerNameSetting |
| isEnableTideData | isEnableReminderSetting | isEnableRunModeFaceSetting |
| isEnableCustomAlertSetting | isEnableRunMeasurementSetting | isEnableHeartRateMonitorSetting |
| isEnableNotificationMethodSetting | isEnableNotificationManager | isEnableNotificationManagerLanguageSetting |
| isEnableNotificationManagerTextSizeSetting | isEnableTargetValueSetting | isEnableUserProfileSetting |
| isEnableMarkingNaviPointSetting | isEnableModeCustomizeSetting | isEnableModeCustomize2Setting |
| isEnableModeCustomize3Setting | isEnableBTCustomDispSetting | isUseWT5City |
| isUseWT2City | isUseCityNameThreeLetterCode | isUseCityNameOnDstSettings |
| isUseLocationAndRadioInformation | isUseLocationAndRadioInformationOnHighAccuracy | isReadLocationAndRadioInformationBeforeWriteDstWatchState |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | isUseReadAndWriteSettingForSensor | isUseReadAndWriteSettingForUserProfile |
| isUseReadAndWriteTideData | isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | isUseReadAndWriteSettingForBTCustomDispOnUpdateROM |
| isNothingToRewriteOnUpdateROM | isUseDstWatchStateAutoDstRep | isPartTimeLinkAndAlwaysConnect |
| isUseMultiple | isUseNotificationManagerServer | isUseScheduleTimerServer |
| isUseShortConnectionInterval | isTriggerEmailCheckFromWatch | isWriteCurrentTimeOnChangedCasioANotWReqNot |
| isUseSTWOnExtendConnecting | isMoveHandOnChangeDay | isRequestConnectionPriorityOnConnect |
| isSpecialSupportForRandomAddress | isNeedCurrentTimeDiff | isUseDisableMtuReqBitForBLEValue |
| isCountUpConnectingPeriodValue | isUseShortReadTxPower | isLegacyDefaultAutoReconnectTime |
| isNeedGetSerial | isSendAnalyticsForAWS | isStartQW3475LogReceiveOnConnected |
| isStartQW3475WriteCEPDataOnConnected | isStartQW3515WriteLLEDataOnConnected | isStartQW5618LogReceiveOnConnected |
| isStartDiveDataReceiveOnConnected | isStartQW5641LogReceiveOnConnected | isStartQW3515LogReceiveOnConnected |
| isStartQW3599LogReceiveOnConnected | isClearCurrentWatchNotificationList | isUseCEPData |
| isUseLLEData | isUseLeapSecond | isUseMap |
| isUseSonyFirm | isUseCasioFirm | isUseNordicBleFirmAirData |
| isUseSwimFirmAirData | isNoCheckTemperatureOnAirDataSequence | isNoCheckAirDataVersionDstId |
| isAlwaysNotifyAirDataStartReason | isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo |
| isCheckBatteryLevelOnUpdateROM | isUsePrimaryBattery | isNeedReadQxCodeOnConfig |
| isNeedCreateBond | isPairingInsteadOfLlsAl | isUseSotbWatchSoft |
| isUseStmWatchSoft | isNeedCheckWatchSoftNotEraseBeforeUpdate | isNeedCheckBatteryLevelBeforeUpdate |
| skipDEXSequence | isNeedPendingNotification | |

The DEX skip flag is disabled, so the DEX request and write-back run on every connection where the watch pushes a block. [DEC]

### Flag values

| Method | Value for GA-B010 | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 20 on the raw battery scale | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 16, DRSP category 0x05, 220 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5713" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "5736" | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "14531-03" (Dialog DA14531) | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "03" | [DEC] |
| getTzLibDstIdConvertAddress | timezone library address variant QW5713 | [DEC] |

## Payload layouts

Payload offsets exclude the class byte.

### Current time (class 0x09, write)

10 bytes: year u16le at 0, month at 2, day at 3, hour at 4, minute at 5, second at 6, weekday at 7 (1 = Monday to 7 = Sunday), fraction at 8 (milliseconds x 256 / 1000), reason at 9 (1 = manual write on connect) [DEC]

### BLE settings (class 0x11, read and write)

Connect rewrite sets bytes 0 to 2 to 10 (15 on Qualcomm BT 5.0 stacks), byte 3 to 6, clears bit 0x04 in byte 4 and clears bit 0x08 when the full AirData file set flag is set. Auto-reconnect hour at 11 (bit 7 set means disabled), minute at 12. Invalid values 0xFF and 0xFE get replaced with the default 00:30. Termination byte at 9 (0 = terminate, 3 = terminate and advertise again) [DEC]

The BLE_SETTINGS write path also shifts the auto-reconnect hour and minute to avoid collisions with the automatic time sessions of other paired watches. The model allows 4 automatic time sessions per day, which gives 00:30, 06:30, 12:30 and 18:30 from the default base 00:30. [DEC]

### DST watch state (class 0x1D, read and write)

14 bytes: home watch number at 0, world watch number at 1, home DST state at 2, world DST state at 3, city numbers u16le at 4, 6, 8, 10 and 12. State bits: 0x01 = DST on, 0x02 = automatic, 0x04 = automatic replace. City value 0xFFFF marks an empty slot [DEC]

The model sets the high-transparency DST flag. When the phone-computed DST state differs from the watch DST state at the current time write, the client skips the write and returns status 4097, which forces a reconnect to update the DST settings first. [DEC]

The client rewrites the DST_WATCH_STATE payload on connect: watch numbers become 0 and 1, the home city number is replaced with the phone-computed home city, world city slots 2 to 4 are cleared to 0xFFFF, and the home DST state is recomputed. The automatic-replace state bit exists in the artifacts, but the model flag for automatic DST replace is disabled. [DEC]

### DST setting (class 0x1E, read and write)

6 bytes: unit at 0 (0 = home, 1 = world), city number u16le at 1, UTC offset at 3 in 15-minute units (signed), DST offset at 4 in 15-minute units, rule identifier at 5. Two reads return the two slots [DEC]

### BLE features (class 0x10, read)

Payload byte 7 holds the connection kind [DEC]

### App info (class 0x22, read and write)

11 bytes: 10 identifier bytes plus OS byte at 10 (2 = Android). A reconnect read must match the stored identifier [DEC]

### Watch name (class 0x23, read and write)

UTF-8, zero-padded, truncated to the limited watch name length [DEC]

### Module ID (class 0x26, read)

Module identifier as a hex string, stored when it differs from the stored value [DEC]

### Watch condition (class 0x28, read)

Battery level raw at 0, temperature signed at 1, flash status bits at 2, ephemeris request at 3 (value 1), MTU u16le at 4, log-data status at 6 (1 or 2 means data waiting), modified flags at 7 (bit 0 = Bluetooth settings, bit 1 = home city DST, bit 2 = status change not permitted), lifelog status at 8 [DEC]

### Usage statistics layout (category 0x05, version 16, 220 bytes)

Named fields from the parser constants in the artifacts. [DEC]

| Offset | Size | Meaning |
|---|---|---|
| 0 | 1 | Battery log, every 2 hours |
| 1 | 1 | Temperature log, every 2 hours |
| 2 | 1 | Power generation log, every 2 hours |
| 3 | 1 | Recover system log |
| 4 | 1 | BLE system log |
| 5 | 1 | Heavy load operation log |
| 6 | 144 | Data A, 24 records of 6 bytes |
| 144 | 1 | BLE automatic-time trial log |
| 158 | 1 | Latest battery log |
| 159 | 1 | Latest temperature log |
| 160 | 1 | Latest power generation log |
| 161 | 1 | Latest power generation log, reserved |
| 162 | 18 | Battery log, every 8 hours |
| 180 | 18 | Temperature log, every 8 hours |
| 198 | 18 | Power generation log, every 8 hours |
| 216 | 2 | First sleep time log |
| 218 | 2 | Sleep time log |

The parser also defines a data B group of 7 records of 2 bytes, and its exact offset overlaps the named fields above. The placement is not fully resolved. [DEC][?] Scaling and encoding per field are not recovered. [?]

## Bulk transfers

Bulk data moves through the DRSP control characteristic and the CONVOY data characteristic. [DEC]

DRSP request packet, phone to watch, 5 bytes. [DEC]

| Field | Offset | Size | Meaning |
|---|---|---|---|
| Command | 0 | 1 | 0 = start, 3 = abort, 4 = end and commit |
| Category | 1 | 1 | Transfer category, see the table below |
| Length | 2 | 3 | Length little-endian 24-bit, zero on start for watch-driven transfers |

The DRSP notification packet from the watch carries command at 0, category at 1, total length little-endian 24-bit at 2 to 4, and unit little-endian 16-bit at 5 to 6. [DEC] CONVOY notifications carry raw payload blocks, and the receiver concatenates them until the announced length arrives. [DEC] A two-byte CONVOY notification with bytes 03 00 cancels the transfer. [DEC] Transfer timeouts sit at 5 seconds, and the DRSP write timeout sits at 20 seconds. [DEC]

### Categories this family uses

| Category | Data | Finish behaviour | Marks |
|---|---|---|---|
| 0x05 | Usage statistics, version 16 layout, 220 bytes fixed | new connections commit with command 4, reconnects abort with command 3 on timeout | [DEC] |
| 0x11 | Lifelog record | watch-driven, start with length zero, watch announces the total length | [DEC] |
| 0x28 | DEX block write, phone to watch | start with length 77, then 77 payload bytes on CONVOY in MTU-sized chunks | [DEC] |

The receive path applies no byte inversion and no CRC check to these categories. The DEX write path chunks the payload by the negotiated MTU minus 4 bytes and applies no inversion and no CRC. The inversion and the CRC-16 belong to the sector-based write path used for firmware and AirData blocks. [DEC] The lifelog record layout is not recovered. [?]

## Bond behaviour

The model sets the SMP pairing flag. On a new connection with kind 0, 1, 9 or 10 the client checks the bond state after reading BLE_FEATURES. An unbonded watch triggers the system bond flow with PIN bytes 00 and a 60 second timeout, and the configuration waits for bonding before service discovery completes. A bonded watch continues directly to the APP_INFO write. [DEC]

The legacy pairing path after the BLE_SETTINGS write is disabled for this model, because the no-pairing flag is set. A write status of 5 on BLE_SETTINGS signals a pairing error and leaves the session waiting for the bond flow. [DEC]

The reconnect path compares the APP_INFO identifier against the stored value. A mismatch deletes the watch record and aborts the session. [DEC]

## Differences between models

The family has one model, so no inter-model differences exist inside the family. Against the sibling single-model families that share the same base class, this handler adds three steps that family 26 does not run: the MODULE_ID read, the WATCH_COND read with its battery and temperature gate, and the DEX request with the 77-byte write-back. It drops the fish data transfer and the mode-customise read that family 26 runs. Family 38 shares the MODULE_ID and WATCH_COND reads but skips the usage-statistics transfer and the DEX sequence, and uses the packed multi-feature channel for the DST read. [DEC]

One quirk deserves attention. The watch-condition gate in the handler compares the raw battery level against the literal 18, while the model battery threshold flag evaluates to 20. The two values serve different paths, and the gate value is the one that decides whether the usage-statistics transfer and the AirData sequence run. [DEC]

## Verification status

**Hardware captures are needed for this family.** Most models here have no capture behind them yet. See [how to contribute](../../CONTRIBUTING.md) to verify this map on a real watch.

Derived from the decompiled Casio software artifacts [DEC]: the dispatch case, the service and characteristic UUIDs, the tunnelling formats, the full connect sequence, the connection kind table, the capability flags and their values, the BLE_SETTINGS connect rewrite, the DST payload layouts, the watch-condition gate, the DEX write-back size, the DRSP and CONVOY packet formats, the transfer categories, and the pairing behaviour.

Confirmed by hardware captures or community projects [HW]: none. The community projects cover the F-B100W (family qw3552) and the GBD-200 (family qw3475) only. Both share the all-features tunnelling transport with this family, so their captures corroborate the transport layer in general, but no capture covers the GA-B010.

Not recovered [?]: the lifelog record layout on category 0x11, the DEX block content and its notification channel, the data B placement in the usage-statistics layout, the CITY_NAME payload layout, the BASIC, ALM_1, ALM_2, TMR and EXERCISE payload layouts, the scaling of the usage-statistics fields, the MODULE_ID value for this model, the raw battery scale to percent mapping, and whether connection kinds 6, 7, 8, 11 and 17 can occur on this hardware.
