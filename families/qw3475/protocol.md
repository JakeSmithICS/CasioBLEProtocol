# QW3475 family protocol map

## Scope

`QW3475Handler` handles 12 device entries at family index 22. [DEC]

The app enables All-Features access for every listed entry. [DEC]

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |
| `GBD_H1000` | `GBD-H1000` | 22 | 76 | [DEC] |
| `GSR_H1000` | `GSR-H1000` | 22 | 77 | [DEC] |
| `GBD_100` | `GBD-100` | 22 | 78 | [DEC] |
| `GBX_100` | `GBX-100` | 22 | 79 | [DEC] |
| `GBD_200` | `GBD-200` | 22 | 80 | [DEC] |
| `GBD_H2000` | `GBD-H2000` | 22 | 81 | [DEC] |
| `DW_H5600` | `DW-H5600` | 22 | 82 | [DEC] |
| `GM_H5600` | `GM-H5600` | 22 | 83 | [DEC] |
| `GPR_H1000` | `GPR-H1000` | 22 | 84 | [DEC] |
| `GBD_300` | `GBD-300` | 22 | 85 | [DEC] |
| `GBX_H5600` | `GBX-H5600` | 22 | 86 | [DEC] |
| `GDG_B100` | `GDG-B100` | 22 | 87 | [DEC] |

All twelve models tunnel every feature through the all-features characteristics and also use the multiple-packed variant [DEC].

The models split into two hardware generations. Seven models run the activity log receive flow for the QW3475 module generation with SOTB watchsoft. Five models (GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600) run the lifelog flow for the QW3515 module generation with STM watchsoft instead [DEC].

See the [CASIO WATCHES 4.7.0 sources](../../docs/sources.md#casio-watches-470) for model and handler references. The [shared transport reference](../../docs/core-transport.md) defines UUIDs and offsets.

## GATT services and characteristics

The app uses the Casio Watch Features service, UUID 26eb000d-b012-49a8-b1f8-394fb2032b0f. The table lists the endpoints used by the client and the endpoints listed in the GBD-200 HCI notes. A full GATT inventory of each model remains open. [?]

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |
| ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Request a feature | [DEC][HW: GBD-200] |
| ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Feature data | [DEC][HW: GBD-200] |
| MULTIPLE_ALL_REQ | 26eb002e-b012-49a8-b1f8-394fb2032b0f | GATT write without response | Packed feature request | [DEC] |
| MULTIPLE_ALL_FEAT | 26eb002f-b012-49a8-b1f8-394fb2032b0f | GATT write with response and notification | Packed feature data | [DEC] |
| DRSP | 26eb0023-b012-49a8-b1f8-394fb2032b0f | GATT write and notification | Bulk control | [DEC][HW: GBD-200] |
| CONVOY | 26eb0024-b012-49a8-b1f8-394fb2032b0f | GATT write and notification | Bulk data | [DEC][HW: GBD-200] |
| NOTIFICATION | 26eb0030-b012-49a8-b1f8-394fb2032b0f | GATT write without response on GBD-200 | Phone notifications | [DEC][HW: GBD-200] |

## Feature and opcode table

Entries below describe the reviewed handler, shared feature code and GBD-200 traffic. A model-specific mark covers the stated operation only.

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |
| `0x09` | CURRENT_TIME | W | See payload layouts | [DEC][HW: GBD-200] |
| `0x0A` | phone finder event | N | See payload layouts | [HW: GBD-200] |
| `0x10` | BLE_FEATURES | R | See payload layouts | [DEC][HW: GBD-200] |
| `0x11` | BLE_SETTINGS | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x13` | BASIC | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x15` | ALM slot 1 | R/W | See payload layouts | [DEC] |
| `0x16` | ALM slots 2 to 5 | R/W | See payload layouts | [DEC] |
| `0x1D` | DST_WATCH_STATE | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x1E` | DST_SETTING | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x1F` | CITY_NAME | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x20` | VERSION_INFO | R | See payload layouts | [DEC][HW: GBD-200] |
| `0x22` | APP_INFO | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x23` | WATCH_NAME | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x24` | LOCATION_AND_RADIO_INFORMATION | W | See payload layouts | [DEC][HW: GBD-200] |
| `0x25` | LEAP_SECOND_INFORMATION | W | See payload layouts | [DEC] |
| `0x26` | MODULE_ID | R | See payload layouts | [DEC][HW: GBD-200] |
| `0x28` | WATCH_COND | R/N | See payload layouts | [DEC][HW: GBD-200] |
| `0x2A` | PROGRAM_TMR | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x2E` | TIDE_DATA | R/W | See payload layouts | [DEC] |
| `0x2F` | SETTING_FOR_SENSOR | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x39` | CURRENT_TIME_MANAGER | R | See payload layouts | [DEC] |
| `0x3A` | CONNECTION_PARAMETER_MANAGER | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x3B` | ADVERTISE_PARAMETER_MANAGER | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x3D` | NOTIFICATION_MANAGER | R/N | App name. The GBD-200 capture also shows the value 01 during a resync | [DEC][HW: GBD-200] |
| `0x43` | TARGET_VALUE | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x44` | TIMER_NAME | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x45` | USER_PROFILE | R/W | See payload layouts | [DEC][HW: GBD-200] |
| `0x47` | SERVICE_DISCOVERY_MANAGER | N | See payload layouts | [DEC][HW: GBD-200] |
| `0x48` | session event | N | See payload layouts | [HW: GBD-200] |
| `0x4D` | REWRITE_STEP_COUNT_DATA | W | See payload layouts | [DEC] |
| `0x5A` | Operation log in the app. Event meaning open in capture | N | The GBD-200 notes show traffic for this ID without decoding the event | [DEC][HW: GBD-200][?] |

## Connect sequence

The handshake runs in two halves. The first half identifies the watch and reads the connection kind. The second half writes settings and the current time. The family handler overrides only the second half. The first half comes from the shared all-features base handler [DEC].

### First half, new connect

1. Enable notifications on the all-features characteristic, CCC write `01 00` [DEC].
2. Enable notifications on the multiple all-features characteristic [DEC].
3. Read WATCH_NAME `0x23` [DEC][HW: GBD-200].
4. Read BLE_FEATURES `0x10`. The connection kind is payload byte 7 [DEC][HW: GBD-200].
5. Kinds 0, 1, 9 and 10 continue. Any other kind on a new connect fails with a kind mismatch [DEC].
6. The SMP pairing flag is false for all twelve models, so the flow skips bond creation and writes APP_INFO directly [DEC]. Five models set a separate create-bond flag that acts in the connection client layer [DEC][?].
7. Write APP_INFO `0x22`, then dispatch to the second half by kind [DEC][HW: GBD-200].

### First half, reconnect

1. Enable both notification CCCs [DEC].
2. Read APP_INFO `0x22` and compare the stored identifier. A mismatch deletes the registration and aborts [DEC].
3. Read BLE_FEATURES `0x10` for the connection kind [DEC][HW: GBD-200].
4. Run the AirData watch-setting check, which decides whether settings must go back to the watch [DEC].
5. If a settings return is pending, read BLE_FEATURES again. Otherwise write WATCH_NAME `0x23` with the stored name [DEC].
6. Dispatch to the second half by kind [DEC].

### Second half, ordered steps

Kinds 0, 1, 5, 9 and 10 enter at step 1. Kind 128 enters at step 5. All other kinds enter at step 3 [DEC].

1. Read BLE_SETTINGS `0x11`, clear bits `0x04` and `0x08` of payload byte 4, write the buffer back [DEC].
2. Kinds 9 and 10 only: read ADVERTISE_PARAMETER_MANAGER `0x3B` and write it back, then read CONNECTION_PARAMETER_MANAGER `0x3A` and write it back [DEC].
3. Read MODULE_ID `0x26`. The payload is the module identifier as a hex string [DEC][HW: GBD-200].
4. Kinds 3 and 4 skip this step. All other kinds read WATCH_COND `0x28` and store the battery level [DEC].
5. Run the AirData update sequence: version reads, DST data check, firmware version checks [DEC]. The GBD-200 capture shows version information `0x20`, watch condition `0x28`, GPS position `0x24`, world city `0x1F`, sensor setting `0x2F` and user profile `0x45` transfers inside this phase [HW: GBD-200].
6. Kinds 13 and 14 read CURRENT_TIME_MANAGER `0x39` and run the always-connect time update. Other kinds write LEAP_SECOND_INFORMATION `0x25`, skipped on models without leap second support [DEC].
7. Read DST_WATCH_STATE `0x1D` through the multiple-packed reader and write the values back [DEC].
8. Write CURRENT_TIME `0x09`. Kinds 3 and 4 use a write that completes on a one-second timer without waiting for the watch response. Other kinds wait for the response [DEC].
9. If the AirData check flagged a settings return: write REWRITE_STEP_COUNT_DATA `0x4D`, then restore the tide data setting on GBX-100 [DEC].
10. Kinds 9, 10, 12 and 128 read WATCH_COND `0x28` once more. Kinds 3 and 4 disconnect after the time write [DEC].
11. The session ends when the watch sends SERVICE_DISCOVERY_MANAGER `0x47` with command byte `0x01` [DEC][HW: GBD-200].

The GBD-200 capture shows a different interleaving inside step 5 and step 7: the DST read and echo appear before the GPS and profile writes [HW: GBD-200]. The exact ordering inside the AirData sequence is not fully determined [?].

## Connection kinds

The kind byte sits at payload byte 7 of BLE_FEATURES `0x10` [DEC][HW: GBD-200]. The family handler and the shared base dispatch on it as follows [DEC]:

| Kind | Name | What this family does |
| --- | --- | --- |
| 0 | pairing | full second half from step 1 [DEC] |
| 1 | reconnect | full second half from step 1 [DEC] |
| 2 | find me | finish immediately with a find-me success, no settings written [DEC] |
| 3 | automatic time | skip watch condition read, write time without waiting, disconnect [DEC] |
| 4 | get time | same as kind 3 [DEC] |
| 5 | return setting | full second half plus step count and tide data return [DEC] |
| 6 | stopwatch reconnect | shared stopwatch task, not the family second half [DEC] |
| 7 | location indicator | shared location indicator task [DEC] |
| 8 | mission log | shared mission log task [DEC] |
| 9 | pairing, not part-time | second half plus advertise and connection parameter writes [DEC] |
| 10 | reconnect, not part-time | same as kind 9 [DEC] |
| 11 | find me, not part-time | shared find-me task [DEC] |
| 12 | get time, not part-time | second half from step 3, final watch condition read [DEC] |
| 13 | auto connect, releasing sleep | current time manager update instead of leap second write [DEC] |
| 14 | auto connect, link loss | same as kind 13 [DEC] |
| 17 | fish log | shared fish log task [DEC] |
| 128 | reconnect after BLE update | second half enters at the AirData step [DEC] |

Kinds 6, 7, 8, 11 and 17 route to shared base tasks rather than the family second half [DEC]. No hardware capture confirms which of these kinds the twelve models emit [?].

## Capability matrix

### Client flags

Values come from `CasioLibUtil.DeviceType` in app version 4.7.0. They describe app branches. [DEC]

| Client predicate | App result by model | Evidence |
| --- | --- | --- |
| `isUseAllFeatures` | Enabled | [DEC] |
| `isUseMultiple` | Enabled | [DEC] |
| `isPartTimeLink` | Enabled | [DEC] |
| `isPartTimeLinkAndAlwaysConnect` | Enabled | [DEC] |
| `getTimeAdjustmentCount` | 4 | [DEC] |
| `isEnableAlmSetting` | Enabled | [DEC] |
| `isUseOver2AlmSetting` | Enabled | [DEC] |
| `isEnableTmrSetting` | Disabled | [DEC] |
| `isEnableProgramTmrSetting` | Enabled | [DEC] |
| `isEnableExerciseSetting` | Disabled | [DEC] |
| `isEnableNotificationManager` | Enabled | [DEC] |
| `isEnableReminderSetting` | Disabled | [DEC] |
| `isUseReadAndWriteCityName` | Enabled | [DEC] |
| `isUseWT5City` | Disabled | [DEC] |
| `isUseDstWatchStateAutoDstRep` | Disabled | [DEC] |
| `isUseCEPData` | Enabled for `GBD-H1000`. Disabled for the other entries | [DEC] |
| `isStartQW3475LogReceiveOnConnected` | Disabled for `GBD-H2000`, `DW-H5600`, `GM-H5600`, `GPR-H1000`, `GBX-H5600`. Enabled for the other entries | [DEC] |
| `isStartQW3515LogReceiveOnConnected` | Enabled for `GBD-H2000`, `DW-H5600`, `GM-H5600`, `GPR-H1000`, `GBX-H5600`. Disabled for the other entries | [DEC] |
| `isSmpPairing` | Disabled | [DEC] |
| `isNeedCreateBond` | Enabled for `GBD-H2000`, `DW-H5600`, `GM-H5600`, `GPR-H1000`, `GBX-H5600`. Disabled for the other entries | [DEC] |

Flags evaluated from the decompiled device type definitions for family index 22 [DEC]. Every flag below was evaluated per model. Mixed rows list the models explicitly.

### Enabled on all twelve models

| Capability | Flag meaning |
|---|---|
| Alarm setting, five alarms over two feature IDs | alarm read and write [DEC] |
| Program timer and timer names | interval timer on `0x2A` and `0x44` [DEC][HW: GBD-200] |
| Run mode face, custom alert, run measurement | features `0x3E`, `0x3F`, `0x40` [DEC] |
| Notification method and notification manager | features `0x42`, `0x3D`, with language and text size [DEC] |
| Target value and user profile | features `0x43`, `0x45` [DEC][HW: GBD-200] |
| City name read and write | feature `0x1F` [DEC][HW: GBD-200] |
| Sensor setting read and write | feature `0x2F` [DEC][HW: GBD-200] |
| Location and radio information | feature `0x24` [DEC][HW: GBD-200] |
| Basic setting read and write on update | feature `0x13` [DEC][HW: GBD-200] |
| Part-time link with always-connect behaviour | connection model [DEC] |
| Multiple-packed all-features mode | transport [DEC] |
| All-features tunnelling | transport [DEC] |
| Read connection interval from the watch | BLE_SETTINGS handling [DEC] |
| Specific BLE setting value modification | BLE_SETTINGS handling [DEC] |
| AirData all-file transfer | update sequence [DEC] |
| SOTB watchsoft | firmware channel [DEC] |
| Four time adjustments per day | auto time sync schedule [DEC] |
| City list history of six entries | world time [DEC] |

### Disabled on all twelve models

| Capability | Consequence |
|---|---|
| Simple timer setting `0x18` | no countdown timer feature [DEC] |
| Stopwatch target time | no target time feature [DEC] |
| Exercise setting `0x2D` | no exercise profile feature [DEC] |
| Reminder setting | no reminder feature [DEC] |
| Mode customise, all three variants | no mode customise features [DEC] |
| BT custom display | no custom display feature [DEC] |
| Five-city and two-city world time variants | single world city model [DEC] |
| City name three-letter code | full city names only [DEC] |
| High accuracy location | standard location data [DEC] |
| Schedule timer server | no schedule timer feature [DEC] |
| High performance mode, short connection interval | default connection parameters [DEC] |
| SMP pairing | no SMP bond at connect [DEC] |
| Serial number read | no serial request [DEC] |
| Legacy default auto-reconnect time | current schedule rules [DEC] |
| Watchsoft update channel flag | SOTB and STM channels apply instead [DEC] |
| HT DST watch state pairing | standard DST state handling [DEC] |
| Extend connecting server | no extended connect mode [DEC] |

### Mixed flags within the family

| Flag | Models with the flag set |
|---|---|
| Tide data `0x2E` | GBX-100 only [DEC] |
| Heart rate monitor `0x41` | GBD-H1000, GSR-H1000 [DEC] |
| Marking navi point `0x46` | GBD-H1000, GSR-H1000, GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Leap second `0x25` | all except GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100 [DEC] |
| Map data | GBD-H1000, GSR-H1000, GBD-H2000, GPR-H1000 [DEC] |
| Sony firm file | GBD-H1000, GSR-H1000, GBD-H2000, GPR-H1000 [DEC] |
| Casio firm file | GBD-H1000, GSR-H1000 [DEC] |
| BLE firmware AirData, Dialog folder `14531-03-3475` | GBD-H1000, GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100 [DEC] |
| Nordic BLE firmware AirData | GSR-H1000, GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Swim firm AirData, vendor bosch | GBD-H2000, GPR-H1000 [DEC] |
| STM watchsoft | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Create bond at connect | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Pairing instead of link loss alert | GBD-H1000, GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100 [DEC] |
| Primary battery | GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100 [DEC] |
| Battery level M1 = 6 | GBD-H1000, GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100 [DEC] |
| Battery level M1 = 4 | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Battery level M1 = 255 | GSR-H1000 [DEC] |
| Check battery before update | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Check watchsoft not erased before update | GSR-H1000 only [DEC] |
| Update BLE firmware before watchsoft | all except GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Pending notification during lifelog | GBD-H2000, GPR-H1000 [DEC] |
| Clear current watch notification list | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |
| Nothing to rewrite on update ROM | GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600 [DEC] |

### AirData server identifiers

| Model | Watchsoft model number | Map model number | GPS LSI name |
|---|---|---|---|
| GBD-H1000 | 3475 or 3475A [DEC] | 3475 [DEC] | 5603f [DEC] |
| GSR-H1000 | 3491 or 3491A [DEC] | 3491 [DEC] | 5603f [DEC] |
| GBD-100 | 3481 or 3481A [DEC] | none [DEC] | none [DEC] |
| GBX-100 | 3482 or 3482A [DEC] | none [DEC] | none [DEC] |
| GBD-200 | 3506 [DEC] | none [DEC] | none [DEC] |
| GBD-H2000 | 3515 [DEC] | 3515 [DEC] | 5610f [DEC] |
| DW-H5600 | 3516 [DEC] | none [DEC] | none [DEC] |
| GM-H5600 | 3516 [DEC] | none [DEC] | none [DEC] |
| GPR-H1000 | 3554 [DEC] | 3554 [DEC] | 5610f [DEC] |
| GBD-300 | 3568 [DEC] | none [DEC] | none [DEC] |
| GBX-H5600 | 3586 [DEC] | none [DEC] | none [DEC] |
| GDG-B100 | 3587 [DEC] | none [DEC] | none [DEC] |

The DST and city data model number is 5501 for all twelve models [DEC]. The BLE firmware folder is `14531-03-3475` with file identity `03` [DEC]. The generic watchsoft model number lookup returns no value for every family 22 model, so the SOTB table above is the operative one [DEC].

## Payload layouts

Feature message layout tables give payload offsets, which exclude the feature opcode. The message byte is the payload offset plus one. Bulk payload tables count from the first payload byte, since bulk data carries no opcode. Multi-byte integers are little-endian unless a table says otherwise.

### CURRENT_TIME `0x09` write payload

Ten payload bytes follow the opcode [DEC][HW: GBD-200]:

| Payload byte | Size | Meaning |
| --- | --- | --- |
| 0 to 1 | 2 | year, little-endian |
| 2 | 1 | month, 1 to 12 |
| 3 | 1 | day of month |
| 4 | 1 | hour |
| 5 | 1 | minute |
| 6 | 1 | second |
| 7 | 1 | day of week, Monday 1 to Sunday 7 [DEC]. The GBD-200 capture reads Sunday 0 to Saturday 6 [HW: GBD-200][?] |
| 8 | 1 | fractional second, milliseconds times 256 divided by 1000 |
| 9 | 1 | reason, 1 = manual sync [DEC][HW: GBD-200] |

### APP_INFO `0x22`

Eleven payload bytes: a ten-byte persistent random identifier at payload bytes 0 to 9, plus an OS byte `0x02` for Android at payload byte 10 [DEC][HW: GBD-200]. The watch stores whatever was last written and returns it on every read [HW: GBD-200]. The read path compares the identifier and the OS byte against the stored values [DEC].

### BLE_FEATURES `0x10` read payload

Payload byte 7 carries the connection kind [DEC][HW: GBD-200]. Bytes 0 to 6 are opaque in the decompiled code [DEC]. The F-B100W implementation decodes six preceding bytes as a MAC address [HW: F-B100W]. The same interpretation on GBD-200 remains open. [?]

### WATCH_COND `0x28` read payload

| Payload byte | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | battery level, unsigned raw scale [DEC] |
| 1 | 1 | temperature, signed [DEC] |
| 2 | 1 | flash status bits, one bit per sector, set means not erased [DEC] |
| 3 | 1 | ephemeris data request, value 1 asks for data [DEC] |
| 6 | 1 | transfer ready flag in bulk recovery, value `0x01` means ready [HW: GBD-200] |

The battery raw scale to percent mapping is not recovered [?].

### BLE_SETTINGS `0x11`

The family reads the buffer, modifies it, and writes it back [DEC]. For all twelve models the modification clears bits `0x04` and `0x08` of payload byte 4 and leaves the rest unchanged [DEC]. Known offsets from the decompiled constants:

| Payload byte | Meaning |
| --- | --- |
| 5 to 6 | connection interval, little-endian, units of 1.25 ms [DEC] |
| 7 to 8 | peripheral latency [DEC] |
| 11 | auto-reconnect hour, bit 7 set means disabled [DEC] |
| 12 | auto-reconnect minute [DEC] |
| 13 | connecting period [DEC] |

The time adjustment count is four per day for all twelve models [DEC].

### CONNECTION_PARAMETER_MANAGER `0x3A`

Layout verified on GBD-200 [HW: GBD-200]:

| Payload byte | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | sub-command |
| 1 to 2 | 2 | minimum interval, little-endian, units of 1.25 ms |
| 3 to 4 | 2 | maximum interval, little-endian, units of 1.25 ms |
| 5 to 6 | 2 | latency, little-endian |
| 7 to 8 | 2 | supervision timeout, little-endian, units of 10 ms |

Watch defaults are 308 to 320 (385 to 400 ms), latency 4, timeout 600 (6 s) [HW: GBD-200]. The pairing capture shows the phone writing the same block with the timeout raised to 15 s [HW: GBD-200].

### ALM `0x15` and `0x16`

Five alarms of four bytes each [DEC]. The over-two-alarm flag is set for all twelve models, so slot 1 travels on `0x15` and slots 2 to 5 on `0x16` [DEC].

| Byte within one alarm | Meaning |
| --- | --- |
| 0 | condition flags, `0x40` = alarm on, `0x20` = one-time [DEC] |
| 1 | reserved [DEC][?] |
| 2 | hour [DEC] |
| 3 | minute [DEC] |

### PROGRAM_TMR `0x2A` and TIMER_NAME `0x44`

One interval timer with five named steps and an auto-repeat count [HW: GBD-200]. The config packet on `0x2A` is 17 bytes: opcode, auto-repeat count binary 1 to 20, then five triplets of seconds BCD, minutes BCD, reserved byte [HW: GBD-200]. Seconds come before minutes. A skipped step encodes as duration zero [HW: GBD-200]. Each name packet on `0x44` is 20 bytes: opcode, slot number 1 to 5, then an 18-byte zero-padded ASCII field [HW: GBD-200]. Read-back packets can arrive prefixed with `FF 81` [HW: GBD-200].

### TARGET_VALUE `0x43`

The GBD-200 notes show a 15-byte message including opcode 0x43. The table uses payload offsets. [HW: GBD-200]

| Payload byte | Size | Meaning |
| --- | --- | --- |
| 0 to 1 | 2 | daily step goal, little-endian. The notes identify the goal in subtype 0x34 |
| 3 to 4 | 2 | daily kcal goal, little-endian, phone to watch only |
| 5 to 6 | 2 | monthly distance goal, little-endian, units of 100 m |
| 8 to 9 | 2 | monthly time goal, little-endian, minutes |
| 10 to 11 | 2 | daily distance goal, little-endian, units of 5 m |

The exchange runs twice with subtypes `0x40` and `0x34` [HW: GBD-200].

### TIDE_DATA `0x2E`

GBX-100 only, the single model with the tide flag set [DEC]. Writes go out as a unit byte plus 16 bytes, unit 0 then unit 1 [DEC]. No hardware capture was reviewed [?].

### LEAP_SECOND_INFORMATION `0x25`

Written during the second half on models with leap second support: current leap second, next leap second, and the next update year, month and day [DEC]. GBD-100, GBX-100, GBD-200, GBD-300 and GDG-B100 skip this write [DEC].

### REWRITE_STEP_COUNT_DATA `0x4D`

Written when a settings return is pending and the model flag allows it. The payload derives from the day shift between watch time and phone time [DEC]. GBD-H1000, GBD-100, GBX-100, GBD-200, GBD-300 and GDG-B100 carry the flag. The other six models do not [DEC].

## Bulk transfers

Bulk data moves over two characteristics: DRSP `26eb0023` for control and CONVOY `26eb0024` for payload [DEC][HW: GBD-200].

### DRSP command format

| Format | Bytes | Use |
| --- | --- | --- |
| Short | `cmd, category` | ready-to-transfer start [DEC][HW: GBD-200] |
| Length | `cmd, category, length LE24` | simple data request [DEC][HW: GBD-200] |
| Address and length | `cmd, category, address LE32, length LE32` | addressed block request [DEC][HW: GBD-200] |
| Sector | `cmd, category, sector, length LE32` | lifelog sector request [DEC] |

Command bytes used by this family: `0x00` start transaction, `0x03` abort, `0x04` end transaction or ACK, `0x06` restart sector after a CRC mismatch, `0x07` sector end confirmation, `0x08` restart sector request [DEC][HW: GBD-200].

### CONVOY block encoding

Payload arrives in blocks of 256 or 512 bytes plus two CRC bytes, low byte then high byte [DEC]. The CRC-16 runs over the encoded block bytes through a native library, so the polynomial is not visible in the decompiled artifacts [DEC][?]. After the CRC check passes, every payload byte is XORed with `0xFF` to decode [DEC][HW: GBD-200]. Two consecutive CRC mismatches abort the transfer. The first mismatch triggers a sector restart or an abort depending on the mode [DEC].

CONVOY control packets carry a kind byte at offset 0: `0x00` start state, `0x01` air data information, `0x02` current parameter, `0x03` fail reason, `0x04` connection parameter, `0x05` air data, `0x06` current parameter 2, `0x07` log status manager [DEC]. Start state reasons: 1 low battery, 2 low temperature, 3 flash not erased, 4 busy, 7 in preparation [DEC].

### Activity and GPS log receive flow

Seven models start this flow on connect. The other five use the QW3515 module lifelog flow instead [DEC]. The flow reads a group header, then per-log headers, then data blocks [DEC]:

| Step | DRSP category | Address | Size |
| --- | --- | --- | --- |
| Act log group header | `0x1D` | `0x46A000` | 256 bytes [DEC][HW: GBD-200] |
| Act log header, per log index i | `0x1E` | `0x46A100 + i * 256` | 256 bytes [DEC][HW: GBD-200] |
| Act log data blocks | `0x1F` | from header | 4096-byte blocks, 512-byte CONVOY blocks [DEC] |
| Act lap data blocks | `0x20` | from header | 4096-byte blocks, 512-byte CONVOY blocks [DEC] |
| GPS log header | `0x21` | `0x2000 + i * 512` | 512 bytes [DEC] |
| GPS log data blocks | `0x10` | from header | 4096-byte blocks, 512-byte CONVOY blocks [DEC] |

The app reads two inverted bitmasks for 100 log slots. Byte `i/8` bit `i%8` clear means log i exists, and byte `i/8 + 13` bit `i%8` clear means log i was already transferred [DEC]. The GBD-200 capture confirms the 13-byte inverted slot bitmask at payload bytes 5 to 17 and a 104-slot ring buffer [HW: GBD-200].

The per-log header layout from the decompiled parser, offsets count from the first header byte [DEC]:

| Byte | Size | Meaning |
| --- | --- | --- |
| 0 | 1 | flags, bit `0x02` clear means GPS data present |
| 132 to 135 | 4 | total log data size, little-endian |
| 140 to 143 | 4 | total lap data size, little-endian |
| 149 to 150 | 2 | start year, little-endian |
| 151 to 155 | 5 | start month, day, hour, minute, second |
| 163 to 166 | 4 | first log data address, little-endian |
| 167 to 170 | 4 | first lap data address, little-endian |

Each 4096-byte data block carries an enabled-data length and a next-block address [DEC]. In act mode the length sits at bytes 1 to 2 and the next address at bytes 6 to 9, with payload from byte 16. In GPS mode the length sits at bytes 0 to 1 and the next address at bytes 5 to 8 [DEC]. A next address of all `0xFF` bytes ends the chain [DEC].

Before data blocks, a ready sequence runs on category `0x1C` for act data and `0x0E` for GPS data: DRSP start, CONVOY start state, then a connection parameter negotiation that can raise the supervision timeout to 15 s for the transfer [DEC][HW: GBD-200].

### Steps record, category `0x11`

Verified on GBD-200 [HW: GBD-200]. The phone writes `00 11 00 00 00` to DRSP, the watch answers with the total length, then CONVOY blocks arrive XOR-encoded. The phone finishes with `04 11 00 00 00` [HW: GBD-200]. Decoded layout, offsets count from the first payload byte:

| Byte | Size | Meaning |
| --- | --- | --- |
| 0 to 1 | 2 | payload length, little-endian |
| 2 | 1 | year minus 2000 |
| 3 to 6 | 4 | month, day, hour, minute |
| 7 to 10 | 4 | steps, little-endian, `0xFFFFFFFE` means no data |
| 11 to 12 | 2 | calories, little-endian, `0xFFFE` means no data |
| 13 to 14 | 2 | birth year, little-endian |
| 15 to 16 | 2 | birth month, birth day |
| 17 | 1 | `0x00`, then hourly history blocks follow |
| 18 onward | variable | blocks of type byte, length little-endian, then little-endian counts, type `0x04` steps, `0x05` calories |

### Sport session transfer

Verified on GBD-200 [HW: GBD-200]. The phone starts with DRSP category `0x1C`, pings CONVOY with `00 00 00`, and receives `00 00 04` when ready or `00 01 04` when busy [HW: GBD-200]. A capability query and set follow, moving the link to 30 ms intervals with latency 0 and a 15 s timeout for the transfer [HW: GBD-200]. The session list arrives on category `0x1D` at address `0x46A000`, per-session summaries on `0x1E`, and per-lap meta blocks on `0x20` [HW: GBD-200]. CONVOY data packets keep byte 0 as the type and XOR bytes 1 onward with `0xFF`. The payload starts after a three-byte header [HW: GBD-200]. The close uses cancel `0x03`, not ACK [HW: GBD-200].

The session summary layout from the GBD-200 capture, offsets count from the first payload byte [HW: GBD-200]:

| Offset | Size | Meaning |
| --- | --- | --- |
| +126 | 2 | record stride, little-endian, value 7 |
| +130 | 4 | total track bytes, little-endian |
| +134 | 2 | record count, little-endian |
| +142 | 1 | segment count |
| +147 | 7 | start time, BCD year low, year high, month, day, hour, minute, second |
| +154 | 7 | end time, same format |
| +162 | 2 | track block address, little-endian |
| +166 | 2 | meta block address, little-endian |
| +169 | 4 | distance km, float32 little-endian |
| +174 | 2 | duration minutes, seconds |
| +178 | 2 | kcal |
| +182 | 1 | cadence |

Each lap record in the meta block is 19 bytes: distance float32 at 0 to 3, elapsed minutes and seconds at 5 to 6, lap duration at 8 to 9, average pace at 10 to 11, calories at 12, cadence at 16, end marker at 18 [HW: GBD-200].

## Bond behaviour

The SMP pairing flag is false for all twelve models, so the connect flow skips bond creation and writes APP_INFO directly [DEC]. Five models (GBD-H2000, DW-H5600, GM-H5600, GPR-H1000, GBX-H5600) set a separate create-bond flag that acts in the connection client layer [DEC][?]. Six models (GBD-H1000, GBD-100, GBX-100, GBD-200, GBD-300, GDG-B100) set the pairing-instead-of-link-loss-alert flag [DEC].

## Differences between models

The family splits into two generations. GBD-H2000, DW-H5600, GM-H5600, GPR-H1000 and GBX-H5600 run the QW3515 module lifelog path with STM watchsoft, create bonds at connect, and skip the activity log receive flow [DEC]. The other seven models run the activity log receive flow with SOTB watchsoft [DEC].

The mixed-flags table in the capability matrix lists every capability flag that differs between models, and the AirData server identifiers table lists the per-model update-server values.

## Verification status

### Evidence scope

Hardware evidence covers the GBD-200 and the operations described in the [community hardware evidence](../../docs/sources.md#hardware-evidence). Other models in this report still need direct captures. [?]

See the [contribution guide](../../CONTRIBUTING.md) for capture requirements.

### Quirks and open questions

- APP_INFO is written once at pairing and only read afterwards. A GBD-200 capture shows that rewriting it with a foreign token stops the watch sending `0x48` session events [HW: GBD-200].
- The GBD-200 notes record `0x3D 01` about three seconds after `0x47 01` and again on main-menu entry. The latter event resets the observed transfer state. The phone recovers by toggling the DRSP and CONVOY CCCs and running a steps fetch warm-up [HW: GBD-200].
- The decompiled write path uses Monday 1 to Sunday 7. The GBD-200 capture notes report Sunday 0 to Saturday 6. Treat the GBD-200 interpretation as model-specific. [DEC][HW: GBD-200][?]
- The reviewed Java path delegates its checksum to a native library. The checksum parameters remain open here. [DEC][?]
- The battery raw scale to percent mapping is unknown. Only the raw byte is read [DEC][?].
- The app disables the automatic DST replacement predicate across the family and enables the CEP data predicate on GBD-H1000. The separate connect-time CEP write predicate includes GBD-H1000 and GSR-H1000. See the client flags and the source methods. [DEC]
- The exact interleaving of DST reads inside the AirData sequence differs between the decompiled flow and the GBD-200 capture [DEC][HW: GBD-200][?].
- Which connection kinds each of the twelve models emits in practice is not captured [?].
- Feature `0x48` is named location service for run mode in the decompiled constants but carries session events in the GBD-200 capture [DEC][HW: GBD-200][?].
- Feature `0x5A` appears in a 2026 capture with unknown meaning. The decompiled constants name `0x5A` as operation log [HW: GBD-200][DEC][?].
- The GBX-100 tide data layout has no hardware capture [DEC][?].
