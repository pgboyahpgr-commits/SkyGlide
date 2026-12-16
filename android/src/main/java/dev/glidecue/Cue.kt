package dev.glidecue

import android.accessibilityservice.AccessibilityService
import android.app.KeyguardManager
import android.content.Intent
import android.graphics.PixelFormat
import android.graphics.Rect
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.Gravity
import android.view.MotionEvent
import android.view.ViewConfiguration
import android.view.View
import android.view.WindowManager
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo as Node
import android.widget.ImageButton
import android.widget.Toast
import java.lang.ref.WeakReference

class Cue : AccessibilityService() {
    companion object {
        private var service = WeakReference<Cue>(null)
        val active: Cue? get() = service.get()
    }

    private val manager by lazy { getSystemService(WindowManager::class.java) }
    private val handler = Handler(Looper.getMainLooper())
    private var button: View? = null
    private var highlight: View? = null
    private var session = java.security.SecureRandom().nextLong()
    private var started = 0L
    private var app = ""
    private var windowId = -1
    private fun locked() = getSystemService(KeyguardManager::class.java).isDeviceLocked
    private fun message(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()

    private fun layout(w: Int, h: Int) = WindowManager.LayoutParams(
        w, h, WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
        WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
        PixelFormat.TRANSLUCENT
    )

    internal fun refreshAvatar() {
        val icon = button as? ImageButton ?: return
        icon.setImageResource(avatar().drawable)
        icon.scaleX = .84f
        icon.scaleY = .84f
        icon.animate().scaleX(1f).scaleY(1f).setDuration(200).start()
    }

    private fun enableDrag(icon: ImageButton, params: WindowManager.LayoutParams) {
        val slop = ViewConfiguration.get(this).scaledTouchSlop
        var downX = 0f
        var downY = 0f
        var initialX = 0
        var initialY = 0
        var dragging = false
        icon.setOnTouchListener { view, event ->
            val dx = event.rawX - downX
            val dy = event.rawY - downY
            when (event.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    dragging = false
                    downX = event.rawX
                    downY = event.rawY
                    initialX = params.x
                    initialY = params.y
                }
                MotionEvent.ACTION_MOVE -> {
                    if (!dragging && dx * dx + dy * dy > slop * slop) {
                        dragging = true
                        view.cancelLongPress()
                        view.isPressed = false
                    }
                    if (dragging && view.isAttachedToWindow) {
                        val screen = resources.displayMetrics
                        val limit = ((screen.heightPixels - view.height) / 2).coerceAtLeast(0)
                        val sign = if (view.layoutDirection == View.LAYOUT_DIRECTION_RTL) 1 else -1
                        params.x = (initialX + sign * dx.toInt()).coerceIn(0, (screen.widthPixels - view.width).coerceAtLeast(0))
                        params.y = (initialY + dy.toInt()).coerceIn(-limit, limit)
                        manager.updateViewLayout(icon, params)
                    }
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    if (dragging) {
                        val cancel = MotionEvent.obtain(event)
                        cancel.action = MotionEvent.ACTION_CANCEL
                        view.onTouchEvent(cancel)
                        cancel.recycle()
                    }
                }
            }
            dragging
        }
    }

    override fun onServiceConnected() {
        service = WeakReference(this)
        if (button != null) return
        button = ImageButton(this).apply {
            setImageResource(avatar().drawable)
            contentDescription = "Review a SkyGlide command"
            setBackgroundColor(0)
            setOnClickListener { begin() }
            setOnLongClickListener { disableSelf(); true }
            val params = layout(-2, -2).apply { gravity = Gravity.END or Gravity.CENTER_VERTICAL }
            enableDrag(this, params)
            manager.addView(this, params)
        }
    }

    private fun begin() {
        cancel()
        val root = rootInActiveWindow ?: return
        val pkg = root.packageName?.toString() ?: return
        if (locked() || pkg == packageName || root.findFocus(Node.FOCUS_INPUT)?.isPassword == true) {
            message("Choose an unlocked app without a focused password field.")
            return
        }
        app = pkg
        windowId = root.windowId
        started = SystemClock.elapsedRealtime()
        startActivity(Intent(this, Request::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK
            putExtra("session", session)
            putExtra("package", app)
        })
    }

    fun allow(id: Long, command: Command) {
        if (id != session || locked() || SystemClock.elapsedRealtime() - started > 60_000) {
            message("Review expired. Tap your companion again.")
            return
        }
        val token = ++session
        val deadline = SystemClock.elapsedRealtime() + 1500
        fun resume() {
            if (token != session || active !== this || locked()) return
            val root = rootInActiveWindow
            if (SystemClock.elapsedRealtime() >= deadline) {
                message("Could not return to the original window.")
            } else if (root == null || root.packageName?.toString() == packageName) {
                handler.postDelayed({ resume() }, 80)
            } else if (root.packageName?.toString() != app || root.windowId != windowId ||
                    root.findFocus(Node.FOCUS_INPUT)?.isPassword == true) {
                message("The app or focused field changed. Action cancelled.")
            } else if (!perform(command, root)) {
                message("No unique, available target. Try the exact label.")
            }
        }
        handler.postDelayed({ resume() }, 150)
    }

    private fun perform(command: Command, root: Node): Boolean {
        when (command.verb) {
            "home" -> return performGlobalAction(GLOBAL_ACTION_HOME)
            "back" -> return performGlobalAction(GLOBAL_ACTION_BACK)
            "recent" -> return performGlobalAction(GLOBAL_ACTION_RECENTS)
            "notifications" -> return performGlobalAction(GLOBAL_ACTION_NOTIFICATIONS)
        }
        val scrolling = command.verb == "down" || command.verb == "up"
        var budget = 450
        val matches = mutableListOf<Node>()
        fun visit(node: Node, depth: Int) {
            if (--budget < 0 || depth > 32) { budget = -1; return }
            if (node.isPassword || node.packageName?.toString() != app) return
            if (node.isVisibleToUser && node.isEnabled) {
                if (if (scrolling) node.isScrollable else
                    listOf(node.text, node.contentDescription).any { it?.toString()?.equals(command.label, true) == true }
                ) matches.add(node)
            }
            for (i in 0 until node.childCount) {
                if (budget <= 0 || matches.size > 1 || i > 450) { budget = -1; return }
                val child = node.getChild(i) ?: continue
                visit(child, depth + 1)
            }
        }
        visit(root, 0)
        var target = matches.singleOrNull() ?: return false
        if (budget <= 0 || locked() || !target.refresh() || target.isPassword) return false
        if (command.verb == "find") {
            val bounds = Rect().also(target::getBoundsInScreen)
            if (bounds.isEmpty) return false
            showHighlight(bounds)
            return true
        }
        if (!scrolling) {
            var parents = 3
            while (!target.isClickable && parents-- > 0) target = target.parent ?: return false
            if (!target.isClickable) return false
        }
        if (!target.isEnabled || target.isPassword || !target.isVisibleToUser ||
            target.windowId != windowId || target.packageName?.toString() != app ||
            rootInActiveWindow?.windowId != windowId || locked()) return false
        return target.performAction(when (command.verb) {
            "down" -> Node.ACTION_SCROLL_FORWARD
            "up" -> Node.ACTION_SCROLL_BACKWARD
            "tap" -> Node.ACTION_CLICK
            else -> return false
        })
    }

    private fun showHighlight(bounds: Rect) {
        val ring = View(this).apply {
            background = GradientDrawable().apply {
                setStroke(6, 0xff59ecc7.toInt())
                cornerRadius = 22f
                setColor(0x2459ecc7)
            }
        }
        highlight = ring
        manager.addView(ring, layout(bounds.width(), bounds.height()).apply {
            // Accessibility screen bounds use physical coordinates in every locale.
            gravity = Gravity.TOP or Gravity.LEFT
            flags = flags or WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN
            x = bounds.left
            y = bounds.top
        })
        handler.postDelayed({ clearHighlight() }, 2800)
    }
    private fun clearHighlight() {
        highlight?.let { manager.removeView(it) }
        highlight = null
    }
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {
        if (highlight != null && event?.windowId != windowId) clearHighlight()
        if (locked()) cancel()
    }
    private fun cancel() {
        session++
        handler.removeCallbacksAndMessages(null)
        clearHighlight()
    }
    override fun onInterrupt() = cancel()
    override fun onDestroy() {
        cancel()
        if (active === this) service.clear()
        button?.let { manager.removeView(it) }
        button = null
        super.onDestroy()
    }
}
