# Core transport

This document covers the GATT layout, the All-Features tunnel, the DRSP and CONVOY bulk channels, MTU handling, and scan rules for Casio connected watches. See [Sources](sources.md) for the evidence marks.

## UUID construction rules

Every profile UUID derives from a 32-bit prefix integer through one of two base rules [DEC]:

| Prefix condition | UUID base | Example |
|---|---|---|
| Bits 31 to 16 equal 0x26EB | `xxxxxxxx-b012-49a8-b1f8-394fb2032b0f` | prefix 0x26EB000D gives `26eb000d-b012-49a8-b1f8-394fb2032b0f` |
| Any other value | `xxxxxxxx-0000-1000-8000-00805f9b34fb` | prefix 6144 gives `00001800-0000-1000-8000-00805f9b34fb` |

The prefix prints as eight lowercase hex digits. Negative prefixes print as two's complement, so prefix -218 yields `ffffff26-0000-1000-8000-00805f9b34fb` under the second rule [DEC].

## Services

The profile defines seventeen services [DEC]:

| Service | UUID |
|---|---|
| Generic access | `00001800-0000-1000-8000-00805f9b34fb` |
| Alert notification | `00001811-0000-1000-8000-00805f9b34fb` |
| Immediate alert | `00001802-0000-1000-8000-00805f9b34fb` |
| Link loss | `00001803-0000-1000-8000-00805f9b34fb` |
| Tx power | `00001804-0000-1000-8000-00805f9b34fb` |
| Device information | `0000180a-0000-1000-8000-00805f9b34fb` |
| Current time | `00001805-0000-1000-8000-00805f9b34fb` |
| Phone alert status | `0000180e-0000-1000-8000-00805f9b34fb` |
| Nordic ASA | `0000fe59-0000-1000-8000-00805f9b34fb` |
| Casio alert notification | `26eb0000-b012-49a8-b1f8-394fb2032b0f` |
| Casio phone alert status | `26eb0001-b012-49a8-b1f8-394fb2032b0f` |
| Casio current time | `26eb0002-b012-49a8-b1f8-394fb2032b0f` |
| Casio immediate alert | `26eb0005-b012-49a8-b1f8-394fb2032b0f` |
| Casio virtual server | `26eb0007-b012-49a8-b1f8-394fb2032b0f` |
| Casio watch features | `26eb000d-b012-49a8-b1f8-394fb2032b0f` |
| Key commander | `26eb0018-b012-49a8-b1f8-394fb2032b0f` |
| More alert notification | `26eb001a-b012-49a8-b1f8-394fb2032b0f` |

The watch features service carries the tunnel endpoints, the bulk channels, and most feature characteristics [DEC]. All-Features models treat this service as their only primary service during configuration [DEC].

## Characteristic inventory

### Watch features service, 26eb block

These characteristics use the Casio base and sit on the watch features service [DEC]. The class column gives the tunnel feature ID where the decompiled routing defines one.

| Characteristic | UUID | Class |
|---|---|---|
| BLE features | `26eb000e-b012-49a8-b1f8-394fb2032b0f` | 0x10 |
| Setting for BLE | `26eb000f-b012-49a8-b1f8-394fb2032b0f` | 0x11 |
| Setting for basic | `26eb0011-b012-49a8-b1f8-394fb2032b0f` | 0x13 |
| Setting for alarm | `26eb0013-b012-49a8-b1f8-394fb2032b0f` | 0x15, 0x16 |
| Setting for timer | `26eb0015-b012-49a8-b1f8-394fb2032b0f` | 0x18 |
| DST flag | `26eb0017-b012-49a8-b1f8-394fb2032b0f` | none |
| Setting for hand set | `26eb0020-b012-49a8-b1f8-394fb2032b0f` | 0x1A |
| Setting for STW | `26eb0022-b012-49a8-b1f8-394fb2032b0f` | 0x1C |
| DRSP, bulk control | `26eb0023-b012-49a8-b1f8-394fb2032b0f` | bulk channel |
| CONVOY, bulk data | `26eb0024-b012-49a8-b1f8-394fb2032b0f` | bulk channel |
| DST watch state | `26eb0025-b012-49a8-b1f8-394fb2032b0f` | 0x1D |
| DST setting | `26eb0026-b012-49a8-b1f8-394fb2032b0f` | 0x1E |
| City name | `26eb0027-b012-49a8-b1f8-394fb2032b0f` | 0x1F |
| Version information | `26eb0028-b012-49a8-b1f8-394fb2032b0f` | 0x20 |
| DST transaction | `26eb0029-b012-49a8-b1f8-394fb2032b0f` | 0x21 |
| Client information | `26eb002a-b012-49a8-b1f8-394fb2032b0f` | 0x22 |
| Watch name | `26eb002b-b012-49a8-b1f8-394fb2032b0f` | 0x23 |
| ALL_REQ, tunnel read request | `26eb002c-b012-49a8-b1f8-394fb2032b0f` | endpoint |
| ALL_FEAT, tunnel data | `26eb002d-b012-49a8-b1f8-394fb2032b0f` | endpoint |
| Multiple read request | `26eb002e-b012-49a8-b1f8-394fb2032b0f` | endpoint, multiple mode |
| Multiple all features | `26eb002f-b012-49a8-b1f8-394fb2032b0f` | endpoint, multiple mode |
| Notification | `26eb0030-b012-49a8-b1f8-394fb2032b0f` | notification channel |

Class 0x15 and class 0x16 both route to the setting-for-alarm characteristic. The tunnel layer concatenates the two reads into one value on models that split alarms across them [DEC]. The DST flag has no tunnel class mapping, so its placement on this service is inferred [?].

### Watch features service, ff block

Sixty-two characteristics carry negative prefixes from -220 to -124 [DEC]. The decompiled rule places them on the SIG base with two's complement prefixes, which produces UUIDs such as `ffffff26-0000-1000-8000-00805f9b34fb` for module ID [DEC]. This block looks anomalous. Each class byte equals the prefix low byte (class = prefix + 256), which suggests the intended on-air UUIDs use the Casio base with an `ff` high byte, for example `26ebff26-b012-49a8-b1f8-394fb2032b0f` [?]. Hardware captures are needed to settle the on-air values.

| Class | Characteristic | Prefix | UUID per decompiled rule |
|---|---|---|---|
| 0x24 | Location and radio information | -220 | `ffffff24-0000-1000-8000-00805f9b34fb` |
| 0x25 | Leap second information | -219 | `ffffff25-0000-1000-8000-00805f9b34fb` |
| 0x26 | Module ID | -218 | `ffffff26-0000-1000-8000-00805f9b34fb` |
| 0x27 | Kisyu data information | -217 | `ffffff27-0000-1000-8000-00805f9b34fb` |
| 0x28 | Watch condition | -216 | `ffffff28-0000-1000-8000-00805f9b34fb` |
| 0x29 | Setting for STW target time | -215 | `ffffff29-0000-1000-8000-00805f9b34fb` |
| 0x2A | Setting for program timer | -214 | `ffffff2a-0000-1000-8000-00805f9b34fb` |
| 0x2B | Setting for STW connection parameter | -213 | `ffffff2b-0000-1000-8000-00805f9b34fb` |
| 0x2C | STW control | -212 | `ffffff2c-0000-1000-8000-00805f9b34fb` |
| 0x2D | Setting for exercise | -211 | `ffffff2d-0000-1000-8000-00805f9b34fb` |
| 0x2E | Tide data | -210 | `ffffff2e-0000-1000-8000-00805f9b34fb` |
| 0x2F | Setting for sensor | -209 | `ffffff2f-0000-1000-8000-00805f9b34fb` |
| 0x30 | Reminder name | -208 | `ffffff30-0000-1000-8000-00805f9b34fb` |
| 0x31 | Setting for reminder | -207 | `ffffff31-0000-1000-8000-00805f9b34fb` |
| 0x32 | Count-down alarm name | -206 | `ffffff32-0000-1000-8000-00805f9b34fb` |
| 0x33 | Setting for count-down alarm | -205 | `ffffff33-0000-1000-8000-00805f9b34fb` |
| 0x34 | Setting for STW target last time | -204 | `ffffff34-0000-1000-8000-00805f9b34fb` |
| 0x35 | Location indicator | -203 | `ffffff35-0000-1000-8000-00805f9b34fb` |
| 0x36 | Correct sensor | -202 | `ffffff36-0000-1000-8000-00805f9b34fb` |
| 0x37 | Mission log | -201 | `ffffff37-0000-1000-8000-00805f9b34fb` |
| 0x38 | Setting for mode customise | -200 | `ffffff38-0000-1000-8000-00805f9b34fb` |
| 0x39 | Current time manager | -199 | `ffffff39-0000-1000-8000-00805f9b34fb` |
| 0x3A | Connection parameter manager | -198 | `ffffff3a-0000-1000-8000-00805f9b34fb` |
| 0x3B | Advertise parameter manager | -197 | `ffffff3b-0000-1000-8000-00805f9b34fb` |
| 0x3C | Setting for schedule timer | -196 | `ffffff3c-0000-1000-8000-00805f9b34fb` |
| 0x3D | Notification manager | -195 | `ffffff3d-0000-1000-8000-00805f9b34fb` |
| 0x3E | Setting for run mode face | -194 | `ffffff3e-0000-1000-8000-00805f9b34fb` |
| 0x3F | Setting for custom alert | -193 | `ffffff3f-0000-1000-8000-00805f9b34fb` |
| 0x40 | Setting for run measurement | -192 | `ffffff40-0000-1000-8000-00805f9b34fb` |
| 0x41 | Setting for heart rate monitor | -191 | `ffffff41-0000-1000-8000-00805f9b34fb` |
| 0x42 | Setting for notification method | -190 | `ffffff42-0000-1000-8000-00805f9b34fb` |
| 0x43 | Setting for target value | -189 | `ffffff43-0000-1000-8000-00805f9b34fb` |
| 0x44 | Timer name | -188 | `ffffff44-0000-1000-8000-00805f9b34fb` |
| 0x45 | Setting for user profile | -187 | `ffffff45-0000-1000-8000-00805f9b34fb` |
| 0x46 | Setting for marking navi point | -186 | `ffffff46-0000-1000-8000-00805f9b34fb` |
| 0x47 | Service discovery manager | -185 | `ffffff47-0000-1000-8000-00805f9b34fb` |
| 0x48 | Location service for run mode | -184 | `ffffff48-0000-1000-8000-00805f9b34fb` |
| 0x49 | Connection check | -183 | `ffffff49-0000-1000-8000-00805f9b34fb` |
| 0x4A | Setting for mode customise 2 | -182 | `ffffff4a-0000-1000-8000-00805f9b34fb` |
| 0x4B | Setting for fish | -181 | `ffffff4b-0000-1000-8000-00805f9b34fb` |
| 0x4C | Synchronous buzzer | -180 | `ffffff4c-0000-1000-8000-00805f9b34fb` |
| 0x4D | Rewrite step count data | -179 | `ffffff4d-0000-1000-8000-00805f9b34fb` |
| 0x4E | Activity face | -178 | `ffffff4e-0000-1000-8000-00805f9b34fb` |
| 0x4F | Physical settings | -177 | `ffffff4f-0000-1000-8000-00805f9b34fb` |
| 0x50 | Smart alarm | -176 | `ffffff50-0000-1000-8000-00805f9b34fb` |
| 0x51 | Watch face | -175 | `ffffff51-0000-1000-8000-00805f9b34fb` |
| 0x52 | Widget list | -174 | `ffffff52-0000-1000-8000-00805f9b34fb` |
| 0x53 | Activity list | -173 | `ffffff53-0000-1000-8000-00805f9b34fb` |
| 0x54 | Activity item | -172 | `ffffff54-0000-1000-8000-00805f9b34fb` |
| 0x55 | Training alert | -171 | `ffffff55-0000-1000-8000-00805f9b34fb` |
| 0x56 | Form alert | -170 | `ffffff56-0000-1000-8000-00805f9b34fb` |
| 0x57 | Activity settings | -169 | `ffffff57-0000-1000-8000-00805f9b34fb` |
| 0x58 | Activity widget list | -168 | `ffffff58-0000-1000-8000-00805f9b34fb` |
| 0x59 | Setting for mode customise 3 | -167 | `ffffff59-0000-1000-8000-00805f9b34fb` |
| 0x5A | Operation log | -166 | `ffffff5a-0000-1000-8000-00805f9b34fb` |
| 0x5B | QX code | -165 | `ffffff5b-0000-1000-8000-00805f9b34fb` |
| 0x63 | Setting for BT custom display | -157 | `ffffff63-0000-1000-8000-00805f9b34fb` |
| 0x80 | Setting for pace guide | -128 | `ffffff80-0000-1000-8000-00805f9b34fb` |
| 0x81 | Setting for MT run mode face | -127 | `ffffff81-0000-1000-8000-00805f9b34fb` |
| 0x82 | Setting for heart rate zone | -126 | `ffffff82-0000-1000-8000-00805f9b34fb` |
| 0x83 | Setting for MT setting | -125 | `ffffff83-0000-1000-8000-00805f9b34fb` |
| 0x84 | Nordic BLE firmware update information | -124 | `ffffff84-0000-1000-8000-00805f9b34fb` |

On All-Features models these characteristics are reached through the tunnel, so the direct UUID may never appear on air for those models [DEC].

### Characteristics on other services

| Service | Characteristic | UUID | Class |
|---|---|---|---|
| Link loss | Alert level | `00002a06-0000-1000-8000-00805f9b34fb` | 0x00 |
| Immediate alert | Alert level | `00002a06-0000-1000-8000-00805f9b34fb` | 0x01 |
| Casio phone alert status | Ringer control point | `00002a40-0000-1000-8000-00805f9b34fb` | 0x03 |
| Casio alert notification | New alert | `00002a46-0000-1000-8000-00805f9b34fb` | 0x07 |
| Casio current time | Current time | `00002a2b-0000-1000-8000-00805f9b34fb` | 0x09 |
| Casio immediate alert | Alert level | `00002a06-0000-1000-8000-00805f9b34fb` | 0x0A |
| Casio virtual server | Virtual server feature | `26eb0008-b012-49a8-b1f8-394fb2032b0f` | 0x0B |
| Casio virtual server | Alert request notification | `26eb0009-b012-49a8-b1f8-394fb2032b0f` | 0x0C |
| Casio virtual server | Alert command notification | `26eb000a-b012-49a8-b1f8-394fb2032b0f` | 0x0D |
| More alert notification | More alert | `26eb001b-b012-49a8-b1f8-394fb2032b0f` | 0x0E |
| More alert notification | More alert for long | `26eb001c-b012-49a8-b1f8-394fb2032b0f` | 0x0F |
| Key commander | Destination of key commander | `26eb001e-b012-49a8-b1f8-394fb2032b0f` | 0x19 |
| Generic access | Device name | `00002a00-0000-1000-8000-00805f9b34fb` | none |
| Tx power | Tx power level | `00002a07-0000-1000-8000-00805f9b34fb` | none |
| Current time | Current time | `00002a2b-0000-1000-8000-00805f9b34fb` | none |
| Current time | Local time information | `00002a0f-0000-1000-8000-00805f9b34fb` | none |
| Device information | Firmware revision string | `00002a26-0000-1000-8000-00805f9b34fb` | none |
| Alert notification | Alert notification control point | `00002a44-0000-1000-8000-00805f9b34fb` | none |
| Alert notification | Unread alert status | `00002a45-0000-1000-8000-00805f9b34fb` | none |
| Alert notification | New alert | `00002a46-0000-1000-8000-00805f9b34fb` | none |
| Alert notification | Supported new alert category | `00002a47-0000-1000-8000-00805f9b34fb` | none |
| Alert notification | Supported unread alert category | `00002a48-0000-1000-8000-00805f9b34fb` | none |
| Phone alert status | Alert status | `00002a3f-0000-1000-8000-00805f9b34fb` | none |
| Phone alert status | Ringer setting | `00002a41-0000-1000-8000-00805f9b34fb` | none |
| Phone alert status | Ringer control point | `00002a40-0000-1000-8000-00805f9b34fb` | none |
| Key commander | Key container | `26eb0019-b012-49a8-b1f8-394fb2032b0f` | none |
| Key commander | Player name | `26eb001d-b012-49a8-b1f8-394fb2032b0f` | none |

The service affiliation of the three key commander characteristics follows prefix proximity in the decompiled catalogue and is inferred [?]. The tunnel routing maps class 0x19 to the watch features service [DEC].

## All-Features tunnelling

All-Features models route nearly every feature access through two characteristics on the watch features service [DEC]:

| Role | Characteristic | UUID | Write type |
|---|---|---|---|
| Read request | ALL_REQ | `26eb002c-b012-49a8-b1f8-394fb2032b0f` | no response |
| Responses, writes, notifications | ALL_FEAT | `26eb002d-b012-49a8-b1f8-394fb2032b0f` | default, with response |

A read starts with a write to ALL_REQ. The client writes the feature ID plus optional parameter bytes with write type no-response [DEC]. ALL_FEAT notifies the response. Its first byte repeats the feature ID, followed by the payload [DEC]. Community captures on F-B100W confirm this request and response pair [HW: F-B100W].

A write goes to ALL_FEAT with write type default. The message holds the feature ID at byte 0 followed by the payload [DEC]. The client caps the total message at 20 bytes including the feature ID, so one write carries at most 19 payload bytes [DEC].

An error arrives as a notification on ALL_FEAT with byte 0 set to 0xFF. Byte 1 carries the status code [DEC]. Community captures on F-B100W confirm the 0xFF error notification [HW: F-B100W]. The decompiled status values are [DEC]:

| Status | Meaning |
|---|---|
| 0 | OK |
| 5 | Pairing error |
| 6 | Not OK, also reported on timeout |
| 130 | Move-hand error |
| 240 | Correct-state error |
| 241 | Move-hand error, legacy |

The app also uses internal reconnect status 4097. That value belongs to the client state machine. [DEC]

Requests execute one at a time on a single queue. Each request waits up to 10 s and reports status 6 on timeout [DEC]. A notification whose feature ID does not match the outstanding request is delivered as an unsolicited change [DEC]. A notification that arrives before the write response for the same feature ID is buffered and delivered after it [DEC].

### Multiple-packed mode

A second endpoint pair exists for packed transfers: multiple read request at `26eb002e-b012-49a8-b1f8-394fb2032b0f` and multiple all features at `26eb002f-b012-49a8-b1f8-394fb2032b0f` [DEC]. The client enables this mode only when the MTU reported in watch condition reaches 185 bytes [DEC]. Family 32 models do not use this mode. Their capability flag for it is false [DEC].

## CCC descriptor usage

Notifying characteristics carry the standard CCC descriptor `00002902-0000-1000-8000-00805f9b34fb` [DEC]. The decompiled value constants are [DEC]:

| Value | Meaning |
|---|---|
| `00 00` | Disable notifications and indications |
| `01 00` | Enable notifications |
| `02 00` | Enable indications |
| `03 00` | Default constant, both bits set |

The client writes `01 00` to the ALL_FEAT descriptor at the start of every All-Features session [DEC]. Bulk transfers write `01 00` to the DRSP and CONVOY descriptors before the first request and `00 00` to both after the last response [DEC].

## DRSP and CONVOY bulk channels

DRSP at `26eb0023-b012-49a8-b1f8-394fb2032b0f` carries transfer control messages. CONVOY at `26eb0024-b012-49a8-b1f8-394fb2032b0f` carries payload data and parameter negotiation [DEC]. Both sit on the watch features service. DRSP writes use write type default. CONVOY writes use write type no-response [DEC].

### DRSP message formats

| Format | Length | Layout | Verified use |
|---|---|---|---|
| Short | 2 bytes | command, category | usage not confirmed [?] |
| Length | 5 bytes | command, category, length LE24 | exercise category 0x11 [DEC] [HW: F-B100W] |
| Length and unit | 7 bytes | command, category, length LE24, unit LE16 | operation log category 0x32 [DEC] |
| Dual length | 10 bytes | command, category, value LE32, value LE32 | GPS log categories 0x0E to 0x10 [DEC] |
| Lifelog | 7 bytes | command, category 0x2E, sector id, length LE32 | QW3515 lifelog [DEC] |

Multi-byte fields are little-endian. The client parses incoming DRSP notifications by category: category 0x2E selects the lifelog layout, categories 0x0E to 0x10 select the dual-length layout, and all others use the length and unit layout [DEC].

### DRSP commands

| Command | Meaning | Direction |
|---|---|---|
| 0x00 | Start transaction. The watch announces the total length | both |
| 0x03 | Abort transaction | both |
| 0x04 | End transaction. Commits consumed history on exercise transfers | both |
| 0x07 | Sector end. The client echoes it back as confirmation | watch, then client |
| 0x08 | Sector failure | watch only |

Commands 0x07 and 0x08 appear only in the lifelog format [DEC].

### DRSP categories

| Category | Transfer |
|---|---|
| 0x05 | Usage statistics |
| 0x0E to 0x10 | GPS log, dual-length format |
| 0x11 | Exercise and step records |
| 0x19 | Altitude |
| 0x22 | Dive log |
| 0x25 | Fish log |
| 0x26 | Fish log save |
| 0x2E | QW3515 lifelog |
| 0x32 | Operation log |
| 0x38 | Dive log, version 2 |

The category table comes from the decompiled transfer type catalogue [DEC]. Published captures cover the F-B100W exercise transfer and GBD-200 step and sport transfers. Category 0x11 carries different records on those models. [HW: F-B100W][HW: GBD-200]

### CONVOY data kinds

Byte 0 of every CONVOY message holds the data kind [DEC]:

| Kind | Name | Content |
|---|---|---|
| 0x00 | Start state | state byte, reason byte |
| 0x01 | Air data information | lengths and counts, 12 bytes |
| 0x02 | Current parameter | MTU byte, sector size, offset, area number |
| 0x03 | Fail reason | reason byte, 0 means no issue |
| 0x04 | Connection parameter | intervals, latency, supervision timeout |
| 0x05 | Air data | bulk payload blocks |
| 0x06 | Current parameter 2 | MTU LE16, sector size LE32, offset LE32, area byte |
| 0x07 | Log status manager | status bytes |

Start state reasons in kind 0x00 messages are: 1 low battery, 2 low temperature, 3 flash not erased, 4 busy, 7 in preparation [DEC].

### Generic bulk transaction

The exercise transfer on category 0x11 runs as follows [DEC]. Community captures on F-B100W confirm the same sequence [HW: F-B100W]:

1. The client enables DRSP and CONVOY notifications through their CCC descriptors.
2. The client writes a 5-byte request `00 11 <length LE24>` to DRSP. The length field is 0 for exercise types, and the watch announces the real total length in its response.
3. The watch notifies DRSP with command 0x00, the category, and the total length.
4. Payload arrives as CONVOY notifications, which the client concatenates.
5. The client finishes with DRSP command 0x04 to commit and consume the watch history, or command 0x03 to abort and peek without consuming.
6. The client disables both CCC descriptors before any further feature writes.

A two-byte CONVOY notification `03 00` cancels a running transfer [DEC]. The generic transfer server waits up to 20 s for a DRSP write result. A 5 s inactivity timeout runs during the transfer and resets as blocks arrive on transfer types that extend it [DEC].

## QW3515 lifelog transaction flow

The lifelog transfer on module QW3515 uses DRSP category 0x2E with the 7-byte lifelog format [DEC]. The watch drives the sector ids and lengths [DEC]. The decompiled sequence is:

1. The client enables DRSP and CONVOY notifications through their CCC descriptors.
2. The client writes the initial request `00 2E FF FF FF FF FF` to DRSP.
3. The watch answers with a DRSP notification `00 2E <id> <length LE32>` that opens a sector.
4. The client echoes `00 2E <id> <length LE32>` back to DRSP to accept the sector.
5. Payload arrives as CONVOY notifications with kind byte 0x05.
6. The client validates and decodes each block as described below.
7. The watch ends the sector with DRSP command 0x07 carrying the same id and length. The client verifies that the received length equals the announced length, stores the sector, and echoes `07 2E <id> <length LE32>` back.
8. After each sector confirmation the client writes a log status manager message, kind 0x07 followed by 14 zero bytes, to CONVOY.
9. Steps 3 to 8 repeat for every sector.
10. The watch ends the transaction with DRSP command 0x04. The client disables both CCC descriptors.
11. Either side aborts with DRSP command 0x03. The watch reports sector failure with command 0x08.

Before the first sector the client exchanges CONVOY start state (kind 0x00), connection parameter (kind 0x04), and current parameter (kind 0x06) messages with the watch [DEC]. The decompiled timeouts are: 5 s for a watch response, 10 s for a GATT operation result, 3 s after a log status manager write, and 2 s before a start-state retry [DEC]. The sector payload layout itself is not recovered from the decompiled Java code and lives in a compiled component.

### Block encoding and CRC

Each block carries up to 512 payload bytes plus a 2-byte CRC [DEC]. The watch XOR-encodes every payload byte with 0xFF before transmission [DEC]. The client accumulates bytes until it holds min(512, remaining) payload bytes plus 2 CRC bytes, then computes CRC-16 over the encoded payload bytes and compares it against the appended low byte and high byte [DEC]. On a match the client inverts each payload byte to decode it and appends the block to the sector buffer. On a mismatch the transfer aborts [DEC]. The CRC routine lives in a native library, so the polynomial is not visible in the decompiled Java code [?].

### Connection parameter negotiation

The client negotiates connection parameters through CONVOY kind 0x04 messages during the lifelog transfer [DEC]. The message layout is `[04 01 <min interval LE16> <max interval LE16> <latency LE16> <supervision timeout LE16>]`, with intervals in 1.25 ms units and the supervision timeout in 10 ms units [DEC]. The decompiled sequence writes:

| Step | Message | Effect |
|---|---|---|
| First | `04 00 00 00 00 00 00 00 00 00` | No-change marker |
| Second | `04 01 18 00 18 00 00 00 DC 05` | 30 ms intervals, 15 s supervision timeout |
| Restore | `04 01 30 01 40 01 04 00 DC 05` | 380 ms and 400 ms intervals, latency 4, 15 s supervision timeout |

The watch reports its current parameters in CONVOY kind 0x06 messages: MTU LE16 at bytes 1 to 2, sector data size LE32 at bytes 3 to 6, sector offset LE32 at bytes 7 to 10, and area number at byte 11 [DEC].

## MTU handling

The decompiled Java code contains no explicit MTU request call [DEC]. Any negotiation therefore happens in the platform stack [?]. The watch reports its MTU in two places [DEC]:

| Source | Location |
|---|---|
| Watch condition feature 0x28 | payload bytes 4 to 5, little-endian |
| CONVOY current parameter 2, kind 0x06 | message bytes 1 to 2, little-endian |

The multiple-packed tunnel mode requires an MTU of at least 185 bytes [DEC]. Community implementations request an MTU of 512 on F-B100W [HW: F-B100W]. The watch condition payload also carries battery level at byte 0, signed temperature at byte 1, flash status bits at byte 2, an ephemeris request flag at byte 3, log data status at byte 6, modified flags at byte 7, and lifelog status at byte 8 [DEC].

## Scan and advertising name rules

The client scans with hardware filters on seventeen service UUIDs [DEC]. The table lists the 8-digit prefixes on each base defined above:

| Base | Filter prefixes |
|---|---|
| SIG base `xxxxxxxx-0000-1000-8000-00805f9b34fb` | 00001800, 00001811, 00001802, 00001803, 00001804, 0000180a, 00001805, 0000180e, 0000fe59 |
| Casio base `xxxxxxxx-b012-49a8-b1f8-394fb2032b0f` | 26eb0000, 26eb0001, 26eb0002, 26eb0005, 26eb0007, 26eb000d, 26eb0018, 26eb001a |

On HarmonyOS devices the client scans without filters [DEC].

A scan result passes the name gate in two stages [DEC]:

1. The client strips null characters from the advertised name and compares it case-insensitively against `CASIO ` plus each entry of a configured model list.
2. The name must then resolve to a known model. The lookup strips the `CASIO ` prefix and tests model contain-names by case-sensitive substring match, the length of each enum entry’s first contain-name, longest first.

Community captures confirm the advertised name `CASIO F-B100W` on that model [HW: F-B100W]. The scan restarts on a timer: 2 s after the request, then every 30 s when background connection is enabled or every 10 s otherwise [DEC].
