#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
# slim.sh: keeps the build system from reading what an emulated phone does not use. Analysing the
# whole tree takes more memory than a 32 GB machine has. Remove the marker files to undo it.
[ -f build/envsetup.sh ] || { echo "slim.sh: run it from the root of the source tree" >&2; exit 2; }
for d in cts/hostsidetests cts/tests system/software_defined_vehicle hardware/qcom-caf hardware/qcom vendor/qcom \
  device/google platform_testing/tests development/samples packages/apps/Car \
  hardware/nxp hardware/samsung; do
  [ -d "$d" ] && touch "$d/.find-ignore"
done
# Inside those directories the image does use these. Each stays visible, and only its siblings hide.
#   AconfigDemo: SettingsProvider links its flags. apex/keys: signs the software gatekeeper.
#   dlkm_loader: loads the emulator's kernel modules; without it there is no graphics and no boot.
#   bt_vhci_forwarder: the emulator's Bluetooth.
keeps="development/samples/AconfigDemo device/google/cuttlefish/apex/keys
  device/google/cuttlefish/guest/commands/dlkm_loader device/google/cuttlefish/guest/commands/bt_vhci_forwarder"
for keep in $keeps; do
  [ -d "$keep" ] || { echo "slim.sh: $keep is gone" >&2; exit 1; }
  child="$keep"
  while :; do
    parent=$(dirname "$child")
    was_hidden=no; [ -e "$parent/.find-ignore" ] && was_hidden=yes
    rm -f "$parent/.find-ignore"
    for sibling in "$parent"/*/; do
      [ "${sibling%/}" = "$child" ] || touch "$sibling.find-ignore"
    done
    [ $was_hidden = yes ] && break
    child="$parent"
    # shellcheck disable=SC2194 # The list is fixed, and the child is looked for in it.
    case " cts/hostsidetests cts/tests development/samples device/google " in *" $child "*) break;; esac
    [ "$child" = . ] && { echo "slim.sh: $keep was not hidden" >&2; exit 1; }
  done
done
# One keep may have hidden another: every keep, and the way to it, ends visible.
for keep in $keeps; do
  while [ "$keep" != . ]; do rm -f "$keep/.find-ignore"; keep=$(dirname "$keep"); done
done
