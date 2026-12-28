# Windows, timers and threads

## The window

```iyi
win = Kilim.window("Notes", 800, 600, root)
win.run
```

`Kilim.window(title, width, height, root)` opens a window around the root
widget; `run` waits for and handles events until the window is closed, then
closes it. Everything happens on the one UI thread: event handlers, timers
and inbox handlers all run there and may change any widget. kilim redraws only
when something changed, so an idle window uses no CPU.

`win.ui` is the window's `Ui`, which the dialog API and focus calls take
(`Kilim.confirm(win.ui, ...)`, `win.ui.focus(widget)`).

A Linux desktop tells apps apart by a name that their windows carry (`WM_CLASS`), and
finds an app's `.desktop` file, with its icon, by it. It is the program's file name: a
program `notes` goes with `notes.desktop`. For another one, say
`Kilim.window("Notes", 800, 600, root, app_id: "org.example.notes")`.

## Several windows

```iyi
win = Kilim.window("Notes", 760, 480, root)
settings = Kilim.window("Settings", 360, 300, form)
win.run        # both work; returns once win has closed
```

`run` looks after every window that is open, and a window may be opened at any time, from a
button's handler too. Closing `settings` closes only that one; `run` returns when the window it
was called on closes, whatever else is open. For windows that are equals, call it on each:
`win.run`, then `settings.run`, which goes on with what is left, or returns at once if that
window has closed already.

A handler may change the widgets of any window. Focus, shortcuts, palette, stylesheet, timers,
inboxes and dialogs belong to one window: a `Kilim.confirm` in one leaves the others usable.

`close` in a handler closes the window once the handler and the others of that moment have run.
To keep a settings window for the next time, hide it:
`settings.on_close { settings.hide; false }`. The app ends with `win` all the same.

On macOS, Cmd+Q closes every window; if the `on_close` of one says no, all of them stay.

## Icon, title and kind of window

```iyi
img = Kilim::Image::Image.from_png(File.read("icon.png"))
win.icon = img if img
win.title = "Notes (3)"
win.on_top = true                    # above other apps' windows; win.on_top? reads it
win.min_size = {480, 320}            # the inside, in logical units
```

- **`icon`** takes an [image](images.md); a square one of 256 pixels is enough. Windows shows
  it in the title bar, the taskbar and Alt+Tab, Linux in the taskbar and the window list,
  where a desktop that knows the app's `.desktop` file may show that one's. macOS has no icon
  for a window: there it is the app's, in the Dock, while the app runs.
- **`min_size`** holds for the user's hand and for `resize`. A window that is smaller grows.

What a window is for is said as it is made:

```iyi
Kilim.window("Now playing", 360, 96, pill, frame: false, taskbar: false, focus: false)
```

- **`frame: false`**: no title bar and no borders. The user can neither move nor size it, so
  the app places it with `move`: on Windows it opens in the corner of the screen. On macOS
  it has no full screen.
- **`taskbar: false`**: no button in the taskbar. On Windows such a window with a frame has a
  narrow title bar, without the buttons that minimize and maximize. On macOS it changes
  nothing: the Dock shows apps, not windows.
- **`focus: false`**: neither showing the window nor a click in it takes the keyboard from
  the window the user is in. Buttons work; text fields get no keys. For what shows itself
  while the user does something else. On Windows `maximize` and full screen still take it.

On Linux the window manager is asked for all of these, and a few do not listen.

## Closing

`win.close` closes the window from code; called in a handler, say a Quit
button's, it ends `run`, and after a `close` before it `run` returns at once.
When the user closes the window, `on_close` can stop it:

```iyi
win.on_close do
  next true if saved
  Kilim.confirm(win.ui, "Close without saving?", "Your changes will be lost.", "Close") { win.close }
  false   # stay open; the dialog decides
end
```

The block returns `true` to let the window close and `false` to keep it. It is
asked for the close button, Alt+F4, Cmd+Q and a window manager's close, but not
for `win.close`, when the user signs out, or for Quit in the macOS Dock. For those there is
`on_end`, the last moment to save. It cannot keep the program running, so ask nothing there:

```iyi
win.on_end { save_draft }
```

On Linux it runs for SIGTERM, which a session sends as it ends. With several windows, each
one's block runs.

To hide the window instead of closing it: `win.on_close { win.hide; false }`.

## Size and place

```iyi
win.size                    # {800, 600}: the inside, in logical units
win.position                # {120, 90}: the top left corner on the desktop
win.resize(1000, 700)
win.move(40, 40)
win.maximize
win.maximized?
win.fullscreen = true       # false brings the window back as it was
win.fullscreen?
win.on_resize { |w, h| sidebar.visible = w > 700 }
```

An app that opens where it was closed keeps `position`, `size` and `maximized?`, and gives
them back in this order: `move`, `resize`, `maximize`. Keep the first two only while
`maximized?` and `fullscreen?` are false.

`position` and `move` count in the system's own units, which are the same on every screen:
pixels on Windows and Linux, points on macOS. On Windows a `move` to a screen that is gone
does nothing. `resize` and `move` do nothing either while the window is maximized or full
screen. `maximize` shows a hidden window.

On Linux the window manager decides: what was asked for is there only once it has answered,
some steps of the loop later, and Wayland's stand-in for X11 may not say or change the place.

## Keyboard shortcuts

```iyi
win.shortcut(Key::N) { new_note }                    # Ctrl+N, or Cmd+N on macOS
win.shortcut(Key::S, shift: true) { save_as }        # Ctrl/Cmd+Shift+S
win.shortcut(Key::Delete, primary: false) { delete_selected }
win.shortcut(Key::F5, primary: false) { reload }
win.shortcut(Key::Left, primary: false, alt: true) { go_back }  # Alt+Left, or Option+Left
win.shortcut(Key::Plus) { zoom_in }                  # also Key::Minus, Key::Comma, Key::D0 to D9
```

A shortcut runs before the focused widget sees the key. With `primary: false`
(a plain key such as Delete) it applies only while no text field is focused,
so typing is never taken over. F1 to F12, and Alt on Windows and Linux, type nothing and
work there too. A key pressed with Alt runs only a shortcut with `alt: true`; widgets do
not see it. On macOS Option types signs and moves by words, so there widgets do. `Key` is `Kilim::Event::Key`; for the short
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
Thousands of values do not hold up the window: after a few milliseconds of them
it takes input, runs timers and draws, then goes on with the next.
`send` is the only kilim call allowed from another thread: such a task cannot
touch the window or its widgets (the compiler refuses it), only the inbox. Sent
values must be `Share`: strings, numbers, `Share` structs, and kilim's `Image`.

After the window closes, `send` drops the value and answers `false`. `group` waits
for its tasks, so one that goes on and on has to end then, or the program goes on
without a window:

```iyi
group do |g|
  g.spawn(unit: :new) do
    while results.send(read_sensor)
      sleep(1000)
    end
  end
  win.run
end
```

A task that waits long between two sends learns of it late. If nothing is lost when
it stops half way, write `break` after `win.run`: that leaves the group and cancels
its tasks, in the middle of a `sleep` too.

On Intel Macs iyi 0.22.0 has no `group` or `spawn`, so there an app cannot send
from another thread.

## File dialogs

```iyi
win.open_file(types: {"Images" => ["png", "jpg"], "All files" => ["*"]}) { |path| load(path) }
win.open_files { |paths| paths.each { |p| add(p) } }
win.save_file("notes.txt", types: {"Text" => ["txt"]}) { |path| save(path) }
win.open_folder(title: "Export to", folder: last_folder) { |path| export(path) }
```

These are the system's own dialogs. Each call returns at once; the block runs on
the UI thread with the full path when the user has picked, and not at all when
they cancel. While a dialog is open the window takes no input, but its timers,
its inboxes and drawing go on. Only one can be open: another call does nothing.

- **`types`** fills the type menu: a name, and its extensions without the dot.
  `"*"` is every file. macOS shows no names and allows all the extensions
  together.
- **`folder`** is the full path to start in. Without it, or when it is gone, the
  system picks.
- **`title`** replaces the dialog's own. macOS shows it above the files.
- **Saving** asks before a file is overwritten. A name typed without an
  extension gets its type's, unless that is a file the user was not asked about.

On Linux kilim asks xdg-desktop-portal, which most desktops have, then zenity or
kdialog. Without any of them the block does not run and stderr says why.

## The clipboard

Text fields copy and paste by themselves. For a "Copy link" button:

```iyi
win.ui.clipboard.set(link)      # false if the system did not take it
text = win.ui.clipboard.get     # "" when there is no text on it
```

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

### A tray icon

```iyi
import kilim/tray::{Tray, TrayItem}

lines = -> { [TrayItem.new("3 jobs done"), TrayItem.separator, TrayItem.new("Open", 1), TrayItem.new("Quit", 2)] }

win.tray = Tray.new(picture, "Agent", lines, ->(id : Int32) do
  win.show if id == 1
  win.close if id == 2
  nil
end)
```

- **Where.** The notification area on Windows, the menu bar on macOS, and the panel of a
  Linux desktop that takes StatusNotifierItems: KDE, Ubuntu, Waybar and others do, plain
  GNOME needs its AppIndicator extension. Where none does, no icon shows, so give the app
  another way in.
- **The picture** is an `Image`, square, 64 pixels a side is enough. macOS takes only its
  shape, from the alpha, and draws it in the menu bar's colour.
- **The menu** opens with either mouse button, and its lines are asked for each time. A line
  without an id cannot be picked.
- **It lasts as long as the window**, shown or hidden. Leave the app with `win.close`: after
  an `exit`, Windows keeps a dead icon until the pointer passes over it.
- **On macOS** an app whose tray is set while no window shows has no Dock icon. While the
  menu is open there, the app's windows and timers wait.
- Setting `win.tray` again puts the new one in its place.

On Windows, a hook sees every window message before kilim does; returning
`true` marks it handled:

```iyi
WM_TIMECHANGE = 0x001E_u32

win.hook = ->(msg : UInt32, wp : UInt64, lp : Int64) do
  show_time if msg == WM_TIMECHANGE   # the user has set the clock
  false   # kilim still sees it
end
```

Use it for what kilim has no API for. The raw handles are there too
(`win.handle`), for calls kilim does not bind.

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
- **Moving and showing it.** The window has no title bar, so the app moves it with
  `move`. `focus: false` and `taskbar: false` keep it from taking the focus and a
  taskbar button.
- **Platforms.** On Windows it is a layered window that Direct2D draws into, with
  per-pixel alpha. On macOS and Linux the window is opaque for now, and a
  debug build says so on stderr.

## Light and dark

`win.palette = DARK`, `win.system_dark?` and `win.on_system_dark`: see
[Theming](theming.md).
