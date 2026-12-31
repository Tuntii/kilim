package dev.iyi.android.kilim

import android.content.Context
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Shader
import android.os.Build
import android.os.Looper
import android.os.SystemClock
import android.provider.Settings
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.accessibility.AccessibilityManager
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputConnection
import android.view.inputmethod.InputMethodManager
import androidx.core.graphics.Insets
import androidx.core.graphics.withSave
import androidx.core.graphics.withTranslation
import androidx.core.view.ViewCompat
import java.lang.Float.intBitsToFloat
import java.lang.ref.WeakReference
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/**
 * Shows a Kilim UI: hands it touches, keys, IME and hover events, and replays the batched
 * command buffer on the hardware-accelerated Android Canvas. One JNI call records a frame and
 * one copies the command words; between changes the view schedules nothing.
 */
class KilimView(context: Context) : View(context) {
    private var ops = IntArray(16_384)
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val crisp = Paint()
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val picture = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private val gradient = Paint(Paint.ANTI_ALIAS_FLAG)
    private val box = RectF()
    private val reading = context.getSystemService(AccessibilityManager::class.java)
    private val reader = Reader(this)

    /** What the system bars, cutouts and keyboard take from the window, in pixels. */
    var insets: Insets = Insets.NONE
        set(value) { if (field != value) { field = value; shape() } }

    /** A small window, e.g. picture-in-picture; passed to the UI as mode bit 16. */
    var small = false
        set(value) { if (field != value) { field = value; shape() } }

    /** Runs after anything that may have changed what Back does. */
    var onChange: () -> Unit = {}

    /** True when the last frame was drawn by a hardware-accelerated canvas. */
    var hardware = true
        private set

    private var typing = false

    init {
        isFocusable = true
        isFocusableInTouchMode = true
        if (Build.VERSION.SDK_INT >= 26) defaultFocusHighlightEnabled = false
        ViewCompat.setAccessibilityDelegate(this, reader)
        reading?.addTouchExplorationStateChangeListener { shape() }
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        KilimNative.wakeView = WeakReference(this)
    }

    override fun onDetachedFromWindow() {
        if (KilimNative.wakeView?.get() === this) KilimNative.wakeView = null
        super.onDetachedFromWindow()
    }

    /** Transfers bytes to the UI thread without touching managed İyi objects on the caller. */
    fun postMessage(bytes: ByteArray) {
        val copy = bytes.copyOf()
        post {
            if (KilimNative.started) {
                KilimNative.message(copy)
                schedule()
            }
        }
    }

    /** Bits: 0..1 form (0 phone, 1 tablet, 2 TV), 4 reduced motion, 8 screen reader, 16 small, 32 keyboard. */
    private fun mode(): Int {
        val config = resources.configuration
        val remote = config.uiMode and Configuration.UI_MODE_TYPE_MASK == Configuration.UI_MODE_TYPE_TELEVISION ||
            !context.packageManager.hasSystemFeature(PackageManager.FEATURE_TOUCHSCREEN)
        val form = if (remote) 2 else if (minOf(config.screenWidthDp, config.screenHeightDp) >= 600) 1 else 0
        val still = Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f
        val spoken = reading?.isTouchExplorationEnabled == true
        return form or (if (still) 4 else 0) or (if (spoken) 8 else 0) or (if (small) 16 else 0) or (if (typing) 32 else 0)
    }

    /** Called on size/insets/configuration changes. Starts native code once per process. */
    fun shape(keyboard: Boolean = typing) {
        typing = keyboard
        if (width == 0 || height == 0) return
        val d = resources.displayMetrics.density
        val text = resources.configuration.fontScale
        if (!KilimNative.started) {
            KilimNative.load()
            KilimNative.start(width, height, d, text, mode())
            KilimNative.started = true
        }
        val i = insets
        KilimNative.surface(width, height, d, text, mode(), i.left / d, i.top / d, i.right / d, i.bottom / d)
        schedule()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) = shape()
    override fun onConfigurationChanged(newConfig: Configuration) { super.onConfigurationChanged(newConfig); shape() }

    private val later = Runnable { invalidate() }
    private var resting = false

    /** Asks for the next frame if one is due, or sets the alarm for the next timer. A resting UI does nothing. */
    fun schedule() {
        if (!KilimNative.started) return
        removeCallbacks(later)
        val wait = KilimNative.due(SystemClock.uptimeMillis())
        if (wait == 0) postInvalidateOnAnimation() else {
            if (wait > 0) postDelayed(later, wait.toLong())
            if (!resting) {
                resting = true
                Looper.myQueue().addIdleHandler { resting = false; KilimNative.idle(); false }
            }
        }
        onChange()
    }

    override fun onDraw(canvas: Canvas) {
        if (!KilimNative.started) return
        hardware = canvas.isHardwareAccelerated
        val a = System.nanoTime()
        val count = KilimNative.draw(SystemClock.uptimeMillis())
        val b = System.nanoTime()
        if (count > 0) KilimNative.copy(room(count), count)
        val c = System.nanoTime()
        play(canvas)
        if (count > 0) {
            KilimMetrics.frame(b - a, c - b, System.nanoTime() - c, count)
            reader.changed()
        }
        schedule()
    }

    private fun room(count: Int): IntArray {
        if (count > ops.size) ops = IntArray(count * 3 / 2)
        return ops
    }

    private fun play(canvas: Canvas) = canvas.withSave {
        val o = ops
        var i = 0
        while (true) {
            when (o[i]) {
                0 -> break
                1 -> { clip(canvas, i); i += 5 }
                2 -> { canvas.restore(); i++ }
                3 -> { crisp.color = o[i + 5]; canvas.drawRect(f(i + 1), f(i + 2), f(i + 3), f(i + 4), crisp); i += 6 }
                4 -> { outline(canvas, i, 0f, o[i + 5], 1f); i += 6 }
                5 -> { fill.color = o[i + 6]; val r = f(i + 5); canvas.drawRoundRect(f(i + 1), f(i + 2), f(i + 3), f(i + 4), r, r, fill); i += 7 }
                6 -> { outline(canvas, i, f(i + 5), o[i + 6], f(i + 7)); i += 8 }
                7 -> { stroke.color = o[i + 5]; stroke.strokeWidth = 1f; canvas.drawLine(f(i + 1) + .5f, f(i + 2) + .5f, f(i + 3) + .5f, f(i + 4) + .5f, stroke); i += 6 }
                8 -> { val p = KilimNative.fonts[o[i + 2]]; p.color = o[i + 5]; canvas.drawText(KilimNative.texts[o[i + 1]], f(i + 3), f(i + 4), p); i += 6 }
                9 -> { picture(canvas, i); i += 7 }
                10 -> i += 5
                11 -> { canvas.saveLayerAlpha(null, (f(i + 1) * 255).toInt().coerceIn(0, 255)); i += 2 }
                12 -> { gradient(canvas, i); i += 8 + 2 * o[i + 7] }
                else -> error("operation ${o[i]} at $i")
            }
        }
    }

    private fun f(i: Int) = intBitsToFloat(ops[i])
    private fun clip(canvas: Canvas, i: Int) { canvas.save(); canvas.clipRect(f(i + 1), f(i + 2), f(i + 3), f(i + 4)) }

    private fun outline(canvas: Canvas, i: Int, radius: Float, color: Int, width: Float) {
        val half = width / 2
        stroke.color = color; stroke.strokeWidth = width
        val r = (radius - half).coerceAtLeast(0f)
        canvas.drawRoundRect(f(i + 1) + half, f(i + 2) + half, f(i + 3) - half, f(i + 4) - half, r, r, stroke)
    }

    private fun picture(canvas: Canvas, i: Int) {
        val n = ops[i + 1]
        val tile = (if (n > 0) KilimNative.pictures.getOrNull(n) else null) ?: return
        val left = f(i + 2); val top = f(i + 3); val w = f(i + 4) - left; val h = f(i + 5) - top; val r = f(i + 6)
        if (r <= 0f) { box.set(left, top, left + w, top + h); canvas.drawBitmap(tile.bitmap, null, box, picture) }
        else canvas.withTranslation(left, top) {
            fill.shader = tile.paint(w, h)
            fill.color = -1
            drawRoundRect(0f, 0f, w, h, r, r, fill)
            fill.shader = null
        }
    }

    private fun gradient(canvas: Canvas, i: Int) {
        val l = f(i + 1); val t = f(i + 2); val r = f(i + 3); val b = f(i + 4); val radius = f(i + 5); val n = ops[i + 7]
        val angle = Math.toRadians(f(i + 6).toDouble())
        val sx = sin(angle).toFloat(); val sy = -cos(angle).toFloat()
        val half = (abs((r - l) * sx) + abs((b - t) * sy)) / 2
        val x = (l + r) / 2; val y = (t + b) / 2
        gradient.shader = LinearGradient(x - sx * half, y - sy * half, x + sx * half, y + sy * half,
            IntArray(n) { ops[i + 9 + 2 * it] }, FloatArray(n) { f(i + 8 + 2 * it) }, Shader.TileMode.CLAMP)
        canvas.drawRoundRect(l, t, r, b, radius, radius, gradient)
        gradient.shader = null
    }

    // ------------------------------------------------------------ Input

    @Suppress("ClickableViewAccessibility")
    override fun onTouchEvent(e: MotionEvent): Boolean {
        val action = when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> 0
            MotionEvent.ACTION_UP -> 1
            MotionEvent.ACTION_MOVE -> 2
            MotionEvent.ACTION_CANCEL -> 3
            else -> return true
        }
        if (action == 0) requestFocus()
        for (h in 0 until e.historySize) KilimNative.touch(action, e.getHistoricalX(h), e.getHistoricalY(h), e.getHistoricalEventTime(h))
        KilimNative.touch(action, e.x, e.y, e.eventTime)
        if (action == 1) keyboard(KilimNative.field(KilimNative.FIELD_KIND) != KilimNative.NO_FIELD)
        schedule()
        return true
    }

    override fun dispatchHoverEvent(e: MotionEvent) = reader.dispatchHoverEvent(e) || super.dispatchHoverEvent(e)

    override fun onHoverEvent(e: MotionEvent): Boolean {
        KilimNative.hover(e.x, e.y, e.actionMasked != MotionEvent.ACTION_HOVER_EXIT)
        schedule()
        return true
    }

    override fun onGenericMotionEvent(e: MotionEvent): Boolean {
        if (e.actionMasked != MotionEvent.ACTION_SCROLL || !e.isFromSource(InputDevice.SOURCE_CLASS_POINTER)) return super.onGenericMotionEvent(e)
        KilimNative.wheel(e.x, e.y, e.getAxisValue(MotionEvent.AXIS_HSCROLL), e.getAxisValue(MotionEvent.AXIS_VSCROLL))
        schedule()
        return true
    }

    fun press(key: Int) { KilimNative.key(key, 0, 0, SystemClock.uptimeMillis()); schedule() }

    override fun onKeyDown(code: Int, e: KeyEvent): Boolean {
        val kind = KilimNative.field(KilimNative.FIELD_KIND)
        val key = Keys.of(code)
        if (code == KeyEvent.KEYCODE_DPAD_CENTER && kind != KilimNative.NO_FIELD) {
            if (e.repeatCount == 0) keyboard(true)
            return true
        }
        val mods = (if (e.isShiftPressed) 1 else 0) or (if (e.isCtrlPressed) 2 else 0) or (if (e.isAltPressed) 4 else 0)
        val taken = key >= 0 && KilimNative.key(key, mods, if (e.repeatCount > 0) 1 else 0, e.eventTime)
        val sign = e.unicodeChar
        if (kind != KilimNative.NO_FIELD && sign >= 32 && sign and Integer.MIN_VALUE == 0 && !e.isCtrlPressed) {
            KilimNative.type(String(Character.toChars(sign)).toByteArray(Charsets.UTF_8))
        }
        schedule()
        return taken || super.onKeyDown(code, e)
    }

    override fun onKeyUp(code: Int, e: KeyEvent): Boolean {
        val key = Keys.of(code)
        if (key == Keys.ENTER) {
            KilimNative.key(key, 0, KilimNative.RELEASED, e.eventTime)
            schedule()
            return true
        }
        return super.onKeyUp(code, e)
    }

    // ------------------------------------------------------------ IME

    override fun onCheckIsTextEditor() = KilimNative.started && KilimNative.field(KilimNative.FIELD_KIND) != KilimNative.NO_FIELD

    override fun onCreateInputConnection(info: EditorInfo): InputConnection? {
        if (!KilimNative.started) return null
        val kind = KilimNative.field(KilimNative.FIELD_KIND)
        if (kind == KilimNative.NO_FIELD) return null
        KilimInput.describe(kind, info)
        return KilimInput(this, kind)
    }

    private var shownFor = KilimNative.NO_FIELD

    fun keyboard(show: Boolean) {
        val manager = context.getSystemService(InputMethodManager::class.java) ?: return
        val kind = KilimNative.field(KilimNative.FIELD_KIND)
        if (show) {
            if (shownFor != kind || !manager.isActive(this)) manager.restartInput(this)
            shownFor = kind
            manager.showSoftInput(this, 0)
        } else if (shownFor != KilimNative.NO_FIELD) {
            shownFor = KilimNative.NO_FIELD
            manager.hideSoftInputFromWindow(windowToken, 0)
        }
    }
}
