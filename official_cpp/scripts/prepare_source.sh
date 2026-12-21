#!/usr/bin/env bash
set -euo pipefail
package=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
upstream=${1:-"$package/../data/raw/official"}
dest=${2:-"$package/source"}
revision=21e5e8889abce3872e97baf1310382e3d3306cf8
if (( $# > 2 )); then
    echo "Usage: $0 [official-repository [new-source-directory]]" >&2
    exit 2
fi
# Stage alongside the destination so a failed export cannot leave partial sources.
stage=$(mktemp -d -- "$(dirname -- "$dest")/.ges-source.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
git -C "$upstream" archive "$revision" Code/{Configure.h,main.cpp,lsd.cpp,Debugger,Feature,Mesh,Stitching,Util,model/CropLayer.h} |
    tar -x -C "$stage" --exclude='.vshistory'
(
    cd "$stage"
    export GIT_CEILING_DIRECTORIES="$(dirname -- "$(pwd -P)")"
    git apply --check "$package/patches/linux_compatibility.patch"
    git apply "$package/patches/linux_compatibility.patch"
)
if [[ -e "$dest" || -L "$dest" ]]; then
    echo "Source destination already exists: $dest" >&2
    exit 1
fi
mv -T -- "$stage" "$dest"
echo "Prepared $revision in $dest/Code"
