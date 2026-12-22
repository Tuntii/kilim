<p align="center">
  <img src="assets/logo.svg" alt="kilim logo: a small woven kilim rug" width="120">
</p>

<h1 align="center">kilim</h1>

<p align="center">
  A retained-mode GUI library for <a href="https://iyi.dev">iyi</a>, woven from scratch on Win32 + Direct2D on Windows, AppKit + CoreGraphics on macOS and Xlib + Cairo on Linux.
</p>

<p align="center">
  <a href="https://github.com/Tuntii/kilim/actions/workflows/ci.yml"><img src="https://github.com/Tuntii/kilim/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Tuntii/kilim" alt="License: Apache-2.0"></a>
  <img src="https://img.shields.io/badge/iyi-0.22.0-blue" alt="iyi 0.22.0">
  <img src="https://img.shields.io/badge/platforms-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platforms: Windows, Linux, macOS">
</p>

<p align="center">
  <a href="https://kilim.tuntii.com">Documentation</a> ·
  <a href="docs/quick-start.md">Quick start</a> ·
  <a href="#widgets">Widgets</a> ·
  <a href="#installation">Installation</a> ·
  <a href="ROADMAP.md">Roadmap</a> ·
  <a href="#contributing">Contributing</a>
</p>

<p align="center">
  <img src="assets/readme/demo.gif" alt="The kilim to-do example: typing tasks, ticking one off, scrolling the list and deleting a row" width="480">
</p>

## Why kilim

- **Draws its own widgets.** kilim does not wrap the operating system's
  controls, so an app looks the same on Windows, Linux and macOS.
- **Small, declarative API.** You build a tree of widgets once and change
  them directly (`label.text = "..."`, `list.add(row)`), in the spirit of V's
  `ui`.
- **Plain iyi.** No `--crystal` and no Crystal standard library. On Windows
  kilim uses only the system's Win32, Direct2D and DirectWrite, and on macOS
  only AppKit, CoreGraphics and CoreText, so there are no libraries to ship;
  on Linux the native backend uses X11, Cairo, FreeType and HarfBuzz from your
  distribution, and SDL3 stays available as a fallback with `-Dsdl`.
- **Unicode text that works.** Turkish and other non-ASCII text displays and
  edits correctly, in kilim's own typeface, Kilim Sans, or one you choose
  (`Kilim.face =`). Characters it lacks (emoji, CJK) come from the system's
  fonts on Windows and macOS; on Linux and with SDL they are drawn as empty boxes.
- **Styled like a web page.** A CSS-like stylesheet in your code restyles any
  widget by type, class, id or state (`button.primary:hover { ... }`), down to
  its parts (`slider::thumb`, `list-view::row:selected`), with shadows, outline
  widths, colour transitions and variables that follow light and dark; no web
  view. See [Styling](https://kilim.tuntii.com/styling.html).
- **Fast where it counts.** A frame where nothing changed costs under a tenth
  of a millisecond with 10 000 rows, a list draws only the rows on screen, and
  only the part of the window that changed is painted again.
- **Room to design.** Gradient backgrounds, soft shadows, round-cornered and
  blurred images, and see-through windows on Windows for floating panels and
  pills.
- **Idle means idle.** kilim redraws only when something changes (a running
  transition asks for frames until it ends, then the loop sleeps), and the
  layout follows live while you drag-resize the window.
- **Tested on three platforms.** Every commit runs the tests, a smoke test
  and a self-driving to-do app on Windows, Linux and macOS.

## A closer look

<p align="center">
  <img src="assets/readme/showcase.png" alt="The same settings screen in the light and the dark palette: tabs with a thick violet indicator, a slider with a round white thumb, rounded toggles, a radio group, a list with a selected row and a progress bar, on cards with soft shadows" width="760">
</p>

Everything above is kilim's own widgets under one stylesheet, written in your
code; the dark half is the same sheet with a few variables changed under `@dark`:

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

list-view::row:selected { background: brand lighter 85%; color: brand darker 30%; }
button.primary { transition: background 140ms; shadow: 0 4 12 #6d28d94d; }
```

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/readme/motion.gif" alt="A pointer moves over three buttons whose colours ease in, drags a slider's thumb, switches a toggle on and runs down a list whose rows light up under it" width="100%"><br>
      <b>Motion.</b> Colours ease in when the pointer arrives (a <code>transition</code> in
      the sheet), the slider follows the drag, rows light up under the pointer.
      kilim asks for frames only while something moves.
    </td>
    <td width="50%" valign="top">
      <img src="assets/readme/scroll.gif" alt="A list of 10 000 rows scrolled faster and faster, with the time of each frame shown above it, between 1 and 2 ms" width="100%"><br>
      <b>10 000 rows.</b> The list lays out and draws only the rows on screen. The
      number above it is the frame time measured in the clip itself, 1 to 2 ms:
      software rendering at 2x on a Linux server, so a desktop GPU does better.
    </td>
  </tr>
</table>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/performance-dark.svg">
  <img src="assets/readme/performance-light.svg" alt="Time one action takes in a 10 000-row kilim app, log scale, against one frame at 60 Hz (16.7 ms): window resized 2.3 ms, one row's text changed 0.509 ms, keystroke in a 10 000-line text area 0.238 ms, keystroke in a text box 0.108 ms, a frame where nothing changed 0.085 ms, a 10 000-row list view drawn 0.003 ms, pointer moved 0.002 ms" width="760">
</picture>

Every action above fits many times into one frame at 60 Hz. The numbers come from
[`bench/core.iyi`](bench/core.iyi), which CI runs on every platform; the clips and
pictures are made by [`examples/readme_media.iyi`](examples/readme_media.iyi).

## Documentation

Guides and the API reference, generated from the source, are at
**[kilim.tuntii.com](https://kilim.tuntii.com)**.

While you develop (never in `--release` builds), kilim sends anonymous reports of
errors inside it, so its authors can see where it is hard to use:
[what is sent and how to turn it off](docs/telemetry.md) (`KILIM_TELEMETRY=0`).

## Quick start

Install iyi, add one line to your `iyi.mod`, and a counter app is about ten
lines of code: see the **[quick start](docs/quick-start.md)**.

For a bigger example, see [`examples/todo_app.iyi`](examples/todo_app.iyi): a to-do
list with a textbox, buttons, checkboxes, scrolling and Turkish text.

<p align="center">
  <img src="assets/readme/todo.png" alt="The to-do example with a ticked task, Turkish text and a scrollbar" width="480">
</p>

## Built with kilim

- **[loser](https://github.com/Tuntii/loser)**: a personal task tracker that
  keeps tasks as Markdown files, syncs GitHub issues and pull requests, and
  lets Claude Code read and update them over MCP. It uses list views, text
  areas, dropdowns, modals, shortcuts, timers and the window inbox for
  background work.

Built something with kilim? Open a pull request to add it here.

## Widgets

`import github.com/tuntii/kilim` gives you these builders under `Kilim`:

| Builder | What it is |
|---|---|
| `window(title, width, height, child)` | The app window; `.run` starts the event loop. |
| `column(children, padding:, spacing:, sizing:)` | Lays its children out top to bottom. |
| `row(children, padding:, spacing:, sizing:)` | Lays its children out left to right. |
| `panel(children, padding:, spacing:, background:, border:, radius:, sizing:)` | A column on a card: the palette's `popup_bg`, `border` and `radius` unless given. A border with alpha 0 draws none. |
| `label(text, wrap:, size:, bold:, color:, muted:)` | Text; set `label.text = ...` to change it. `size` (logical units, `FONT_SIZE` by default) and `bold` set its font; `label.font = Kilim::Canvas::Font.new(22_f32, true)` changes it later. `muted: true` draws it in the palette's secondary colour, `color:` in its own. |
| `button(text, on_click:, primary:, sizing:)` | A clickable button. Space and Enter work when it has focus. `primary: true` fills it with the accent. |
| `toggle(text, checked:, on_change:, sizing:)` | An on/off switch; a click or Space flips it. `checked =` does not call `on_change`. |
| `radio_group(options, selected:, on_change:, sizing:)` | One of a few options, all shown; arrows move the choice. `selected = ` does not call `on_change`; -1 selects none. |
| `tabs(titles, pages, selected:, on_change:, sizing:)` | A page per title under a row of tabs; only the shown page is in the tree. Left/Right switch when the bar has focus. |
| `checkbox(text, checked:, on_change:, sizing:)` | A checkbox with a label. Checked items are drawn struck through. |
| `textbox(placeholder, on_change:, on_submit:, sizing:)` | A single-line text field with copy and paste. From code: `text =`, `caret` / `caret =` (a character index), `select_all` and `selected_text`; none of them calls `on_change`. |
| `text_area(placeholder, on_change:, sizing:)` | A multi-line text field that wraps words and scrolls on its own. Enter starts a new line; Up, Down, Home and End move by visual line. `text =` shows the new text from its start; to keep the caret, `c = area.caret; area.text = s; area.caret = c`. It also has `select_all` and `selected_text`. |
| `slider(min, max, value:, step:, on_change:, sizing:)` | A value in a range: a click on the track jumps there, dragging follows; arrows step, Page Up/Down move a tenth, Home/End go to the ends. `step` snaps to `min + n * step`. `value =` from code does not call `on_change`. |
| `progress_bar(value, sizing:)` | How much is done, 0 to 1; set `value =` as the work goes on. |
| `dropdown(options, selected:, on_change:, sizing:)` | Shows the chosen option; a click, Space or Enter opens the list as an overlay. Up and Down change the choice, Enter or a click picks, Escape or a click outside closes (that click does not reach the widget under it). |
| `confirm(ui, title, message, ok_text, &on_ok)` | A modal confirmation: centred over a dimmed window, Cancel / `ok_text`. OK has the focus, so Enter confirms (Enter on a focused Cancel cancels); Escape cancels. Input behind it is ignored, Tab stays inside, window shortcuts do not fire, and focus goes back to the previous widget on close. The block runs after the dialog closes. Underneath: `Context#show_modal(widget)` / `#close_modal`; a dropdown inside a modal opens above it. |
| `scroll(child, sizing:)` | A vertically scrolling viewport with a scrollbar. |
| `image(img, size:)` | Shows an image, scaled to fit with its aspect ratio kept and centred; `image =` changes it, `nil` shows nothing. It asks for `size` (a `Size`) if given, else for the image's own size. Make one with `Kilim::Image::Image.from_png(bytes)` (read through `std/png`), `.from_jpeg(bytes)` (baseline JPEG, read by kilim's own decoder; not progressive) or `.from_rgba(width, height, bytes)`; each answers `nil` for data it cannot use. An image never changes, so one made on another thread can be sent through an inbox. `from_jpeg` runs on any thread; `from_png` has to run on the UI thread for now (iyi 0.22's `std/png` cannot be reached from a parallel task). Any widget can draw one too: `canvas.draw_image(img, rect)`. |
| `list_view(on_select:, sizing:)` | A selectable list; set `rows =` to `ListRow`s (title, optional detail line, header rows). Up, Down, PageUp and PageDown move the selection; long text ends in an ellipsis. Put it inside `scroll(...)`: on its own it neither scrolls nor keeps the selection in view. `rows =` keeps the selection on the row with the same `key`, so read `selected` after it. |

Every builder but `window` and `confirm` also takes `id:`, `classes:` and
`style:`; `win.stylesheet = Kilim.css("...")` restyles the app with CSS-like
rules (see [Styling](docs/styling.md)).

**Sizing.** Each child of a `row` or `column` sizes itself along that box's
direction:

- `Kilim.fit` (default) takes the size of its content.
- `Kilim.fixed(v)` takes `v` logical pixels.
- `Kilim.fill(weight)` shares the space that is left, in proportion to its
  weight.

Across the other direction, children stretch. A `textbox` with `fill` belongs
inside a `row`; inside a `column` it would grow vertically.

**Types.** The widget types live in submodules (`kilim/label`,
`kilim/button`, `kilim/box`, …). With only the package import, write them
with their qualified names (`Kilim::Widget::Widget`). For short names, also
import `github.com/tuntii/kilim/kilim/<name>::{Type}`, as the [quick start](docs/quick-start.md) does
for `Widget`.

**Timers.** `win.every(5000) { ... }` runs a block on the event loop every five
seconds and `win.after(ms) { ... }` runs it once; both return an id for
`win.cancel_timer(id)`. The loop sleeps until the next timer is due, so idle
windows use no CPU, and the block runs on the UI thread and may change widgets.

**Hidden windows.** `Kilim.window(title, w, h, root, show: false)` opens the
window hidden; `win.show`, `win.hide` and `win.visible?` change and read that
while the loop keeps running, for an app that lives in the tray or starts with
the system. On Windows, `win.hook = ->(msg : UInt32, wp : UInt64, lp : Int64) { ... }`
sees every window message before kilim does; returning `true` marks it handled.
Use it for what kilim has no API for: a tray icon's callback message, `WM_CLOSE`
to hide instead of quit, `TaskbarCreated`. A window started hidden on Windows
creates no Direct3D device until it is first shown.

**Light and dark.** Widgets draw in the window's palette, light by default.
`win.palette = DARK` (with `import github.com/tuntii/kilim/kilim/theme::{DARK, LIGHT}`)
switches the window to the dark one (and `LIGHT` back): everything repaints in its colours, and on Windows and macOS the
title bar turns dark too. `win.system_dark?` says whether the system is set to
dark mode (Windows, macOS and SDL; X11 has no such setting and answers `false`).
kilim does not switch by itself; on Windows, an app that follows the system can
ask again when `win.hook` sees `WM_SETTINGCHANGE`. A widget of your own draws
with `c.palette.fg`, `c.palette.bg` and the rest (see `Palette` in
`kilim/canvas.iyi`) rather than fixed colours, so it follows too; a `Label`
given its own colour keeps it. The old constants (`FG`, `BG`, ...) are the light
palette's colours.

**Fonts.** `Font.new(size, bold, face: f)` (in `kilim/canvas.iyi`) is a size in
logical units, regular or bold, and a typeface. Without one it is Kilim Sans,
or what `Kilim.face =` set before the window opened: `NOTO_SANS` (in
`kilim/noto_sans.iyi`) or a `Face` of your own over a font file's bytes. A widget of your own draws and
measures in one with `c.text(x, y, s, colour, font)`, `c.measure(s, font)` and
`c.line_height(font)`; without a font they use the default one. Kilim Sans has a
bold of its own; a `Face` made without one is emboldened by the backend.

**Background work.** Slow work (a network sync, a file scan) runs in a
task of its own (`g.spawn(unit: :new)`) and hands its result to the UI through
an inbox:

```iyi
results = win.inbox(String) { |r| label.text = r; nil }   # handler: UI thread
group do |g|
  g.spawn(unit: :new) { results.send(scan_files) }       # another thread
  win.run
end
```

`send` wakes the loop, which passes each value to the handler, in send order.
`send` is the only kilim call allowed from another thread: such a task
cannot touch the window or its widgets (the compiler refuses it), only the inbox.
Sent values must be `Share`: strings, numbers, `Share` structs. After the window
closes, sends are dropped.

**Drag and drop.** List rows can be dragged between lists and reordered inside one,
for a board with one column per status:

```iyi
col = Kilim.list_view
col.drag_kind = "task"   # rows can be dragged; the payload carries the row's key
col.drop_kind = "task"   # takes drags of this kind
col.on_drop = ->(d : Kilim::Widget::DragData, at : Int32) { move_task(d.items[0], status, at); nil }
```

`at` is the insertion index in the rows as they are (0 to `rows.size`); the app
moves its data and sets `rows` again. A press becomes a drag once the pointer moves
4 px with the button held, so a click still selects. Escape cancels, and near the
top or bottom edge of a `scroll` the list scrolls. Any widget can be a source or a
target through the `Widget` hooks (`drag_start`, `accepts_drop?`, `drag_over`,
`drop`, ...); see `kilim/widget.iyi`. Dragging has no keyboard equivalent, so give
the same action a shortcut too. Only drags inside one window are supported.

**Hover.** A list marks the row under the pointer in the palette's `row_hover`
(given to `Palette.new`, or else halfway between `bg` and `row_selected`). A widget
of your own can do the same: Ui calls its `pointer_move(x, y)` while the pointer
moves over it with no button held, and paints a frame when it answers `true`.

**Keyboard.** Tab and Shift+Tab move focus. In a textbox, use the arrow keys,
Home/End, Backspace/Delete and Enter. Click and drag, or hold Shift with the
arrows, Home and End, to select. Ctrl+Left/Right (Option on macOS) moves by word,
and with Shift selects by word; a double-click selects the word under the pointer.
Ctrl/Cmd+A selects all, Ctrl/Cmd+C copies the
selection (nothing is copied when it is empty), Ctrl/Cmd+X cuts it and
Ctrl/Cmd+V pastes over it. Ctrl/Cmd+Z undoes (typing goes back a word at a
time), Ctrl+Y or Ctrl/Cmd+Shift+Z redoes; setting `text=` clears the history.
`window.shortcut(Key::N) { ... }`
runs a block on Ctrl/Cmd+N before the focused widget sees the key; with
`primary: false` (a plain key such as Delete) it applies only while no text field
is focused. `Key` is `Kilim::Event::Key`; for the short name, import
`github.com/tuntii/kilim/kilim/event::{Key}`.

## Installation

### iyi 0.22.0

kilim is pinned to iyi **0.22.0**. The official installers pin the version
with the `IYI_VERSION` environment variable (without it they install the
latest release). Fetch the installer from the same tag:

```powershell
# Windows (needs the Visual C++ build tools: "Desktop development with C++")
$env:IYI_VERSION = '0.22.0'
irm https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.ps1 | iex
```

```sh
# Linux / macOS (needs cc)
curl -fsSL https://raw.githubusercontent.com/iyilang/iyi/v0.22.0/install.sh | IYI_VERSION=0.22.0 sh
```

### Linux arm64 and Intel Macs

iyi 0.22.0 ships compilers for Windows x86-64, Linux x86-64 and macOS arm64
only. For Linux arm64 and Intel Macs (x86-64) build on one of those with
`iyi build --cross-compile --target aarch64-linux-gnu main.iyi` (or
`x86_64-apple-darwin`): it writes `main.o` and prints the `cc` line that links
it, which you run on the target. CI builds and runs kilim this way on both
(`scripts/cross-build.sh`). On Intel Macs iyi 0.22.0 has no `group` or
`spawn`, so an app there cannot send to an inbox from another thread.

### Linux: X11, Cairo, FreeType and HarfBuzz

On Linux the default build is a native X11 backend (Xlib + Cairo + FreeType +
HarfBuzz). It needs the development packages, for example on Debian and Ubuntu:

```sh
sudo apt-get install libx11-dev libcairo2-dev libfreetype-dev libharfbuzz-dev
```

**Breaking change:** a Linux build without flags no longer uses SDL. Install
these packages, or build with `-Dsdl` to keep using SDL3.

### SDL3 and SDL3_ttf

The versions are pinned in `scripts/sdl-versions.txt`. SDL is only needed for
the SDL backend, which a program selects with `-Dsdl` (`iyi run -Dsdl
main.iyi`) on every platform; the default build uses the native backend.

| Platform | Setup |
|---|---|
| Windows | `. .\scripts\fetch-sdl.ps1` (the leading dot matters). It downloads the VC development packages into `vendor/windows/`, checks their SHA256, and sets `IYI_LIBRARY_PATH` and `PATH` for the current session. Ship `SDL3.dll` and `SDL3_ttf.dll` next to your exe. |
| Linux | `bash scripts/build-sdl-linux.sh` builds from source and installs to `/usr/local` (only for `-Dsdl`; needs cmake, ninja and the X11 development packages; see `.github/workflows/ci.yml`). |
| macOS | `brew install sdl3 sdl3_ttf` and `export IYI_LIBRARY_PATH=$(brew --prefix)/lib`. |

iyi looks for `SDL3.lib` (`libSDL3` on Unix) in the directories listed in
`IYI_LIBRARY_PATH`. On Windows the DLLs must also be on `PATH` at run time.

### Windows: software rendering

On Windows kilim draws through a Direct3D 11 device on the GPU, and uses WARP,
the software rasterizer, only when no GPU is usable. Build with `-Dkilim_warp`
to try WARP first. A GPU device loads the graphics driver into the process,
which for a small window costs more memory than everything else: a window with
one label holds about 19 MB of private memory on the GPU and about 3 MB with
WARP (#55). WARP draws on the CPU, so keep the default for large windows that
redraw often.

### Working on kilim itself

```sh
iyi test                                            # core tests, no SDL or X11 needed
iyi run examples/todo.iyi                           # the to-do example
KILIM_SELFTEST=todo.bmp iyi run examples/todo.iyi   # hands-off acceptance test, writes todo.bmp
iyi run examples/smoke_win32.iyi                    # Windows: native backend end to end
iyi run examples/smoke_macos.iyi                    # macOS: native backend end to end
xvfb-run -a iyi run examples/smoke_x11.iyi          # Linux: native X11 backend end to end
iyi run -Dsdl examples/smoke.iyi                    # SDL backend end to end
```

Benchmarks print Markdown tables (median and 95th percentile per case, for
100, 1,000 and 10,000 list rows). CI runs them on every platform and shows the
results in the job summary:

```sh
iyi run bench/core.iyi     # layout, draw traversal, hit-testing, typing; no SDL
iyi run bench/render.iyi   # one full frame in a real window, text included
```

The README's pictures come from a real window under X11 (`xvfb-run` works):

```sh
iyi run --release examples/readme_media.iyi -- media   # frames as BMP
python3 scripts/readme_media.py media                   # showcase.png, todo.png, motion.gif, scroll.gif, demo.gif
python3 scripts/perf_chart.py                           # performance-{light,dark}.svg
```

To use a local clone from another project, add
`replace github.com/tuntii/kilim => ../kilim` to that project's `iyi.mod`. The
module path is lower-case because iyi does not allow upper-case paths.

In CI (`SDL_RENDER_DRIVER=software`), a run that cannot open a window is
retried with `SDL_VIDEO_DRIVER=offscreen`. Screenshots are uploaded as BMP
artifacts.

## Status

kilim is at **v0.6**: native on Windows, macOS and Linux, tested in CI on
Windows, Linux (x86-64 and arm64) and macOS (arm64 and Intel), and used by a
real app ([loser](https://github.com/Tuntii/loser)). Still young; not there yet:

- menu bar, context menus and multiple windows (one window per process);
- metrics in the theme, high contrast, rich text, animation;
- inline IME composition on Windows and Linux: text typed through an input
  method arrives when it is committed, and until then the input method shows it
  in its own window (on macOS it is drawn in the field);
- accessibility (screen readers);
- Wayland (Linux runs on X11 or XWayland), mobile and web.

A change repaints only what looks different: each frame is recorded and
compared with the one before, and on Windows, macOS and Linux (X11) only the
areas where they differ are drawn again and handed to the compositor or the X
server, not what lies between them (SDL draws a changed frame whole). A frame in which nothing
visible changed is not drawn or presented at all. Only the widgets that changed
(and the ones they move) are laid out again, rows scrolled out of view are
skipped, widget sizes are cached and rendered text is reused. Ship with
`iyi build --release`: the optimiser makes kilim's own work three to five
times faster. Median milliseconds for a frame of the to-do list in which
everything is laid out and drawn again (after a resize), on a Windows desktop,
iyi 0.22.0 (`bench/core.iyi` is layout and drawing without a window;
`bench/render.iyi` adds Direct2D and presenting to a real window):

| rows | core, debug | core, `--release` | native window, debug | native window, `--release` |
|---:|---:|---:|---:|---:|
| 100 | 0.055 | 0.013 | 0.36 | 0.29 |
| 1,000 | 0.39 | 0.13 | 0.78 | 0.33 |
| 10,000 | 4.0 | 0.95 | 5.0 | 1.4 |

Typing 50 characters into a 10,000-row window, with a frame after each, takes
about 28 ms in a debug build and 14 ms with `--release` (206 and 64 ms in v0.4.0,
1.8 s for one frame in v0.1.1): only the text field is laid out and repainted
again. Most of what is left is Direct2D handing the frame to the GPU and DXGI
presenting it, about 0.17 ms a frame.
A release build of `examples/todo.iyi` takes about 9 s instead of 1.5 s
and is 935 KB instead of 1.1 MB, so keep debug builds for day-to-day work.
See the [roadmap](ROADMAP.md) for what comes next. Progress is tracked on the
[project board](https://github.com/users/Tuntii/projects/4).

## Contributing

Issues labelled
[good first issue](https://github.com/Tuntii/kilim/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
are a good place to start, for example Linux arm64 and Intel macOS support in
CI.

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)
(`feat:`, `fix:`, `perf:`, `docs:`, `ci:`, `bench:` and so on), because releases
are cut from them. After every merge to `master` whose CI passes,
[semantic-release](https://github.com/semantic-release/semantic-release) tags
the next version, publishes the release notes, adds them to
[CHANGELOG.md](CHANGELOG.md) and bumps the version the quick start pins.
`feat` and breaking changes (`feat!:` or a `BREAKING CHANGE:` footer) make a
minor release while kilim is before 1.0; `fix` and `perf` make a patch. Other
types (`docs`, `ci`, `test`, `chore`, `refactor`, `bench`) release nothing. Pull requests are
merged with a merge commit rather than squashed, so
each commit keeps its message.

<details>
<summary>Manual checklist (things CI cannot see)</summary>

CI runs without a visible display, so check these by hand on a real screen:

- Typing Turkish text from a real keyboard, and AltGr characters such as `@`.
- Scrolling with the mouse wheel, and the scroll direction on macOS with
  natural scrolling.
- Resizing the window by dragging: the layout should follow without freezing.
- CPU use while idle should be close to 0 %, also with an inbox on native Linux
  (X11 waits on a wake pipe). With `-Dsdl` on Linux an inbox costs about 100
  wakeups/s.
- On Windows at 125-150 % display scaling, the UI should have the same
  physical size as other apps, also after moving the window to a monitor with
  a different scale. (With `-Dsdl`, SDL may report a pixel density of 1 and put
  the scale in `SDL_GetWindowDisplayScale`.)
- With a Japanese, Chinese or Korean IME on Windows, the composition and
  candidate windows open next to the caret and do not cover the text. On
  macOS the composition is drawn at the caret, underlined, and the candidate
  window and the emoji picker (Ctrl+Cmd+Space) open there.
- On macOS: text sharp on a Retina display, moving the window between a
  Retina and a non-Retina display, trackpad scrolling, and Cmd+Q closing the app.
- On AltGr layouts (Polish AltGr+C, Hungarian AltGr+V), the character is typed
  and copy/paste is not triggered.
- On Linux (X11), under a real window manager: with `Xft.dpi: 192` in
  `~/.Xresources` the UI is twice the size and sharp; a Turkish layout types
  ç, ğ, ı, İ, ö, ş and ü both with ibus running and with it stopped (`XMODIFIERS`
  still set); a held key repeats in a text field while a held Enter confirms a
  dialog once; Shift+Tab moves focus backwards; Ctrl+C/V work with a Russian or
  Greek layout active.

</details>

## License

kilim is licensed under the [Apache License 2.0](LICENSE).

The embedded font, Kilim Sans, is drawn by `scripts/build_font.py`; its Greek,
Cyrillic and symbols come from
[Noto Sans](https://github.com/notofonts/latin-greek-cyrillic) (v2.015). Both are
under the SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). It is embedded in
every built program (regular and bold, ~640 KB); Noto Sans only in one that imports it (~620 KB).
