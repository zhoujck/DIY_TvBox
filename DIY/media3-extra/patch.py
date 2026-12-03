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
    media3_ass = Path(sys.argv[2]) if len(sys.argv) > 2 else None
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
    replace_once(
        media3
        / "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/trackselection/DecodeTrackSelector.java",
        "import androidx.media3.exoplayer.RendererCapabilities;\n",
        "import androidx.media3.common.Timeline;\n"
        "import androidx.media3.exoplayer.RendererCapabilities;\n"
        "import androidx.media3.exoplayer.source.MediaSource;\n",
        "DecodeTrackSelector imports",
    )
    replace_once(
        media3
        / "libraries/exoplayer/src/main/java/androidx/media3/exoplayer/trackselection/DecodeTrackSelector.java",
        """  @Override
  protected boolean isRendererAllowed(RendererCapabilities rendererCapability, TrackGroup group) {
""",
        """  protected Parameters resolveParametersForSelection(
      MappedTrackInfo mappedTrackInfo,
      MediaSource.MediaPeriodId periodId,
      Timeline timeline,
      Parameters parameters) {
    return parameters;
  }

  @Override
  protected boolean isRendererAllowed(RendererCapabilities rendererCapability, TrackGroup group) {
""",
        "DecodeTrackSelector.resolveParametersForSelection",
    )
    if media3_ass is not None:
        replace_once(
            media3_ass
            / "libraries/exoplayer_libass/src/main/java/androidx/media3/exoplayer/libass/LibassPlaybackSession.java",
            """  public LibassPlaybackSession(LibassConfiguration configuration, boolean enabled) {
    this(
        configuration == null ? null : configuration.getFontConfig(),
        configuration == null ? null : configuration.getFontsDirectory(),
        configuration == null ? null : configuration.getDefaultFontFamily(),
        enabled);
  }
""",
            """  public LibassPlaybackSession(LibassConfiguration configuration) {
    this(configuration, true);
  }

  public LibassPlaybackSession(LibassConfiguration configuration, boolean enabled) {
    this(
        configuration == null ? null : configuration.getFontConfig(),
        configuration == null ? null : configuration.getFontsDirectory(),
        configuration == null ? null : configuration.getDefaultFontFamily(),
        enabled);
  }
""",
            "LibassPlaybackSession configuration constructor",
        )


if __name__ == "__main__":
    main()
