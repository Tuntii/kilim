# Android (experimental)

On Android, kilim draws into a `View` the host app owns. The host runs the loop and
forwards touches and keys; kilim lays out, hit-tests and records what to draw. The host
must provide its own `View`, native functions and JNI glue.

This backend is experimental. Native file dialogs are unavailable; requests report the
gap and do not call their completion block. The clipboard is private to the app, not the
Android system clipboard. Desktop window management, tray and screenshots are not provided.

This change covers the library. The `View`, the JNI glue, the packaging and a runtime
for iyi live in the host. iyi 0.22.0 emits Android objects, but a plain build does not
link into a shared library (its heap's thread-locals need a different TLS model), so the
host brings an adapted runtime.

## View lifecycle

1. Create one `AndroidWindow` for the root widget on the UI thread and keep every later
   call on that thread. The host owns the runtime's lifetime.
2. Call `surface(width_px, height_px, density)` after layout or a density change, with a
   positive density. Touch points are in logical units.
3. Forward down, move, up and cancel to `Touch`, with monotonic milliseconds, the same
   clock as `draw` and `due`. Use `SystemClock.uptimeMillis()`: this must match iyi's
   `Time.monotonic_nanoseconds` / Android `CLOCK_MONOTONIC`, including across suspend.
4. In `onDraw`, call `draw(now)` and replay that many 32-bit words. 0 means the last
   picture stands, so keep the words for redraws the system asks for.
5. After input or drawing, call `due(now)`: 0 asks for the next frame, a positive number
   for a delay in ms, -1 waits for input.
6. Close the window before freeing the host's resources. Close stops inbox sends, delivers
   accepted values, and releases the canvas images. There is no desktop loop to start.

A list that opens a detail page sets `list.open_on_release = true`: a tap then opens the
row on release. A swipe cancels it, and Enter still opens the selected row.
`AndroidWindow` turns on `ui.arrows`, so the arrow keys of a hardware keyboard move the
focus.

## Native functions

[android_canvas.iyi](../kilim/android_canvas.iyi) declares what the host implements.

- `kilim_android_room` hands out the command buffer and keeps what was written when it grows.
- `font`, `ascent`, `descent`, `text` and `width` use the same typefaces and metrics as
  the replay, so text is drawn as wide as it was laid out. `text` gets a byte count; copy
  the UTF-8 bytes if they are needed later. Face 0 means the host's default typeface:
  this includes Kilim Sans and faces loaded from bytes or files. An app can use a host
  face with `Face.new(host: n)` instead.
- `image` and `forget` manage bitmaps by number. Never keep a pointer into the managed
  heap after the call returns.
- `kilim_android_wake()` can be called from any thread by an inbox sender. It must post
  to the UI thread and schedule a `draw` even when `due` last returned -1. It must return
  promptly and never call back synchronously. If the host has multiple windows, wake each
  affected view (or all views); the function has no window argument. Keep the host wake
  facility alive until the window has closed.

The experimental runtime included in `android/` is single-threaded. Its managed
objects, including an `Inbox`, cannot be used from worker threads. For that runtime,
workers should post copied data through `KilimView.postMessage` and let the UI thread
call İyi; the host wake callback does not change the collector's threading guarantees.

The command stream is internal: build the host and the library from the same version.
The replay needs clips, rectangles and rounded rectangles, lines, text, images, layers
and gradients. Android paints every frame straight to its canvas; desktop windows keep
the display list, its damage replay and Tab navigation.

## Checking a change

```sh
iyi test test/android_input_test.iyi   # touch, keys and a direct frame, on a recording canvas
iyi test --timeout 120
```

Both run without Android. A real `View` and a host are needed to check it on a device.
