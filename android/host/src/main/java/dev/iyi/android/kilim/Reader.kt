package dev.iyi.android.kilim

import android.content.Context
import android.graphics.Rect
import android.os.Bundle
import android.view.View
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityManager
import androidx.core.view.accessibility.AccessibilityEventCompat
import androidx.core.view.accessibility.AccessibilityNodeInfoCompat
import androidx.core.view.accessibility.AccessibilityNodeInfoCompat.AccessibilityActionCompat
import androidx.core.view.accessibility.AccessibilityNodeProviderCompat
import androidx.customview.widget.ExploreByTouchHelper

/**
 * Accessibility tree for the drawing: every button, field, text and row the İyi UI names
 * becomes a virtual node that TalkBack can focus, click, edit and scroll. Frames that change
 * nothing readable are ignored; while a reader is active the tree is compared at most a few
 * times per second.
 */
internal class Reader(private val view: KilimView) : ExploreByTouchHelper(view) {
    private class Node(val id: Int, val role: String, val box: Rect, val flags: Int, val name: String, val value: String)

    private val manager = view.context.getSystemService(Context.ACCESSIBILITY_SERVICE) as AccessibilityManager
    private var nodes: List<Node> = emptyList()
    private var raw = ByteArray(0)
    private var stale = true
    private var pending = false

    fun changed() {
        stale = true
        if (pending || !manager.isEnabled) return
        pending = true
        view.postDelayed({ pending = false; compare() }, 90)
    }

    private fun compare() {
        if (!KilimNative.started || !manager.isEnabled) return
        val before = raw
        val known = nodes
        val now = all()
        if (raw.contentEquals(before)) return
        invalidateRoot()
        val focus = focus()
        if (focus != null && known.none { it.id == focus.id && it.flags and FOCUSED != 0 }) {
            sendEventForVirtualView(focus.id, AccessibilityEvent.TYPE_VIEW_FOCUSED)
        }
        for (n in now) if (n.flags and SAYS != 0 && known.none { it.id == n.id && it.name == n.name }) {
            invalidateVirtualView(n.id, AccessibilityEventCompat.CONTENT_CHANGE_TYPE_TEXT)
        }
    }

    private fun all(): List<Node> {
        if (!stale || !KilimNative.started) return nodes
        stale = false
        raw = KilimNative.spoken()
        nodes = String(raw, Charsets.UTF_8).split('\u001E').filter { it.isNotEmpty() }.mapNotNull { r ->
            val f = r.split('\u001F')
            if (f.size < 9) null else Node(f[0].toInt(), f[1], Rect(f[2].toInt(), f[3].toInt(), f[4].toInt(), f[5].toInt()),
                f[6].toInt(), f[7], f[8])
        }
        return nodes
    }

    private val provider by lazy {
        val inner = super@Reader.getAccessibilityNodeProvider(view)!!
        object : AccessibilityNodeProviderCompat() {
            override fun createAccessibilityNodeInfo(id: Int) = inner.createAccessibilityNodeInfo(id)?.also {
                if (id != HOST_VIEW_ID) it.isFocused = id == focus()?.id
            }
            override fun findFocus(kind: Int) = if (kind == AccessibilityNodeInfoCompat.FOCUS_INPUT) focus()?.let { createAccessibilityNodeInfo(it.id) } else inner.findFocus(kind)
            override fun performAction(id: Int, action: Int, arguments: Bundle?) = inner.performAction(id, action, arguments)
        }
    }

    private fun focus() = all().firstOrNull { it.flags and FOCUSED != 0 }

    override fun getAccessibilityNodeProvider(host: View): AccessibilityNodeProviderCompat = provider
    override fun getVirtualViewAt(x: Float, y: Float): Int = all().lastOrNull { it.box.contains(x.toInt(), y.toInt()) }?.id ?: HOST_ID
    override fun getVisibleVirtualViews(ids: MutableList<Int>) { all().forEach { ids.add(it.id) } }

    override fun onPopulateNodeForVirtualView(id: Int, node: AccessibilityNodeInfoCompat) {
        val n = all().firstOrNull { it.id == id }
        if (n == null) { node.contentDescription = ""; node.setBoundsInParent(Rect(0, 0, 1, 1)); return }
        @Suppress("DEPRECATION") node.setBoundsInParent(if (n.box.isEmpty) Rect(0, 0, 1, 1) else n.box)
        node.className = when (n.role) {
            "button", "row", "tab", "menu" -> "android.widget.Button"
            "check" -> "android.widget.Switch"
            "edit" -> "android.widget.EditText"
            "slider" -> "android.widget.SeekBar"
            "image" -> "android.widget.ImageView"
            else -> "android.widget.TextView"
        }
        if (n.role == "edit") {
            node.text = n.value.ifEmpty { n.name }
            node.hintText = n.name
            node.isEditable = true
            node.addAction(AccessibilityActionCompat.ACTION_SET_TEXT)
        } else node.contentDescription = n.name
        if (n.role != "edit" && n.value.isNotEmpty()) node.stateDescription = n.value
        if (n.flags and SAYS != 0) node.liveRegion = View.ACCESSIBILITY_LIVE_REGION_POLITE
        node.isEnabled = n.flags and DISABLED == 0
        node.isPassword = n.flags and SECRET != 0
        if (n.role == "check") { node.isCheckable = true; node.isChecked = n.flags and ON != 0 } else if (n.flags and ON != 0) node.isSelected = true
        if (n.role != "text" && n.role != "image" && node.isEnabled) {
            node.isClickable = true
            node.addAction(AccessibilityActionCompat.ACTION_CLICK)
        }
        if (n.flags and HOLDS != 0) {
            node.isLongClickable = true
            node.addAction(AccessibilityActionCompat(AccessibilityNodeInfoCompat.ACTION_LONG_CLICK, "Hold"))
        }
        if (n.role == "slider") {
            node.addAction(AccessibilityActionCompat.ACTION_SCROLL_FORWARD)
            node.addAction(AccessibilityActionCompat.ACTION_SCROLL_BACKWARD)
        }
        if (n.role == "row") {
            node.isScrollable = false
            node.addAction(AccessibilityActionCompat.ACTION_SCROLL_FORWARD)
            node.addAction(AccessibilityActionCompat.ACTION_SCROLL_BACKWARD)
        }
    }

    override fun onPerformActionForVirtualView(id: Int, action: Int, arguments: Bundle?): Boolean {
        val what = when (action) {
            AccessibilityNodeInfoCompat.ACTION_CLICK -> 1
            AccessibilityNodeInfoCompat.ACTION_LONG_CLICK -> 2
            AccessibilityNodeInfoCompat.ACTION_SET_TEXT -> 3
            AccessibilityNodeInfoCompat.ACTION_SCROLL_FORWARD -> 4
            AccessibilityNodeInfoCompat.ACTION_SCROLL_BACKWARD -> 5
            else -> return false
        }
        val text = arguments?.getCharSequence(AccessibilityNodeInfoCompat.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE)?.toString()?.toByteArray(Charsets.UTF_8)
        val done = KilimNative.spokenAct(id, what, text)
        stale = true
        view.schedule()
        invalidateVirtualView(id)
        if (done && what == 1) {
            sendEventForVirtualView(id, AccessibilityEvent.TYPE_VIEW_CLICKED)
            if (all().any { it.id == id && it.role == "edit" }) view.keyboard(true)
        }
        return done
    }

    private companion object {
        const val FOCUSED = 2
        const val ON = 4
        const val DISABLED = 8
        const val SECRET = 16
        const val HOLDS = 32
        const val SAYS = 64
    }
}
