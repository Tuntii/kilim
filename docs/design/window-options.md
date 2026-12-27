# Window options: design

Status: **approved on 27 December 2026.** ROADMAP, February 2027, item 1.

## What it is for

[iytm](https://github.com/sdogruyol/iytm) sets its icon and makes its second window
topmost, without a taskbar button and without the focus, by calling user32 itself, which
works on Windows only. An app should say it to kilim, on every platform.

## The API

```iyi
win = Kilim.window("Now playing", 360, 96, pill, frame: false, taskbar: false, focus: false)
win.icon = image
win.title = "Notes (3)"
win.min_size = {480, 320}
win.on_top = true
```

- `frame`, `taskbar` and `focus` are said as the window is made and are true by default:
  nothing changes for an app that names none of them.
- `focus: false` belongs to the window, not to one `show`: iytm's small window does not take
  the keyboard when it is clicked either.
- The window is never smaller than `min_size`, by the user's hand or by `resize`.

## Approaches

1. **Named arguments and properties**, as `show:`, `transparent:` and `fullscreen=` are.
   Picked.
2. A `WindowOptions` value: a second way to say what the arguments say.
3. Everything a property that can change later: changing a frame or the focus rule of a window
   on the screen needs its own code on each system, and no app asks for it.

## On each system

| | Windows | macOS | Linux (X11) |
|---|---|---|---|
| `frame: false` | `WS_POPUP` | borderless `NSWindow` that can be key | `_MOTIF_WM_HINTS` |
| `taskbar: false` | `WS_EX_TOOLWINDOW` | nothing: the Dock shows apps | `_NET_WM_STATE_SKIP_TASKBAR`, `_SKIP_PAGER` |
| `focus: false` | `WS_EX_NOACTIVATE`, shown with `SW_SHOWNA` | non-activating `NSPanel` | `WM_HINTS`, input false |
| `icon=` | `WM_SETICON`, small and large | the app's icon in the Dock | `_NET_WM_ICON` |
| `min_size=` | `WM_GETMINMAXINFO` | `contentMinSize` | `WM_NORMAL_HINTS` |
| `on_top=` | `HWND_TOPMOST` | floating window level | `_NET_WM_STATE_ABOVE` |

`move` on X11 writes `WM_NORMAL_HINTS` too, so place and smallest size are written together.
A window manager forgets `_NET_WM_STATE` when a window is hidden: `show` says it again.

## Not here

Dragging a window without a frame by its inside, asking where the screens and the pointer
are, and more than one window at a time.

## Steps

1. `Image#icon_pixels`, with a test in `test/image_test.iyi`.
2. Windows, with checks in `examples/smoke_win32.iyi`.
3. X11, with checks in `examples/smoke_x11.iyi`.
4. macOS, with checks in `examples/smoke_macos.iyi`.
5. `Kilim.window`, `docs/windows.md`, `docs/platforms.md`, ROADMAP.

Checks for what is easy to get wrong: a picture that is not square or is half transparent;
`min_size` larger than the window; `resize` below it; `move` after `min_size` on X11; hide
and show of a window on top; Cmd+Q in a window without a frame.
