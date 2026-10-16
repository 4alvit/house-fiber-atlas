# DC and PoE screening methods

The reusable [numerical models](NUMERICAL_MODELS.md), [power calculator](POWER_INPUTS.md), [dual-feeder inputs](DUAL_POWER_INPUTS.md) and [routing studies](ROUTING_INPUTS.md) separate mathematical checks from equipment approval. Their outputs describe the supplied load subset and assumptions. Unknown loads remain unknown, not zero.

## Electrical boundaries and conservation

Use the complete supply-and-return resistance, including common connections. With one-way length L, conductor resistance per length r at reference temperature Tref, and temperature coefficient alpha:

```text
Rloop = 2 * L * r * (1 + alpha * (T - Tref)) + Rcontacts
Vs = Vi + I * Rloop
Psource = Pload + I² * Rloop
```

For a constant-power load the current changes with receiving voltage. Solve the coupled equation and check that a real operating point exists; the calculators retain the higher-voltage static solution. A static solution does not establish dynamic stability or successful startup.

When an internal PSE voltage drop delta is represented separately, keep its heat in the same energy balance:

```text
I = Pown / Vi + Ppse / (Vi - delta)
Pinternal = delta * Ppse / (Vi - delta)
Psource = Pown + Ppse + Pinternal + I² * Rloop
```

Keep power at the PSE output distinct from power at the remote PD. Do not add cable losses twice when an existing PSE allowance already includes them. Likewise, model converter losses only when that converter is part of the stated circuit.

## Capacity, margins and alternatives

Check receiving-voltage limits, each port, each shared port group, the total device budget and the supply circuit independently. Spare Ethernet ports do not imply spare PoE capacity. Manufacturer maximum consumption, own-device heat and output power are different quantities. Consult the applicable hardware revision and power mode, not only a product-family name. [MikroTik PoE documentation](https://manual.mikrotik.com/docs/hardware/poe-out/), [PoE power boundaries](https://www.ti.com/document-viewer/lit/html/SSZT530/GUID-C380D019-4CB4-409D-8526-06DF8E0F00BF), [Juniper power-mode guidance](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html).

Sweep source voltage, conductor temperature, contact resistance, route length and the stated load allocation. Capacity bounds computed separately consume the same margin and cannot simply be added. A mathematical limit with no reserve is not a recommended equipment rating. Startup, illumination/heater modes and shared-source sag require their own evidence.

An ideal parallel-conductor comparison halves only the duplicated copper component when the branches are identical; common contacts remain. A disconnected spare cable changes neither resistance nor automatic failover. A thermal or electrical benefit in the model is not permission to parallel small conductors or double-lug a terminal. Conductor construction, terminations and applicable circuit rules need separate review.

Compare regulation with direct supply using the entire input range, efficiency, idle draw and failure points. Do not assume a regulator can boost when its topology cannot, or that lowering nominal voltage resolves a low-voltage load limit.

## Protection, installation and availability

Protection design includes the source end of a long branch, the weakest conductor and pigtail, DC voltage rating, fault-interruption capacity, disconnect duty and actual terminations. A battery-management system does not by itself prove branch protection. Cable gauge alone does not determine a fuse rating or wet/outdoor suitability. [DC wiring and protection](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

Include only heat dissipated locally when assessing an enclosure: electronics, optics and conversion losses, rather than all remote PoE output. An ambient rating does not approve an unventilated recess. Allow connector bends, service access and cooling.

A controller on an independent protected supply branch can survive switch maintenance, but shared battery faults and unavailable network services still matter. Confirm its exact converter input/output range, connector, cable drop and peripheral demand. Energy capacity and daily generation do not establish voltage compatibility, interrupting capacity or guaranteed runtime.
