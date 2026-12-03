"""Add playback APIs that current FongMi/TV calls and this Media3 pin does not have."""

import sys
from pathlib import Path


def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if new in text:
        print(f"already present: {label}")
        return
    if old not in text:
        raise SystemExit(f"anchor missing for {label}: {path}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"patched {label}")


def main() -> None:
    media3 = Path(sys.argv[1])
    replace_once(
        media3 / "libraries/mpvplayer/src/main/java/androidx/media3/mpvplayer/MpvPlayer.java",
        """  public boolean isMotionInterpolationSupported() {
    return false;
  }
""",
        """  public boolean isMotionInterpolationSupported() {
    return false;
  }

  public boolean canSetMotionInterpolationFps() {
    return isMotionInterpolationSupported();
  }
""",
        "MpvPlayer.canSetMotionInterpolationFps",
    )
    replace_once(
        media3
        / "libraries/decoder_ffmpeg/src/main/java/androidx/media3/decoder/ffmpeg/FfmpegMotionRenderersFactory.java",
        """  public FfmpegMotionRenderersFactory setEnableSurfaceControlFrameRetention(boolean enabled) {
    this.surfaceControlFrameRetentionEnabled = enabled;
    return this;
  }
}
""",
        """  public FfmpegMotionRenderersFactory setEnableSurfaceControlFrameRetention(boolean enabled) {
    this.surfaceControlFrameRetentionEnabled = enabled;
    return this;
  }

  public FfmpegMotionRenderersFactory setEnableRuntimeUpdates(boolean enabled) {
    return this;
  }

  public FfmpegMotionRenderersFactory setAudioPassthroughEnabled(boolean enabled) {
    return this;
  }
}
""",
        "FfmpegMotionRenderersFactory runtime setters",
    )
    replace_once(
        media3 / "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/ExoPlayer.java",
        "  void setVideoEffects(List<Effect> videoEffects);\n",
        """  void setVideoEffects(List<Effect> videoEffects);

  default void setDolbyVisionOutputPolicy(int policy) {}

  default void setAudioPassthroughEnabled(boolean enabled) {}
""",
        "ExoPlayer live output setters",
    )
    replace_once(
        media3
        / "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/source/preload/DefaultPreloadManager.java",
        "  private final class PreloadMediaSourceHolder extends MediaSourceHolder {\n",
        """  public void setDolbyVisionOutputPolicy(int policy) {}

  public void setAudioPassthroughEnabled(boolean enabled) {}

  private final class PreloadMediaSourceHolder extends MediaSourceHolder {
""",
        "DefaultPreloadManager live output setters",
    )


if __name__ == "__main__":
    main()
