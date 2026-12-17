// Adapted from fundotinc/joyride VoiceBars.kt. See assets/licenses/joyride.txt.
package dev.glidecue

import kotlin.math.abs
import kotlin.math.exp

// Slightly longer than a 40 ms audio sample. Both rise and fall cover 90% in ~200 ms.
private const val SPRING_TIME_MS = 52f

/** Display-only springs for the five level samples. All times use the UI animation clock. */
internal class VoiceBars {
    val heights = FloatArray(5)
    private val targets = FloatArray(heights.size)
    private val velocities = FloatArray(heights.size)
    private var lastUpdate = -1L

    /** Request a first frame only when a resting meter needs to move. */
    fun level(bands: DoubleArray, nowMs: Long): Boolean {
        // Audio arrives between frames. Follow the old targets up to this sample's time.
        advance(nowMs)
        var changed = false
        for (i in targets.indices) {
            val next = bands[i].toFloat()
            // Ignore tiny fluctuations, but always let silence bring a bar back to zero.
            if (abs(next - targets[i]) >= .04f || (next == 0f && targets[i] != 0f)) {
                targets[i] = next
                changed = true
            }
        }
        if (!changed || lastUpdate >= 0) return false
        lastUpdate = nowMs
        return true
    }

    /** Return whether another display frame is needed. */
    fun advance(nowMs: Long): Boolean {
        if (lastUpdate < 0) return false
        if (nowMs <= lastUpdate) return true
        // Exact critically damped spring, with velocity measured per spring time constant.
        val dt = (nowMs - lastUpdate) / SPRING_TIME_MS
        val decay = exp(-dt)
        var moving = false
        for (i in heights.indices) {
            val offset = heights[i] - targets[i]
            val step = (velocities[i] + offset) * dt
            val next = (offset + step) * decay
            val velocity = (velocities[i] - step) * decay
            if (abs(next) < .005f && abs(velocity) < .005f) {
                heights[i] = targets[i]
                velocities[i] = 0f
            } else {
                heights[i] = targets[i] + next
                velocities[i] = velocity
                moving = true
            }
        }
        lastUpdate = if (moving) nowMs else -1L
        return moving
    }
}

// Recognition reports one RMS envelope, not frequency bins. Display its
// recent history without keeping audio. Repaint only while bars are moving.
internal class SpeechMeter(context: android.content.Context) : android.view.View(context) {
    private var bars = VoiceBars()
    private val samples = DoubleArray(5)
    private val ink = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        color = 0xff84f4d6.toInt()
        strokeCap = android.graphics.Paint.Cap.ROUND
    }
    private fun now() = android.view.animation.AnimationUtils.currentAnimationTimeMillis()

    fun level(db: Float) {
        if (!db.isFinite()) return
        samples.copyInto(samples, 0, 1)
        samples[4] = ((db + 2.0) / 12.0).coerceIn(0.0, 1.0)
        if (bars.level(samples, now())) postInvalidateOnAnimation()
    }

    fun reset() {
        samples.fill(0.0)
        bars = VoiceBars()
        invalidate()
    }

    override fun onDraw(canvas: android.graphics.Canvas) {
        val animate = android.animation.ValueAnimator.areAnimatorsEnabled()
        val moving = bars.advance(if (animate) now() else now() + 1000)
        ink.strokeWidth = width / 10f
        for ((i, h) in bars.heights.withIndex()) {
            val x = (i + .5f) * width / 5
            val radius = h * height * .38f
            canvas.drawLine(x, height / 2f - radius, x, height / 2f + radius, ink)
        }
        if (moving) postInvalidateOnAnimation()
    }
}
