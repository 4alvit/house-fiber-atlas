# Shed Mist AP and RuView sensing review

Reviewed the local `ruview-home-sensing` project and its retained operating records without changing that project, contacting its running services, or sending messages to another chat. Primary vendor documentation was checked for AP63 and ESP32-S3 radio capabilities. This note addresses the user's additional shed AP and proposed horizontal polarization as an experimental sensing extension.

## Decision for the network design

Include one additional Mist AP63 and its own PoE Ethernet run from the shed switch. This is local to the shed: it does not add another home-run cable to the house switch and does not change the house-switch placement ranking. The fiber uplink provides its wired backhaul.

Treat its sensing role as a **candidate Wi-Fi transmitter at a new location**, not an additional CSI receiver. The existing RuView path takes measurements from ESP32 boards. No AP63 raw-CSI ingestion adapter was found in the reviewed local project. The Mist scanning radio and vBLE location features do not establish that the AP supplies compatible CSI to RuView.

The new geometry may improve discrimination after measurement, but the present evidence does not show that it improves presence, standing/seated classification, position, or falls. Its value for those tasks must be demonstrated with labeled comparisons.

## What the current RuView project actually receives

The documented deployed sensor technology is **ESP32-S3**, using one receive-antenna stream with **64 I/Q pairs from LLTF** in the home firmware profile. The S3 supports 2.4 GHz Wi-Fi; its radio does not receive 5 GHz Wi-Fi. Thus the shed AP's 5 GHz service can improve ordinary client networking but does not directly create a measurement stream for these receivers. [Espressif ESP32-S3 specifications](https://www.espressif.com/products/socs/esp32-s3), [ESP32-S3 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf).

Local source evidence is specific:

- `firmware/patches/0005-associated-csi-qualification.patch` enables `HOME_CSI_ASSOCIATED_ONLY`, keeps promiscuous mode disabled, and prevents the headless mode from re-enabling ambient data capture. Its intended input is traffic received by the associated station, with the existing gateway self-ping providing traffic.
- `firmware/patches/0009-associated-lltf-only.patch` leaves LLTF enabled and disables additional HT/STBC training fields for that S3 profile, yielding the intended 64-pair stream.
- `README.md` describes the collector source as `CSI_SOURCE=esp32`; `inference/README.md` documents the actual sensor contract.

Consequently, merely powering the shed AP while all ESP32 nodes remain associated to their existing AP **does not add an independently identified shed-to-node CSI stream**. It can change airtime contention and indirectly affect existing streams. To evaluate the shed transmitter deliberately, a selected receiver must actually associate to its measured 2.4 GHz BSSID, or an additional receiver must be commissioned for that link. A normal single-radio station does not retain its old AP link and acquire a second simultaneous AP association merely because another AP appears.

A new dedicated receiver would provide an additional spatial observation while leaving the existing links available. Re-associating an existing receiver instead **replaces that receiver's link for the test interval**. Neither arrangement supplies coherent multi-antenna MIMO CSI simply by concatenating separate boards; local `inference/model-audit.md` already identifies that input-contract problem with upstream pose models.

## Current receivers and geometry

The project documents three installed receiver centres in the home plan's X/Y/Z frame, where Y is height:

- Node 1: approximately `(5.49, 1.50, 15.53)` m, by the living/dining clock.
- Node 2: approximately `(7.24, 1.50, 6.38)` m, in the kitchen refrigerator cabinet.
- Node 3: approximately `(4.91, 1.50, 9.10)` m, near the kitchen microwave.

The owner supplied the 1.50 m centre height; planar offsets and antenna phase centres remain approximate. All are recorded as using internal antennas based on the owner's report. `config/placements.json` is the geometry source of truth in RuView; this network study does not update it.

A shed transmitter adds a potential path from the rear yard at a lower elevation toward these points. That path may cross the yard, exterior wall, floor construction and several rooms. A drawn line is a proposed propagation geometry, not a measured sensing footprint. Movement in the yard or another room can be a confound rather than useful evidence about a particular target room. Existing receiver positions are concentrated in the kitchen and living area; the addition alone does not establish sensing coverage in all three bedrooms.

## “Horizontal polarization” needs a precise definition

The checked AP63 datasheet specifies four internal omnidirectional antennas for 2.4 GHz and four for 5 GHz, plus separate Bluetooth and scanning functions. It does **not** establish a selectable pure horizontal-polarization mode. AP63E is the separate external-antenna model. A physical mounting orientation should not be relabeled as a confirmed single polarization. [Juniper AP63 datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

For the internal-antenna AP63, record the experiment as **AP position + height + yaw/pitch/roll + face direction**, and keep the effective polarization unverified until supported by antenna documentation or measurement. If the intent is to rotate the housing by 90 degrees, call it a 90-degree housing-roll trial. If the intent is AP63E with a particular external antenna, record that antenna's exact model, ports and documented polarization separately. Turning an AP changes both its antenna orientation and potentially its directional response; it is not proof that the resulting link contains a clean additional polarization channel.

The vendor installation guide describes wall/pole brackets, including an articulating mount. Use a mechanically supported, reproducible mounting arrangement with cable protection; do not treat a casually positioned unit as a calibrated orientation. [Juniper mounting guide](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html).

## AP identity and attribution

A Wi-Fi network name (SSID), the AP management MAC, and a specific 2.4 GHz WLAN BSSID are different identifiers. For the shed experiment, record the actual BSSID to which the receiver is connected, the frequency/channel, bandwidth, AP firmware/configuration revision, transmit-power setting, and physical orientation.

The current ADR-018 raw packets **do not carry AP BSSID, firmware hash or placement**. `inference/README.md` requires those in a reviewed `ruview.commissioning.profile.v1`, bound through `commissioning_sha256`. Contemporaneous receiver radio/runtime observations must establish attribution; BSSID cannot be recovered from those I/Q arrays afterward. Split or reject intervals after any roam, fallback, reboot, channel change or physical move until the new profile is established. An SSID match or strong RSSI alone does not prove the source link.

The firmware preferred-BSSID policy uses bounded attempts and fallback, not a permanent guarantee of association. `/wasm/list` radio state and the supported preferred-AP diagnostics establish the actual link at the time of observation. The local activity/proof path also checks boot, station MAC, BSSID, channel, uptime and freshness; changing the AP is a new radio baseline, not an invisible replacement under an old calibration.

## A controlled comparison that can answer the question

First distinguish three different experiments; combining them would make the result difficult to interpret.

1. **Network-impact test:** keep current receiver associations unchanged and compare shed AP off/on. This can test contention, CSI cadence, HTTP proofs and network reliability. It does not establish an additional shed CSI link.
2. **Transmitter-location test:** keep a selected receiver in one fixed position, then compare its current AP link with a verified shed-AP link. These are two complete radio configurations; make no claim that position is the only variable when the AP hardware differs. A dedicated spare receiver permits simultaneous monitoring of the original links but has its own identity and placement baseline.
3. **Orientation test:** once the shed link is qualified, keep AP position, receiver, BSSID, channel, bandwidth, power, traffic source and firmware fixed; compare the baseline orientation with the proposed rotated orientation. Record exact mounting angles and repeatability. Give each orientation its own calibration/profile rather than pooling their raw windows invisibly.

For a first CSI trial, 2.4 GHz at 20 MHz matches the present operating width. Select the actual channel from a controlled local assessment and explicit radio configuration, not from an assumption that six APs can occupy six independent non-overlapping 2.4 GHz channels. Keep automatic channel/power changes from silently altering a measurement interval. The AP's ordinary 5 GHz service should not be confused with the 2.4 GHz sensing trial.

Before scoring recognition, qualify transport in the actual mounted positions: raw frame cadence and largest gaps, input dimensions/frequency, sequence continuity, receiver boot/runtime faults, HTTP proof success, collector freshness and time spent unavailable. A high RSSI does not establish a good CSI stream. Existing local histories include acceptable short windows followed by failures, so preserve failed trials rather than presenting only the best interval.

Then use independent observations for empty, standing, seated, normal walking and normal seated-to-standing transitions at several measured or explicitly approximate locations. Include adjacent-room and yard activity while the target room is empty. Repeat the configurations in balanced order across separate sessions and reserve an untouched session for evaluation. Record doors, appliances, pets, other occupants, reference-clock uncertainty, and the actual action intervals. A planned schedule must not become a truth label automatically.

Compare, per configuration and room: unavailable duration; empty-room false positives; occupied misses; standing-versus-seated confusion; transition delay; and model performance on held-out sessions. Report confidence/uncertainty from the available sample size. A model whose input changes from three to four receivers needs an explicit compatible input contract and new validation; it is not the same model with a free extra feature.

Use the existing private capture/reference workflow in `docs/pose-reference-pilot.md`, `docs/coverage-commissioning.md`, and `inference/reference-sessions.md`. Do not put raw CSI, household video, credentials or private captures into this planning repository.

## Recognition and current operating limits

Current local documentation keeps **presence experimental**, reports possible-fall flags as **heuristics**, and does not claim a qualified household posture or person-position model. The software for offline posture/position evaluation does not supply missing labeled data. An additional radio path cannot by itself turn those outputs into validated falls or standing/seated recognition.

Static lying is not a fall event, and better standing/seated classification is not proof of fall sensitivity or specificity. Use existing safe reference material and an appropriate event evaluator for falls; do not ask occupants to perform unsafe deliberate falls. `inference/model-audit.md`, `inference/fall-detection.md`, and `inference/fall-evaluation.md` distinguish these targets.

This review read repository records, not live state. The latest retained stability records say node 2 has an unsuccessful unloaded baseline and disabled automatic module restoration, and node 3 retains callback overruns with restoration disabled. The October 14 local radio record also reports a guarded channel-1 trial in which all three receivers failed to reassociate before timeout; automatic rollback restored the previous channel-11 configuration and fresh CSI. These facts argue for a separate, observable experiment after baseline qualification, not for applying the new household channel plan to the existing RuView fleet during an active capture.

## Evidence consulted

Local source and records in `../ruview-home-sensing`:

- `README.md` and `docs/stability-2026-10-14.md` for current recorded deployment and acceptance limits.
- `firmware/README.md`, `firmware/patches/0005-associated-csi-qualification.patch`, `0009-associated-lltf-only.patch`, and `0013-preferred-ap-recovery.patch` for radio capture and association behavior.
- `docs/radio-and-proof-budget-2026-10-14.md` for the failed guarded channel change and successful rollback.
- `docs/receiver-positions.md`, `config/placements.json`, and `docs/antenna-selection-investigation.md` for sensor geometry and antenna-path uncertainty.
- `inference/README.md` and `inference/pipeline.py` for commissioning metadata, packet limitations and input checks.
- `docs/coverage-commissioning.md`, `docs/pose-reference-pilot.md`, and `inference/model-audit.md` for calibration, reference observations and recognition limits.

Vendor sources are linked next to their supported hardware statements. No live radio configuration, firmware, receiver association, RuView source or another chat was changed by this review.
