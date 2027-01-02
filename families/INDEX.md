# Model to family to handler index

The index comes from the CASIO WATCHES 4.7.0 device enum and handler factory. [DEC]

Family index is the first argument in the device enum. A name match is the substring the client checks after it strips the CASIO prefix, if present. Factory case identifies the app’s dispatch branch.

The app lists 141 entries and routes 140 to 34 primary handlers. The GBA-400 entry has no handler in this build.

| Handler | Family indices | Models (contain-names) | Protocol | Hardware evidence reviewed |
|---|---|---|---|---|
| `CasioEcb500Handler` | 6 | `CASIO_ECB_500` ("ECB-500") | [casioecb500/protocol.md](casioecb500/protocol.md) | None reviewed |
| `CasioEqb500Handler` | 5 | `CASIO_EQB_500` ("EQB-500") | [casioeqb500/protocol.md](casioeqb500/protocol.md) | None reviewed |
| `CasioEqb510Handler` | 6 | `CASIO_EQB_510` ("EQB-510") | [casioeqb510/protocol.md](casioeqb510/protocol.md) | None reviewed |
| `CasioShb100Handler` | 7, 8 | `SHB_100` ("SHB-100")<br>`SHB_200` ("SHB-200")<br>`EQB_600` ("EQB-600")<br>`EQB_700` ("EQB-700") | [casioshb100/protocol.md](casioshb100/protocol.md) | None reviewed |
| `CasioStb1000Handler` | 4 | `CASIO_STB_1000` ("STB-1000") | [casiostb1000/protocol.md](casiostb1000/protocol.md) | None reviewed |
| `GshockTypeAHandler` | 1 | `GSHOCK_TYPE_A_2KEY` ("GB-5600A")<br>`GSHOCK_TYPE_A_3KEY` ("GB-6900A") | [gshocktypea/protocol.md](gshocktypea/protocol.md) | None reviewed |
| `GshockTypeBHandler` | 2 | `GSHOCK_TYPE_B_2KEY` ("GB-5600B")<br>`GSHOCK_TYPE_B_3KEY` ("GB-6900B", "GB-X6900B") | [gshocktypeb/protocol.md](gshocktypeb/protocol.md) | None reviewed |
| `ModidTest5501Handler` | 11 | `MODID_TEST_5501` ("MODID TEST 5501") | [modidtest5501/protocol.md](modidtest5501/protocol.md) | None reviewed |
| `QW3452Handler` | 14 | `GPR_B1000` ("GPR-B1000") | [qw3452/protocol.md](qw3452/protocol.md) | None reviewed |
| `QW3459_5536Handler` | 15, 16 | `GMW_B5000` ("GMW-B5000")<br>`GW_B5600` ("GW-B5600")<br>`MRG_B5000` ("MRG-B5000")<br>`GMW_B5000_SHARP` ("GMW-B5000#")<br>`GW_B5600_SHARP` ("GW-B5600#")<br>`MRG_B5000_SHARP` ("MRG-B5000#")<br>`TRN_50` ("TRN-50")<br>`GCW_B5000` ("GCW-B5000")<br>`PRJ_BW002` ("PRJ-BW002")<br>`GR_B100` ("GR-B100")<br>`ECB_800` ("ECB-800")<br>`ECB_900` ("ECB-900")<br>`ECB_950` ("ECB-950")<br>`GST_B200` ("GST-B200")<br>`GST_B300` ("GST-B300") | [qw3459_5536/protocol.md](qw3459_5536/protocol.md) | None reviewed |
| `QW3475Handler` | 22 | `GBD_H1000` ("GBD-H1000")<br>`GSR_H1000` ("GSR-H1000")<br>`GBD_100` ("GBD-100")<br>`GBX_100` ("GBX-100")<br>`GBD_200` ("GBD-200")<br>`GBD_H2000` ("GBD-H2000")<br>`DW_H5600` ("DW-H5600")<br>`GM_H5600` ("GM-H5600")<br>`GPR_H1000` ("GPR-H1000")<br>`GBD_300` ("GBD-300")<br>`GBX_H5600` ("GBX-H5600")<br>`GDG_B100` ("GDG-B100") | [qw3475/protocol.md](qw3475/protocol.md) | GBD-200, selected exchanges |
| `QW3509Handler` | 30 | `DW_B5600` ("DW-B5600")<br>`GA_B001` ("GA-B001")<br>`G_B001` ("G-B001")<br>`ECB_S10` ("ECB-S10") | [qw3509/protocol.md](qw3509/protocol.md) | None reviewed |
| `QW3552Handler` | 32 | `GD_B500` ("GD-B500")<br>`ABL_100WE` ("ABL-100WE")<br>`GMD_B300` ("GMD-B300")<br>`WS_B1000` ("WS-B1000")<br>`F_B100W` ("F-B100W") | [qw3552/protocol.md](qw3552/protocol.md) | F-B100W, selected exchanges |
| `QW3575Handler` | 34 | `GMW_BZ5000` ("GMW-BZ5000")<br>`GW_BX5600` ("GW-BX5600") | [qw3575/protocol.md](qw3575/protocol.md) | None reviewed |
| `QW3590Handler` | 36 | `DW_GH5600` ("DW-GH5600") | [qw3590/protocol.md](qw3590/protocol.md) | None reviewed |
| `QW3599Handler` | 37 | `GWF_300` ("GWF-300") | [qw3599/protocol.md](qw3599/protocol.md) | None reviewed |
| `QW3612Handler` | 38 | `DW_BX6900` ("DW-BX6900") | [qw3612/protocol.md](qw3612/protocol.md) | None reviewed |
| `QW5501Handler` | 10 | `GPW_2000` ("GPW-2000", "GPW-G2000")<br>`MRG_G2000` ("MRG-G2000")<br>`OCW_G2000` ("OCW-G2000") | [qw5501/protocol.md](qw5501/protocol.md) | None reviewed |
| `QW5519Handler` | 9 | `EQB_501` ("EQB-501")<br>`EQB_800` ("EQB-800")<br>`EQB_900` ("EQB-900")<br>`GST_B100` ("GST-B100") | [qw5519/protocol.md](qw5519/protocol.md) | None reviewed |
| `QW5526Handler` | 12 | `MRG_B1000` ("MRG-B1000")<br>`LIW_B1000` ("LIW-B1000")<br>`OCW_S4000` ("OCW-S4000")<br>`MTG_B1000` ("MTG-B1000")<br>`OCW_T3000` ("OCW-T3000")<br>`OCW_T4000` ("OCW-T4000")<br>`OCW_T6000` ("OCW-T6000")<br>`OCW_T4000A` ("OCW-T4000A")<br>`OCW_T4000B` ("OCW-T4000B")<br>`OCW_T4000C` ("OCW-T4000C")<br>`GR_B300` ("GR-B300")<br>`MRG_B2100` ("MRG-B2100")<br>`GMC_B2100` ("GMC-B2100")<br>`OCW_SG1000` ("OCW-SG1000")<br>`MTG_B4000` ("MTG-B4000") | [qw5526/protocol.md](qw5526/protocol.md) | None reviewed |
| `QW5554Handler` | 13 | `GBA_800` ("GBA-800")<br>`BSA_B100` ("BSA-B100")<br>`GBD_800` ("GBD-800")<br>`GMA_B800` ("GMA-B800")<br>`GMD_B800` ("GMD-B800") | [qw5554/protocol.md](qw5554/protocol.md) | None reviewed |
| `QW5588Handler` | 18 | `GWR_B1000` ("GWR-B1000")<br>`OCW_T200` ("OCW-T200") | [qw5588/protocol.md](qw5588/protocol.md) | None reviewed |
| `QW5594Handler` | 17 | `GMC_B100` ("GMC-B100")<br>`GG_B100` ("GG-B100")<br>`GG_B100X` ("GG-B100X")<br>`PRT_B50` ("PRT-B50")<br>`GR_B200` ("GR-B200") | [qw5594/protocol.md](qw5594/protocol.md) | None reviewed |
| `QW5602Handler` | 26 | `PRT_B70` ("PRT-B70") | [qw5602/protocol.md](qw5602/protocol.md) | None reviewed |
| `QW5603Handler` | 19, 21 | `OCW_S5000` ("OCW-S5000")<br>`OCW_B1200` ("OCW-B1200")<br>`OCW_S6000` ("OCW-S6000")<br>`OCW_T5000` ("OCW-T5000")<br>`OCW_S7000` ("OCW-S7000")<br>`OCW_B1300` ("OCW-B1300")<br>`OCW_B1400` ("OCW-B1400")<br>`OCW_S400` ("OCW-S400") | [qw5603/protocol.md](qw5603/protocol.md) | None reviewed |
| `QW5604Handler` | 20 | `EQB_1000` ("EQB-1000")<br>`EQB_1100` ("EQB-1100")<br>`EQB_1200` ("EQB-1200")<br>`EQB_2000` ("EQB-2000") | [qw5604/protocol.md](qw5604/protocol.md) | None reviewed |
| `QW5618Handler` | 23 | `ECB_10` ("ECB-10")<br>`ECB_20` ("ECB-20")<br>`ECB_30` ("ECB-30")<br>`ECB_40` ("ECB-40") | [qw5618/protocol.md](qw5618/protocol.md) | None reviewed |
| `QW5623_5624Handler` | 24, 25 | `GWF_A1000` ("GWF-A1000")<br>`OCW_P2000` ("OCW-P2000")<br>`MRG_B2000` ("MRG-B2000")<br>`MTG_B2000` ("MTG-B2000")<br>`MRG_BF1000` ("MRG-BF1000") | [qw5623_5624/protocol.md](qw5623_5624/protocol.md) | None reviewed |
| `QW5641Handler` | 28 | `GBA_900` ("GBA-900")<br>`GBA_950` ("GBA-950") | [qw5641/protocol.md](qw5641/protocol.md) | None reviewed |
| `QW5657Handler` | 27 | `GST_B400` ("GST-B400")<br>`GST_B500` ("GST-B500")<br>`ECB_S100` ("ECB-S100")<br>`MSG_B100` ("MSG-B100")<br>`GA_B2100` ("GA-B2100")<br>`ECB_2000` ("ECB-2000")<br>`ECB_2300` ("ECB-2300")<br>`GM_B2100` ("GM-B2100")<br>`ECB_2200` ("ECB-2200")<br>`GST_B600` ("GST-B600")<br>`GBM_2100` ("GBM-2100")<br>`PRJ_B001` ("PRJ-B001") | [qw5657/protocol.md](qw5657/protocol.md) | None reviewed |
| `QW5672Handler` | 29 | `MTG_B3000` ("MTG-B3000")<br>`OCW_5700` ("OCW-5700")<br>`MTG_B3100` ("MTG-B3100")<br>`OCW_5800` ("OCW-5800")<br>`GST_B1000` ("GST-B1000")<br>`GMC_B2500` ("GMC-B2500")<br>`EQB_1300` ("EQB-1300") | [qw5672/protocol.md](qw5672/protocol.md) | None reviewed |
| `QW5713Handler` | 31 | `GWG_B1000` ("GWG-B1000")<br>`PRW_B1000` ("PRW-B1000") | [qw5713/protocol.md](qw5713/protocol.md) | None reviewed |
| `QW5736Handler` | 33 | `GA_B010` ("GA-B010") | [qw5736/protocol.md](qw5736/protocol.md) | None reviewed |
| `QW5756Handler` | 35 | `GWR_B3000` ("GWR-B3000")<br>`EQW_B1000` ("EQW-B1000")<br>`OCW_P3000` ("OCW-P3000")<br>`GST_W1000` ("GST-W1000")<br>`MRG_B3000` ("MRG-B3000") | [qw5756/protocol.md](qw5756/protocol.md) | None reviewed |
| None in app 4.7.0 | 3 | `GMIX_GBA_400` ("GBA-400") | [gmixgba400/protocol.md](gmixgba400/protocol.md) | GBA-400+ protocol open |

## Notes

- See [Sources](../docs/sources.md) for the F-B100W and GBD-200 operations corroborated by hardware.
- The GBA-400 has a separate companion app. See the [GBA-400 report](gmixgba400/protocol.md).
- Cases 6, 7 and 8 (`CASIO_EQB_500`, `CASIO_EQB_510`, `CASIO_ECB_500`) select the handler based on `ConnectType`: `NORMAL` selects the model-specific handler, any other value selects `CasioEqb500FindMeHandler`.
- `QW5519Handler` takes a boolean constructor argument: `false` for case 13 (`EQB_501`), `true` for cases 14 to 16 (`EQB_800`, `EQB_900`, `GST_B100`).
- Protocol doc slugs are the lowercase handler name minus the `Handler` suffix, for example `QW3552Handler` gives `qw3552/`. The machine readable form is [index.json](index.json).
- Every protocol map follows the standard template in [docs/template.md](../docs/template.md): the same eleven sections in the same order.
