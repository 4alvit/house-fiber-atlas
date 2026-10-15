# Cameras: verification of the actual hardware

HA contains records for Tapo C201, C225 and C120. This was a read-only registry check, without video streams, camera control or configuration changes. The anonymized result is `source/camera-registry-evidence.json`; the records do not prove that all devices are currently operating, and they have not been mapped to the nine planned endpoints.

The owner clarified: **the cameras will be new units with native Ethernet/PoE**. The project therefore does not include PoE→DC/USB splitters for the old Tapo units. Tapo nameplate power is not substituted into the new-camera calculations.

The check mattered: [C201](https://www.tp-link.com/us/home-networking/cloud-camera/tapo-c201/), [C225 V2](https://www.tp-link.com/us/home-networking/cloud-camera/tapo-c225/) and [C120 revisions 1.0/1.6](https://static.tp-link.com/upload/product-overview/2026/202604/20260416/Tapo%20C120%201.0%261.6_Datasheet.pdf) use Wi-Fi; native Ethernet is not listed. The corresponding versions require 9, 12 and 5 V DC. Simply adding PoE power would not turn them into wired cameras. The revisions of the existing devices have not been established.

**In the final calculation:** nine camera runs remain; 5/10/15.4 W per PSE port are scenarios, not measurements. Selecting new models requires maximum loads with IR/lighting, PTZ motion and a heater, if fitted. Camera-side PD power and switch-side PSE power differ by Ethernet-channel losses. This is especially important for netPower's 1.4 A limit on each eight-port group.
