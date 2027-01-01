#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
# boot.sh <directory>: starts an image on an emulator with no window, from scratch. adb reaches it as emulator-5580.
# The directory is the x86_64 one inside the zip that emu_img_zip makes.
#   AVD=name   which virtual device (cobogos)
#   KEEP=1     keeps what the last run left on the phone
#   GPU=host   draws with the graphics card. Without it Android is so slow that parts of it are taken for dead.
[ -f "$1/system.img" ] || { echo "boot.sh: no system.img in '$1'" >&2; exit 2; }
wipe=-wipe-data; [ -z "$KEEP" ] || wipe=
exec "${ANDROID_HOME:-$HOME/Android/Sdk}/emulator/emulator" -avd "${AVD:-cobogos}" -sysdir "$(realpath "$1")" \
  -no-window -no-audio -no-snapshot ${wipe:+"$wipe"} \
  -memory 4096 -cores 6 -gpu "${GPU:-swiftshader_indirect}" -port 5580
