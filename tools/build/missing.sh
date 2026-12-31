#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
# missing.sh <product without release> <target>: names the modules the target needs and the tree hides.
# The build only finds them hours later, one at a time. Run it after `build.sh <product> nothing`.
[ -f build/envsetup.sh ] || { echo "missing.sh: run it from the root of the source tree" >&2; exit 2; }
found=$(set -o pipefail; prebuilts/build-tools/linux-x86/bin/ninja -f "out/combined-$1.ninja" -t commands "$2" \
  | { grep -oE "module [^ ]+ missing dependencies: [^\"']+" || true; } | sort -u) || { echo "missing.sh: could not read the graph" >&2; exit 2; }
[ -z "$found" ] && { echo "nothing missing"; exit 0; }
echo "$found"; exit 1
