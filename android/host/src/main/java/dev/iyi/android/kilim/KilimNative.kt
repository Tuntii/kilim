package dev.iyi.android.kilim

import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Shader
import android.graphics.Typeface
import java.nio.ByteBuffer
import java.lang.ref.WeakReference

/**
 * The door to libkilim.so. The native methods are registered by JNI_OnLoad + RegisterNatives in
 * kilim_android.c, so no Java package name is part of a C symbol. Everything runs on the UI thread:
 * İyi code owns a single-threaded collector and the widget tree is never touched from a worker.
 */
object KilimNative {
    init { System.loadLibrary("kilim") }

    @JvmStatic external fun start(w: Int, h: Int, density: Float, text: Float, mode: Int)
    @JvmStatic external fun surface(w: Int, h: Int, density: Float, text: Float, mode: Int, left: Float, top: Float, right: Float, bottom: Float)
    /** Records a frame if anything changed; returns the number of command words, 0 when the last frame stands. */
    @JvmStatic external fun draw(now: Long): Int
    @JvmStatic external fun copy(into: IntArray, count: Int)
    /** 0: next frame; > 0: in that many ms; -1: wait for an event. */
    @JvmStatic external fun due(now: Long): Int
    @JvmStatic external fun touch(action: Int, x: Float, y: Float, time: Long)
    @JvmStatic external fun wheel(x: Float, y: Float, dx: Float, dy: Float)
    @JvmStatic external fun hover(x: Float, y: Float, inside: Boolean)
    @JvmStatic external fun key(key: Int, mods: Int, repeat: Int, time: Long): Boolean
    @JvmStatic external fun type(text: ByteArray)
    @JvmStatic external fun preedit(text: ByteArray)
    @JvmStatic external fun message(bytes: ByteArray)
    @JvmStatic external fun field(what: Int): Int
    @JvmStatic external fun spoken(): ByteArray
    @JvmStatic external fun spokenAct(id: Int, action: Int, text: ByteArray?): Boolean
    /** Saves the small navigation state as UTF-8 key/value pairs, for Activity recreation / process death. */
    @JvmStatic external fun state(): ByteArray
    @JvmStatic external fun restore(bytes: ByteArray)
    /** Collects garbage when enough has accumulated; called from an idle handler. */
    @JvmStatic external fun idle(): Boolean
    @JvmStatic external fun heap(into: LongArray)
    @JvmStatic external fun machine(): String

    const val FIELD_KIND = 0
    const val FIELD_BACK = 1
    const val FIELD_TOP = 2
    const val FIELD_BOTTOM = 3
    const val NO_FIELD = 0
    const val PLAIN = 1
    const val SECRET = 2
    const val SEARCH = 3
    const val LAST = 4
    const val RELEASED = 2

    @Volatile var started = false
    @Volatile internal var wakeView: WeakReference<KilimView>? = null
    /** Posts to the UI thread; does not enter the single-threaded managed runtime here. */
    @JvmStatic fun wake() {
        val view = wakeView?.get() ?: return
        view.post { view.schedule() }
    }
    /** The app behind the interface; set before [start]. */
    var host: KilimHost? = null

    // ------------------------------------------------------------ what İyi asks for (JNI callbacks)

    internal val fonts = ArrayList<Paint>()
    internal val texts = ArrayList<String>()
    internal val pictures = ArrayList<Tile?>()

    private val faces by lazy {
        val regular = Typeface.create("sans-serif", Typeface.NORMAL)
        val regularBold = Typeface.create("sans-serif", Typeface.BOLD)
        val medium = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        val mediumBold = Typeface.create("sans-serif", Typeface.BOLD)
        val display = Typeface.create("sans-serif-condensed", Typeface.NORMAL)
        val displayBold = Typeface.create("sans-serif-condensed", Typeface.BOLD)
        arrayOf(
            regular to regularBold,
            regular to regularBold,
            medium to mediumBold,
            display to displayBold,
        )
    }

    /** Called once before the first frame; faces are Android system families, no bundled asset. */
    fun load() {
        fonts.clear()
        texts.clear()
        pictures.clear()
        faces.size
    }

    @JvmStatic fun font(number: Int, pixels: Float, bold: Boolean, italic: Boolean, face: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG or Paint.SUBPIXEL_TEXT_FLAG)
        p.textSize = pixels
        p.typeface = faces.getOrElse(face) { faces[0] }.let { if (bold) it.second else it.first }
        if (italic) p.textSkewX = -.21f
        while (fonts.size <= number) fonts.add(p)
        fonts[number] = p
    }

    @JvmStatic fun ascent(font: Int): Float = -fonts[font].fontMetrics.ascent
    @JvmStatic fun descent(font: Int): Float = fonts[font].fontMetrics.descent
    @JvmStatic fun text(number: Int, text: String) { if (number == texts.size) texts.add(text) else texts[number] = text }
    @JvmStatic fun width(text: Int, font: Int): Float = fonts[font].measureText(texts[text])

    @JvmStatic fun image(number: Int, w: Int, h: Int, pixels: ByteBuffer) {
        while (pictures.size <= number) pictures.add(null)
        val bitmap = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        bitmap.copyPixelsFromBuffer(pixels)
        pictures[number] = Tile(bitmap)
    }

    @JvmStatic fun forget(number: Int) { if (number < pictures.size) pictures[number] = null }

    @JvmStatic fun send(bytes: ByteArray) { host?.command(bytes) }
    @JvmStatic fun ask(bytes: ByteArray): ByteArray = host?.ask(bytes) ?: ByteArray(0)
}

internal class Tile(val bitmap: Bitmap) {
    private val shader by lazy(LazyThreadSafetyMode.NONE) { BitmapShader(bitmap, Shader.TileMode.CLAMP, Shader.TileMode.CLAMP) }
    private val scale = Matrix()
    private var width = 0f
    private var height = 0f

    fun paint(w: Float, h: Float): Shader {
        if (w != width || h != height) {
            width = w; height = h
            scale.setScale(w / bitmap.width, h / bitmap.height)
            shader.setLocalMatrix(scale)
        }
        return shader
    }
}
