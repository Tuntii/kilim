package dev.iyi.android.kilim

import android.text.InputType
import android.view.KeyEvent
import android.view.inputmethod.BaseInputConnection
import android.view.inputmethod.EditorInfo

/**
 * IME bridge for the focused Kilim text field. The field keeps the text; the keyboard only
 * composes a word in its own buffer until commit. UTF-8 bytes are sent to the İyi side.
 */
internal class KilimInput(private val view: KilimView, private val kind: Int) : BaseInputConnection(view, false) {
    private var composing = ""

    override fun commitText(text: CharSequence, at: Int): Boolean {
        compose("")
        if (text.isNotEmpty()) KilimNative.type(text.toString().toByteArray(Charsets.UTF_8))
        view.schedule()
        return true
    }

    override fun setComposingText(text: CharSequence, at: Int): Boolean {
        compose(text.toString()); view.schedule(); return true
    }

    override fun setComposingRegion(start: Int, end: Int) = false

    override fun finishComposingText(): Boolean {
        val s = composing
        compose("")
        if (s.isNotEmpty()) KilimNative.type(s.toByteArray(Charsets.UTF_8))
        view.schedule()
        return true
    }

    private fun compose(s: String) {
        if (s != composing) {
            composing = s
            KilimNative.preedit(s.toByteArray(Charsets.UTF_8))
        }
    }

    override fun deleteSurroundingText(before: Int, after: Int): Boolean {
        repeat(before) { view.press(BACKSPACE) }
        repeat(after) { view.press(DELETE) }
        return true
    }

    override fun sendKeyEvent(e: KeyEvent): Boolean { view.dispatchKeyEvent(e); return true }

    override fun performEditorAction(action: Int): Boolean {
        finishComposingText()
        when (action) {
            EditorInfo.IME_ACTION_NEXT -> view.press(TAB)
            else -> { view.keyboard(false); view.press(Keys.ENTER) }
        }
        return true
    }

    companion object {
        private const val TAB = 0
        private const val BACKSPACE = 3
        private const val DELETE = 4

        fun describe(kind: Int, info: EditorInfo) {
            info.inputType = InputType.TYPE_CLASS_TEXT or when (kind) {
                KilimNative.SECRET -> InputType.TYPE_TEXT_VARIATION_PASSWORD
                KilimNative.SEARCH -> InputType.TYPE_TEXT_VARIATION_FILTER or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
                else -> InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            }
            info.imeOptions = EditorInfo.IME_FLAG_NO_EXTRACT_UI or EditorInfo.IME_FLAG_NO_FULLSCREEN or
                (when (kind) {
                    KilimNative.SEARCH -> EditorInfo.IME_ACTION_SEARCH
                    KilimNative.SECRET, KilimNative.LAST -> EditorInfo.IME_ACTION_GO
                    else -> EditorInfo.IME_ACTION_NEXT
                })
        }
    }
}
