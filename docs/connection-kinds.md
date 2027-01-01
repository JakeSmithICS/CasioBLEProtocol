# Connection kinds

This document covers the connection-kind byte in the BLE features value and the session shape each kind triggers in the decompiled connection handlers. Verification marks: [DEC] from decompiled Casio software artifacts, [HW] from community hardware captures, [?] inferred or unverified.

## The kind byte

Every session reads the BLE features feature (class 0x10) early and takes the connection kind from byte index 7 of its payload [DEC]. That is message byte 8 when the tunnel class byte is included [DEC]. The client reads the byte as unsigned. A payload shorter than 8 bytes reports kind 0 [DEC]. The kind byte selects the whole session shape, and community captures on F-B100W confirm the read happens on every connection [HW].

## Kind values

The decompiled constants define the following kinds [DEC]:

| Kind | Name | Meaning |
|---|---|---|
| 0 | Pairing | First connect after pairing |
| 1 | Reconnect | Phone-initiated reconnect |
| 2 | Find me | Watch button on part-time link models |
| 3 | Auto time | Scheduled time adjustment, four times per day |
| 4 | Get time | User-requested time check |
| 5 | Return setting | Watch asks for settings to be returned |
| 6 | STW reconnect | Stopwatch session handover |
| 7 | Location indicator | Watch requests a location indicator update |
| 8 | Mission log | Mission log transfer |
| 9 | Pairing, not part-time | Pairing on always-connect models |
| 10 | Reconnect, not part-time | Reconnect on always-connect models |
| 11 | Find me, not part-time | Find me on always-connect models |
| 12 | Get time, not part-time | Time check on always-connect models |
| 13 | Auto connect, releasing sleep | Always-connect model wakes from sleep |
| 14 | Auto connect, link loss | Always-connect model recovers from link loss |
| 17 | Fish log reconnect | Fish log transfer |
| 128 | Reconnect after BLE update | Connect after a BLE firmware update |
| -2 | Location point | Internal mark set by a location indicator command |
| -3 | Auto time, not part-time | Internal mark set when a session ends after a time write |

Kinds -2 and -3 are written by the client itself, not read from the watch [DEC]. The scheduled auto time adjustment runs four times per day from a configurable base time, default 00:30, which gives 00:30, 06:30, 12:30, and 18:30 [DEC]. Community captures on F-B100W confirm the default schedule [HW].

## New connect gating

A phone-initiated connect accepts only kinds 0, 1, 9, and 10. Any other kind aborts the session with a kind-mismatch failure [DEC]. The decompiled sequence is:

1. Enable ALL_FEAT notifications through the CCC descriptor.
2. Read the watch name (class 0x23).
3. Read BLE features (class 0x10) and take the kind byte.
4. Check the multi-connection restriction described below.
5. On SMP-pairing models, start bonding when the watch is not bonded. Then write client information (class 0x22): a 10-byte persistent random client identifier plus an OS byte, where 2 means Android.
6. Store the watch name and enter the kind dispatch.

## Reconnect flow

A watch-initiated reconnect runs a longer preamble before the dispatch [DEC]:

1. Enable ALL_FEAT notifications through the CCC descriptor.
2. Read client information (class 0x22). A mismatch with the stored identifier deletes the stored watch data and aborts with a client-information mismatch.
3. Read BLE features (class 0x10) and take the kind byte.
4. Check the multi-connection restriction.
5. For kind 5 only, run the settings-return sequence when its stored write-limit timestamp allows it. The sequence writes DST watch state (class 0x1D), DST setting (class 0x1E), city name (class 0x1F), and location and radio information (class 0x24) back to the watch, then re-reads BLE features.
6. For kind 128, enter the dispatch directly. For all other kinds, write the stored watch name back (class 0x23) first.

## Kind dispatch

The shared dispatch in the decompiled handlers maps each kind to a session task and a first operation [DEC]:

| Kind | Session task | First operation |
|---|---|---|
| 0, 1, 5, 9, 10 | Full configuration | Read setting for BLE (class 0x11) |
| 2 | Find me | None. The session finishes at once with a find-me success result |
| 3, 4, 12, 13, 14 | Connect task, settings read skipped | Post-settings entry point of the connect task |
| 6 | STW session | Read STW connection parameter (class 0x2B) |
| 7 | Location indicator session | Read location indicator (class 0x35) |
| 8 | Mission log session | Read setting for BLE (class 0x11) |
| 11 | Find me, not part-time | Wait for the alert exchange to complete |
| 17 | Fish log session | Fish log bulk transfer, DRSP category 0x25 |
| 128 | Connect task | Write update data for the kind |

Individual families add their own branches on top of this dispatch, so the family documents carry the exact sequences [DEC].

## Session shapes by kind

### Kinds 0, 1, 9, 10: full configuration

These kinds run the complete configuration session. The family 32 handler shows the shape [DEC]:

1. Read setting for BLE (class 0x11), modify the alert and reconnect fields, write it back.
2. Read module ID (class 0x26) and watch condition (class 0x28).
3. Run the update-data check for the kind and transfer any pending data.
4. Read DST watch state (class 0x1D), write it back, read DST setting (class 0x1E) twice, write both back.
5. Run the exercise bulk transfer on DRSP category 0x11 for kinds 0, 1, 3, and 4.
6. Write the current time.
7. Finish. Kinds 3 and 4 disconnect at once with a success-and-disconnect result. Other kinds wait about 1 s first.

### Kinds 2 and 11: find me

Kind 2 ends the configuration session immediately with a find-me success result [DEC]. The phone-side alert runs outside the configuration flow [DEC]. Community captures on F-B100W show the request arrive as a tunnel notification for class 0x0A carrying alert level 0x02 (high) [HW]. Kind 11 waits for the alert exchange to complete and then finishes [DEC].

### Kinds 3 and 4: time session

These kinds skip the settings read and enter the connect task at its post-settings entry point [DEC]. In the family 32 handler the time write uses no-response mode for kinds 3 and 4, and the session ends with success-and-disconnect instead of the usual 1 s wait [DEC]. Kind 3 also records an auto-connect history entry with the adjustment time [DEC]. On always-connect families, kinds 13 and 14 write the time through the current time manager feature (class 0x39) instead [DEC]. Community captures on F-B100W show the watch disconnecting itself about 7 s after the time write, and hanging up after roughly 6 to 20 s when no time arrives [HW].

### Kind 5: return setting

Kind 5 triggers the settings-return sequence in the reconnect preamble, then runs the full configuration session [DEC]. The sequence is gated by a stored write-limit timestamp, so it does not run on every reconnect [DEC].

### Kind 6: STW session

The session reads the STW connection parameter (class 0x2B), writes the modified value back, reads STW control (class 0x2C), and finishes [DEC].

### Kind 7: location indicator

The session reads the location indicator (class 0x35) and keeps a location command listener registered until the exchange completes [DEC]. A location indicator command with value 0 re-marks the session kind as location point (-2) [DEC].

### Kind 8: mission log

The session reads setting for BLE (class 0x11) and then enters the mission-log variant of the connect task [DEC]. The base dispatch falls back to the normal connect task when a family does not override it [DEC].

### Kind 17: fish log

The session runs the fish log bulk transfer on DRSP category 0x25 and finishes when the transfer completes [DEC].

### Kind 128: reconnect after BLE update

Kind 128 skips the watch-name write in the reconnect preamble and starts the update-data write as its first operation [DEC]. It counts as a manual connection for update eligibility, together with kinds 0, 1, 5, 9, and 10 [DEC].

## Multi-connection restriction

When the restriction setting is enabled, the client gates new connects against watches that are already connected [DEC]:

| Situation | Result |
|---|---|
| Restriction disabled | Continue |
| Watch not paired and any watch connected | Fail |
| Always-connect model, not the top connected device, kind 11 | Fail |
| Always-connect model, not the top connected device, other kinds | Time-adjust only |
| Part-time model, another part-time model connected | Fail |
| Part-time model, kind 2, 3, or 4, no part-time model connected | Continue |
| Part-time model, an always-connect model connected, other kinds | Fail |

A time-adjust-only result sets a flag that makes the session disconnect right after the current-time write, and the family handler then re-marks the kind as -3 [DEC]. A failed check aborts the session with a kind-mismatch failure [DEC].
