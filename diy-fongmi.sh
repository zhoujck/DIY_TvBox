#!/bin/bash
# 在 DIY_TvBox 仓库根目录执行。先克隆 FongMi/TV，再用 DIY/fongmi 里的文件覆盖原仓库同路径文件。
set -euo pipefail

CURRENT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO="${1:-$CURRENT_DIR/TV}"
OVERLAY="$CURRENT_DIR/DIY/fongmi"

if [[ ! -f "$REPO/gradlew" ]]; then
  echo "找不到 $REPO/gradlew。请先克隆 FongMi/TV：" >&2
  echo "  git clone -b fongmi --depth=1 https://github.com/FongMi/TV.git \"$REPO\"" >&2
  exit 1
fi

if [[ ! -d "$OVERLAY" ]]; then
  echo "找不到替换目录 $OVERLAY" >&2
  exit 1
fi

cp -a "$OVERLAY/." "$REPO/"
echo "已用 DIY/fongmi 覆盖 FongMi 原文件"

python3 "$CURRENT_DIR/DIY/bundle_quickjs.py" "$REPO"
