#!/usr/bin/env python3
"""把 FongMi 的 QuickJS 打进主包，不再安装 com.fongmi.runtime.quickjs。"""

import sys
from pathlib import Path

repo = Path(sys.argv[1])

# runtime-release.aar 里才有 libquickjs-wrapper.so。只依赖 Java 包时界面会显示已安装，调用时找不到原生库。
native = repo / "quickjs/libs/runtime-release.aar"
if not native.is_file():
    raise SystemExit(f"找不到 {native}")
libs = repo / "app/libs"
libs.mkdir(parents=True, exist_ok=True)
(libs / "quickjs-runtime.aar").write_bytes(native.read_bytes())

def replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"{path} 里找不到要替换的内容：{old.splitlines()[0]}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


app_gradle = repo / "app/build.gradle"
replace(
    app_gradle,
    "    implementation project(':catvod')\n",
    "    implementation project(':catvod')\n    implementation project(':quickjs')\n",
)

runtime = repo / "catvod/src/main/java/com/github/catvod/utils/RuntimeModule.java"
replace(
    runtime,
    """    public boolean isInstalled() {
        return external().info != null;
    }
""",
    """    public boolean isInstalled() {
        if (this == QUICKJS) return true;
        return external().info != null;
    }
""",
)
replace(
    runtime,
    """    public String getVersionName() throws IOException {
        PackageInfo info = getInstalledInfo();
        return info == null ? null : info.versionName;
    }
""",
    """    public String getVersionName() throws IOException {
        if (this == QUICKJS) {
            try {
                return Runtime.context().getPackageManager().getPackageInfo(Runtime.context().getPackageName(), 0).versionName;
            } catch (PackageManager.NameNotFoundException e) {
                return "bundled";
            }
        }
        PackageInfo info = getInstalledInfo();
        return info == null ? null : info.versionName;
    }
""",
)
replace(
    runtime,
    """    public long getVersionCode() throws IOException {
        PackageInfo info = getInstalledInfo();
        return info == null ? 0 : versionCode(info);
    }
""",
    """    public long getVersionCode() throws IOException {
        if (this == QUICKJS) return Long.MAX_VALUE;
        PackageInfo info = getInstalledInfo();
        return info == null ? 0 : versionCode(info);
    }
""",
)
replace(
    runtime,
    """    public synchronized String readAsset(String path) {
        try {
            require();
""",
    """    public synchronized String readAsset(String path) {
        if (this == QUICKJS) {
            String asset = path.replace("assets://", "");
            if (asset.startsWith("assets/")) asset = asset.substring("assets/".length());
            try (InputStream input = Runtime.context().getAssets().open(asset)) {
                return Path.readOrThrow(input);
            } catch (IOException e) {
                throw new IllegalStateException("Unable to read " + title + " runtime asset", e);
            }
        }
        try {
            require();
""",
)
replace(
    runtime,
    """    public synchronized <T extends RuntimePlugin> T entry(Class<T> type) {
        require();
""",
    """    public synchronized <T extends RuntimePlugin> T entry(Class<T> type) {
        if (this == QUICKJS) {
            try {
                return type.cast(Class.forName(getEntryClass()).getConstructor().newInstance());
            } catch (ReflectiveOperationException | ClassCastException e) {
                throw new IllegalStateException("Unable to load " + title + " Java runtime", e);
            }
        }
        require();
""",
)
replace(
    runtime,
    """    public synchronized void load(Consumer<String> loader) {
        if (this == BDJ) throw new IllegalStateException("BD-J loading belongs to the player");
""",
    """    public synchronized void load(Consumer<String> loader) {
        if (this == QUICKJS) {
            External state = external();
            if (state.complete) return;
            if (state.loadFailure != null) throw state.loadFailure;
            try {
                System.loadLibrary("quickjs-wrapper");
                state.complete = true;
            } catch (UnsatisfiedLinkError e) {
                state.loadFailure = e;
                throw e;
            }
            return;
        }
        if (this == BDJ) throw new IllegalStateException("BD-J loading belongs to the player");
""",
)
replace(
    runtime,
    """    public synchronized void require() {
        if (!isInstalled()) throw new MissingException(this);
""",
    """    public synchronized void require() {
        if (this == QUICKJS) return;
        if (!isInstalled()) throw new MissingException(this);
""",
)

installer = repo / "app/src/main/java/com/fongmi/android/tv/utils/RuntimeInstaller.java"
replace(
    installer,
    """    public static boolean isRemovable(RuntimeModule module) throws IOException {
        return module.getVersionName() != null;
    }
""",
    """    public static boolean isRemovable(RuntimeModule module) throws IOException {
        if (module == RuntimeModule.QUICKJS) return false;
        return module.getVersionName() != null;
    }
""",
)
print("QuickJS 已改为打进主包")
