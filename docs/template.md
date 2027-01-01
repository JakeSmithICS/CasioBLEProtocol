# Family map template

Every family protocol map in this repository follows the same eleven sections in the same order. Readers can move between families without relearning the layout, and contributors can see what each section must hold.

## Sections

| Section | Content |
|---|---|
| Scope | Models covered, handler name, family index, dispatch cases, transport summary |
| GATT services and characteristics | Complete service and characteristic UUID table |
| Feature and opcode table | Every feature or command with its class identifier or opcode and its direction |
| Connect sequence | Full handshake step by step with exact payload bytes, new connect and reconnect paths |
| Connection kinds | Connection reason byte values and what each kind changes in the sequence |
| Capability matrix | Every capability flag evaluated for every model in the family |
| Payload layouts | Byte-level layouts for every recovered data structure |
| Bulk transfers | Chunking, CRC and sequencing |
| Bond behaviour | Pairing and bonding behaviour per model |
| Differences between models | How the models in the family differ from each other |
| Verification status | What is marked [DEC], [HW] and [?], and what hardware verification is outstanding |

A section with no content for a family keeps its heading and carries one factual line stating the absence, with its verification mark.

The H1 title is the handler name minus the Handler suffix, then the words family protocol map. For example `QW3552Handler` gives `# QW3552 family protocol map`.
