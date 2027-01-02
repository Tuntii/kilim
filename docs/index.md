# Desktop apps in iyi, the same on every system

kilim is a GUI library for [iyi](https://iyi.dev). You write one program, and it opens
the same window on Windows, macOS and Linux. There is no browser inside.

<p class="go"><a href="quick-start.md">Open your first window</a> <a href="widgets.md">See the widgets</a></p>

![The same settings screen in the light and the dark palette: tabs, a slider, toggles, a radio group, a list and a progress bar on cards with soft shadows](../assets/readme/showcase.png)

## A whole program

<div class="pair" markdown="1">

```crystal
import github.com/tuntii/kilim
import github.com/tuntii/kilim/kilim/widget::{Widget}

def main : Int32
  count = Kilim.label("0")
  n = 0
  inc = Kilim.button("Increment", -> { n += 1; count.text = n.to_s; nil })
  root = Kilim.column([count, inc] of Widget, padding: 12, spacing: 8)
  Kilim.window("Counter", 240, 120, root).run
  0
end

exit main
```

<div markdown="1">

<!-- shot: counter | The counter after three clicks -->

You build the widgets once and then change them: `count.text = "1"`. kilim lays out and
paints again only what that changed.

The [quick start](quick-start.md) goes from nothing to this window in four steps.

</div>
</div>

## Styled with rules, like a web page

<div class="pair" markdown="1">

```css
brand = #6d28d9
@dark
  brand = #a78bfa

slider
  ::thumb
    width 22
    height 22
    background white
    border 2 brand
    shadow 0 2 6 #0004

button.primary
  transition: background 140ms
  shadow: 0 4 12 #6d28d94d
```

<div markdown="1">

![A pointer moves over three buttons whose colours ease in, drags a slider's thumb, switches a toggle on and runs down a list whose rows light up under it](../assets/readme/motion.gif)

Rules go by type, class, id and state, down to one part of a widget. Variables, gradients,
shadows and transitions are there, and `@dark` holds what differs in the dark. See
[Styling](styling.md).

</div>
</div>

## Widgets for real screens

Tables that sort, fields that check what is typed, dialogs, messages, Markdown, tabs, drag
and drop. Each is in [Widgets](widgets.md) with its picture and its code.

<div class="shots" markdown="1">

<!-- shot: table | A table sorted by its amounts -->

<!-- shot: split | A list and a note, with a line between them that moves -->

<!-- shot: dialog | A question before something is deleted -->

<!-- shot: toast | Messages, one with an Undo button -->

<!-- shot: autocomplete | A field that offers what matches -->

<!-- shot: color | A colour, typed or picked -->

</div>

When none of them fits, [write your own](custom-widgets.md): a class with a size and a
`draw`.

## Built with kilim

| App | What it is | Runs on |
|---|---|---|
| [iytm](https://github.com/sdogruyol/iytm) | An unofficial YouTube Music app, with no account | Windows, macOS (beta) |
| [goodnet](https://github.com/deAYS/goodnet) | A web browser: kilim draws its tabs, toolbar and menus, WebView2 the pages | Windows |
| [iyi-lab](https://github.com/cangnss/iyi-lab) | Programming microcontrollers, for beginners: editor, emulator, live chart | macOS, Linux |
| [TrnL Play](https://github.com/harunturanli/TrnL-Play) | A music player with no account | Windows, macOS |
| [Silkele](https://github.com/hakansen/iyi-silkele) | Finds `node_modules`, `target` and the like in old projects and bins them | Windows |
| [Yokla](https://github.com/hakansen/iyi-yokla) | Tries out HTTP APIs from their OpenAPI or Swagger description | Windows |
| [Port Killer](https://github.com/hakansen/port-killer-iyi) | Shows from the tray which program listens on which port, and ends it | Windows |
| [loser](https://github.com/Tuntii/loser) | A task tracker with Markdown files, GitHub sync and an MCP server | Windows |

[kilim-winlook](https://github.com/hakansen/kilim-winlook) is a set of components that gives
a kilim app the look of Windows. Each of these is its author's own project.

Made something? [Open a pull request](contributing.md) to add it here.

## Fast, and quiet when nothing happens

<div class="pair" markdown="1">

![A list of 10 000 rows scrolled faster and faster, with the time of each frame shown above it, about 3 ms](../assets/readme/scroll.gif)

<div markdown="1">

A list of 10 000 rows scrolls at about 3 ms a frame, drawn in software. In an app with that
list, a key typed into a text box takes 0.1 ms and a resized window 2.3 ms; a screen at
60 Hz leaves 16.7 ms.

A window in which nothing happens draws nothing and uses no CPU.

[How it was measured](platforms.md#what-kilim-does-to-stay-fast)

</div>
</div>

## Tests that need no screen

An app's widgets can be made, filled in and read without a window, so its tests run on a
machine with no screen. This one types into the search of the [tutorial's notes app](tutorial.md):

```iyi
  app.search.text = "MILK"
  app.refresh
  expect_eq app.list.rows.map(&.title), ["Shopping"], "search ignores case and looks in the body"
```

Keys and clicks can be sent the same way: see
[Testing without a window](text-input.md#testing-without-a-window).

## What else is in it

- **Text**: selection, undo, Turkish and other languages, emoji, and input methods for
  Chinese, Japanese and Korean. See [Text and fonts](text.md).
- **Around the window**: timers, shortcuts, the system's file dialogs, a tray icon, and an
  inbox for results from other threads. See [Windows, timers and threads](windows.md).
- **Light and dark**, following the system. See [Theming](theming.md).
- **One file to ship**: a window with a line of text is a program of 1.8 MB on Windows,
  2.3 MB on macOS and 4.5 MB on Linux, typeface included. See
  [Release builds](platforms.md#release-builds).
- **Tested on five platforms** at every commit: Windows, and Linux and macOS on both x86-64
  and ARM.

## Before you choose it

kilim draws with Direct2D on Windows, Core Graphics on macOS and Cairo on Linux, and its
widgets are its own: they do not take on the look of each system.

These are missing today: a menu bar, mobile and web, native Wayland (it runs through
XWayland), and screen readers on macOS and Linux, where they hear only announcements. The
[full list](platforms.md#not-supported-yet) is kept up to date.

kilim is at **v0.x**, so the API can change between minor releases. The
[roadmap](../ROADMAP.md) says what comes before 1.0, the [changelog](../CHANGELOG.md) what
each release changed.

## Where to start

1. [Quick start](quick-start.md): from nothing to a window in four steps.
2. [Tutorial](tutorial.md): a notes app with a list, search, an editor and a file.
3. [Layout](layout.md): rows, columns and sizes, which everything else builds on.
4. [Widgets](widgets.md): every builder and what it does.
5. [API reference](api/index.html): every public module, type and method.
