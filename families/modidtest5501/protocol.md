# ModidTest5501 family protocol map

## Scope

Family index 11 covers one model, MODID_TEST_5501, with advertised contain-name "MODID TEST 5501". The dispatch mapping routes switch case 20 to the handler ModidTest5501Handler [DEC]. The handler extends the base configuration handler directly and runs a short fixed read sequence. It does not use the shared all-features base handler that families 14, 36 and 37 use, and it reads no connection kind [DEC].

| Model enum | Advertised contain-name | Family index | Handler switch case | Marks |
|---|---|---|---|---|
| MODID_TEST_5501 | MODID TEST 5501 | 11 | 20 | [DEC] |

The advertised name carries the prefix "CASIO " before the contain-name, giving "CASIO MODID TEST 5501" [DEC]. The model name reads as an internal module-identification test target. The artifacts hold no product documentation for it, and no real watch with this name has been seen in community captures [?].

The handler requires one primary service, the Casio watch features service 26eb000d-b012-49a8-b1f8-394fb2032b0f. The configuration fails when that service is missing from the discovered GATT database [DEC].

## GATT services and characteristics

The table lists the services and characteristics this family's connect flow touches. The full discovered database on a real watch is unverified [?].

| Service | Service UUID | Characteristic | Characteristic UUID | Direction | Marks |
|---|---|---|---|---|---|
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_REQ | 26eb002c-b012-49a8-b1f8-394fb2032b0f | phone to watch, write | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | ALL_FEAT | 26eb002d-b012-49a8-b1f8-394fb2032b0f | both directions, write and notify | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | VERSION_INFO | 26eb0028-b012-49a8-b1f8-394fb2032b0f | read, direct path only | [DEC] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | MODULE_ID | ffffff26-0000-1000-8000-00805f9b34fb | read, direct path only | [DEC][?] |
| Casio watch features | 26eb000d-b012-49a8-b1f8-394fb2032b0f | KISYU_DATA_INFORMATION | ffffff27-0000-1000-8000-00805f9b34fb | read, direct path only | [DEC][?] |
| Generic access | 00001800-0000-1000-8000-00805f9b34fb | Device name | 00002a00-0000-1000-8000-00805f9b34fb | read | [DEC] |
| CCC descriptor | 00002902-0000-1000-8000-00805f9b34fb | written on ALL_FEAT | value 01 00 enables notifications | phone to watch, write | [DEC] |

The UUID constructor in the artifacts formats negative prefix values into the standard Bluetooth base UUID, which produces the ffffff26 and ffffff27 forms above. Whether a watch exposes those dedicated characteristics is unverified [?]. The expected access path is the all-features tunnel below [DEC].

### All-features tunnelling

The model flag for all-features tunnelling is set, because family index 11 sorts after the tunnelling threshold in the model enum [DEC]. When the discovered GATT database contains the ALL_FEAT characteristic, the connection layer creates the tunnelling server and every feature read or write with a class identifier goes through it [DEC]: a read writes the opcode byte to ALL_REQ and the answer arrives as an ALL_FEAT notification with the same opcode at index 0, a write sends opcode plus payload to ALL_FEAT with at most 20 bytes total, and a notification whose first byte is 0xFF signals an error with the status in byte 1 [DEC]. Requests are serialised on one queue with a 10 second timeout each [DEC]. The same tunnel mechanism was captured on F-B100W hardware by the trrrst-watch project and on GBD-200 hardware in the dakk protocol notes, both other families [HW]. When the watch lacks the ALL_FEAT characteristic, reads fall back to the dedicated characteristics listed above [DEC][?].

## Feature and opcode table

Dir uses R for read, W for write and N for notify. Payload offsets exclude the opcode byte.

| ID | Name | Dir | Payload layout | Marks |
|---|---|---|---|---|
| 0x20 | VERSION_INFO | R | Version bytes, offsets listed in the payload layouts section | [DEC] |
| 0x26 | MODULE_ID | R | Module identifier as a hex string | [DEC] |
| 0x27 | KISYU_DATA_INFORMATION | R | Layout not recovered [?] | [DEC][?] |
| 0xFF | Terminate request | W | One payload byte 0x00 | [DEC] |

## Connect sequence

The handler runs a fixed six-step sequence. There is no connection-kind read and no branching [DEC].

1. Service check. The configuration verifies the primary service 26eb000d-b012-49a8-b1f8-394fb2032b0f is present, otherwise it fails [DEC].
2. Optional wait. When the wait-on-first-write flag is set for the connection, the handler sleeps 2000 ms before the first write [DEC].
3. Enable notifications. Write the CCC descriptor 00002902-0000-1000-8000-00805f9b34fb on ALL_FEAT with value 01 00 [DEC].
4. Read the GAP device name, characteristic 00002a00-0000-1000-8000-00805f9b34fb on service 00001800-0000-1000-8000-00805f9b34fb. The read goes direct to the characteristic, not through the tunnel [DEC].
5. Read VERSION_INFO, opcode 0x20. [Tt]unnelled: write 20 to ALL_REQ, answer on ALL_FEAT [DEC].
6. Read KISYU_DATA_INFORMATION, opcode 0x27. [Tt]unnelled: write 27 to ALL_REQ [DEC].
7. Read MODULE_ID, opcode 0x26. [Tt]unnelled: write 26 to ALL_REQ. The payload is stored as the module identifier hex string [DEC].
8. Finish. The read values move into the watch record cache and the configuration reports success [DEC].

The sequence reads no BLE_FEATURES, writes no APP_INFO, writes no settings and writes no current time [DEC].

### Session termination

On a successful configuration the connection client schedules a terminate task 2000 ms later [DEC]. The task writes an all-features request with class byte 0xFF and payload byte 0x00, which ends the session [DEC]. The write is skipped when the connection has already dropped [DEC]. Whether the watch honours this terminate request on real hardware is unverified [?].

## Connection kinds

This family reads no connection kind and the connect sequence has no kind branching [DEC].

## Capability matrix

One model exists in this family, so each flag has a single evaluated value. All evaluations come from the per-model capability flags in the decompiled artifacts [DEC].

### Feature flags for settings

| Flag | Value | Marks |
|---|---|---|
| isEnableAlmSetting | false | [DEC] |
| isUseOver2AlmSetting | false | [DEC] |
| isEnableTmrSetting | false | [DEC] |
| isEnableStwTargetTimeSetting | false | [DEC] |
| isEnableProgramTmrSetting | false | [DEC] |
| isEnableTimerNameSetting | false | [DEC] |
| isEnableExerciseSetting | false | [DEC] |
| isEnableTideData | false | [DEC] |
| isEnableReminderSetting | false | [DEC] |
| isEnableRunModeFaceSetting | false | [DEC] |
| isEnableCustomAlertSetting | false | [DEC] |
| isEnableRunMeasurementSetting | false | [DEC] |
| isEnableHeartRateMonitorSetting | false | [DEC] |
| isEnableNotificationMethodSetting | false | [DEC] |
| isEnableNotificationManager | false | [DEC] |
| isEnableNotificationManagerLanguageSetting | false | [DEC] |
| isEnableNotificationManagerTextSizeSetting | false | [DEC] |
| isEnableTargetValueSetting | false | [DEC] |
| isEnableUserProfileSetting | false | [DEC] |
| isEnableMarkingNaviPointSetting | false | [DEC] |
| isEnableModeCustomizeSetting | false | [DEC] |
| isEnableModeCustomize2Setting | false | [DEC] |
| isEnableModeCustomize3Setting | false | [DEC] |
| isEnableBTCustomDispSetting | false | [DEC] |
| isUseReadAndWriteCityName | false | [DEC] |
| isUseReadAndWriteSettingForSensor | false | [DEC] |
| isUseReadAndWriteSettingForUserProfile | false | [DEC] |
| isUseReadAndWriteTideData | false | [DEC] |

### World time and location flags

| Flag | Value | Marks |
|---|---|---|
| isUseWT5City | false | [DEC] |
| isUseWT2City | false | [DEC] |
| isUseCityNameThreeLetterCode | false | [DEC] |
| isUseCityNameOnDstSettings | false | [DEC] |
| isUseLocationAndRadioInformation | true | [DEC] |
| isReadLocationAndRadioInformationBeforeWriteDstWatchState | false | [DEC] |
| isUseLocationAndRadioInformationOnHighAccuracy | false | [DEC] |
| isNeedConvertLocationAndRadioInformationRadioIdForHongKongMacau | false | [DEC] |
| getTzLibDstIdConvertAddress | QW5501 address variant | [DEC] |

The location and radio flag is true because the model is listed by name in that flag's evaluation, alongside the GPW-2000 family [DEC]. No code path in this handler reads or writes that feature [DEC][?].

### Transport and connection flags

| Flag | Value | Marks |
|---|---|---|
| isUseAllFeatures | true | [DEC] |
| isUseMultiple | false | [DEC] |
| isPartTimeLink | true | [DEC] |
| isPartTimeLinkAndAlwaysConnect | false | [DEC] |
| isNoPairing | true | [DEC] |
| isLimitedWatchName | true | [DEC] |
| isUseReadConnectionInterval | true | [DEC] |
| isUseShortConnectionInterval | false | [DEC] |
| isUseSpecificateSettingForBLEValue | true | [DEC] |
| isUseDisableMtuReqBitForBLEValue | false | [DEC] |
| isLegacyDefaultAutoReconnectTime | false | [DEC] |
| isCountUpConnectingPeriodValue | false | [DEC] |
| isUseShortReadTxPower | false | [DEC] |
| isTriggerEmailCheckFromWatch | false | [DEC] |
| isWriteCurrentTimeOnChangedCasioANotWReqNot | false | [DEC] |
| enableExtendConnectingServer | true | [DEC] |
| isUseSTWOnExtendConnecting | false | [DEC] |
| isMoveHandOnChangeDay | false | [DEC] |
| isRequestConnectionPriorityOnConnect | false | [DEC] |
| isSpecialSupportForRandomAddress | false | [DEC] |
| isEnableHighPerformanceMode | false | [DEC] |
| isWorkSpeedServer | false | [DEC] |
| isEnableAppControl | false | [DEC] |
| isUseNotificationManagerServer | false | [DEC] |
| isUseScheduleTimerServer | false | [DEC] |
| isNeedCurrentTimeDiff | false | [DEC] |
| isUseDstWatchStateAutoDstRep | false | [DEC] |

### Update and firmware flags

| Flag | Value | Marks |
|---|---|---|
| isUseAirDataAllFile | true | [DEC] |
| isUseWatchSoft | true | [DEC] |
| isUseSotbWatchSoft | false | [DEC] |
| isUseStmWatchSoft | false | [DEC] |
| isUseBleFirmAirData | false | [DEC] |
| isUseNordicBleFirmAirData | false | [DEC] |
| isUseSwimFirmAirData | false | [DEC] |
| isUseMap | false | [DEC] |
| isUseSonyFirm | false | [DEC] |
| isUseCasioFirm | false | [DEC] |
| isUseLeapSecond | false | [DEC] |
| isUseCEPData | false | [DEC] |
| isUseLLEData | false | [DEC] |
| isNeedUpdateBleFirmBeforeWriteWatchSoft | true | [DEC] |
| isNeedCheckWatchSoftNotEraseBeforeUpdate | false | [DEC] |
| isNeedCheckBatteryLevelBeforeUpdate | false | [DEC] |
| isCheckBatteryLevelOnUpdateROM | false | [DEC] |
| isNoCheckTemperatureOnAirDataSequence | false | [DEC] |
| isNoCheckAirDataVersionDstId | false | [DEC] |
| isAlwaysNotifyAirDataStartReason | false | [DEC] |
| isNeedRewriteStepCountDataOnUpdateAirDataSotbWatchSoft | false | [DEC] |
| isNothingLastConfirmationSectorEndCommandOnUpdateAirDataDstInfo | false | [DEC] |
| isNothingToRewriteOnUpdateROM | false | [DEC] |
| isUseReadAndWriteSettingForBasicOnUpdateROM | false | [DEC] |
| isUseReadAndWriteLocationAndRadioInformationOnUpdateROM | false | [DEC] |
| isUseReadAndWriteCityNameOnUpdateROM | false | [DEC] |
| isUseReadAndWriteSettingForBTCustomDispOnUpdateROM | false | [DEC] |
| isUsePrimaryBattery | false | [DEC] |
| isNeedReadQxCodeOnConfig | false | [DEC] |
| skipDEXSequence | false | [DEC] |

### Log and transfer flags

| Flag | Value | Marks |
|---|---|---|
| isUseGoogleAnalyticsData | true | [DEC] |
| isStartQW3475LogReceiveOnConnected | false | [DEC] |
| isStartQW3475WriteCEPDataOnConnected | false | [DEC] |
| isStartQW3515WriteLLEDataOnConnected | false | [DEC] |
| isStartQW5618LogReceiveOnConnected | false | [DEC] |
| isStartDiveDataReceiveOnConnected | false | [DEC] |
| isStartQW5641LogReceiveOnConnected | false | [DEC] |
| isStartQW3515LogReceiveOnConnected | false | [DEC] |
| isStartQW3599LogReceiveOnConnected | false | [DEC] |
| isClearCurrentWatchNotificationList | false | [DEC] |
| isNeedPendingNotification | false | [DEC] |
| isSendAnalyticsForAWS | false | [DEC] |
| isEnabledBatteryDataOnGoogleAnalytics | true | [DEC] |

### Bond flags

| Flag | Value | Marks |
|---|---|---|
| isSmpPairing | false | [DEC] |
| isNeedCreateBond | false | [DEC] |
| isPairingInsteadOfLlsAl | false | [DEC] |

### Flag values

| Method | Value for this model | Marks |
|---|---|---|
| getTimeAdjustmentCount | 4 automatic time sessions per day | [DEC] |
| getCityListHistorySize | 6 cities | [DEC] |
| getBatteryM1Level | 255, meaning no threshold | [DEC] |
| getBatteryLevelOnUpdateROM | 255 | [DEC] |
| getGoogleAnalyticsDataType | usage-statistics version 2, DRSP category 0x05, expected size 242 bytes, allowed size 241 bytes | [DEC] |
| getDstIdModelNumForAirDataServer | "5501" | [DEC] |
| getWatchSoftModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getMapFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getMapModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getGpsLsiNameForAirDataServer | "0000a", the invalid-model fallback | [DEC] |
| getSonyFirmFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getCasioFirmFileNameForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getBleFirmFolderNameIdForAirDataServer | "00-00", the invalid-model fallback | [DEC] |
| getBleFirmFileNameIdForAirDataServer | "00", the invalid-model fallback | [DEC] |
| getSotbWatchSoftModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getNordicBleFirmModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getStmWatchSoftModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getSwimFirmVendorNameForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getSwimFirmModelNumForAirDataServer | "0000", the invalid-model fallback | [DEC] |
| getServiceSize | -1, the default | [DEC] |
| isHTDSTWatchStateAndDSTSettingWatch | false | [DEC] |

The invalid-model fallbacks show that the update-server tables carry no entry for this model. The watch-software flag is true while its model number is invalid, so an update check would log a warning and find no package [DEC][?].

## Payload layouts

Offset convention: feature message arrays carry the feature opcode at index 0. Payload offsets in tables exclude that byte, so message byte = payload offset + 1. Multi-byte integers are little-endian unless a table says otherwise.

### VERSION_INFO payload offsets

| Offset | Field | Marks |
|---|---|---|
| 0 | DST data version | [DEC] |
| 1 | DST identifier | [DEC] |
| 2 | Protected watch software version | [DEC] |
| 3 | Rewritable watch software version | [DEC] |
| 4 | Map version | [DEC] |
| 5 | Timezone table version | [DEC] |
| 7 and 8 | Sony firmware version | [DEC] |
| 9 | Casio firmware version | [DEC] |
| 12 | BLE firmware version | [DEC] |
| 13 and 14 | BLE additional information | [DEC] |
| 16 | Rewritable sub watch software version | [DEC] |
| 18 | Swim firmware version | [DEC] |

Most of these fields are meaningless for this model, because every firmware and map update flag evaluates false (see the capability matrix) [DEC].

## Bulk transfers

The connect flow starts no bulk transfer. The handler never touches the DRSP characteristic 26eb0023-b012-49a8-b1f8-394fb2032b0f or the CONVOY characteristic 26eb0024-b012-49a8-b1f8-394fb2032b0f [DEC]. The model's usage-statistics type exists in the transfer type table (category 0x05, version 2 layout, 242 bytes) but no code path in this handler starts it [DEC][?].

The generic bulk transfer mechanism is documented in the qw3552 and qw3475 family maps. Community captures on F-B100W hardware (trrrst-watch project) and GBD-200 hardware (dakk protocol notes) confirm the DRSP command packet, the CONVOY data channel and the commit and abort commands for those families [HW]. Whether this model's firmware implements the same mechanism is unverified [?].

## Bond behaviour

All pairing flags evaluate false for this model: no SMP pairing request, no bond creation, no pairing-instead-of-link-loss behaviour [DEC]. The no-legacy-pairing flag is true because family index 11 sorts after the threshold model [DEC]. The artifacts therefore contain no bonding steps for this family. Whether a real watch demands bonding at the system level is unverified [?].

## Differences between models

The family has one model, so there are no intra-family differences. The handler is shared with no other family: dispatch case 20 is the only case that selects ModidTest5501Handler [DEC].

## Verification status

**Hardware captures are needed for this family.** Most models here have no capture behind them yet. See [how to contribute](../../CONTRIBUTING.md) to verify this map on a real watch.

Verification marks: [DEC] from decompiled Casio software artifacts, [HW] verified on real hardware through community captures, [?] inferred or unverified. No community captures exist for this model. Where a shared mechanism was captured on another family's hardware, the citation names the project and the model.

[DEC] items: the model-to-family mapping, the dispatch case, the handler structure, the six-step connect sequence, the terminate task, the tunnelling mechanism, every capability flag value, the VERSION_INFO offsets, the APP_INFO-free and time-write-free flow.

[HW] items: none for this model. The all-features tunnel and the DRSP/CONVOY mechanism were captured on other families' hardware only (trrrst-watch on F-B100W, dakk protocol notes on GBD-200) [HW].

[?] items: whether a real MODID TEST 5501 watch exists and exposes the expected GATT database, the KISYU_DATA_INFORMATION payload layout, the MODULE_ID payload value, whether the watch honours the 0xFF terminate write, whether the dedicated ffffff26 and ffffff27 characteristics exist, and whether the system demands bonding.

### Open questions

1. The KISYU_DATA_INFORMATION (0x27) payload layout is not recovered [?].
2. The MODULE_ID (0x26) value this model reports is unconfirmed [?].
3. The purpose of the model itself is undocumented in the artifacts [?].
4. Whether the terminate write (class 0xFF, payload 0x00) produces a watch-side disconnect is unconfirmed [?].
5. Whether the location and radio information feature (0x24) works on this model, given its flag is set but no flow uses it [?].
