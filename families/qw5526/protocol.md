# QW5526 family protocol map

## Scope

`QW5526Handler` handles 15 device entries at family index 12. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `MRG_B1000` | `MRG-B1000` | 12 | 21 | [DEC] |
| `LIW_B1000` | `LIW-B1000` | 12 | 22 | [DEC] |
| `OCW_S4000` | `OCW-S4000` | 12 | 23 | [DEC] |
| `MTG_B1000` | `MTG-B1000` | 12 | 24 | [DEC] |
| `OCW_T3000` | `OCW-T3000` | 12 | 25 | [DEC] |
| `OCW_T4000` | `OCW-T4000` | 12 | 26 | [DEC] |
| `OCW_T6000` | `OCW-T6000` | 12 | 27 | [DEC] |
| `OCW_T4000A` | `OCW-T4000A` | 12 | 28 | [DEC] |
| `OCW_T4000B` | `OCW-T4000B` | 12 | 29 | [DEC] |
| `OCW_T4000C` | `OCW-T4000C` | 12 | 30 | [DEC] |
| `GR_B300` | `GR-B300` | 12 | 31 | [DEC] |
| `MRG_B2100` | `MRG-B2100` | 12 | 32 | [DEC] |
| `GMC_B2100` | `GMC-B2100` | 12 | 33 | [DEC] |
| `OCW_SG1000` | `OCW-SG1000` | 12 | 34 | [DEC] |
| `MTG_B4000` | `MTG-B4000` | 12 | 35 | [DEC] |

The handler name is QW5526Handler. It extends a shared base handler used by several families, so the transport and the first half of the handshake are common with families 9, 10, 13 and others [DEC]. Family 12 models split into sub-groups by capability flags, documented in the capability matrix.

Family 12 uses the All Features tunnelling transport, because the capability flag for All Features is enabled for every family 12 model [DEC]. All feature access travels through two characteristics on the primary service, not through dedicated per-feature characteristics [DEC].

### Models

Fifteen models share family index 12 and the QW5526Handler [DEC]. The model column gives the advertised name substring used for identification [DEC]:

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

Primary service UUID: `26eb000d-b012-49a8-b1f8-394fb2032b0f` [DEC]. This matches the sibling family 32 capture [HW: F-B100W].

| Channel | UUID prefix | Operation | Role |
| --- | --- | --- | --- |
| ALL_REQ | `26eb002c` | phone to watch, write | Read request: write `[feature_id]` plus optional argument bytes |
| ALL_FEAT | `26eb002d` | both | Feature write `[feature_id]` plus payload, and all notifications |
| DRSP | `26eb0023` | both | Bulk transfer control |
| CONVOY | `26eb0024` | both | Bulk transfer payload data |
| NOTIFICATION | `26eb0030` | phone to watch | Notification channel, unused by this family [DEC] |

The full UUID base is `26ebXXXX-b012-49a8-b1f8-394fb2032b0f` [DEC][HW: GBD-200][HW: F-B100W].

Read request format: write `[feature_id]` to ALL_REQ, the answer arrives as an ALL_FEAT notification whose first byte echoes the feature id [DEC]. A slotted read appends a slot byte, for example `[0x1E] [slot]` for DST_SETTING [DEC]. Write format: write `[feature_id]` plus payload to ALL_FEAT, truncated to 20 bytes total, so at most 19 payload bytes per write [DEC]. An error answer is a notification whose first payload byte is `0xFF` [DEC][HW: F-B100W]. Each tunnelled request carries a 10 second timeout [DEC]. The CCC descriptor `00002902-0000-1000-8000-00805f9b34fb` enables notifications [DEC].

The Multiple All Features channel (`26eb002e` and `26eb002f`) is not used, because the corresponding capability flag is disabled for all family 12 models [DEC].

## Feature and opcode table

Layouts come from decompiled artifacts [DEC]. Sibling-family hardware confirmations are noted where they exist.

### Identity and status features

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x10` | BLE_FEATURES | R | Byte 7 = connection kind. Bytes 0 to 6 opaque [DEC]. Byte 7 confirmed on sibling captures [HW: GBD-200][HW: F-B100W] | [DEC] |
| `0x22` | APP_INFO | R/W | 11 bytes: bytes 0 to 9 app id, byte 10 OS (2 = Android) [DEC]. Layout confirmed on sibling capture [HW: GBD-200] | [DEC] |
| `0x23` | WATCH_NAME | R/W | UTF-8, zero padded [DEC]. Confirmed on sibling capture [HW: F-B100W] | [DEC] |
| `0x26` | MODULE_ID | R | Payload is the module id bytes, rendered as a hex string [DEC] | [DEC] |
| `0x28` | WATCH_CONDITION | R | See Payload layouts [DEC] | [DEC] |
| `0x5B` | QX_CODE | R | Read only on OCW-T6000, OCW-T4000A/B/C. Payload layout not recovered [?] | [DEC] |

### Time and settings features

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x09` | CURRENT_TIME | W | 10 bytes, see Payload layouts [DEC] | [DEC] |
| `0x11` | BLE_SETTINGS | R/W | See Payload layouts [DEC] | [DEC] |
| `0x13` | BASIC | R/W | Byte 0 bitmasks, byte 1 light duration, see Payload layouts [DEC] | [DEC] |
| `0x15` | SETTING_FOR_ALM_1 | R/W | 4 bytes per alarm, see Payload layouts [DEC] | [DEC] |
| `0x16` | SETTING_FOR_ALM_2 | R/W | Second alarm group [DEC] | [DEC] |
| `0x18` | SETTING_FOR_TMR | R/W | Byte 0 hour, byte 1 minute, byte 2 second, byte 6 state [DEC] | [DEC] |
| `0x1D` | DST_WATCH_STATE | R/W | 14 bytes, see Payload layouts [DEC] | [DEC] |
| `0x1E` | DST_SETTING | R/W | 6 bytes per slot, see Payload layouts [DEC] | [DEC] |
| `0x24` | LOCATION_AND_RADIO_INFORMATION | W | Written for most family 12 models, disabled on GR-B300 and GMC-B2100 [DEC] | [DEC] |

## Connect sequence

The handshake runs as a message-driven state machine. Each completed request posts a message, and the handler answers that message with the next request [DEC]. Two first-half variants exist: a new-connect task for an unregistered watch, and a reconnect task for a registered watch [DEC]. The sections below trace the new-connect flow for connection kind 0, then the reconnect path.

### New connect, kind 0 or 1

1. Start configuration. If the first-write wait flag is set, sleep 2000 ms [DEC]. Then either read the Tx Power Level (standard Tx Power service) when a wait is needed, or enable ALL_FEAT notifications by writing `01 00` to the ALL_FEAT CCC descriptor [DEC]. The Tx Power read, when taken, posts a message that re-runs the check after a 3000 ms delay [DEC].
2. ALL_FEAT CCC written. Request the Multiple ALL_FEAT CCC enable. For family 12 this is cancelled because Multiple All Features is unsupported, and the completion message posts immediately with no bytes written [DEC].
3. Read WATCH_NAME. Write `[0x23]` to ALL_REQ. Answer: `[0x23]` plus the name bytes [DEC].
4. Read BLE_FEATURES. Write `[0x10]` to ALL_REQ. Answer: `[0x10]` plus payload. Payload byte 7 is the connection kind [DEC].
5. Connection kind read. For kinds 0, 1, 9, 10 the handler sets the analytics-reset flag and writes APP_INFO. Write `[0x22]` plus 10 app-id bytes plus OS byte `0x02` to ALL_FEAT, 12 bytes total [DEC].
6. APP_INFO written. Save the watch record, then enter the second half. For kinds 0, 1, 5, 9, 10 the second half starts by reading BLE_SETTINGS. Write `[0x11]` to ALL_REQ [DEC].
7. BLE_SETTINGS read. Modify the payload in memory, then write it back. Write `[0x11]` plus the modified payload to ALL_FEAT [DEC]. The modifications for family 12 set payload bytes 0 to 2 to `0x0A`, byte 3 to `0x06`, clear bits `0x04` and `0x08` in byte 4, and replace an invalid auto-reconnect hour or minute (payload bytes 11 and 12) with the default 00:30 [DEC].
8. BLE_SETTINGS written. Read MODULE_ID. Write `[0x26]` to ALL_REQ. Answer: `[0x26]` plus the module id bytes [DEC].
9. MODULE_ID read. Store the module id, then fetch the serial number over the network when the model requires it and no serial is cached [DEC]. Then branch on the QX-code flag. Most family 12 models read WATCH_CONDITION next, four models read QX_CODE first [DEC].
10. Read WATCH_CONDITION. Write `[0x28]` to ALL_REQ. Answer: `[0x28]` plus the status payload [DEC]. For the four QX-code models, read QX_CODE first with `[0x5B]` to ALL_REQ, store the result, then read WATCH_CONDITION [DEC].
11. WATCH_CONDITION read. Evaluate the battery and temperature guard. If the guard allows, write the MTU size to watch RAM over DRSP category 3, otherwise skip to the RAM-done message [DEC].
12. RAM write done or skipped. Evaluate the second battery and temperature guard. If it passes, run the analytics data transfer over DRSP category 5. The timeout mode depends on the connection kind [DEC]. If the guard fails, skip to the analytics-done message [DEC].
13. Analytics transfer done. If the guard passes, run the AirData update sequence covering DST data, watch software and, for later models, BLE firmware [DEC]. If the guard fails, skip to the AirData-done message [DEC].
14. AirData done or skipped. Read DST_WATCH_STATE. Write `[0x1D]` to ALL_REQ. Answer: `[0x1D]` plus a 14 byte payload [DEC].
15. DST_WATCH_STATE read. Write the computed DST watch state values back. Write `[0x1D]` plus the 14 byte payload to ALL_FEAT [DEC].
16. DST_WATCH_STATE written. Write CURRENT_TIME. Write `[0x09]` plus a 10 byte time payload to ALL_FEAT [DEC]. For kinds 3 and 4 use the no-wait-response variant [DEC].
17. CURRENT_TIME written. For kinds 3 and 4 mark the result as success-and-disconnect, otherwise sleep 1000 ms. Then run the post-connect data update and finish [DEC].

### Reconnect first half

A registered watch uses the reconnect task [DEC]. The order changes: after the CCC steps the handler reads APP_INFO (`[0x22]` to ALL_REQ) and compares the returned app id against the stored one [DEC]. A mismatch deletes the watch record and fails with an app-info mismatch [DEC]. A match proceeds to read BLE_FEATURES, then runs a write-watch-setting pass over AirData before entering the second half [DEC].

## Connection kinds

The connection kind arrives in BLE_FEATURES payload byte 7 and selects the flow at two points: the first-half kind check and the second-half entry [DEC].

| Kind | Name | First-half action | Second-half entry |
| --- | --- | --- | --- |
| 0 | Pairing | Write APP_INFO | Full sequence from BLE_SETTINGS read |
| 1 | Reconnect | Write APP_INFO | Full sequence from BLE_SETTINGS read |
| 2 | Find Me | Rejected for new connect | Finish at once as success-findme, no second half |
| 3 | Auto time | Not a new-connect kind | Skip BLE_SETTINGS, enter at MODULE_ID read |
| 4 | Get time | Not a new-connect kind | Skip BLE_SETTINGS, enter at MODULE_ID read |
| 5 | Return setting | Not a new-connect kind | Full sequence from BLE_SETTINGS read |
| 6 | Reconnect STW | Not a new-connect kind | Dedicated STW task, read STW connection parameter `0x2B` |
| 7 | Location indicator | Not a new-connect kind | Dedicated task, read location indicator |
| 8 | Mission log | Not a new-connect kind | Mission-log task, read BLE_SETTINGS |
| 9 | Pairing, not part-time | Write APP_INFO | Full sequence from BLE_SETTINGS read |
| 10 | Reconnect, not part-time | Write APP_INFO | Full sequence from BLE_SETTINGS read |
| 11 | Find Me, not part-time | Rejected for new connect | Dedicated task, wait for the service-discovery message |
| 17 | Fish log | Not a new-connect kind | Dedicated task, fish data transfer DRSP category 37 |
| 128 | Reconnect after BLE update | Not a new-connect kind | Enter at AirData write |

Kinds 0, 1, 9 and 10 are the only kinds accepted on a new connect. Any other kind fails with a connection-kind mismatch [DEC]. On a reconnect the kind check is looser and a time-adjust-only result sets a disconnect flag [DEC].

For kinds 3 and 4 the second half skips the BLE_SETTINGS read and write, entering at the MODULE_ID read, and the session ends with success-and-disconnect after the time write [DEC]. Kind 3 also runs the analytics transfer with an abort timeout. Kind 4 skips the analytics transfer [DEC].

The connection kind is read from BLE_FEATURES payload byte 7 at the start of every session and selects the flow [DEC]. The table above lists each kind and its trigger. The kinds this family handles in the second half are 0, 1, 3, 4, 5, 9, 10 and 128 through the shared second-half task, plus the dedicated tasks for kinds 2, 6, 7, 8, 11 and 17 [DEC].

Kind 2 (Find Me) finishes at once with a success-findme result and raises the phone alert, without running the second half [DEC]. Kinds 3 and 4 skip the settings read and write and end with success-and-disconnect after the time write [DEC]. Kind 128 enters directly at the AirData write for a post-firmware-update reconnect [DEC]. Kinds 6, 7, 8, 11 and 17 run dedicated short tasks for stopwatch, location indicator, mission log, find-me-not-part-time and fish log respectively [DEC]. These dedicated kinds are handled by the shared base handler. Whether any family 12 model reports them is not verified [?].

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
| `isUseDstWatchStateAutoDstRep` | Disabled for `LIW-B1000`, `GR-B300`, `GMC-B2100`. Enabled for the other entries | [DEC] |
| `isUseCEPData` | Disabled | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Disabled | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Disabled | [DEC] |

The flags below come from the capability methods in the decompiled artifacts [DEC]. Family 12 models share one family index, so any flag written as a family comparison applies to all fifteen models. Flags written as exact-model comparisons split the family. The splits define three sub-groups: the six early models (MRG-B1000, LIW-B1000, OCW-S4000, MTG-B1000, OCW-T3000, OCW-T4000), the seven later models (OCW-T6000, OCW-T4000A/B/C, MRG-B2100, OCW-SG1000, MTG-B4000), and the two outliers (GR-B300, GMC-B2100).

### Enabled for all family 12 models

| Capability | Value |
|---|---|
| Alarm setting | enabled |
| Timer setting | enabled |
| Part-time link | enabled |
| Always-connect variant | disabled |
| All Features transport | enabled |
| Multiple-packed All Features | disabled |
| AirData all-file | enabled |
| Read connection interval | enabled |
| Time adjustments per day | 4 |
| City list history size | 6 |
| Battery level threshold (M1) | 18 |
| DST data model number | 5501 |
| Watch software update | enabled |
| BLE firmware before watch software | required |
| Google Analytics data | enabled |
| Limited watch name | enabled |
| No pairing flag | enabled |
| Extend connecting server | enabled |
| Hong Kong and Macau radio-id conversion | enabled |

### Disabled for all family 12 models

| Capability | Value |
|---|---|
| SMP pairing | disabled |
| Create bond | disabled |
| Over-two-alarm setting | disabled |
| Exercise setting (`0x2D`) | disabled |
| Stopwatch target time | disabled |
| Program timer | disabled |
| Timer name | disabled |
| Tide data | disabled |
| Reminder setting | disabled |
| Heart rate monitor | disabled |
| Notification manager | disabled |
| Notification method | disabled |
| Target value setting | disabled |
| User profile setting | disabled |
| Run mode face | disabled |
| Run measurement | disabled |
| Custom alert | disabled |
| Mode customise (all three variants) | disabled |
| Sensor setting | disabled |
| City name read and write | disabled |
| WT5 city / WT2 city | disabled |
| Three-letter city code | disabled |
| Map data | disabled |
| Sony firmware | disabled |
| Casio firmware | disabled |
| Nordic BLE firmware | disabled |
| Swim firmware | disabled |
| Leap second | disabled |
| CEP data | disabled |
| LLE data | disabled |
| Primary battery | disabled |
| High performance mode | disabled |
| Short connection interval | disabled |
| Schedule timer server | disabled |
| Notification manager server | disabled |
| Log receive on connect (all log types) | disabled |
| Dive data receive on connect | disabled |
| Check battery level on ROM update | disabled |

### Flags that split the family

| Capability | Early six | Later seven | GR-B300, GMC-B2100 |
|---|---|---|---|
| Location and radio information | on | on | off |
| Read QX code on config | off | on (OCW-T6000, T4000A/B/C only) | off |
| BLE firmware AirData | off | on | on |
| Get serial number | on (except LIW-B1000, MTG-B1000) | on (except MTG-B4000) | off |
| Send analytics to AWS | on (except LIW-B1000) | on | off |
| DST watch state auto-DST reply | on (except LIW-B1000) | on | off |
| Basic setting rewrite on ROM update | off | on | off |
| Location and radio rewrite on ROM update | off | on | off |
| Analytics data version | VER_3 | VER_13 | VER_1 |
| Analytics payload size (bytes) | 272 | 414 | 102 |
| Watch software model number | 5526 | 5712 (OCW-T6000, T4000A/B/C, MTG-B4000), 5718 (MRG-B2100), 5731 (OCW-SG1000) | 5719 (GR-B300), 5733 (GMC-B2100) |
| BLE firmware folder | none | 14531-03 | 14531-03 |

All values in the split table come from the decompiled capability methods [DEC].

## Payload layouts

Payload offsets below exclude the feature-id byte, which always sits at index 0 on the wire [DEC].

WATCH_CONDITION (`0x28`) payload layout [DEC]:

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Battery level, unsigned raw scale |
| 1 | 1 | Temperature, signed |
| 2 | 1 | Flash status bitfield |
| 3 | 1 | Ephemeris request flag (1 = request) |
| 4 | 2 | MTU size, little endian |
| 6 | 1 | Log data status (1 or 2 = data present) |
| 7 | 1 | Modified flags: bit 0 BT, bit 1 home-city DST, bit 2 watch status |
| 8 | 1 | Lifelog data status, bit 0 |

Battery and temperature offsets are confirmed on a sibling capture [HW: F-B100W]. The raw battery to percent mapping is not recovered [?].

CURRENT_TIME (`0x09`) payload layout [DEC], confirmed on a sibling capture [HW: F-B100W]:

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 2 | Year, little endian |
| 2 | 1 | Month, 1 to 12 |
| 3 | 1 | Day of month |
| 4 | 1 | Hour, 0 to 23 |
| 5 | 1 | Minute |
| 6 | 1 | Second |
| 7 | 1 | Day of week, Monday = 1 to Sunday = 7 |
| 8 | 1 | Fractions, milliseconds times 256 divided by 1000 |
| 9 | 1 | Reason: 1 = manual, 4 = timezone change, 8 = DST |

BLE_SETTINGS (`0x11`) payload layout [DEC]. Offsets given for the All Features form used by this family:

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Alert bitfield for calls |
| 1 | 1 | Alert bitfield for calendar |
| 2 | 1 | Alert bitfield for SNS |
| 3 | 1 | Alert bitfield for alarm and vibration |
| 4 | 1 | Animation and availability flags, bit 2 and bit 3 cleared on write |
| 5 | 2 | Connection interval, little endian |
| 7 | 2 | Slave latency, little endian |
| 9 | 1 | Termination: 0 = terminate, 3 = terminate and advertise |
| 10 | 1 | Availability confirmation flags |
| 11 | 1 | Auto-reconnect hour, bit 7 = disabled |
| 12 | 1 | Auto-reconnect minute |
| 13 | 1 | Connecting period |

The connect write sets bytes 0 to 2 to `0x0A`, byte 3 to `0x06`, clears bits `0x04` and `0x08` in byte 4, and defaults bytes 11 and 12 to 00:30 when invalid [DEC]. The auto-reconnect hour and minute offsets and the 00:30 default are confirmed on a sibling capture [HW: F-B100W].

BASIC (`0x13`) byte 0 bitmasks [DEC]: `0x01` 24-hour display, `0x02` operation sound, `0x04` auto light, `0x10` power saving, `0x20` beep, `0x40` vibration. Byte 1 holds the light duration, 3 or 6 seconds [DEC].

Alarm (`0x15`, `0x16`) layout [DEC]: each alarm is 4 bytes. Byte 0 is the condition (bit `0x40` alarm on, bit `0x20` one-time), byte 2 is the hour, byte 3 is the minute. Up to 5 alarms exist. The single-alarm setting flag is enabled and the over-two-alarm flag is disabled for all family 12 models [DEC]. The 4 byte alarm layout is confirmed on a sibling capture [HW: F-B100W].

DST_WATCH_STATE (`0x1D`) payload layout, 14 bytes [DEC]:

| Offset | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | Watch number |
| 1 | 1 | Home-time DST state: bit 0 DST on, bit 1 auto |
| 4 | 2 | Home city number, little endian |
| 6 | 2 | World city number, little endian |
| 8 | 2 | City slot 3, `0xFFFF` when cleared |
| 10 | 2 | City slot 4, `0xFFFF` when cleared |

DST_SETTING (`0x1E`) payload layout, 6 bytes per slot [DEC]: byte 0 unit (0 = home, 1 = world), bytes 1 to 2 city number little endian, byte 3 timezone, byte 4 DST offset, byte 5 rule id. Read twice, once per slot [DEC]. The DST layouts are confirmed on a sibling capture [HW: F-B100W].

## Bulk transfers

Family 12 uses the DRSP and CONVOY channel pair for bulk data. The DRSP packet layout is: byte 0 command, byte 1 category, bytes 2 to 4 length little endian 24 bit, bytes 5 to 6 unit little endian 16 bit [DEC]. DRSP commands: 0 start transaction, 2 restart transaction, 3 abort transaction, 4 end transaction, 5 request same data, 6 restart sector, 7 confirm sector end, 8 confirm sector fail, 9 confirm all data [DEC].

### Analytics data transfer

The only bulk receive flow in the family 12 connect sequence is the analytics data transfer over DRSP category 5 [DEC]. The phone drives the transfer with a known payload size, so the watch does not announce the length [DEC]. The payload size depends on the model group [DEC]:

| Model group | Analytics version | Payload size |
| --- | --- | --- |
| Early six | VER_3 | 272 bytes |
| Later seven | VER_13 | 414 bytes |
| GR-B300, GMC-B2100 | VER_1 | 102 bytes |

The start transaction writes `[0x00] [0x05] [size LE24]` to DRSP. The payload arrives as CONVOY notifications and is concatenated in order [DEC]. The end transaction writes command 4, the abort writes command 3 [DEC]. The timeout mode is chosen by connection kind: end for a new pairing, abort for reconnects, and abort-without-force for kind 3 [DEC].

The app leaves CONVOY bytes unchanged for these analytics transfers [DEC]. A family 12 capture is needed to establish the full record layout. [?]

### RAM data write

The MTU size write uses DRSP category 3 (RAM data) [DEC]. It writes the value 23 (0x17) as a 2 byte little endian field at watch RAM address 59156 (0xE714) [DEC]. The write runs only when the battery and temperature guard allows it, and only for watch software versions 1 and 2 [DEC].

### AirData update transfers

The AirData sequence moves firmware and data files over DRSP [DEC]. The categories used are: DST info category 11, watch software category 1, BLE firmware category 26 [DEC]. For family 12 the applicable set is DST data (model 5501), watch software (model 5526 or the per-model numbers in the split table), and BLE firmware (folder 14531-03) for the later models and the two outliers [DEC]. Map, Sony, Casio, Nordic and swim firmware categories are not used, because their capability flags are disabled [DEC].

No exercise, lifelog, GPS-log, tide, fish or dive receive flow runs in the family 12 connect sequence, because every corresponding start-on-connect flag is disabled [DEC]. This differs from sibling family 32, which fetches step data over category 17 [HW: F-B100W].

## Bond behaviour

The SMP bonding branch is not taken, because the SMP pairing flag is disabled for all family 12 models [DEC]. The capability matrix lists the SMP pairing, create-bond and no-pairing flag values for all fifteen models.

## Differences between models

The family splits into sub-groups by capability flags. The later seven models read a QX code, use a larger analytics payload (414 bytes), and accept BLE firmware updates. The early six do none of these [DEC]. GR-B300 and GMC-B2100 disable location and radio information and use the oldest analytics version (102 bytes) [DEC].

The QX-code flag applies to exactly four models: OCW-T6000, OCW-T4000A, OCW-T4000B, OCW-T4000C [DEC]. The get-serial flag excludes LIW-B1000, MTG-B1000, GR-B300, GMC-B2100 and MTG-B4000 [DEC]. The capability matrix lists the flags that split these groups.

## Verification status

### Evidence scope

This review found no direct hardware evidence for the entries in this report. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

A family 12 hardware capture is needed to confirm the connection sequence, the analytics payload layout, and the day-of-week encoding. [?]

### Quirks

- The battery and temperature guards gate three steps: the RAM write, the analytics transfer and the AirData sequence [DEC]. The RAM-write guard blocks the write when temperature is at least 5 and either battery is at least 18 or temperature is at least 15. The second guard passes when battery is at least 18 or temperature is at least 0 [DEC]. The threshold 18 matches the family battery level value [DEC]. The raw battery scale is not recovered [?].

### Open questions

- The app writes Monday as 1 and Sunday as 7 [DEC]. The F-B100W implementation uses the same values [HW: F-B100W]. A GBD-200 capture (family 22) reports Sunday = 0 to Saturday = 6 [HW: GBD-200]. Whether family 12 follows the Monday-based or the Sunday-based encoding is not verified on hardware [?].
- The reconnect path reads APP_INFO and compares the stored app id. A sibling capture reports that rewriting APP_INFO with a foreign value stops the watch sending session events [HW: GBD-200]. Whether family 12 models show the same sensitivity is not verified [?].
- The analytics transfer sends usage telemetry to a Casio server during connect [DEC]. Its payload content and the CRC handling are not recovered from the decompiled artifacts [?].
- The QX_CODE (`0x5B`) payload layout is not recovered [?]. Only four models read it [DEC].
- The dedicated connection kinds 6, 7, 8, 11 and 17 are handled by the shared base handler. No evidence shows a family 12 model reporting them [?].
