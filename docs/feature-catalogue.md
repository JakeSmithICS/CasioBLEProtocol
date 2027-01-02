# Feature catalogue

This catalogue lists feature identifiers from the Android app and reviewed captures. The entries give the operation and the payload layout where the sources establish them.

See [Sources](sources.md) for the evidence marks.

Offsets in every layout table are relative to the first payload byte after the feature ID byte. The feature ID byte itself is not counted. Multi-byte fields are little endian unless the table says otherwise.

## Transport

A read sends the single feature ID byte to ALL_REQ and the answer arrives on ALL_FEAT with the same ID in byte 0. A write sends the feature ID byte followed by the payload to ALL_FEAT. An error notification starts with 0xFF followed by the status code. [DEC][HW: F-B100W] The Android client waits up to 10 seconds for each exchange. [DEC]

The ALL_FEAT payload is at most 20 bytes including the feature ID byte on the default MTU, so larger values are split across unit-numbered reads. [DEC]

Some features are read in two units. The client sends a unit selector byte after the feature ID and the watch returns one unit per exchange. The client concatenates the units. [DEC]

## Family index

The app uses both the family index and the individual device enum entry to select capabilities. The family indices below group the client paths described in this catalogue.

| Index | Example models |
|---|---|
| 5 | EQB-500 |
| 6 | EQB-510, ECB-500 |
| 9 | EQB-501, EQB-800, EQB-900, GST-B100 |
| 10 | GPW-2000, MRG-G2000, OCW-G2000 |
| 12 | MRG-B1000, OCW-S4000, MTG-B1000, OCW-T3000, GR-B300, MRG-B2100 |
| 13 | GBA-800, BSA-B100, GBD-800, GMD-B800 |
| 14 | GPR-B1000 |
| 15 | GMW-B5000, GW-B5600, MRG-B5000 |
| 16 | GR-B100, ECB-800, GST-B200 |
| 17 | GMC-B100, GG-B100, PRT-B50, GR-B200 |
| 18 | GWR-B1000, OCW-T200 |
| 19 | OCW-S5000, OCW-B1200, OCW-S6000 |
| 20 | EQB-1000, EQB-1100, EQB-2000 |
| 21 | OCW-B1300, OCW-B1400, OCW-S400 |
| 22 | GBD-H1000, GSR-H1000, GBD-H2000, DW-H5600, GPR-H1000 |
| 23 | ECB-10, ECB-20, ECB-30, ECB-40 |
| 24 | GWF-A1000 |
| 25 | OCW-P2000, MRG-B2000, MTG-B2000, MRG-BF1000 |
| 26 | PRT-B70 |
| 27 | GST-B400, GST-B500, ECB-S100, GA-B2100, ECB-2000 |
| 28 | GBA-900, GBA-950 |
| 29 | MTG-B3000, GST-B1000, GMC-B2500, EQB-1300 |
| 30 | DW-B5600, GA-B001, G-B001 |
| 31 | GWG-B1000, PRW-B1000 |
| 32 | GD-B500, ABL-100WE, GMD-B300, WS-B1000, F-B100W |
| 33 | GA-B010 |
| 34 | GMW-BZ5000, GW-BX5600 |
| 35 | GWR-B3000, EQW-B1000, OCW-P3000, MRG-B3000 |
| 36 | DW-GH5600 |
| 37 | GWF-300 |
| 38 | DW-BX6900 |

Family 32 is the reference context for the hardware-verified marks in this catalogue. [DEC]

## Alert and link classes 0x00 to 0x0F

These identifiers route to standard and Casio alert services rather than to the watch features service, but they share the same ID namespace on the ALL_REQ and ALL_FEAT tunnel. [DEC]

### 0x00 LINK_LOSS_ALERT_LEVEL

Direction: write. Sets the alert level on the link loss service. Value 0 no alert, 1 mild, 2 high. [DEC]

### 0x01 IMMEDIATE_ALERT_ALERT_LEVEL

Direction: write. Sets the alert level on the immediate alert service, used to make the watch sound from the phone. Value 0 no alert, 1 mild, 2 high. [DEC][HW: F-B100W]

### 0x03 PHONE_ALERT_STATUS_RINGER_CP

Direction: write. Ringer control point on the phone alert status service. [DEC]

### 0x07 NEW_ALERT

Direction: notify. Carries new alert notifications from the watch to the phone on the Casio alert notification service. [DEC]

### 0x09 CURRENT_TIME

Direction: write. Sets the watch date and time. Ten byte payload. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 2 | Year | little endian |
| 2 | 1 | Month, 1 to 12 | n/a |
| 3 | 1 | Day of month, 1 to 31 | n/a |
| 4 | 1 | Hour, 0 to 23 | n/a |
| 5 | 1 | Minute, 0 to 59 | n/a |
| 6 | 1 | Second, 0 to 59 | n/a |
| 7 | 1 | Day of week, Monday 1 to Sunday 7 | n/a |
| 8 | 1 | Sub-second fraction, milliseconds multiplied by 256 then divided by 1000 | n/a |
| 9 | 1 | Adjust reason, 0 none, 1 manual, 4 timezone change, 8 daylight saving | n/a |

Present on every family that exposes the current time service. [DEC]

### 0x0A FIND_ME_ALERT_LEVEL

Direction: notify. Carries the find me alert level from the watch to the phone on the Casio immediate alert service. Value 2 high starts the phone alert, value 0 stops it. [DEC][HW: F-B100W]

### 0x0B VIRTUAL_SERVER_FEATURES

Direction: read and write. Carries the virtual server feature flag on the Casio virtual server service. Layout not determined. [?]

### 0x0C VIRTUAL_SERVER_A_NOT_W_REQ_NOT

Direction: notify. Carries an alert notification request on the Casio virtual server service. Layout not determined. [?]

### 0x0D VIRTUAL_SERVER_A_NOT_W_COM_SET_NOT

Direction: write. Carries an alert notification command setting on the Casio virtual server service. Layout not determined. [?]

### 0x0E MORE_ALERT

Direction: notify. Carries a further alert on the more alert notification service. Layout not determined. [?]

### 0x0F MORE_ALERT_FOR_LONG

Direction: notify. Carries a long form alert on the more alert notification service. Layout not determined. [?]

## Watch feature classes 0x10 to 0x1F

These identifiers route to the Casio watch features service. They form the core set exchanged on every connection. [DEC]

### 0x10 BLE_FEATURES

Direction: read. Reports the connection kind that caused the watch to connect, plus identification bytes. The app reads it during the handshake and uses the kind byte to select the session flow. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 6 | Watch MAC address in reverse order in the F-B100W codec [HW: F-B100W] | n/a |
| 6 | 1 | Meaning open [?] | n/a |
| 7 | 1 | Connection kind, see table below | n/a |

The app recognises these connection kinds in payload byte 7. [DEC]

| Value | Meaning |
|---|---|
| 0 | Pairing |
| 1 | Reconnect, phone initiated |
| 2 | Find me, watch button |
| 3 | Automatic time connection |
| 4 | Get time, watch button |
| 5 | Return setting |
| 6 | Reconnect for stopwatch |
| 7 | Reconnect for location indicator |
| 8 | Reconnect for mission log |
| 9 | Pairing, not part time link |
| 10 | Reconnect, not part time link |
| 11 | Find me, not part time link |
| 12 | Get time, not part time link |
| 13 | Auto connect releasing sleep, not part time link |
| 14 | Auto connect on link loss, not part time link |
| 17 | Reconnect for fish log |
| 128 | Reconnect after BLE firmware update |
| 253 | Automatic time connection, not part time link |
| 254 | Reconnect for location point |

Present on every family that uses the all features transport, which is family index 9 and later. [DEC]

### 0x11 BLE_SETTINGS

Direction: read, write, notify. Holds the BLE link and alert preferences. The layout below is the all features tunnel layout used by family index 9 and later. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Alert bitfield: others bits 0 to 1, mail bits 2 to 3, call bits 6 to 7 | n/a |
| 1 | 1 | Alert bitfield: calendar bits 6 to 7 | n/a |
| 2 | 1 | Alert bitfield: SNS bits 4 to 5 | n/a |
| 3 | 1 | Vibration pattern bits 0 to 3, alarm sound bits 4 to 7 | n/a |
| 4 | 1 | Flags: iBeacon advertise bit 2, disable MTU request bit 3, animation off bit 6 | n/a |
| 5 | 2 | Connection interval in units of 1.25 ms | little endian |
| 7 | 2 | Slave latency | little endian |
| 9 | 1 | Termination request, 0 terminate, 3 terminate and advertise again | n/a |
| 10 | 1 | Availability confirmation, bit 6 enable, bit 7 data | n/a |
| 11 | 1 | Auto reconnect hour in bits 0 to 6, bit 7 set means disabled | n/a |
| 12 | 1 | Auto reconnect minute, 0 to 59 | n/a |
| 13 | 1 | Connecting period in minutes | n/a |

Alert field values: 0 display only, 1 electronic sound, 2 vibration, 3 vibration and sound. Vibration pattern values: 0, 1, 2 select pattern A, B, C. Alarm sound values: 2, 5, 10 seconds. [DEC]

The connect sequence writes bytes 0 to 2 as 10, byte 3 as 6, and clears bits 0x0C of byte 4. The default auto reconnect time is 00:30, giving four sync points per day at 00:30, 06:30, 12:30 and 18:30. [DEC][HW: F-B100W]

On legacy families below index 9 the same fields sit at different offsets on the direct characteristic: auto reconnect hour at byte 17, minute at byte 18, connecting period at byte 19. [DEC]

Present on every family that uses the all features transport. [DEC]

### 0x13 BASIC

Direction: read, write. Holds the basic watch preferences. The mandatory header is two bytes, and world time models append a second city block. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Bitflags: 0x01 24 hour display, 0x02 operation sound, 0x04 auto light, 0x10 power saving, 0x20 beep, 0x40 vibration | n/a |
| 1 | 1 | The app defines values 3 and 6. See the F-B100W illumination mapping below. | n/a |
| 3 | 1 | Date order [HW: F-B100W] | n/a |
| 4 | 1 | Language [HW: F-B100W] | n/a |
| 7 | 2 | Second city code, world time models | little endian |
| 9 | 1 | Second city DST offset, 0 standard time, 4 daylight time | n/a |
| 10 | 1 | Second city time zone, signed, units of 15 minutes | n/a |

Bytes 2, 5 and 6 are not assigned in the decompiled artifacts. The second city block at bytes 7 to 10 applies to world time models, and whether family 32 uses that block is not confirmed. [?]

F-B100W BASIC uses the low nibble at payload offset 1 for the illumination choice. Casio documents 1.5 and 3 seconds for this model. A captured BASIC message used in the TRRRST Watch tests contains 11 payload bytes. The meaning of offsets 2, 5 and 6 remains open. See the [module 3589 specifications](https://support.casio.com/global/en/wat/manual/3589_en/UQIDSYbzkzocku.html). [HW: F-B100W][?]

Present on every family that exposes the basic setting. [DEC]

### 0x15 SETTING_FOR_ALM_1

Direction: read, write. Carries alarm 1 of 5. Four byte payload. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Flags: 0x40 alarm on daily, 0x20 one time, 0x10 snooze, 0x80 hourly chime on alarm 1 only | n/a |
| 1 | 1 | Reserved, observed constant 0x40 [HW: F-B100W][?] | n/a |
| 2 | 1 | Hour, 0 to 23 | n/a |
| 3 | 1 | Minute, 0 to 59 | n/a |

Flag decoding: bit 0x40 clear means off, bit 0x20 set means one time, otherwise daily. [DEC]

Gated by the alarm setting capability. Enabled on families 5, 6, 9, 10, 12, 13, 14, 15, 17, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38. [DEC]

### 0x16 SETTING_FOR_ALM_2

Direction: read, write. Carries alarms 2 to 5 of 5. Sixteen byte payload, four bytes per alarm in the same layout as 0x15. [DEC][HW: F-B100W]

Used only on families with the over two alarm setting capability, which splits the five alarms across 0x15 and 0x16. The client reads 0x15 then 0x16 and concatenates them into one 20 byte value. [DEC]

Enabled on families 6, 13, 14, 15, 17, 22, 23, 26, 27, 28, 30, 31, 32, 33, 34, 36, 37, 38. [DEC]

### 0x18 SETTING_FOR_TMR

Direction: read, write. Carries the countdown timer. The F-B100W writer uses a 15-byte message with a 14-byte payload. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Hour | n/a |
| 1 | 1 | Minute | n/a |
| 2 | 1 | Second | n/a |
| 6 | 1 | State, 0xFC resets timer 1 | n/a |

The F-B100W implementation preserves the remaining payload bytes. The meaning of those bytes on that model remains open. [?]

The app disables its countdown-timer settings predicate for family 32. The F-B100W implementation uses feature 0x18. This evidence applies to F-B100W. [DEC][HW: F-B100W]

### 0x19 DESTINATION_OF_KEY_COMMANDER

Direction: read, write, notify. Carries the destination label for the key commander service as a text string. [DEC]

### 0x1A SETTING_FOR_HANDSET

Direction: write, notify. Carries hand set commands that move the watch hands to a position. Each command is four bytes: command ID in the low nibble of byte 0, motor selection in the high nibble of byte 0, and a 24 bit counter across bytes 1 to 3. [DEC]

Command IDs: 2 set position, 3 add step, 4 normal position, 6 hand set in, 7 hand set out, 8 send set position, 9 send normal position. [DEC]

### 0x1C SETTING_FOR_STW

Direction: read, write. Carries the stopwatch setting. Layout not determined in the decompiled artifacts. [?]

### 0x1D DST_WATCH_STATE

Direction: read, write. Reports the home time and world time DST state and the assigned city numbers. Fourteen byte payload. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Home time watch number | n/a |
| 1 | 1 | World time watch number | n/a |
| 2 | 1 | Home time DST state: bit 0 DST on, bit 1 auto full, bit 2 auto repeat | n/a |
| 3 | 1 | World time DST state, same bits as byte 2 | n/a |
| 4 | 2 | City number 1 | little endian |
| 6 | 2 | City number 2 | little endian |
| 8 | 2 | City number 3 | little endian |
| 10 | 2 | City number 4 | little endian |
| 12 | 2 | City number 5 | little endian |

City number special values: 0xFFFF no city, 0xFFFD unsupported, 0xFFFE, 0xFFFC and 0xFFFB cleared. [DEC]

Present on families with world time and DST support, including family 32. [DEC][HW: F-B100W]

### 0x1E DST_SETTING

Direction: read, write. Carries one city DST rule slot. Six byte payload. Read twice to fetch the home time slot and the world time slot. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Unit, 0 home time, 1 world time | n/a |
| 1 | 2 | City number | little endian |
| 3 | 1 | Time zone offset, signed, units of 15 minutes, 0x80 means unknown | n/a |
| 4 | 1 | DST offset, units of 15 minutes | n/a |
| 5 | 1 | DST rule identifier | n/a |

Present on families with world time and DST support, including family 32. [DEC][HW: F-B100W]

### 0x1F CITY_NAME

Direction: read, write. Carries a city name selected by a unit byte sent after the feature ID. Unit values: 0 home time, 1 to 5 world time 1 to 5, 16 harbor, 6 to 11 three letter codes for the matching city. [DEC]

Layout not determined in the decompiled artifacts. [?]

The CITY_NAME byte layout is undetermined. [?]

Not enabled for family 32, the city name read and write capability flag does not list it. [DEC]

## Watch feature classes 0x20 to 0x2F

### 0x20 VERSION_INFORMATION

The app can read and write firmware and data version information. [DEC] The GBD-200 capture shows a read. [HW: GBD-200]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | DST data version | n/a |
| 1 | 1 | DST ID | n/a |
| 2 | 1 | Protected watch software version | n/a |
| 3 | 1 | Rewritable watch software version | n/a |
| 4 | 1 | Map version | n/a |
| 5 | 1 | Time zone DST table version | n/a |
| 6 | 1 | Unassigned [?] | n/a |
| 7 | 2 | Sony firmware version | little endian |
| 9 | 1 | Casio firmware version | n/a |
| 10 | 2 | Unassigned [?] | n/a |
| 12 | 1 | BLE firmware version | n/a |
| 13 | 1 | BLE additional info 1 | n/a |
| 14 | 1 | BLE additional info 2 | n/a |
| 15 | 1 | Unassigned [?] | n/a |
| 16 | 1 | Rewritable sub watch software version | n/a |
| 17 | 1 | Unassigned [?] | n/a |
| 18 | 1 | Swim firmware version | n/a |

The update check compares byte 3 for the watch software channel and byte 12 for the BLE firmware channel against the packaged versions. [DEC]

Present on every family that exposes the watch features service. [DEC]

### 0x21 DST_TRANSACTION

Direction: write. Controls a DST data transaction. Two byte payload: transaction state in byte 0 (0 start, 1 end) and command in byte 1 (0 connection, 1 world time, 2 replace, 3 home time DST, 4 read world time). [DEC]

### 0x22 APP_INFORMATION

Direction: read, write. Carries the client application identifier and operating system. Eleven byte payload. [DEC]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 10 | Application identifier, ten random bytes persisted as twenty hex characters | n/a |
| 10 | 1 | Operating system, 2 means Android | n/a |

A read succeeds only when the returned identifier matches the persisted value and the OS byte is 2. [DEC]

Present on every family that uses the all features transport. [DEC]

### 0x23 WATCH_NAME

Direction: read, write. Carries the watch display name as UTF-8 bytes, zero padded. The write path truncates to a model specific length. The read path strips all zero bytes before decoding. Nineteen bytes on family 32. [DEC][HW: F-B100W]

Present on every family that exposes the watch features service. [DEC]

### 0x24 LOCATION_AND_RADIO_INFORMATION

Direction: read, write. Carries the last known location and the radio time source. Read takes a unit byte after the feature ID: 0 home time, 1 world time 1, 2 world time 2. [DEC]

Layout not determined in the decompiled artifacts. No-position reason codes exist: 1 cannot get location, 2 does not match the time zone library, 3 cannot access the time zone library. [DEC][?]

The LOCATION_AND_RADIO_INFORMATION byte layout is undetermined. [?]

Not enabled for family 32, the location and radio capability flag does not list it. [DEC]

### 0x25 LEAP_SECOND_INFORMATION

Direction: write. Carries leap second data. Six byte payload: byte 0 and byte 1 hold control values, bytes 2 to 3 hold a little endian count, byte 4 and byte 5 hold further control values. Exact field meanings not determined. [DEC][?]

### 0x26 MODULE_ID

Direction: read. Reports the Casio module number as an ASCII hex string. [DEC]

The manual identifies F-B100W as module 3589. The value returned by feature 0x26 on F-B100W remains open. [?]

Present on every family that exposes the watch features service. [DEC]

### 0x27 KISYU_DATA_INFORMATION

Direction: read. Reports the machine type data. Layout not determined in the decompiled artifacts. [?]

### 0x28 WATCH_CONDITION

Direction: read, notify. Reports the live watch condition. [DEC][HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Battery level, raw scale | n/a |
| 1 | 1 | Temperature, signed | n/a |
| 2 | 1 | Flash status bitfield, bit i set means sector i not erased | n/a |
| 3 | 1 | Ephemeris data request, 1 means requested | n/a |
| 4 | 2 | MTU size | little endian |
| 6 | 1 | Log data status, 1 or 2 means log data present | n/a |
| 7 | 1 | Modified flags: bit 0 BT, bit 1 home city DST, bit 2 watch status not permitted | n/a |
| 8 | 1 | Lifelog data status, bit 0 set means lifelog data present | n/a |

F-B100W evidence identifies the battery and temperature fields. [HW: F-B100W] The battery scale remains open. [?] The app uses 28 as its family 32 low-battery update threshold. [DEC]

Present on every family that exposes the watch features service. [DEC]

### 0x29 SETTING_FOR_STW_TARGET_TIME

Direction: read, write. Carries the stopwatch target time. Read and write are split into two units selected by a unit byte, sixteen bytes per unit. [DEC]

Gated by the stopwatch target time capability. Enabled on families 13 and 32. [DEC]

### 0x2A SETTING_FOR_PROGRAM_TMR

Direction: read, write. Carries the program timer setting. Layout not determined in the decompiled artifacts. [?]

Gated by the program timer capability. Enabled on families 13, 22, 28, 32, 36. [DEC]

### 0x2B SETTING_FOR_STW_CONNECTION_PARAMETER

Direction: read, write. Carries the stopwatch connection parameter. Layout not determined in the decompiled artifacts. [?]

### 0x2C STW_CONTROL

Direction: read, notify. Carries the stopwatch control state. Byte 0 holds the command. Layout beyond byte 0 not determined. [DEC][?]

### 0x2D SETTING_FOR_EXERCISE

The app reads and writes an exercise profile. [DEC] The TRRRST Watch codec uses a 10-byte F-B100W message, including the opcode. The offsets below refer to its nine payload bytes. [HW: F-B100W]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Not determined [?] | n/a |
| 1 | 4 | Step goal, BCD | little endian |
| 5 | 2 | Height, BCD, each byte XOR 0xFF | little endian |
| 7 | 2 | Weight, BCD, each byte XOR 0xFF | little endian |

The F-B100W codec preserves payload byte 0 when updating the profile. Its meaning remains open. [?]

Gated by the exercise setting capability. Enabled on families 13, 17, 26, 32, 33. Family 32 uses this feature instead of the user profile feature 0x45. [DEC]

### 0x2E TIDE_DATA

Direction: read, write. Carries tide data. Read and write are split into two units selected by a unit byte, sixteen bytes per unit. Byte 0 of a unit holds the unit type, and value 2 marks tide settings. [DEC]

Gated by the tide data capability. Enabled on family 22 model GBX-100 only. [DEC]

### 0x2F SETTING_FOR_SENSOR

Direction: read, write. Carries the sensor setting. Five byte payload. Byte 4 holds the home time and world time sensor enable flags, bit 0 home time, bit 1 world time. [DEC]

The app’s sensor-access flag is enabled on GPR-B1000, GMC-B100, GBD-H1000, PRT-B70, GBA-900, GWG-B1000 and DW-GH5600. [DEC] The GBD-200 capture also shows feature 0x2F traffic. [HW: GBD-200]
## Watch feature classes 0x30 to 0x3F

### 0x30 REMINDER_NAME

Direction: read, write. Carries a reminder name selected by a unit byte sent after the feature ID. Layout not determined in the decompiled artifacts. [?]

The app enables its reminder setting on family 15 and most of family 27. It disables the setting on ECB-S100, ECB-2000, ECB-2300 and PRJ-B001. [DEC]

### 0x31 SETTING_FOR_REMINDER

Direction: read, write. Carries a reminder setting selected by a unit byte sent after the feature ID. Layout not determined in the decompiled artifacts. [?]

Gated by the reminder setting capability. [DEC]

### 0x32 COUNT_DOWN_ALARM_NAME

Direction: read, write. Carries a countdown alarm name selected by a unit byte sent after the feature ID. Layout not determined in the decompiled artifacts. [?]

### 0x33 SETTING_FOR_COUNT_DOWN_ALARM

Direction: read, write. Carries a countdown alarm setting selected by a unit byte sent after the feature ID. Layout not determined in the decompiled artifacts. [?]

### 0x34 SETTING_FOR_STW_TARGET_LAST_TIME

Direction: read, write. Carries the stopwatch target last time. Layout not determined in the decompiled artifacts. [?]

### 0x35 LOCATION_INDICATOR

Direction: read, write, notify. Carries the location indicator state. The write path sends eight bytes: command in byte 0, a sub command in byte 1, a 32 bit location value across bytes 2 to 5, and a 16 bit value across bytes 6 to 7. [DEC]

Commands: 0 preserve location, 1 clear location, 2 calculate distance and azimuth. Result codes: 0 success, 1 fail current location, 2 fail unknown, 3 fail no preserved location. [DEC]

### 0x36 CORRECT_SENSOR

Direction: read, write, notify. Carries a sensor correction command. Byte 0 holds the result code and byte 1 bit 0 marks the altimeter correction. [DEC]

### 0x37 MISSION_LOG

Direction: read, write. Carries a mission log command. Byte 0 holds the command ID: 0 no function, 1 start, 2 continue, 3 stop. Bytes 1 to 6 hold a BCD end date and time when present. [DEC]

### 0x38 SETTING_FOR_MODE_CUSTOMISE

Direction: read, write. Carries the mode customise setting. Layout not determined in the decompiled artifacts. [?]

Gated by the mode customise capability. Enabled on family 17. [DEC]

### 0x39 CURRENT_TIME_MANAGER

Direction: read, write, notify. Carries a single command byte that drives the time adjustment state machine. [DEC]

| Value | Meaning |
|---|---|
| 0 | Prepare |
| 1 | Check |
| 2 | Write |
| 3 | Update connection interval |
| 4 | Not need change |
| 5 | Fail |
| 6 | Forced time adjust from the phone |
| 7 | OS time adjust request from the phone |

Present on families with the managed time adjustment flow. [DEC]

### 0x3A CONNECTION_PARAMETER_MANAGER

Direction: read, write. Carries the BLE connection parameter set. Layout not determined in the decompiled artifacts. [?]

The CONNECTION_PARAMETER_MANAGER byte layout is undetermined. [?]

### 0x3B ADVERTISE_PARAMETER_MANAGER

Direction: read, write. Carries the BLE advertise parameter set. Layout not determined in the decompiled artifacts. [?]

The ADVERTISE_PARAMETER_MANAGER byte layout is undetermined. [?]

### 0x3C SETTING_FOR_SCHEDULE_TIMER

Direction: write, notify. Carries a schedule timer entry. Twelve byte payload. [DEC]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Command | n/a |
| 1 | 1 | Entry index | n/a |
| 2 | 5 | Start date and time as BCD: year minus 2000, month, day, hour, minute | n/a |
| 7 | 5 | End date and time as BCD, same field order | n/a |

A start or end value of zero fills its five bytes with 0xFF. [DEC]

### 0x3D NOTIFICATION_MANAGER

Direction: read, write, notify. Carries the notification manager settings. Byte 0 holds the command. [DEC]

Commands include: 0 start by user, 1 start by waking up, 2 start by receiving restarted, 16 pause by data transfer, 17 pause by setting operation, 18 pause by activity mode, 32 stop by set off, 48 read settings, 49 change settings by changed language, 50 change settings by changed notification period. [DEC]

Gated by the notification manager capability. Enabled on families 22, 28, 36. Not enabled for family 32. [DEC]

### 0x3E SETTING_FOR_RUN_MODE_FACE

Direction: read, write. Carries the run mode face setting. Layout not determined in the decompiled artifacts. [?]

Gated by the run mode face capability. Enabled on families 22 and 36. [DEC]

### 0x3F SETTING_FOR_CUSTOM_ALERT

Direction: read, write. Carries the custom alert setting. Layout not determined in the decompiled artifacts. [?]

Gated by the custom alert capability. Enabled on families 22 and 36. [DEC]

## Watch feature classes 0x40 to 0x4F

### 0x40 SETTING_FOR_RUN_MEASUREMENT

Direction: read, write. Carries the run measurement setting. Layout not determined in the decompiled artifacts. [?]

Gated by the run measurement capability. Enabled on families 22, 28, 36. [DEC]

### 0x41 SETTING_FOR_HEART_RATE_MONITOR

Direction: read, write. Carries the heart rate monitor setting. Layout not determined in the decompiled artifacts. [?]

Gated by the heart rate monitor capability. Enabled on family 22 models GBD-H1000 and GSR-H1000. [DEC]

### 0x42 SETTING_FOR_NOTIFICATION_METHOD

Direction: read, write. Carries the notification method setting. Layout not determined in the decompiled artifacts. [?]

Gated by the notification method capability. Enabled on families 22, 28, 36. [DEC]

### 0x43 SETTING_FOR_TARGET_VALUE

Direction: read, write. Carries the target value setting. Layout not determined in the decompiled artifacts. [?]

Gated by the target value capability. Enabled on families 22, 28, 36. [DEC]

### 0x44 TIMER_NAME

Direction: read, write. Carries a timer name selected by a unit byte sent after the feature ID. Layout not determined in the decompiled artifacts. [?]

Gated by the timer name capability. Enabled on families 22 and 36. [DEC]

### 0x45 SETTING_FOR_USER_PROFILE

Direction: read, write. Carries the user profile. Minimum six byte payload. [DEC]

| Offset | Size | Meaning | Endianness |
|---|---|---|---|
| 0 | 1 | Unit flags: bit 2 height imperial, bit 3 weight imperial | n/a |
| 1 | 2 | Height | little endian |
| 3 | 2 | Weight | little endian |
| 5 | 1 | Not determined [?] | n/a |

When bit 2 is set the height value is imperial and the client converts it to metric, clamped to 61 to 272 centimetres. When bit 3 is set the weight value is imperial and the client converts it to metric, clamped to 5 to 453 kilograms. [DEC]

Gated by the user profile capability. Enabled on families 22, 28, 36. Not enabled for family 32, which uses 0x2D instead. [DEC]

### 0x46 SETTING_FOR_MARKING_NAVI_POINT

Direction: read, write. Carries a marking navi point. Written in seventeen byte units selected by a unit byte. Layout not determined in the decompiled artifacts. [?]

The app enables the marking-navigation-point flag on GBD-H1000, GSR-H1000, GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 and DW-GH5600. [DEC]

### 0x47 SERVICE_DISCOVERY_MANAGER

Direction: write, notify. Carries a single command byte that drives service discovery. [DEC]

| Value | Meaning |
|---|---|
| 0 | Not finish |
| 1 | Finish |
| 2 | Send request to write the link loss alert level |

### 0x48 LOCATION_SERVICE_FOR_RUN_MODE

Direction: write, notify. Carries a location service command for run mode. Byte 0 holds the command. [DEC]

Commands: 0 start from watch, 1 stop from watch, 3 GPS available from phone, 4 GPS not available from phone, 5 distance notification from phone, 6 start or resume from watch, 7 suspend from watch. [DEC]

### 0x49 CONNECTION_CHECK

Direction: write, notify. Carries a connection check. Byte 0 holds the value: 0 check from watch, 1 response from phone. [DEC]

### 0x4A SETTING_FOR_MODE_CUSTOMISE_2

Direction: read, write. Carries the second mode customise setting. Layout not determined in the decompiled artifacts. [?]

Gated by the mode customise 2 capability. Enabled on family 26. [DEC]

### 0x4B SETTING_FOR_FISH

Direction: read, write. Carries the fish setting. Layout not determined in the decompiled artifacts. [?]

### 0x4C SYNCHRONOUS_BUZZER

Direction: write, notify. Carries a synchronous buzzer command. The stop value is two bytes: 2 then the type. Byte 0 value 0 marks a start, and byte 1 holds the type: 0 timer, 1 alarm, 2 auto lap. [DEC]

### 0x4D REWRITE_STEP_COUNT_DATA

Direction: write. Carries step count data to rewrite on the watch. Thirty two byte payload holding up to eight 32 bit step counts, little endian, each clamped to 0 to 99999. [DEC]

### 0x4E ACTIVITY_FACE

Direction: read, write. Carries the activity face setting. Layout not determined in the decompiled artifacts. [?]

### 0x4F PHYSICAL_SETTINGS

Direction: read, write. Carries the physical settings. Layout not determined in the decompiled artifacts. [?]
## Watch feature classes 0x50 to 0x5B

### 0x50 SMART_ALARM

Direction: read, write. Carries the smart alarm setting. Layout not determined in the decompiled artifacts. [?]

### 0x51 WATCH_FACE

Direction: read, write. Carries the watch face setting. Layout not determined in the decompiled artifacts. [?]

### 0x52 WIDGET_LIST

Direction: read, write. Carries the widget list. Layout not determined in the decompiled artifacts. [?]

### 0x53 ACTIVITY_LIST

Direction: read, write. Carries the activity list. Layout not determined in the decompiled artifacts. [?]

### 0x54 ACTIVITY_ITEM

Direction: read, write. Carries an activity item. Read and write are split into two units when byte 1 holds the value 70, and the client concatenates unit 0 and unit 1. Layout not determined in the decompiled artifacts. [DEC][?]

### 0x55 TRAINING_ALERT

Direction: read, write. Carries the training alert setting. Layout not determined in the decompiled artifacts. [?]

### 0x56 FORM_ALERT

Direction: read, write. Carries the form alert setting. Layout not determined in the decompiled artifacts. [?]

### 0x57 ACTIVITY_SETTINGS

Direction: read, write. Carries the activity settings. Layout not determined in the decompiled artifacts. [?]

### 0x58 ACTIVITY_WIDGET_LIST

Direction: read, write. Carries the activity widget list. Layout not determined in the decompiled artifacts. [?]

### 0x59 SETTING_FOR_MODE_CUSTOMISE_3

Direction: read, write. Carries the third mode customise setting. Layout not determined in the decompiled artifacts. [?]

Gated by the mode customise 3 capability. Enabled on family 31. [DEC]

### 0x5A OPERATION_LOG

Direction: read. Carries the operation log. Layout not determined in the decompiled artifacts. [?]

### 0x5B QX_CODE

Direction: read. Carries the QX code. Layout not determined in the decompiled artifacts. [?]

## Watch feature class 0x63

### 0x63 SETTING_FOR_BT_CUSTOM_DISP

Direction: read, write. Carries the BT custom display setting. Layout not determined in the decompiled artifacts. [?]

Gated by the BT custom display capability. Enabled on family 38. [DEC]

## Watch feature classes 0x80 to 0x84

These identifiers hold values above 0x7F, so they appear as negative bytes in the decompiled source. The hex values below are the unsigned byte on the wire. [DEC]

### 0x80 SETTING_FOR_PACE_GUIDE

Direction: read, write. Carries the pace guide setting. Layout not determined in the decompiled artifacts. [?]

### 0x81 SETTING_FOR_MT_RUN_MODE_FACE

Direction: read, write. Carries the multi function watch run mode face setting. Layout not determined in the decompiled artifacts. [?]

### 0x82 SETTING_FOR_HEART_RATE_ZONE

Direction: read, write. Carries the heart rate zone setting. Layout not determined in the decompiled artifacts. [?]

### 0x83 SETTING_FOR_MT_SETTING

Direction: read, write. Carries the multi function watch setting. Layout not determined in the decompiled artifacts. [?]

### 0x84 NORDIC_BLE_FW_UPDATE_INFORMATION

Direction: read. Carries the Nordic BLE firmware update information. Layout not determined in the decompiled artifacts. [?]

## Unassigned identifiers

The following identifiers have no assigned feature in the decompiled enum and return no target on the tunnel: 0x02, 0x04, 0x05, 0x06, 0x08, 0x12, 0x14, 0x17, 0x1B, 0x5C to 0x62, and 0x64 to 0x7F. [DEC]
