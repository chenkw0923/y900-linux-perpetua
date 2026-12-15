# About this repository

This repository documents an ongoing, **not-yet-flashed** port of mainline-style Linux to the
Lenovo Legion Y900 13 tablet (TB522FU, Qualcomm SM8750).

## Upstream source

The base kernel is **[denialwm/linux-perpetua](https://github.com/denialwm/linux-perpetua)**,
branch `perpetua/v7.3` (Linux 7.3.7). All Perpetua-specific mechanisms here — especially the
built-in DTB and `/chosen/fdt-handoff` — come from that project and remain under its
GPL-2.0 license. If you use this work, please credit that upstream repository.

A secondary reference was `arkylin/y900-linux` (`y900/diag-7.3`), used only as the source of the
panel/backlight driver patches during the diagnostic phase. No reference-kernel binaries are
redistributed here.

## Device

- Lenovo Legion Y900 13 (TB522FU), SM8750 / Snapdragon 8 Elite, Wi-Fi model
- Stock Android 16, A/B slots; active slot `_a` at the time of the survey
- Bootloader **locked** at the time of writing; no flashing has been performed

## Current progress

- ✅ Fork/patch of `perpetua/v7.3` as `y900-port`; full kernel build previously completed
  (`BUILD_EXIT=0`, Image + 949 modules) in the original sandbox.
- ✅ Panel (NT36536e) and dual backlight (KTZ8869) drivers ported; bindings and device tree added.
- ✅ `fdt-handoff` placeholders replaced with real values extracted from the device's
  `/sys/firmware/fdt`: `stock-compatible = "qcom,sun-qrd"` plus `keep-initrd`.
- ✅ `devices/handoff/test` run with upstream code: 3/3 cases pass (0 / 2 / 2).
- ✅ Verified DTB injected into the prebuilt Image; boot.img packaged locally and verified
  (AVB digest recomputed, kernel payload byte-identical).
- ⚠️ Full rebuild and `devices/check` on this machine are still pending due to slow source/toolchain downloads.
- ⚠️ **No real-device boot test**: bootloader is locked, and user data has not been backed up.
- ❌ Touch, pen, Wi-Fi, Bluetooth, audio, charging, camera, sleep are not ported yet.

## What is intentionally NOT here

For privacy and licensing reasons this repository does **not** contain:

- device serial numbers, Wi-Fi/Bluetooth MAC addresses, SSID/IP logs;
- stock partition images or generated boot/Image binaries;
- vendor firmware and per-device calibration data (`acdbdata`, camera, Wi-Fi, etc.).

See `handoff-data/HARDWARE_NOTES_PUBLIC.md` for how to extract those from your own device.
