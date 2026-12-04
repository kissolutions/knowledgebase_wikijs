---
title: ABB ACH580 VFD — embedded fieldbus and BAS/PLC interface
page_type: hardware
page_status: draft
published: true
tags: hardware, vfd, abb, bacnet, modbus
---

# ABB ACH580 — fieldbus integration constraints

## 0–3. Primary vendor facts

The ACH580 HVAC control program's **embedded fieldbus (EFB)** on RS-485 supports **Modbus RTU**, **BACnet MS/TP** and **N2**, selected by configuration, rather than running several protocols on the same EFB port simultaneously. The protocol and related addressing/baud/points are configured in **parameter group 58**. Manufacturer source: ABB *ACH580 HVAC control program firmware manual*, **3AXD50000027537**, especially EFB interface/parameter group 58. [ABB ACH580 document index](https://library.e.abb.com/public/02fa7e659ce54142a533ee7e0c5846cf/LinkList_ACH580-01.html).

Separate optional Ethernet fieldbus adapters can provide other protocols, subject to installed hardware, firmware and correct port/configuration:

- **FMBT-21:** Modbus/TCP adapter.
- **FBIP-21:** BACnet/IP adapter.
- **FEIP-21:** EtherNet/IP adapter (do not mistake FEIP-21 for FBIP-21).

**Design impact:** switching embedded RS-485 EFB from BACnet MS/TP to Modbus RTU for a PLC removes the direct BACnet MS/TP path on that EFB. If the BAS head-end needs the same values, provide an independently validated path via PLC gateway/integration or a supported separate adapter; don't silently assume dual-protocol EFB operation.

## BACnet MS/TP setup with E-Clipse bypass

The VFD and bypass appear as two BACnet devices on one RS-485 trunk connected to the E-Clipse bypass board. Set up both nodes on the **E-Clipse bypass keypad**. On this package, Group 58 on the separate drive keypad is for the factory-configured link between the drive and the bypass.

| BACnet node | Bypass keypad group | MS/TP MAC | Device instance low | Device instance high |
| --- | --- | --- | --- | --- |
| ACH580 drive (DV) | 58 | `5803` DV MAC ID | `5840` DV OB ID L | `5899` DV OB ID H |
| E-Clipse bypass (BP) | 50 | `5003` BP MAC ID | `5040` BP OB ID L | `5099` BP OB ID H |

1. Connect the MS/TP trunk to bypass terminals `X2-27` (B+), `X2-28` (A−) and `X2-29` (reference). Verify shield and termination settings against ABB Technical Note 067, Figure 1. Set `9802 = 5` (BACnet) and match the trunk baud rate at `5804`.
2. Assign each node a different MAC within the trunk's Max Master limit. ABB documents manager addresses 1–127. The bypass default of `256` falls outside this range. Give each node a unique BACnet Device instance across the entire BACnet network.
3. For an instance from 1 through 65,535, enter the full value in the low field and set the high field to 0. For 65,536 through 4,194,302, enter the last four decimal digits in the low field and the preceding digits in the high field. For example, instance 71,234 uses low = 1234 and high = 7. Setting both fields to 0 uses that node's MAC as its instance.
4. Power-cycle the package during commissioning to apply the communication changes. Discover both nodes from the BAS, confirm each MAC and Device instance, and read a point from each object list. For example, read VFD `AV1` (output frequency) and bypass `BV4` (system mode).

Parameter `1625` sets the scope of BACnet start and enable commands. ABB specifies `0` (Drive Only) for monitoring-only integration, with bypass status points still available. If the approved sequence calls for BACnet start and enable commands in both modes, `1` (System) routes those commands through the bypass node and follows the selected drive or bypass mode.

Sources

- [ABB ACH580 E-Clipse bypass and packaged drive user manual, 3AXD50000289554 Rev C](https://library.e.abb.com/public/a8d8ce51a16e4deab6469e1d15bd7171/3AXD50000289554_en_C_ACH580%20E-Clipse%20and%20Packaged%20Bypass%20Hardware%20Manual%2C%20US.pdf?x-sign=I1HLYe%2FoqJorEK6ZF%2FpjVU8TQnSHFTv2enAVUGnW3h%2BkLgDjI08uV7aVJqctmrtj#page=93), parameter groups 50 and 58, embedded fieldbus setup, and BACnet object lists.
- [ABB Technical Note 067, ACH580 E-Clipse bypass with BACnet, Rev B](https://library.e.abb.com/public/3a2785ad1e8e4ecc830d8dd1119ee0a2/LVD-EOTKN067U-EN_ACH580_E-Clipse_bypass_with_BACnet_RevB.pdf), pp. 1–2.

## 15. Operational verification

Confirm actual model, firmware, installed adapter modules, drive control location/priority, source of run-enable, fault reset, STO/hand/bypass interfaces, parameters and register/object support. Decide which device owns start commands and how loss of the selected network is handled. No safety interlock should depend solely on supervisory network communication unless approved design and code permit.

## 17. Status

**Draft / EFB fact verified from ABB manual reference.** Physical port count, drive model option, communication maps and actual project ownership remain model-/installation-specific.
