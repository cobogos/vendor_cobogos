#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
# hidden.sh <product>: names the packages of the product that slim.sh hides. The build leaves them out without a word.
[ -f build/envsetup.sh ] || { echo "hidden.sh: run it from the root of the source tree" >&2; exit 2; }
IFS=- read -r TARGET_PRODUCT TARGET_RELEASE TARGET_BUILD_VARIANT <<< "$1"
export TARGET_PRODUCT TARGET_RELEASE TARGET_BUILD_VARIANT SOONG_ALLOW_MISSING_DEPENDENCIES=true
work=$(mktemp -d); trap 'rm -r "$work"' EXIT
build/soong/soong_ui.bash --dumpvars-mode --vars="PRODUCT_PACKAGES PRODUCT_PACKAGES_DEBUG" 2> "$work/errors" \
  | sed "s/^[A-Z_]*='//; s/'$//" | tr ' ' '\n' | sort -u > "$work/packages"
[ -s "$work/packages" ] || { cat "$work/errors" >&2; exit 2; }
find . -maxdepth 7 -name .find-ignore -not -path './out/*' -not -path './.repo/*' -printf '%h\n' | while read -r directory; do
  find "$directory" -name Android.bp -print0 | xargs -0 -r grep -HoE '^\s*name: "[^"]+"'
done | sed -E 's/^([^:]+):\s*name: "([^"]+)"/\2 \1/' | sort -u > "$work/hidden"
awk 'NR == FNR { wanted[$1] = 1; next } $1 in wanted' "$work/packages" "$work/hidden"
