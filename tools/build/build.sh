#!/bin/bash
# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
# build.sh <product> <targets...>: builds from the root of the source tree, within what the machine can bear.
#   JOBS          how many things to build at once (10)
#   BUILD_MEMORY  the build is stopped, and nothing else, when it asks for more (27G)
#   KEEP_FREE     gigabytes: the build stops before the disk has less than this (40)
set -o pipefail
[ -f build/envsetup.sh ] || { echo "build.sh: run it from the root of the source tree" >&2; exit 2; }
[ $# -ge 2 ] || { echo "build.sh <product> <targets...>" >&2; exit 2; }

if [ -z "$COBOGOS_BUILD_INSIDE" ]; then
  # In a session of its own, so that stopping it stops all it started.
  COBOGOS_BUILD_INSIDE=1 setsid systemd-inhibit --what=idle:sleep --why="CobogOS build" \
    systemd-run --user --scope -q -p MemoryMax="${BUILD_MEMORY:-27G}" -p MemorySwapMax=6G "$0" "$@" &
  build=$!
  trap 'kill -TERM -- -$build' TERM INT
  while kill -0 $build 2>/dev/null; do
    free=$(df --output=avail -BG . | tail -1 | tr -dc 0-9)
    [ "$free" -lt "${KEEP_FREE:-40}" ] && { echo "build.sh: only ${free}G free, stopping" >&2; kill -TERM -- -$build; exit 99; }
    sleep 10
  done
  wait $build; exit $?
fi

product=$1; shift
# slim.sh hides directories, so some modules are missing on purpose. missing.sh names those that matter.
export SOONG_ALLOW_MISSING_DEPENDENCIES=true SOONG_INCREMENTAL_ANALYSIS=false NINJA_HIGHMEM_NUM_JOBS=1
if command -v ccache > /dev/null; then
  CCACHE_EXEC=$(command -v ccache)
  export USE_CCACHE=1 CCACHE_EXEC
fi
source build/envsetup.sh > /dev/null
lunch "$product" || exit 1
nice -n 10 m -j"${JOBS:-10}" "$@"
