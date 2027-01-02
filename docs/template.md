# Family report template

Use the heading order below for each file named protocol.md. Keep the headings when the app build has no family-specific evidence. State the gap under the heading and mark it [?].

| Section | Include |
| --- | --- |
| Scope | App version, handler and transport. Copy model enum, name match, family index and factory case from the verified index. |
| GATT services and characteristics | Service and characteristic UUIDs used by the client. Mark separately which ones the watch exposes. |
| Feature and opcode table | Feature ID, name, operation, notes and evidence. State the channel if an ID has multiple uses. |
| Connect sequence | New connection and reconnection. State which steps depend on the model or connection kind. |
| Connection kinds | Values the client reads or dispatches. List emitted values separately when a capture shows them. |
| Capability matrix | Exact predicate names and model values. Distinguish an app setting from a feature a watch exposes. |
| Payload layouts | Offset base, field size, encoding, direction and source. Declare packet size with or without its opcode. |
| Bulk transfers | Channel, category, direction and observed boundaries. Give a model for each captured format. |
| Bond behaviour | The Android pairing path and any separately observed watch behaviour. |
| Differences between models | Differences that change the reported behaviour. |
| Verification status | Source references, hardware coverage and the remaining questions. |

Use R for feature reads, W for writes, N for notifications and I for indications. A tunnel read may use a GATT write and a notification. Spell out the GATT operations in the GATT section.

Use payload offsets only when the layout excludes the opcode. Use message indexes for complete tunnel frames and record offsets for bulk data. State the units and byte order where the source establishes them. Use [DEC], [HW: model] and [?] as defined in [Sources](sources.md).

Copy this skeleton. Replace the handler name without its Handler suffix. Use the device enum name for an entry with no handler.

~~~markdown
# <Name> family protocol map

## Scope

| Device enum | Name match | Family index | Factory case | Evidence |
| --- | --- | --- | --- | --- |

## GATT services and characteristics

| Characteristic | UUID | Operation | Role | Evidence |
| --- | --- | --- | --- | --- |

## Feature and opcode table

| ID | Name | Operation | Notes | Evidence |
| --- | --- | --- | --- | --- |

## Connect sequence

### New connection

### Reconnection

## Connection kinds

## Capability matrix

### Client flags

| Client predicate | App result by model | Evidence |
| --- | --- | --- |

## Payload layouts

## Bulk transfers

## Bond behaviour

## Differences between models

## Verification status

### Evidence scope
~~~

Run the [report check](../tools/check_reports.py) from the repository root after editing.

    python3 tools/check_reports.py
