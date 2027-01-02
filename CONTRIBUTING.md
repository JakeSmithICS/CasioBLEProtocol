# Contribute a protocol finding

Use the [family report template](docs/template.md) and the [evidence marks](docs/sources.md) when you edit a report. Name the watch model, source and operation. Keep changes to app behaviour separate from changes backed by hardware.

## Capture a watch session

1. Enable Bluetooth HCI snoop logging on the Android phone used for the test.
2. Connect your watch in the Casio app. Record the operation you want to check, such as an alarm read or step sync.
3. Turn off snoop logging and export the capture from the phone.
4. Record the model, firmware version, Android app version and operation.
5. Remove personal data and identifiers from the capture before sharing it.

Submit the relevant frames and notes in an issue or pull request. For a payload correction, identify the characteristic, direction and frame, then state whether the offset includes the opcode.

Run the report check before submitting changes.

    python3 tools/check_reports.py
