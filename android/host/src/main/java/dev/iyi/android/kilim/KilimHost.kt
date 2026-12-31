package dev.iyi.android.kilim

/**
 * The platform end of the Kilim Android bridge. [command] is fire-and-forget (for example a
 * preference change); [ask] answers a structured question about the host (diagnostics, saved
 * preferences, a native compute measurement). Both are called on the UI thread while İyi code
 * is running, so implementations must not block or re-enter Kilim.
 */
interface KilimHost {
    fun command(bytes: ByteArray)
    fun ask(bytes: ByteArray): ByteArray
}

/**
 * Real per-frame timings measured in [KilimView.onDraw] with System.nanoTime(): the JNI call
 * that records the frame, the copy of the command buffer, and the Android Canvas replay.
 * Nothing is synthesized: when no frame has been drawn yet, [summary] says frames=0.
 */
object KilimMetrics {
    private const val WINDOW = 120
    private val recordNs = LongArray(WINDOW)
    private val copyNs = LongArray(WINDOW)
    private val playNs = LongArray(WINDOW)
    private var at = 0
    private var count = 0
    private var words = 0L
    private var totalFrames = 0L

    @Synchronized
    fun frame(record: Long, copy: Long, play: Long, commandWords: Int) {
        recordNs[at] = record
        copyNs[at] = copy
        playNs[at] = play
        at = (at + 1) % WINDOW
        if (count < WINDOW) count++
        words += commandWords
        totalFrames++
    }

    @Synchronized
    fun summary(): String {
        if (count == 0) return "frames=0;total_frames=$totalFrames"
        fun pct(values: LongArray, p: Double): Long {
            val sorted = values.copyOf(count).sortedArray()
            val index = ((sorted.size - 1) * p).toInt().coerceIn(0, sorted.size - 1)
            return sorted[index] / 1000L
        }
        return "frames=$count;total_frames=$totalFrames;words_avg=${words / count};" +
            "record_p50_us=${pct(recordNs, .50)};record_p95_us=${pct(recordNs, .95)};" +
            "copy_p50_us=${pct(copyNs, .50)};copy_p95_us=${pct(copyNs, .95)};" +
            "play_p50_us=${pct(playNs, .50)};play_p95_us=${pct(playNs, .95)}"
    }

    @Synchronized
    fun reset() {
        at = 0; count = 0; words = 0; totalFrames = 0
    }
}
