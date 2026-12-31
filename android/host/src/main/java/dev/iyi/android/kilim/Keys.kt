package dev.iyi.android.kilim

import android.view.KeyEvent

/** Android key codes mapped to kilim/event Key order. */
object Keys {
    const val ENTER = 1
    const val BACK = 67

    private val named = mapOf(
        KeyEvent.KEYCODE_TAB to 0, KeyEvent.KEYCODE_ENTER to ENTER, KeyEvent.KEYCODE_NUMPAD_ENTER to ENTER,
        KeyEvent.KEYCODE_DPAD_CENTER to ENTER, KeyEvent.KEYCODE_BUTTON_A to ENTER,
        KeyEvent.KEYCODE_SPACE to 2, KeyEvent.KEYCODE_DEL to 3, KeyEvent.KEYCODE_FORWARD_DEL to 4,
        KeyEvent.KEYCODE_DPAD_LEFT to 5, KeyEvent.KEYCODE_DPAD_RIGHT to 6,
        KeyEvent.KEYCODE_MOVE_HOME to 7, KeyEvent.KEYCODE_MOVE_END to 8, KeyEvent.KEYCODE_ESCAPE to 9,
        KeyEvent.KEYCODE_DPAD_UP to 10, KeyEvent.KEYCODE_DPAD_DOWN to 11,
        KeyEvent.KEYCODE_PAGE_UP to 12, KeyEvent.KEYCODE_PAGE_DOWN to 13,
        KeyEvent.KEYCODE_BACK to BACK, KeyEvent.KEYCODE_BUTTON_B to BACK,
        KeyEvent.KEYCODE_MEDIA_PLAY to 68, KeyEvent.KEYCODE_MEDIA_PAUSE to 69,
        KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE to 70, KeyEvent.KEYCODE_HEADSETHOOK to 70,
        KeyEvent.KEYCODE_MEDIA_STOP to 71, KeyEvent.KEYCODE_MEDIA_REWIND to 72,
        KeyEvent.KEYCODE_MEDIA_FAST_FORWARD to 73, KeyEvent.KEYCODE_MEDIA_NEXT to 74,
        KeyEvent.KEYCODE_MEDIA_PREVIOUS to 75, KeyEvent.KEYCODE_CHANNEL_UP to 76,
        KeyEvent.KEYCODE_CHANNEL_DOWN to 77, KeyEvent.KEYCODE_LAST_CHANNEL to 78,
        KeyEvent.KEYCODE_GUIDE to 79, KeyEvent.KEYCODE_INFO to 80, KeyEvent.KEYCODE_SEARCH to 81,
        KeyEvent.KEYCODE_CAPTIONS to 82, KeyEvent.KEYCODE_VOLUME_MUTE to 83, KeyEvent.KEYCODE_MUTE to 83,
        KeyEvent.KEYCODE_BOOKMARK to 84, KeyEvent.KEYCODE_PROG_RED to 85,
        KeyEvent.KEYCODE_PROG_GREEN to 86, KeyEvent.KEYCODE_PROG_YELLOW to 87, KeyEvent.KEYCODE_PROG_BLUE to 88,
    )

    fun of(code: Int): Int = named[code] ?: when (code) {
        in KeyEvent.KEYCODE_A..KeyEvent.KEYCODE_Z -> 14 + code - KeyEvent.KEYCODE_A
        in KeyEvent.KEYCODE_0..KeyEvent.KEYCODE_9 -> 40 + code - KeyEvent.KEYCODE_0
        in KeyEvent.KEYCODE_NUMPAD_0..KeyEvent.KEYCODE_NUMPAD_9 -> 40 + code - KeyEvent.KEYCODE_NUMPAD_0
        else -> -1
    }
}
