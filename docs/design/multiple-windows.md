# Multiple windows: design

Status: **approved on 27 December 2026.** ROADMAP, February 2027, item 1.

## What it is for

[iytm](https://github.com/sdogruyol/iytm) has a second window. `run` looks after its own
window only, so iytm repaints the other one from a timer of the first. Read from the code:
on Windows a second window gets its clicks but draws no change, runs no timer and does not
close by its button; on macOS it is much the same; on Linux nobody reads its events, so it is
never drawn.

## The API

Nothing new. `run` looks after every window that is open:

```iyi
win = Kilim.window("Notes", 760, 480, root)
settings = Kilim.window("Settings", 360, 300, form)
win.run        # both work; returns once win has closed
```

- A window may be opened at any time, from a handler too.
- Closing `settings` closes `settings`. `run` returns when the window it was called on closes,
  as before.
- Windows that are equals: `win.run; settings.run`. The second goes on with what is left, and
  returns at once if that window has closed.
- Focus, shortcuts, palette, stylesheet, timers, inboxes and dialogs stay a window's own.

## Approaches

1. **`run` looks after all open windows.** Picked: programs of today work as they are.
2. An app object that owns the windows and the loop, as Wails has
   (`application.New`, `app.Run`): a second way to do what `run` does. Its rule, to end with
   the last window, keeps a program going unseen when a hidden window is left. A `Kilim.run`
   that ends with the last window can come when an app needs it, without breaking any.
3. A thread for each window: AppKit takes windows on the main thread only, and widgets are
   not Share.

## The loop

`kilim/open_windows.iyi` has the list and the order of a pass, without a backend, so that it
is tested without a screen. A pass:

1. waits for an event, or the nearest timer or frame of any window;
2. timers and caret of each window;
3. the events;
4. what was sent to the inboxes of each window;
5. the frame of each window: after all of the handlers, since one window's handler may change
   another window's widgets;
6. windows that were closed go.

A window that is closed inside a pass goes at its end: the handler that closed it may be its
own button's. `run` inside a handler of another window works, and looks after all of them; a
window closed meanwhile is hidden, and goes once the outer loop has the word again.

The list also keeps an open window that the app holds no more alive.

## On each system

| | Windows | macOS | Linux (X11) |
|---|---|---|---|
| Events | one queue for the thread | one queue for the app | a connection for each window, all in one `poll` |
| While a window is dragged | the timer's pass is for all | as before: AppKit's own loop | the window manager drags |
| Ending | `WM_ENDSESSION` comes to each | the notification comes to each | SIGTERM: `on_end` of each, then all close |

- macOS: Cmd+Q asks every window's `on_close` and closes them all; the first that says no
  stops it, and comes to the front.
- X11: a paste asks the clipboard's owner over the wire and waits for it. When the owner is
  another window of the same program it is this thread that would have to answer: the text is
  taken from that window directly.

## Not here

A window that keeps another one from input, one that stays above its parent, drags from one
window to another.

## Steps

1. `kilim/open_windows.iyi` with `test/open_windows_test.iyi`.
2. Windows, X11, macOS, with checks of two windows in each smoke test.
3. `docs/windows.md`, `docs/platforms.md`, ROADMAP.
4. iytm built against it, since it drives its second window by hand.
