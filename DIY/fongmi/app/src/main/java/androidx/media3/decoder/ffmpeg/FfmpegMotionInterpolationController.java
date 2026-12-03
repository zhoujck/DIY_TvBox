/*
 * Compatibility shim for the current FongMi/TV source.
 *
 * The public Media3 checkout has no frame-interpolation controller. This keeps the
 * settings screen compiling and reports interpolation as unavailable.
 */
package androidx.media3.decoder.ffmpeg;

import androidx.media3.common.util.UnstableApi;
import androidx.media3.exoplayer.ExoPlayer;
import com.google.common.util.concurrent.Futures;
import com.google.common.util.concurrent.ListenableFuture;

@UnstableApi
public final class FfmpegMotionInterpolationController {

  public enum FormatSupport {
    UNKNOWN,
    UNSUPPORTED,
    SUPPORTED
  }

  public enum OutputState {
    INACTIVE,
    SWITCHING,
    ACTIVE
  }

  private final ExoPlayer player;
  private int targetFps;

  public FfmpegMotionInterpolationController(ExoPlayer player) {
    this.player = player;
  }

  public void addListener(Runnable listener) {}

  public void removeListener(Runnable listener) {}

  public ListenableFuture<Void> setTargetFps(int fps) {
    targetFps = fps;
    return Futures.immediateVoidFuture();
  }

  public FormatSupport getFormatSupport() {
    return player == null ? FormatSupport.UNKNOWN : FormatSupport.UNSUPPORTED;
  }

  public OutputState getOutputState() {
    return OutputState.INACTIVE;
  }

  public int getTargetFps() {
    return targetFps;
  }

  public boolean isSupported() {
    return false;
  }

  public boolean isUpdatePending() {
    return false;
  }

  public void release() {}
}
