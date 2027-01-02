# How to contribute

The protocol maps are derived from decompiled Casio software artifacts. Most families have no hardware capture behind them yet, so the maps describe what the software does, not yet what every watch does. Hardware captures are the contribution this project needs most.

## Hardware captures

A capture verifies a family map against a real watch. It confirms the payload layouts, the connection kinds the model emits, and the bulk transfer behaviour.

To make one:

1. Enable Bluetooth HCI snoop logging in the developer options on your Android phone.
2. Connect the watch with the Casio software and let it sync. Do a few actions while it connects: set the time, read the alarms, run a step sync.
3. Turn off the snoop log and pull the btsnoop_hci.log file from the phone.
4. Note the watch model, the watch software version, and what you did during the capture.

Submit the capture as an issue or a pull request with those notes. Redact anything personal before posting. Large captures can be attached as a zip file.

## Other contributions

- Corrections to payload layouts, with the capture or artifact line that shows the correct bytes.
- Missing models or contain-names, with the advertised BLE name of the watch.
- Hardware verification results for a family, recorded against the [?] items in its Verification status section.

Every claim in the maps carries a verification mark: [HW] verified on real hardware, [DEC] from decompiled Casio software artifacts, [?] inferred or unverified. A capture lets a [?] item become [HW].
