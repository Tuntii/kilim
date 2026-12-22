# kilim

kilim is a retained-mode GUI library for [iyi](https://iyi.dev). It draws its
own widgets on the operating system's own graphics: Win32 + Direct2D on
Windows, AppKit + CoreGraphics on macOS and Xlib + Cairo on Linux. An app looks
the same everywhere and ships as one small binary.

```iyi
import github.com/tuntii/kilim
import github.com/tuntii/kilim/kilim/widget::{Widget}

def main : Int32
  count = Kilim.label("0")
  n = 0
  inc = Kilim.button("Increment", -> { n += 1; count.text = n.to_s; nil })
  Kilim.window("Counter", 240, 120, Kilim.column([count, inc] of Widget, padding: 12, spacing: 8)).run
  0
end

exit main
```

You build a tree of widgets once and change them directly
(`label.text = "..."`, `list.rows = rows`). kilim lays out and repaints only
what changed, and an idle window uses no CPU.

<!-- shot: overview | A form in kilim: a bold title, a text field, a dropdown, a checkbox and two buttons -->

## What you get

- **Widgets**: labels (wrapping, sizes, bold), buttons, checkboxes, text
  fields, multi-line text areas, lists with drag and drop, dropdowns, sliders,
  progress bars, toggles, radio groups, tabs, panels, images, modal dialogs,
  scrolling, with round corners and colours you can set. See [Widgets](widgets.md).
- **Text that works**: selection, word moves, undo and redo, copy and paste,
  Turkish and other non-ASCII text in kilim's own typeface or yours, inline IME on
  macOS. See [Text and fonts](text.md).
- **App plumbing**: timers, window shortcuts, a typed inbox for results from
  background threads, hidden windows for tray apps. See
  [Windows, timers and threads](windows.md).
- **Light and dark** palettes, and the system's dark mode setting. See
  [Theming](theming.md).
- **Native on three platforms**, with SDL3 as a fallback everywhere, tested in
  CI on Windows, Linux (x86-64 and arm64) and macOS (arm64 and Intel). See
  [Platforms and performance](platforms.md).

## Where to start

1. [Quick start](quick-start.md): from nothing to a window in four steps.
2. [Tutorial](tutorial.md): a notes app with a list, search, an editor and a
   file, built step by step.
3. [Layout](layout.md): rows, columns, sizing and scrolling, the one idea
   everything else builds on.
4. [Widgets](widgets.md): every builder and what it does.
5. [API reference](api/index.html): every public module, type and method,
   generated from the source.

kilim is at **v0.x**: the API can still change between minor releases. The
[roadmap](../ROADMAP.md) lists what has shipped and what comes before 1.0, and the
[changelog](../CHANGELOG.md) what each release changed. It is used by a real app,
[loser](https://github.com/Tuntii/loser), a task tracker with GitHub sync and
an MCP server.
