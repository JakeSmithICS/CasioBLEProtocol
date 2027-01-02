# QW5672 family protocol map

## Scope

`QW5672Handler` handles 7 device entries at family index 29. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `MTG_B3000` | `MTG-B3000` | 29 | 112 | [DEC] |
| `OCW_5700` | `OCW-5700` | 29 | 113 | [DEC] |
| `MTG_B3100` | `MTG-B3100` | 29 | 114 | [DEC] |
| `OCW_5800` | `OCW-5800` | 29 | 115 | [DEC] |
| `GST_B1000` | `GST-B1000` | 29 | 116 | [DEC] |
| `GMC_B2500` | `GMC-B2500` | 29 | 117 | [DEC] |
| `EQB_1300` | `EQB-1300` | 29 | 118 | [DEC] |

The class extends `UseAllFeaturesModelHandlerBase`, which provides the first-half handshake shared by all All-Features models [DEC].

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

No service or characteristic UUIDs are recorded for this family [?]. The handshake and the bulk transfers name the ALL_FEAT, MULTIPLE_ALL_FEAT, DRSP and CONVOY channels, with CCC descriptor writes of 01 00 [DEC].

## Feature and opcode table

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x09` | CURRENT_TIME | W | See payload layouts | [DEC] |
| `0x10` | BLE_FEATURES | R | See payload layouts | [DEC] |
| `0x11` | SETTING_FOR_BLE | R/W | See payload layouts | [DEC] |
| `0x13` | SETTING_FOR_BASIC | R/W | Read and written back during ROM update only (`isUseReadAndWriteSettingForBasicOnUpdateROM()` true) [DEC]. Byte layout not recovered [?] | [DEC] |
| `0x15` | SETTING_FOR_ALM_1 | R/W | Alarm 1 setting. Enabled (`isEnableAlmSetting()` true) [DEC]. Byte layout not recovered for this family [?] | [DEC] |
| `0x18` | SETTING_FOR_TMR | R/W | Timer setting. Enabled (`isEnableTmrSetting()` true) [DEC]. Byte layout not recovered for this family [?] | [DEC] |
| `0x1D` | DST_WATCH_STATE | R/W | See payload layouts | [DEC] |
| `0x1E` | DST_SETTING | R/W | See payload layouts | [DEC] |
| `0x20` | VERSION_INFORMATION | R | See payload layouts | [DEC] |
| `0x22` | APP_INFORMATION | R/W | See payload layouts | [DEC] |
| `0x23` | WATCH_NAME | R/W | See payload layouts | [DEC] |
| `0x24` | LOCATION_AND_RADIO_INFORMATION | R/W | Group A only (`isUseLocationAndRadioInformation()` true). Read before DST watch state write. Byte layout not recovered [?] | [DEC] |
| `0x26` | MODULE_ID | R | See payload layouts | [DEC] |
| `0x28` | WATCH_CONDITION | R | See payload layouts | [DEC] |

Alarm 2 to 5 (feature `0x16`) is not used. `isUseOver2AlmSetting()` is false for all family 29 models [DEC].

## Connect sequence

The handshake runs in two halves. The base class handles the first half. The QW5672 second-half task handles the rest [DEC].

### First half, new connect

1. Enable ALL_FEAT notifications. CCC write `01 00` to the ALL_FEAT descriptor [DEC].
2. Enable MULTIPLE_ALL_FEAT notifications. CCC write `01 00` [DEC]. Family 29 does not use multiple-packed mode (`isUseMultiple()` false) [DEC].
3. Read WATCH_NAME (feature `0x23`). Response is a UTF-8 string, zero bytes stripped [DEC].
4. Read BLE_FEATURES (feature `0x10`). Payload byte 7 holds the connection kind [DEC].
5. If kind is 0, 1, 9 or 10, write APP_INFO (feature `0x22`). Payload is 11 bytes: 10 random app ID bytes plus OS byte `0x02` (Android) [DEC]. Family 29 has `isSmpPairing()` false, so no bond is created at this point [DEC].
6. Any other kind at this stage fails with MISMATCH_KINDS_OF_CONNECTION [DEC].

### First half, reconnect

1. Enable ALL_FEAT and MULTIPLE_ALL_FEAT notifications as above [DEC].
2. Read APP_INFO (feature `0x22`). The response must match the persisted 10-byte app ID and OS byte `0x02`. A mismatch deletes the watch record and fails with MISMATCH_AI [DEC].
3. Read BLE_FEATURES (feature `0x10`) for the connection kind [DEC].
4. Run the AirData write-setting sequence for the connection kind [DEC].
5. Write WATCH_NAME (feature `0x23`) with the stored name [DEC].
6. Enter the second half [DEC].

### Second half, kinds 0, 1, 5, 9, 10

1. Read SETTING_FOR_BLE (feature `0x11`) [DEC].
2. Write SETTING_FOR_BLE (feature `0x11`) back. The write adjusts the auto-reconnect hour and minute to avoid collisions with other paired watches [DEC].
3. Read MODULE_ID (feature `0x26`). The payload is the module ID as a hex string [DEC].
4. Read WATCH_COND (feature `0x28`) [DEC].
5. Transfer Google Analytics data via DRSP category `0x05`. On new connect the reset flag is set, so the transfer runs with END timeout and force true. On reconnect, kinds 0 and 1 abort with force true, kind 3 aborts with force false, and other kinds skip the transfer [DEC].
6. Run the AirData update sequence (DST data, watch soft, BLE firmware version checks) [DEC].
7. Read DST_WATCH_STATE (feature `0x1D`) [DEC].
8. Write DST watch state values back, created from the current city and timezone data [DEC].
9. Write CURRENT_TIME (feature `0x09`). Kinds 3 and 4 use a no-wait-response variant [DEC].
10. Kinds 3 and 4 set SUCCESS_AND_DISCONNECT. All other kinds sleep 1000 ms then finish [DEC].

### Second half, kind 2 (find me)

The session finishes immediately with SUCCESS_FINDME after the first half. No second-half steps run [DEC].

### Second half, kind 128 (after BLE update)

The AirData write runs directly after the first half. The DST and time steps are skipped [DEC].

## Connection kinds

The connection kind arrives in BLE_FEATURES (feature `0x10`) payload byte 7 [DEC].

| Kind | Name | Behaviour in this family |
| --- | --- | --- |
| 0 | Pairing | Full handshake. GA transfer runs with END timeout on new connect, aborts with force on reconnect [DEC] |
| 1 | Reconnect (phone-initiated) | Full handshake. GA transfer runs with END timeout on new connect, aborts with force on reconnect [DEC] |
| 2 | Find me (watch button) | Finish after first half as SUCCESS_FINDME [DEC] |
| 3 | Automatic time adjustment | Skip SETTING_FOR_BLE, GA transfer abort no force, write time no-wait, disconnect [DEC] |
| 4 | Get time (watch button) | Skip SETTING_FOR_BLE, no GA transfer, write time no-wait, disconnect [DEC] |
| 5 | Return setting | Full handshake [DEC] |
| 9 | Reconnect variant | Full handshake [DEC] |
| 10 | Reconnect variant | Full handshake [DEC] |
| 128 | Reconnect after BLE update | AirData write only [DEC] |

Kinds 6 (STW reconnect), 7 (location indicator), 8 (mission log), 11 (find me not part-time) and 17 (fish log) have dedicated second-half tasks in the base class. No family 29 model is known to emit these kinds [?].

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
| `isEnableTmrSetting` | Enabled | [DEC] |
| `isEnableProgramTmrSetting` | Disabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Disabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Disabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Enabled for `MTG-B3000`. Disabled for the other entries | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

Flags evaluated from the DeviceType enum for family index 29 [DEC]. Group A = MTG-B3000, OCW-5700, MTG-B3100, OCW-5800. Group B = GST-B1000, GMC-B2500, EQB-1300.

### Enabled for all family 29 models

| Capability | Mark |
|---|---|
| Alarm setting (`isEnableAlmSetting`) | [DEC] |
| Timer setting (`isEnableTmrSetting`) | [DEC] |
| Part-time link (`isPartTimeLink`) | [DEC] |
| All Features transport (`isUseAllFeatures`) | [DEC] |
| AirData all-file (`isUseAirDataAllFile`) | [DEC] |
| BLE firmware AirData (`isUseBleFirmAirData`) | [DEC] |
| Watch soft update (`isUseWatchSoft`) | [DEC] |
| Google Analytics data (`isUseGoogleAnalyticsData`) | [DEC] |
| Send analytics for AWS (`isSendAnalyticsForAWS`) | [DEC] |
| No pairing required (`isNoPairing`) | [DEC] |
| Limited watch name (`isLimitedWatchName`) | [DEC] |
| Read connection interval (`isUseReadConnectionInterval`) | [DEC] |
| Specificate setting for BLE value (`isUseSpecificateSettingForBLEValue`) | [DEC] |
| Extend connecting server (`enableExtendConnectingServer`) | [DEC] |
| Basic setting rewrite on ROM update (`isUseReadAndWriteSettingForBasicOnUpdateROM`) | [DEC] |
| BLE firm update before watch soft (`isNeedUpdateBleFirmBeforeWriteWatchSoft`) | [DEC] |
| Time adjustment count = 4 per day (`getTimeAdjustmentCount`) | [DEC] |

### Disabled for all family 29 models

| Capability | Mark |
|---|---|
| SMP pairing (`isSmpPairing`) | [DEC] |
| Multiple-packed features (`isUseMultiple`) | [DEC] |
| Always-connect (`isPartTimeLinkAndAlwaysConnect`) | [DEC] |
| Notification manager (`isEnableNotificationManager`) | [DEC] |
| Heart rate monitor (`isEnableHeartRateMonitorSetting`) | [DEC] |
| Exercise setting (`isEnableExerciseSetting`) | [DEC] |
| User profile (`isEnableUserProfileSetting`) | [DEC] |
| City name read/write (`isUseReadAndWriteCityName`) | [DEC] |
| Tide data (`isEnableTideData`) | [DEC] |
| Reminder setting (`isEnableReminderSetting`) | [DEC] |
| Mode customisation (`isEnableModeCustomizeSetting`) | [DEC] |
| Program timer (`isEnableProgramTmrSetting`) | [DEC] |
| STW target time (`isEnableStwTargetTimeSetting`) | [DEC] |
| Over-2-alarm setting (`isUseOver2AlmSetting`) | [DEC] |
| Serial number read (`isNeedGetSerial`) | [DEC] |
| Leap second (`isUseLeapSecond`) | [DEC] |
| GPS map / Sony firm / Casio firm (`isUseMap`, `isUseSonyFirm`, `isUseCasioFirm`) | [DEC] |
| Swim firm (`isUseSwimFirmAirData`) | [DEC] |
| Nordic BLE firm (`isUseNordicBleFirmAirData`) | [DEC] |
| CEP data (`isUseCEPData`) | [DEC] |
| LLE data (`isUseLLEData`) | [DEC] |
| Dive data receive on connect (`isStartDiveDataReceiveOnConnected`) | [DEC] |
| QW3475/QW3515/QW5618/QW5641/QW3599 log receive on connect | [DEC] |

### Sub-group differences

| Capability | Group A (MTG-B3000, OCW-5700, MTG-B3100, OCW-5800) | Group B (GST-B1000, GMC-B2500, EQB-1300) |
|---|---|---|
| GPS/radio information (`isUseLocationAndRadioInformation`) | enabled [DEC] | disabled [DEC] |
| Read location before DST write (`isReadLocationAndRadioInformationBeforeWriteDstWatchState`) | enabled [DEC] | disabled [DEC] |
| HT DST watch state model (`isHTDSTWatchStateAndDSTSettingWatch`) | disabled [DEC] | enabled [DEC] |
| DST auto rep (`isUseDstWatchStateAutoDstRep`) | MTG-B3000 only [DEC] | disabled [DEC] |
| Google Analytics version | VER_11, 462 B [DEC] | VER_17, 116 B [DEC] |
| Watch soft model number | 5672 [DEC] | 5748 [DEC] |
| BLE firmware folder | da14531-03 [DEC] | da14531-03 [DEC] |
| DST data model number | 5501 [DEC] | 5501 [DEC] |

## Payload layouts

Payload offsets below exclude the feature ID byte at message index 0 [DEC].

### Current time (feature 0x09, write)

10 B: year LE16 at 0-1, month at 2, day at 3, hour at 4, minute at 5, second at 6, day of week at 7 (Mon=1 to Sun=7), fraction at 8 (ms x 256 / 1000), reason at 9 (1=manual) [DEC]

### BLE features (feature 0x10, read)

Byte 7 = connection kind. Bytes 0-6 opaque [DEC]

### BLE settings (feature 0x11, read and write)

Offset 11 = auto-reconnect hour (bit 7 set means disabled, bits 0-6 = hour 0-23). Offset 12 = auto-reconnect minute (0-59). Offset 13 = connecting period [DEC]

### DST watch state (feature 0x1D, read and write)

14 B: watch number HT at 0, watch number WT at 1, DST state HT at 2 (bit 0 = DST on, bit 1 = auto full, bit 2 = auto rep), DST state WT at 3, city numbers LE16 at 4, 6, 8, 10, 12 [DEC]

### DST setting (feature 0x1E, read and write)

6 B: watch number at 0, city number LE16 at 1-2, timezone at 3 (UTC offset / 15), DST diff at 4 (/ 15), DST rule ID at 5 [DEC]

### Version information (feature 0x20, read)

Offset 0 = DST version, 1 = DST ID, 2 = protect watch soft, 3 = rewritable watch soft, 4 = map, 5 = TZ/DST table, 7-8 = Sony firm LE16, 9 = Casio firm, 12 = BLE firm version, 13-14 = BLE additional info, 16 = rewritable sub watch soft, 18 = swim firm [DEC]

### App information (feature 0x22, read and write)

11 B: 10-byte application ID plus OS byte at 10 (`0x02` = Android). Read must match the persisted ID [DEC]

### Watch name (feature 0x23, read and write)

UTF-8, zero-padded. Read strips all zero bytes [DEC]

### Module ID (feature 0x26, read)

Payload is the module ID as a hex string [DEC]

### Watch condition (feature 0x28, read)

Offset 0 = battery level (raw), 1 = temperature (signed), 2 = flash status bits, 3 = ephemeris request flag, 4-5 = MTU LE16, 6 = log data status, 7 = modified flags (bit 0 = BT, bit 1 = HT city DST, bit 2 = watch status), 8 = lifelog status (bit 0) [DEC]

## Bulk transfers

### Google Analytics transfer

Runs during the second half on every full connection [DEC]. Uses DRSP category `0x05` (Google Analytics) [DEC]. The DataType constant sets the expected data size: 462 bytes for VER_11 (group A), 116 bytes for VER_17 (group B) [DEC]. On new connect the transfer runs with END timeout and force true. On reconnect, kinds 0 and 1 abort with force true, kind 3 aborts with force false, and other kinds skip the transfer [DEC]. Collected data is sent to an AWS endpoint when the usage area permits (`isSendAWSFromUsageArea()`) [DEC].

### CONVOY block encoding

Bulk payload data arrives as CONVOY notifications (characteristic `0x24`) [DEC]. Each block carries up to 256 payload bytes plus 2 CRC bytes [DEC]. Every payload byte is XOR-ed with `0xFF` before the CRC check [DEC]. The CRC-16 is computed over the decoded bytes by a native library (`libcrc_api.so`). The polynomial is not present in the decompiled artifacts [?]. The CRC appends low byte first, then high byte [DEC].

### DRSP commands

| Command | Value | Meaning |
| --- | --- | --- |
| START_TRANSACTION | `0x00` | Begin a transfer [DEC] |
| RESTART_TRANSACTION | `0x02` | Restart the transaction [DEC] |
| ABORT_TRANSACTION | `0x03` | Abort, do not consume watch data [DEC] |
| END_TRANSACTION | `0x04` | Commit, consume watch data [DEC] |
| REQUEST_FOR_SAME_DATA | `0x05` | Request the same data again [DEC] |
| RESTART_SECTOR | `0x06` | Restart the current sector [DEC] |
| CONFIRMATION_SECTOR_END | `0x07` | Confirm sector end [DEC] |
| CONFIRMATION_SECTOR_FAIL | `0x08` | Sector failed [DEC] |
| CONFIRMATION_ALL_DATA | `0x09` | Confirm all data received [DEC] |

DRSP packet layout: command byte at offset 0, category byte at offset 1, length LE24 at offsets 2-4, unit LE16 at offsets 5-6 [DEC].

### AirData sequence

The AirData update checks DST data (category `0x02`), watch soft, and BLE firmware versions against server data [DEC]. Family 29 uses watch soft model number 5672 (group A) or 5748 (group B), BLE firmware folder da14531-03, and DST data model number 5501 [DEC]. The sequence reads VERSION_INFORMATION (feature `0x20`) to compare versions [DEC].

## Bond behaviour

No family 29 model uses SMP pairing. The watch bonds through the standard pairing flow instead [DEC].

## Differences between models

The family splits into two capability sub-groups. Group A (MTG-B3000, OCW-5700, MTG-B3100, OCW-5800) supports GPS/radio time information. Group B (GST-B1000, GMC-B2500, EQB-1300) excludes it and uses a different DST watch state model [DEC].

Group A models read GPS/radio information before writing DST watch state. Group B models skip this step entirely [DEC].

MTG-B3000 alone sets `isUseDstWatchStateAutoDstRep()` true via switch case 20. The other six models return false [DEC].

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

No hardware capture was reviewed for any family 29 model. All marks are [DEC] unless noted [?].

### Quirks

- Google Analytics data is collected on every full connection and sent to AWS when the region setting allows. This transfer runs before the time write [DEC].

### Open questions

- The CRC-16 polynomial lives in the native library `libcrc_api.so`. It cannot be recovered from the decompiled artifacts [?].
- The Google Analytics payload layout for VER_11 and VER_17 is not recovered from the decompiled artifacts. Parsing lives in code not present in the decompiled set [?].
- SETTING_FOR_BASIC (feature `0x13`) and SETTING_FOR_ALM_1 (feature `0x15`) byte layouts are not recovered for this family [?].
- Hardware captures for family 29 models are needed to verify payload layouts and the connection kind values each model emits. [?]
- The CRC-16 polynomial is needed from disassembly of the native CRC library or from captured test vectors. [?]
