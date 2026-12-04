---
title: ABB ACH580 VFD and E-Clipse bypass
page_type: hardware
page_status: draft
published: true
tags: hardware, vfd, abb, bacnet, modbus
---

# ABB ACH580 VFD

## Overall

### BACnet MS/TP setup with E-Clipse bypass

The ACH580 and E-Clipse bypass appear in the BAS as separate BACnet devices on one RS-485 trunk. Configure both nodes from the **E-Clipse bypass keypad**.

1. Connect the trunk to the bypass board at `X2-27` (B+), `X2-28` (A−), and `X2-29` (reference). See ABB Technical Note 067, Figure 1, for shield and termination settings.
2. On the bypass keypad, set `9802 = 5` (BACnet) and match the trunk baud rate at `5804`.
3. Give each node a unique MAC on the MS/TP trunk and a unique Device Instance ID across the BACnet network. ABB supports manager MAC addresses 1–127. Keep the assigned addresses within the trunk's Max Master setting.
4. Power-cycle the package during commissioning to apply the settings. Discover both devices from the BAS, confirm each MAC and Device Instance ID, and read a status point from each device.

**Field verified December 4, 2026.** KIS updated the address settings and confirmed separate BACnet access to the VFD and E-Clipse bypass.

### Device Instance ID entry

The same entry rules apply to both nodes:

| Assigned Device Instance ID | LO field | HI field |
| --- | --- | --- |
| 1–65,535 | Full instance ID | `0` |
| 65,536–4,194,302 | Last four decimal digits | All preceding digits |
| Example `71234` | `1234` | `7` |

Setting LO and HI to `0` uses that node's MS/TP MAC as its Device Instance ID.

### Integration checks

Confirm the installed model, firmware, adapters, parameter and object support, command ownership and priority, run-enable and fault-reset sources, STO, Hand and Bypass operation, and the response to network loss. Keep safety interlocks independent of supervisory communications unless the approved design and applicable code permit that dependency.

### ABB references

- [ACH580 HVAC control program firmware manual index](https://library.e.abb.com/public/02fa7e659ce54142a533ee7e0c5846cf/LinkList_ACH580-01.html), document 3AXD50000027537, Group 58 and embedded fieldbus.
- [ACH580 E-Clipse bypass and packaged drive user manual, 3AXD50000289554 Rev C](https://library.e.abb.com/public/a8d8ce51a16e4deab6469e1d15bd7171/3AXD50000289554_en_C_ACH580%20E-Clipse%20and%20Packaged%20Bypass%20Hardware%20Manual%2C%20US.pdf?x-sign=I1HLYe%2FoqJorEK6ZF%2FpjVU8TQnSHFTv2enAVUGnW3h%2BkLgDjI08uV7aVJqctmrtj#page=93), Groups 50 and 58, embedded fieldbus setup, and BACnet object lists.
- [ABB Technical Note 067, ACH580 E-Clipse bypass with BACnet, Rev B](https://library.e.abb.com/public/3a2785ad1e8e4ecc830d8dd1119ee0a2/LVD-EOTKN067U-EN_ACH580_E-Clipse_bypass_with_BACnet_RevB.pdf), pp. 1–2.

## VFD

### BACnet addressing on an E-Clipse package

On the **E-Clipse bypass keypad**, use **Group 58** for the ACH580 VFD's BACnet address. Preserve the factory Group 58 settings on the separate drive keypad for the internal drive-to-bypass link.

| Setting | Parameter | Keypad label |
| --- | --- | --- |
| MS/TP MAC address | `5803` | DV MAC ID |
| Device Instance ID LO | `5840` | DV OB ID L |
| Device Instance ID HI | `5899` | DV OB ID H |

Read `AV1` (output frequency) on the VFD node to verify the drive object list.

### Embedded and optional fieldbus interfaces

The ACH580 drive's own embedded RS-485 port can run one protocol at a time. Select Modbus RTU, BACnet MS/TP, or N2 in Group 58 on the drive. For an E-Clipse package, follow the bypass-keypad setup above for the shared BAS connection.

If the same embedded port is assigned to Modbus RTU for a PLC, provide a separately validated path for BAS access, such as PLC integration through a gateway or a supported Ethernet adapter. Adapter support depends on the installed hardware and firmware.

| Optional adapter | Protocol |
| --- | --- |
| FMBT-21 | Modbus TCP |
| FBIP-21 | BACnet/IP |
| FEIP-21 | EtherNet/IP |

## E-Clipse bypass

### BACnet addressing

On the **E-Clipse bypass keypad**, use **Group 50** for the bypass module's BACnet address.

| Setting | Parameter | Keypad label |
| --- | --- | --- |
| MS/TP MAC address | `5003` | BP MAC ID |
| Device Instance ID LO | `5040` | BP OB ID L |
| Device Instance ID HI | `5099` | BP OB ID H |

The bypass MAC defaults to `256`, which falls outside the supported MS/TP manager range. Read `BV4` (system mode) on the bypass node to verify the bypass object list.

### BACnet command routing

Bypass parameter `1625` determines where BACnet start and enable commands go.

| Value | Behavior |
| --- | --- |
| `0` Drive Only | Routes those commands to the VFD. ABB specifies this setting for BACnet monitoring with hardwired control. Bypass status points remain available. |
| `1` System | Routes those commands through the bypass node to the selected Drive or Bypass mode. Use when the approved sequence calls for BACnet start and enable in both modes. |
