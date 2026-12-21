#!/usr/bin/env bash
set -euo pipefail
package=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
mode=${1:-1}
case "$mode" in
    0) variant=gsp ;;
    1) variant=ges-gsp ;;
    *) echo "RUN_TYPE must be 0 (GSP) or 1 (GES-GSP)" >&2; exit 2 ;;
esac
if (( $# > 3 )); then
    echo "Usage: $0 [RUN_TYPE [prepared-source-directory [build-directory]]]" >&2
    exit 2
fi
source_dir=$(cd -- "${2:-"$package/source"}/Code" && pwd -P)
build_dir=${3:-"$package/build/$variant"}
cmake -S "$package" -B "$build_dir" -DOFFICIAL_CODE_DIR="$source_dir" \
    -DRUN_TYPE="$mode" -DCMAKE_BUILD_TYPE=Release '-DCMAKE_CXX_FLAGS_RELEASE=-O1 -DNDEBUG'
cmake --build "$build_dir" --parallel 1
