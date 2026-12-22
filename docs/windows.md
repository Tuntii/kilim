# Windows, timers and threads

## The window

```iyi
win = Kilim.window("Notes", 800, 600, root)
win.run
```

`Kilim.window(title, width, height, root)` opens a window around the root
widget; `run` waits for and handles events until the window is closed, then
closes it. Everything happens on this one UI thread: event handlers, timers
and inbox handlers all run there and may change any widget. kilim redraws only
when something changed, so an idle window uses no CPU.

`win.ui` is the window's `Ui`, which the dialog API and focus calls take
(`Kilim.confirm(win.ui, ...)`, `win.ui.focus(widget)`).

## Keyboard shortcuts

```iyi
win.shortcut(Key::N) { new_note }                    # Ctrl+N, or Cmd+N on macOS
win.shortcut(Key::S, shift: true) { save_as }        # Ctrl/Cmd+Shift+S
win.shortcut(Key::Delete, primary: false) { delete_selected }
```

A shortcut runs before the focused widget sees the key. With `primary: false`
(a plain key such as Delete) it applies only while no text field is focused,
so typing is never taken over. `Key` is `Kilim::Event::Key`; for the short
name, import `github.com/tuntii/kilim/kilim/event::{Key}`. Shortcuts do not
fire while a modal dialog or a context menu is open.

`Kilim.keys(Key::S, shift: true)` is the shortcut as text, "Ctrl+Shift+S" or
"⇧⌘S", for a [menu's row](widgets.md#context-menu).

## Timers

```iyi
id = win.every(5000) { refresh }     # every five seconds
win.after(300) { hide_hint }         # once, 300 ms from now
win.cancel_timer(id)
```

Both return an id for `cancel_timer`. The loop sleeps until the next timer is
due, and the block runs on the UI thread, so it may change widgets.

## Background work: the inbox

Slow work (a network sync, a file scan) runs in a task of its own and hands
its result to the UI through an inbox:

```iyi
results = win.inbox(String) { |r| label.text = r; nil }   # handler: UI thread
group do |g|
  g.spawn(unit: :new) { results.send(scan_files) }       # another thread
  win.run
end
```

`send` wakes the loop, which passes each value to the handler, in send order.
`send` is the only kilim call allowed from another thread: such a task cannot
touch the window or its widgets (the compiler refuses it), only the inbox. Sent
values must be `Share`: strings, numbers, `Share` structs, and kilim's `Image`.
After the window closes, sends are dropped.

On Intel Macs iyi 0.22.0 has no `group` or `spawn`, so there an app cannot send
from another thread.

## Hidden windows and tray apps

```iyi
win = Kilim.window("Agent", 400, 300, root, show: false)
win.show
win.hide
win.visible?
```

`show: false` opens the window hidden, and `show`, `hide` and `visible?` change
and read that while the loop keeps running, for an app that lives in the tray
or starts with the system. A window started hidden on Windows creates no
Direct3D device until it is first shown.

On Windows, a hook sees every window message before kilim does; returning
`true` marks it handled:

```iyi
WM_CLOSE = 0x0010_u32

win.hook = ->(msg : UInt32, wp : UInt64, lp : Int64) do
  if msg == WM_CLOSE
    win.hide   # the close button hides the window instead of quitting
    true
  else
    false
  end
end
```

Use it for what kilim has no API for: a tray icon's callback message,
`WM_CLOSE` to hide instead of quit, `TaskbarCreated`, `WM_SETTINGCHANGE`. The
raw handles are there too (`win.handle`), for calls kilim does not bind.

## See-through windows

```iyi
win = Kilim.window("Now playing", 360, 96, pill, transparent: true)
```

- **What it is.** A see-through window has no frame, and each frame starts fully
  transparent. What the widgets draw shows on top of whatever is behind the
  window: rounded corners, translucent backgrounds, anti-aliased edges and
  shadows all blend with the desktop. The pointer passes through pixels
  nothing painted.
- **Use.** Floating pills, notifications and overlays. Give the root a
  background with a `radius`, and leave room around it for a `shadow`.
- **Moving and showing it.** The window has no title bar, so the app moves it:
  through `win.handle` on Windows. To keep it from taking the focus or a taskbar
  button, set the extended styles you want there. Keep `WS_EX_LAYERED`, which
  makes it see-through.
- **Platforms.** On Windows it is a layered window that Direct2D draws into, with
  per-pixel alpha. On macOS, X11 and SDL the window is opaque for now, and a
  debug build says so on stderr.

## Light and dark

`win.palette = DARK` and `win.system_dark?`: see
[Theming](theming.md).
