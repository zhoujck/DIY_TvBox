#!/bin/bash
# 在 DIY_TvBox 仓库根目录执行。先把 takagen99 克隆到同级目录，再运行本脚本。
set -euo pipefail

CURRENT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO="$CURRENT_DIR/takagen99"

if [[ ! -f "$REPO/gradlew" ]]; then
  echo "找不到 $REPO/gradlew。请先在仓库根目录执行：" >&2
  echo "  git clone -b main --depth=1 https://github.com/zhoujck/takagen99.git" >&2
  exit 1
fi

python3 - "$REPO" "$CURRENT_DIR" << 'PY'
import sys
from pathlib import Path

repo = Path(sys.argv[1])
root = Path(sys.argv[2])

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")

def strip_marked_block(text: str, marker: str) -> str:
    start = text.find(marker)
    if start < 0:
        return text
    brace = text.find("{", start)
    if brace < 0:
        raise SystemExit(f"找不到 {marker} 对应的大括号")
    depth = 0
    for i in range(brace, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[:start] + text[i + 1 :]
    raise SystemExit(f"无法匹配 {marker} 的结束括号")

def ensure_build_tools(text: str) -> str:
    if "buildToolsVersion" in text:
        return text.replace("buildToolsVersion '30.0.3'", "buildToolsVersion '34.0.0'")
    needle = "compileSdk 34"
    if needle not in text:
        raise SystemExit("找不到 compileSdk 34，无法写入 buildToolsVersion")
    return text.replace(needle, needle + "\n    buildToolsVersion '34.0.0'", 1)

for rel in (
    "app/src/main/res/values/strings.xml",
    "app/src/main/res/values-zh/strings.xml",
):
    path = repo / rel
    write(path, read(path).replace("TVBox", "糖果影视"))

zh = repo / "app/src/main/res/values-zh/strings.xml"
zh_text = read(zh)
old = '"app_source"><'
new = '"app_source">https://gitee.com/zhoujck/tv/raw/master/box<'
if old not in zh_text and "gitee.com/zhoujck/tv/raw/master/box" not in zh_text:
    raise SystemExit("values-zh/strings.xml 里没有 app_source 占位")
write(zh, zh_text.replace(old, new, 1))

icon = root / "DIY/app_icon.png"
if icon.is_file():
    (repo / "app/src/main/res/drawable/app_icon.png").write_bytes(icon.read_bytes())

manifest = repo / "app/src/main/AndroidManifest.xml"
write(manifest, read(manifest).replace("app_banner", "app_icon"))

pyramid = repo / "pyramid/build.gradle"
pyramid_text = "".join(
    line
    for line in read(pyramid).splitlines(keepends=True)
    if "com.chaquo.python" not in line and "python.srcDirs" not in line
)
pyramid_text = strip_marked_block(pyramid_text, "python {")
write(pyramid, ensure_build_tools(pyramid_text))

for rel in ("app/build.gradle", "quickjs/build.gradle"):
    path = repo / rel
    write(path, ensure_build_tools(read(path)))

keystore = root / "DIY/TVBoxOSC.jks"
app_gradle = repo / "app/build.gradle"
app_text = read(app_gradle)
if keystore.is_file() and "signingConfigs" not in app_text:
    (repo / "app/TVBoxOSC.jks").write_bytes(keystore.read_bytes())
    props = repo / "gradle.properties"
    current = read(props)
    if "RELEASE_STORE_FILE=" not in current:
        write(
            props,
            current
            + "\nRELEASE_STORE_FILE=./TVBoxOSC.jks\n"
            + "RELEASE_KEY_ALIAS=TVBoxOSC\n"
            + "RELEASE_STORE_PASSWORD=TVBoxOSC\n"
            + "RELEASE_KEY_PASSWORD=TVBoxOSC\n",
        )
    signing = """
    signingConfigs {
        if (project.hasProperty("RELEASE_STORE_FILE")) {
            myConfig {
                storeFile file(RELEASE_STORE_FILE)
                storePassword RELEASE_STORE_PASSWORD
                keyAlias RELEASE_KEY_ALIAS
                keyPassword RELEASE_KEY_PASSWORD
                v1SigningEnabled true
                v2SigningEnabled true
                enableV3Signing true
                enableV4Signing true
            }
        }
    }

"""
    app_text = app_text.replace("    defaultConfig {", signing + "    defaultConfig {", 1)
    app_text = app_text.replace(
        "        release {",
        "        release {\n"
        "            if (project.hasProperty(\"RELEASE_STORE_FILE\")) {\n"
        "                signingConfig signingConfigs.myConfig\n"
        "            }",
        1,
    )
    write(app_gradle, app_text)

print("DIY end")
PY
