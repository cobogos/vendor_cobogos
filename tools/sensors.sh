#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
#
# sensors.sh <fingerprint|face>: gives a running emulator a sensor that does not exist, with one fingerprint or face
# enrolled and the made-up PIN 1234, and restarts Android. ADB is the command that reaches the emulator.
set -e
case "$1" in fingerprint) off=face ;; face) off=fingerprint ;; *) echo "sensors.sh <fingerprint|face>" >&2; exit 1 ;; esac
${ADB:-adb} root >/dev/null
sleep 2
${ADB:-adb} wait-for-device
${ADB:-adb} shell "on=$1 off=$off sh -s" <<'PHONE'
[ "$(getprop ro.kernel.qemu)$(getprop ro.boot.qemu)" ] || { echo "only for an emulator"; exit 1; }
# Android takes such a sensor only in a debug build, which LineageOS says it is not. This changes that answer in
# memory, until the emulator restarts.
f=$(grep -l ro.debuggable /dev/__properties__/* 2>/dev/null | head -1)
at=$(grep -abo ro.debuggable "$f" | head -1 | cut -d: -f1)
printf 1 | dd of="$f" bs=1 seek=$((at - 92)) conv=notrunc 2>/dev/null
[ "$(getprop ro.debuggable)" = 1 ] || { echo "Android did not take it"; exit 1; }
# The emulator does not say that it can read a face.
if ! mount | grep -q " /vendor/etc/permissions "; then
  d=/data/local/tmp/features
  rm -rf $d; mkdir $d; cp /vendor/etc/permissions/*.xml $d/ 2>/dev/null
  echo '<permissions><feature name="android.hardware.biometrics.face" /></permissions>' > $d/face.xml
  chmod 755 $d; chmod 644 $d/*.xml 2>/dev/null; chcon -R u:object_r:vendor_configs_file:s0 $d 2>/dev/null
  mount -o bind $d /vendor/etc/permissions
fi
locksettings set-pin 1234 2>/dev/null
settings put secure biometric_${on}_virtual_enabled 1
settings put secure biometric_${off}_virtual_enabled 0
setprop persist.vendor.fingerprint.virtual.type udfps
setprop persist.vendor.fingerprint.virtual.sensor_location 540:2010:95
setprop persist.vendor.face.virtual.type RGB
setprop persist.vendor.face.virtual.strength strong
setprop vendor.face.virtual.operation_authenticate_duration 800
setprop vendor.$on.virtual.enrollment_hit 0
# Android writes the settings a few seconds later.
sleep 4; sync; setprop sys.boot_completed 0; stop; sleep 2; start; sleep 5
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 1; done; sleep 5
# After a restart Android asks for the PIN once.
input keyevent WAKEUP; sleep 1; input swipe 540 1700 540 400 200; sleep 2; input text 1234; input keyevent ENTER; sleep 2
setprop persist.vendor.$on.virtual.enrollments 1
cmd $on sync; sleep 2
dumpsys $on | grep -q '"count":1' && echo "ready: one $on, PIN 1234"
PHONE
