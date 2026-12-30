# kilim roadmap

kilim's goal is to be **the** GUI library for iyi: everything a desktop app
needs, with widgets drawn by kilim itself, the same look on every platform,
and a small declarative API in the spirit of V's `ui`.

It was planned in November 2026 as a year of work, ending with v1.0.0 in
November 2027. December 2026 alone brought 144 pull requests, so what is left
is planned over **two months, week by week, with v1.0.0 on 28 February 2027**.

The plan is driven by a real app: [**loser**](https://github.com/Tuntii/loser)
(planned as pano), a desktop project tracker with GitHub
sync and an MCP server, built with kilim in its own repository. What
loser needs and kilim lacks comes first.

## Where we are (v0.35, December 2026)

What shipped, release by release, is under [Done](#done); what is left is under
[Still to do](#still-to-do).

- Widget tree with row/column layout, alignment across it, smallest and largest sizes,
  focus and Tab order, scrolling, live resize. Widgets: label (wrapping, font size and weight), button, checkbox,
  toggle, radio group, slider, progress bar, tabs, panel, split pane, form,
  text field, search field, password field, mask field, autocomplete, number field, colour field and
  multi-line text area (selection, word moves, undo/redo, finding text), selectable list
  (hover, drag and drop between lists), table with columns that sort and resize and rows that filter, dropdown, image view,
  Markdown view, context menu, confirmation dialog, toast.
  Any of them, or a whole form, can be disabled.
- Screen readers read the widgets on Windows, and hear messages on macOS and Linux.
- Stylesheets: CSS-like rules with states, variables and widget parts; gradients,
  shadows, uneven corners and borders, opacity and transitions.
- Kilim Sans and Kilim Mono, typefaces of its own, or one the app chooses; vector paths;
  see-through windows on Windows.
- Timers, window shortcuts, the system's file and folder dialogs, a typed inbox
  for results from background threads, windows that open hidden (`show: false`,
  `show`/`hide`), and `on_close`, which can keep a window open. An icon, a
  smallest size, and windows on top, without a frame, a taskbar button or the focus.
  Several windows at once, which one `run` looks after. A tray icon with a menu.
- Light and dark palettes; PNG and JPEG images on every backend.
- **Native backends everywhere**: Windows (Win32 + Direct2D + DirectWrite,
  DXGI swap chain, inline IME), macOS (AppKit + CoreGraphics + CoreText, inline IME) and
  Linux (Xlib + Cairo + FreeType + HarfBuzz, inline IME with ibus).
- Partial layout and redraw: only changed subtrees are laid out, and only the
  area that looks different is drawn again.
- CI on all five platforms: Windows x86-64, Linux x86-64 and arm64, macOS
  arm64 and x86-64 (the last two cross-compiled, as iyi has no compiler
  there). Unit tests, smoke tests, a self-driving to-do app with screenshots,
  and benchmarks.
- Performance numbers are in
  [Platforms and performance](docs/platforms.md#what-kilim-does-to-stay-fast).

## What 1.0 contains

| Area | At 1.0 |
|---|---|
| Layout | row, column, grid, stack, scroll (both axes), split pane, tabs; alignment, min/max sizes |
| Input | button, checkbox, radio group, toggle switch, slider, number field, text field, password field, multi-line text area, dropdown, date picker, colour picker |
| Display | label (wrapping), image, progress bar, spinner, tooltip, toast |
| Data | virtual list, table with resizable and sortable columns, tree view |
| App | menu bar, context menus, toolbar, status bar, modal and file dialogs, multiple windows, keyboard shortcuts, file drop, cursors, timers and animation, a custom-drawing widget |
| Text | selection, undo/redo, inline IME, Turkish, emoji and CJK; font sizes and weights, styled text, a Markdown view |
| Look | light, dark and high-contrast themes, following the system; rounded corners; CSS-like stylesheets with per-widget styles |
| Platforms | Windows, Linux and macOS on x86-64 and arm64; native backends on Windows, Linux (X11) and macOS |
| Quality | screen-reader support on Windows and macOS, packaging guides, API reference, tutorial, examples gallery |

## Decisions

- **Native backends only.** Windows (Win32), macOS (AppKit) and Linux (X11) each
  have one backend, written against the system's own libraries: one code path to
  test on each platform, and nothing to install or ship beside the app.
- **Five platforms:** Windows x86-64, Linux x86-64, Linux arm64, macOS arm64
  and macOS x86-64.
- **Everything runs in CI**, on every platform, including the benchmarks; a pull
  request that makes kilim slower turns red.
- **Performance comes before new features.**
- **v1.0.0 keeps its date.** What is not ready by the feature freeze on
  14 February moves to 1.1, in the order given under
  [If time runs short](#if-time-runs-short).

## How releases work

- **One release a week**, at the end of the week, with all that was merged in it. A
  fix for a crash or for lost data goes out at once. A merge releases nothing by
  itself: the maintainer starts the release (the `ci` workflow on `master`), and
  semantic-release makes it once CI has passed on every platform. From v0.6.1 to
  v0.32.0 every merge was a release, up to eight on one day.
- Version numbers follow from what ships, so the plan below names weeks and
  themes, not versions.
- Before 1.0, `feat` and breaking changes make a minor release and `fix` or
  `perf` a patch; `docs`, `ci`, `test`, `chore`, `refactor` and `bench` release
  nothing.
- Commit messages stay Conventional Commits, and pull requests are merged
  with a merge commit.
- Each release appends its notes to `CHANGELOG.md` and bumps the version the
  quick start (`docs/quick-start.md`) pins, in a `chore(release)` commit.

## Done

What has shipped, newest first. The [CHANGELOG](CHANGELOG.md) (from v0.6.1)
and the [GitHub releases](https://github.com/Tuntii/kilim/releases) have the
details.

| Release | Date | What it brought |
|---|---|---|
| v0.35.0 | Dec 2026 | What an input method composes is drawn in the text on every system, not over it; a password never goes through an input method; many limits against odd files and messages. |
| v0.34.0 | Dec 2026 | Rows and columns align their children; smallest and largest sizes for every widget; a search field; a table's columns can be resized and its rows filtered. |
| v0.33.0 | Dec 2026 | On Linux, characters the typeface lacks and emoji come from the system's fonts, and what an input method composes is drawn in the field. |
| v0.32.0 | Dec 2026 | What an IME composes is drawn in the field on Windows, as on macOS. |
| v0.31.0 | Dec 2026 | Autocomplete: a text field that offers matching options. |
| v0.30.0 | Dec 2026 | A tray icon with a menu on Windows, macOS and Linux, in the window's own loop. |
| v0.29.x | Dec 2026 | **Kilim Mono**, a monospace typeface; a size and a typeface for one text field; `indent` for Tab in a text area. |
| v0.28.0 | Dec 2026 | A table with columns that sort; a password field; finding a text in a text area. |
| v0.27.0 | Dec 2026 | Several windows, looked after by one `run`; `Kilim.font_size`. |
| v0.26.0 | Dec 2026 | A mask field; a window's icon and smallest size, windows on top, and windows without a frame, a taskbar button or the focus. |
| v0.25.x | Dec 2026 | Window size, place and full screen; typing goes to a list's row; hidden widgets; read-only fields and a longest length; more ways to select text; the system's motion, wheel and caret settings; many fixes. |
| v0.24.0 | Dec 2026 | Tabs and form rows can be added and removed; the keyboard scrolls; shortcuts with F1 to F12, digits and Alt. |
| v0.23.0 | Dec 2026 | A list opens a row with a double click or Enter; the wheel's event says which keys are held. |
| v0.22.0 | Dec 2026 | Messages at the bottom of the window (`Kilim.toast`). |
| v0.21.0 | Dec 2026 | On Windows screen readers read every widget but the Markdown view, and a text by its letters, words and lines. |
| v0.20.x | Dec 2026 | A number field, a colour field, a form, a split pane and a Markdown view; screen readers on Windows; the dark setting on Linux; scrolling by parts of a notch and large clipboard texts on Linux; programs start without the Visual C++ package and are smaller; a graphics driver's colour filter no longer breaks the colours. |
| v0.19.0 | Dec 2026 | One native backend on each platform; timers fire on time on Windows. |
| v0.18.0 | Dec 2026 | Context menus; the system's file and folder dialogs; disabled widgets and forms; a graphics driver reset no longer closes the app on Windows. |
| v0.17.0 | Dec 2026 | `on_close` can keep a window open; an emoji or an accented letter is one character to the keys; long confirmation messages wrap. |
| v0.16.0 | Dec 2026 | The scrollbar drags; a radius for each corner, a width and a colour for each border, `opacity` on widgets, parts and in transitions. |
| v0.15.0 | Dec 2026 | **Kilim Sans**, kilim's own typeface, and `Kilim.face =` for another; each change is painted on its own. |
| v0.14.0 | Dec 2026 | Letter spacing, line height, text alignment and the pointer's cursor in stylesheets. |
| v0.13.0 | Dec 2026 | Vector paths, filled and stroked, anti-aliased on every backend. |
| v0.12.0 | Dec 2026 | Gradients, rounded and blurred images, see-through windows on Windows. |
| v0.11.0 | Dec 2026 | Widget parts in stylesheets (`slider::thumb`, `list-view::row`). |
| v0.10.0 | Dec 2026 | Border widths, soft shadows and colour transitions; anonymous error reports while developing. |
| v0.9.0 | Dec 2026 | **Stylesheets**: CSS-like rules with selectors, states, variables, `@light`/`@dark`, classes, ids and inline styles, in an indented easy form or plain CSS; kilim's own look is a default sheet. |
| v0.8.0 | Dec 2026 | Font sizes and weights in `Canvas` on every backend (synthetic bold); `Image.from_jpeg`, a baseline JPEG decoder in iyi; the list marks the row under the pointer (`Widget#pointer_move`, `Palette#row_hover`). |
| v0.7.0 | Dec 2026 | Images: `Canvas#draw_image` on every backend, `ImageView`, `ImageCache`; light and dark palettes (`win.palette =`), `system_dark?`. |
| v0.6.1 | Dec 2026 | macOS x86-64 passes `CGRect` the x86-64 way. Since this release, every green merge to `master` releases on its own. |
| v0.6.0 | Dec 2026 | Windows that open hidden (`show: false`, `show`/`hide`), a Win32 message hook, `-Dkilim_warp`; Linux arm64 and macOS x86-64 run the whole suite in CI. |
| v0.5.0 | Dec 2026 | **Native X11 backend** on Linux (Xlib + Cairo + FreeType + HarfBuzz), Xft.dpi and live DPI changes. |
| v0.4.1 | Dec 2026 | Partial layout (clean subtrees are skipped), dirty rectangles: each frame is recorded, diffed and only the damage is drawn; Win32 on a D3D11 + flip-model DXGI swap chain; lazy text-area wrapping. |
| v0.4.0 | Dec 2026 | **Native macOS backend** (AppKit + CoreGraphics + CoreText, `NSTextInputClient` inline IME); drag and drop (a `Ui` drag session, list sources and targets, reordering, auto-scroll). |
| v0.3.0 | Nov 2026 | Undo/redo in text fields, label wrapping, double-click and word-wise caret moves, caret API (`caret`, `select_all`, `selected_text`), text area rewraps only what changed, layout before hit-testing, CI upkeep, `--release` docs. |
| v0.2.1 | Nov 2026 | iyi 0.21.0. |
| v0.2.0 | Nov 2026 | What a real app needs: timers, the typed inbox, window shortcuts, `ListView`, text selection, `TextArea`, dropdown and the overlay layer, modal confirmation dialog. |
| v0.1.x | Nov 2026 | First release; semantic-release; layout and draw caching; **native Windows backend** (Win32 + Direct2D + DirectWrite, embedded Noto Sans, IME window at the caret). |

## Still to do

Eight weeks, about five pull requests each. Only what has not shipped is listed;
a week whose items run out early starts the next one.

### Week 1, to 10 January: text input and alignment

All of it shipped in December, up to v0.34.0. Week 2 starts early.

### Week 2, 11 to 17 January: layout and small widgets

1. feat: a grid container.
2. feat: a stack container (children on top of each other).
3. feat: follow the system's light or dark setting by itself (today an app
   asks `system_dark?` and sets `on_system_dark`).
4. feat: spinner.
5. feat: tooltip.

### Week 3, 18 to 24 January: lists and data

1. feat: a virtual list benchmarked at 100,000 rows (rows out of view are
   already skipped when drawing).
2. feat: multiple selection in lists (keyboard included).
3. feat: horizontal and two-axis scrolling.
4. feat: tree view.

### Week 4, 25 to 31 January: rich text

The Markdown view already has links, selection and copy; this week gives them
to any text.

1. feat: styled text spans (bold, italic, colour, monospace), and a rich label
   that wraps them.
2. feat: links, selection and copy in the rich label.
3. feat: a drawn italic Kilim Sans next to the regular and the bold.
4. perf: cache laid-out rich text.
5. test: rich text on every backend.

### Week 5, 1 to 7 February: app features

1. feat: menus inside menus, then a menu bar (native on Windows and macOS).
2. feat: toolbar and status bar.
3. feat: dropping files onto a window.
4. feat: an animation frame callback.
5. feat: date picker.

### Week 6, 8 to 14 February: accessibility, then the feature freeze

1. feat(macos): NSAccessibility.
2. feat(x11): AT-SPI.
3. feat(win32): UI Automation for the Markdown view.
4. feat: a high-contrast theme, and a keyboard-only pass over every widget.
5. docs: the API review, as a list of the last breaking renames.

**14 February: feature freeze.** After it only fixes, the renames, packaging and
docs go in.

### Week 7, 15 to 21 February: stable API and packaging

1. refactor!: the last breaking renames, and short names from a single import
   if iyi allows it by then.
2. chore: move to the newest iyi release (a deliberate, tested upgrade).
3. feat(win32): app icon and manifest in a single exe.
4. docs: packaging on Windows, `.app` bundles on macOS (arm64, x86-64,
   universal) and AppImage on Linux (x86-64, arm64).
5. ci: build the example apps as packages.

### Week 8, 22 to 28 February: v1.0.0

1. example: an examples gallery of five apps, among them a widget gallery, a
   Markdown viewer and a file browser.
2. docs: the tutorial goes on to a packaged app (the API reference is generated
   on [kilim.tuntii.com](https://kilim.tuntii.com)).
3. docs: a migration guide from 0.x and the 1.0 compatibility promise.
4. ci: every platform and benchmark gate required for a release, and breaking
   changes make a major release.
5. release: v1.0.0.

### If time runs short

These move to 1.1 first, in this order: the drawn italic (the slanted one stays),
the date picker, toolbar and status bar, AT-SPI on Linux. None of them changes
the API that 1.0 promises to keep.

## Every week

- **Manual checks on real machines**: Turkish and AltGr typing, a real IME, mouse
  wheel and natural scrolling, drag-resize, idle CPU, 125-150 % scaling, moving
  between displays, and what the week brought.
- **loser moves to the newest kilim**, so that a real app meets each change
  before the API is frozen.
- **Housekeeping**: the project board, issues, and the
  [packs.iyi.dev](https://packs.iyi.dev/github.com/tuntii/kilim) listing.

## After 1.0

- A Wayland backend for Linux.
- X11 follow-ups: clipboard text that survives the app exiting (a
  CLIPBOARD_MANAGER handoff), per-monitor RandR scale, and pixel conversion for
  displays that are not 24/32-bit TrueColor (the X11 backend exits on them today).
- An optional "rebuild the tree from state" layer on top of the retained
  widgets.
- Mobile and web.

## CI matrix

| Platform | Runner | iyi | Backend |
|---|---|---|---|
| Windows x86-64 | `windows-latest` | native | Win32 + Direct2D |
| Linux x86-64 | `ubuntu-24.04` + Xvfb | native | X11 |
| Linux arm64 | `ubuntu-24.04-arm` + Xvfb | cross-compiled on `ubuntu-24.04`, linked on the runner | X11 |
| macOS arm64 | `macos-15` | native | AppKit |
| macOS x86-64 | `macos-15-intel` | cross-compiled on `macos-15`, linked on the runner | AppKit |

Each native row runs `iyi test`, the smoke test, the to-do selftest with a
screenshot, and the benchmarks; the two cross-compiled rows run the tests, the
smoke test and the to-do selftest. iyi 0.22.0 publishes compiler binaries only
for Windows x86-64, Linux x86-64 and macOS arm64, and has no `group`/`spawn` on
x86-64 macOS, so the Intel row skips the threaded inbox checks.
