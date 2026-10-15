# Placement of the five archived Mist AP63 radios

Use **AP4 in the rear bedroom (A1), AP2 in the middle bedroom (A2), AP0 in the studio (A3), AP1 in the kitchen (A4), and AP3 in the living room (A5)** as the initial placement proposal. Cable endpoints, switch assignments and routes remain unchanged. This assigns the existing radio packages; it does not infer their current rooms from their names.

The robust geometric finding is the pair structure: share one 2.4 GHz channel between rear bedroom and studio, share the other between middle bedroom and living room, and leave the kitchen on the unique channel 11. The captured powers weakly favor channel 6 on the first pair and channel 1 on the second. Four hardware orientations tie exactly. Non-DFS 5 GHz radios in the two end rooms are a practical tie-break, not a calculated coverage advantage.

## Proposed room schedule

- **A1 Rear bedroom: AP4**; 2.4 GHz channel 6 / 20 MHz, archived 8 dBm per chain; 5 GHz primary 36 / 80 MHz, non-DFS.
- **A2 Middle bedroom: AP2**; 2.4 GHz channel 1 / 20 MHz, archived 18 dBm per chain; 5 GHz primary 136 / 80 MHz, DFS.
- **A3 Studio: AP0**; 2.4 GHz channel 6 / 20 MHz, archived 17 dBm per chain; 5 GHz primary 104 / 80 MHz, DFS.
- **A4 Kitchen: AP1**; 2.4 GHz channel 11 / 20 MHz, archived 8 dBm per chain; 5 GHz primary 120 / 80 MHz, DFS.
- **A5 Living room: AP3**; 2.4 GHz channel 1 / 20 MHz, archived 8 dBm per chain; 5 GHz primary 149 / 80 MHz, non-DFS.

The 2.4 GHz cochannel distances are **9.932 m for channel 6** (A1–A3) and **11.958 m for channel 1** (A2–A5). All points are on the assumed Y=3.00 m attic support plane. These are center-to-center straight distances, not cable routes or surveyed radio paths.

## Exhaustive geometric and power screening

All **120 bijections** were enumerated and cross-checked against an independent enumeration of the 15 unlabelled geometric pair partitions. The minimum same-channel distance is maximized at **9.932 m**. The selected pair structure also minimizes the sum of inverse-square pair distances without power weighting. Eight assignments tie for this equal-power objective; four tie after applying the archived powers.

`J_n = sum_same_channel [(10^(P_i/10) + 10^(P_j/10)) / (d_ij/1m)^n]`, for n=2, 3 and 4. Lower is better in this screening metric. The two directions of each cochannel pair are summed. This proxy omits the propagation constant and cannot be interpreted as received power, RSSI, SINR, airtime or throughput. Exponents 2–4 are sensitivity scenarios, not measured attic attenuation.

At n=2, the selected score is 1.057466. Reversing channel 1 and 6 across the same two pairs gives 1.098266, only **3.86% higher** (about 0.16 dB). The selected order also wins at n=3 and n=4. The geometry does not justify claiming that this small power-weighted margin is physically meaningful.

Juniper describes these power numbers as **per-chain** values; they are not EIRP or electrical consumption. The source is the May 6, 2026 archive, not a live query, and the 2.4 GHz configuration says to use the site setting. The cause of the configured/statistical discrepancy is unknown. [Juniper power notation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html)

## Alternatives and robustness

The equal-score alternative is AP0→A1, AP1→A4, AP2→A5, AP3→A2, AP4→A3. It puts the non-DFS radios in the middle bedroom and studio. Both this and the selected end-room layout have a maximum AP-endpoint-to-nearest-non-DFS-AP distance of **6.616 m**. The mean is **3.440 m** for the selected layout versus **3.112 m** for the middle-room layout. This is not client coverage: select the latter if actual client tests favor centrally located non-DFS service.

A channel-order alternative is AP0→A2, AP1→A4, AP2→A3, AP3→A1, AP4→A5. It retains the best pair distances and non-DFS service at both ends, but reverses channels 1/6. When all powers are equal it ties with the selection; a change in the small relative high-power difference can reverse its ranking.

For each exponent, all **81 combinations** of −3/0/+3 dB perturbations to the four contributing APs were checked. At n=2 the selected assignment has median regret 0.00% and maximum regret 21.46% relative to the best permutation in that scenario. The same two room pairs win every scenario; the proposed channel ordering wins 53/81 and the reversed ordering wins 28/81 at each exponent. Scenario counts are deterministic sensitivity counts, not probabilities. Full winner-pattern counts for n=2/3/4 are in JSON.

A separate seeded test perturbed every X/Z center independently within ±0.25 m for 500 scenarios at fixed captured powers. The selected maximum regret was 0.00%. These artificial perturbations are not survey confidence intervals. The conclusion depends much more on actual propagation and future radio settings than on millimeter precision in the floor model.

## 5 GHz, DFS and client checks

The archived 80 MHz blocks are already disjoint: AP0=100/104/108/112, AP1=116/120/124/128, AP2=132/136/140/144, AP3=149/153/157/161, AP4=36/40/44/48. Permuting APs does not change that zero internal cochannel overlap. It does not prove that 80 MHz is best for the local environment; adjacent-channel effects and neighboring WLANs are unmodeled.

AP0, AP1 and AP2 have DFS radios; AP3 and AP4 do not in this captured US-oriented channel plan. DFS detections may interrupt clients and force channel changes, invalidating the original disjoint-block assumption. Confirm the actual regulatory profile and clients on the chosen channels, particularly the 132–144 block. No client device model or DFS support has been inferred from the zero 5 GHz client counts in the archive. [Juniper common Wi-Fi issues](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-wifi-issues.html), [Cisco DFS channel identification](https://www.cisco.com/c/en/us/support/docs/smb/wireless/CB-Wireless-Mesh/kmgmt3539-dfs-channel-identification-cbw.html)

RRM can adjust power and channels, so this physical arrangement is only a starting point. After mounting, record actual channel/power values and neighbor RSSI, then test roaming, packet loss and throughput at occupied locations with doors and HVAC in representative states. Test non-DFS fallback where required. Do not copy a hypothetical fixed power prescription from this calculation. [Juniper RRM](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html)

## Limits and commissioning

All five 2.4 GHz radios stay enabled in this assignment exercise. This is not evidence that five simultaneous 2.4 GHz radios outperform fewer; reducing radios or channel width would be a separate configuration task. Samsung/reserve radios, Zigbee, the sixth shed AP and neighboring WLANs are not scored. Shared-channel APs may contend for airtime even at the best distances; walls can also create hidden-node conditions.

The ceiling, roof, insulation, ductwork, antenna orientation, client locations and link asymmetry are not measured. Physical mounting must keep the AP off insulation and maintain its permitted thermal installation. Moving APs changes RuView transmitter paths and should be followed by a controlled recalibration if those paths are used. No live Mist, Home Assistant or RuView settings were changed.

Reproduce with `.venv-atlas/bin/python scripts/analyze_mist_placement.py`. Outputs: `data/mist-placement-analysis.json`, this report, `exports/mist-placement-candidates.csv`, and `radio-figures/23-mist-placement-analysis.png/.svg`. Source hashes and internal checks are saved in JSON.
