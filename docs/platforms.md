# Platforms and performance

## Backends

| Platform | Backend |
|---|---|
| Windows x86-64 | Win32 + Direct2D + DirectWrite, on a D3D11 flip-model swap chain |
| macOS arm64 and x86-64 | AppKit + CoreGraphics + CoreText |
| Linux x86-64 and arm64 | Xlib + Cairo + FreeType + HarfBuzz (X11; Wayland through XWayland) |

They need no libraries beyond what the system has (on Linux,
the X11, Cairo, FreeType and HarfBuzz packages your distribution ships). The
same app code runs on every backend.

| Build flag | Does |
|---|---|
| `-Dkilim_warp` | Windows: draw with WARP, the software rasterizer, first (less memory, more CPU). |
| `--release` | iyi's optimiser: kilim's own work runs three to five times faster. |

## What differs between them

Widgets, layout, stylesheets, text editing, drag and drop, timers, shortcuts and images are
the same everywhere. These are not:

| | Windows | macOS | Linux |
|---|---|---|---|
| Sharp on a display with another scale | yes, each its own | yes, each its own | one scale for all (`Xft.dpi`) |
| [Input methods](text.md#input-methods-ime): the text being composed | in the field | in the field | in the field, with ibus; fcitx5 has a setting |
| Characters the typeface lacks | from the system's fonts | from the system's fonts | from the system's fonts, where fontconfig is |
| [Following light and dark](theming.md) | yes | yes | yes, where the desktop says |
| The title bar in the window's palette | yes | yes | up to the window manager |
| [File dialogs](windows.md#file-dialogs) | the system's | the system's | the desktop's portal, zenity or kdialog |
| [Screen readers](widgets.md#screen-readers) | read the widgets | hear notes | hear notes |
| [`win.icon`](windows.md#icon-title-and-kind-of-window) | the window's | the app's, in the Dock | the window's, where the desktop shows it |
| [A tray icon](windows.md#a-tray-icon) | in the notification area | in the menu bar, in its colour | where the desktop takes StatusNotifierItems |
| [See-through windows](windows.md#see-through-windows) | yes | no | no |
| [A hook for the system's messages](windows.md#hidden-windows-and-tray-apps) | yes | no | no |
| [Work on other threads](windows.md#background-work-the-inbox) | yes | arm64 only | yes |
| Copied text once the app has closed | stays | stays | is gone, unless a clipboard manager keeps it |
| [The middle mouse button](text.md#editing-keys) pastes what is selected | no | no | yes |

## Release builds

Ship with `iyi build --release main.iyi -o app`. A release build of the to-do
example takes about 19 s instead of 3 s, so keep debug builds for day-to-day work.

What a release build of kilim v0.36.0 weighs, measured in CI:

| Program | Windows x86-64 | macOS arm64 | Linux x86-64 |
|---|---:|---:|---:|
| A window with a line of text | 1.8 MB | 2.3 MB | 4.5 MB |
| The to-do example | 1.9 MB | 2.4 MB | 4.7 MB |

About 640 KB of each is Kilim Sans, regular and bold. CI stops a change that makes one of
them more than 3 % bigger.

On Windows a program built like that opens a console window beside its own when it is
started from the Explorer. To ship one without:

```sh
iyi build --release main.iyi -o app --link-flags "/SUBSYSTEM:WINDOWS /ENTRY:mainCRTStartup"
```

What it prints then goes nowhere, so keep the console while you develop.

## What kilim does to stay fast

- **Idle means idle.** The loop sleeps until an event, a timer or an inbox
  send arrives; nothing is drawn when nothing changed.
- **Partial layout.** Only the widgets that changed (and the ones they move)
  are laid out again; widget sizes are cached.
- **Partial redraw.** Each frame is recorded and compared with the one before;
  only the area where they differ is drawn again. macOS and the X server are
  handed only that area too; Windows gets the whole frame, as a graphics
  driver's colour filter may have painted over the one shown last.
- **Skipping what is out of view.** Rows scrolled out of view are not drawn,
  and rendered text is reused.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../assets/readme/performance-dark.svg">
  <img src="../assets/readme/performance-light.svg" alt="Time one action takes in a 10 000-row kilim app, log scale, against one frame at 60 Hz (16.7 ms): window resized 2.3 ms, one row's text changed 0.509 ms, keystroke in a 10 000-line text area 0.238 ms, keystroke in a text box 0.108 ms, a frame where nothing changed 0.085 ms, a 10 000-row list view drawn 0.003 ms, pointer moved 0.002 ms" width="760">
</picture>

Every action fits many times into one frame at 60 Hz. These are the medians of
[`bench/core.iyi`](../bench/core.iyi) on Linux x86-64, measured on 20 December 2026; CI
runs it on every platform.

![A list of 10 000 rows scrolled faster and faster, with the time of each frame shown above it, about 3 ms](../assets/readme/scroll.gif)

The number above the list is the frame time measured in the clip itself: software
rendering at 2x on a Linux server, so a desktop GPU does better.

Median milliseconds for a frame of the to-do list in which everything is laid
out and drawn again (after a resize), on a Windows desktop, iyi 0.22.0
(`bench/core.iyi` is layout and drawing without a window; `bench/render.iyi`
adds Direct2D and presenting to a real window):

| rows | core, debug | core, `--release` | native window, debug | native window, `--release` |
|---:|---:|---:|---:|---:|
| 100 | 0.055 | 0.013 | 0.36 | 0.29 |
| 1,000 | 0.39 | 0.13 | 0.78 | 0.33 |
| 10,000 | 4.0 | 0.95 | 5.0 | 1.4 |

Typing 50 characters into a 10,000-row window, with a frame after each, takes
about 28 ms in a debug build and 14 ms with `--release`: only the text field is
laid out and repainted again. Most of what is left is Direct2D handing the frame to
the GPU and DXGI presenting it, about 0.17 ms a frame.

## Scaling and displays

Sizes are logical pixels. Windows follows per-monitor DPI (125-150 % and moving
between monitors), macOS draws at the Retina scale, and X11 reads `Xft.dpi`
and follows live changes to it. Per-monitor scale on X11 (RandR) is not
supported.

## Tested in CI

Every commit runs on five platforms: the unit tests, a smoke test that drives
the backend end to end with pixel checks, a self-driving to-do app that
writes a screenshot, and the benchmarks.

| Platform | Runner | Backend |
|---|---|---|
| Windows x86-64 | `windows-latest` | Win32 + Direct2D |
| Linux x86-64 | `ubuntu-24.04` + Xvfb | X11 |
| Linux arm64 | `ubuntu-24.04-arm` + Xvfb (cross-compiled) | X11 |
| macOS arm64 | `macos-15` | AppKit |
| macOS x86-64 | `macos-15-intel` (cross-compiled) | AppKit |

The smoke tests of the three systems type one list of texts into a text field and a text
area: Turkish letters, some with a dead key and with AltGr, emoji made of several
characters, and Chinese, Japanese and Korean. Each is walked over with the arrow keys,
deleted, selected, copied, pasted and undone
([`examples/smoke_texts.iyi`](../examples/smoke_texts.iyi)). The keys are made by the test.
All three do the same with them. Which key is a dead one is up to the system's keyboard: `^`
on a Turkish one is on Windows, and types itself on Linux.

CI has no real screen, so some things are checked by hand before releases:
typing from a real keyboard (Turkish, AltGr), a real IME, wheel and trackpad
scrolling, drag-resizing, idle CPU and display scaling. The checklist is in the
[contributing guide](contributing.md#what-ci-cannot-see).

## Not supported yet

- A menu bar, and drags from one window to another.
- Accessibility: [screen readers](widgets.md#screen-readers) read kilim's widgets on
  Windows only. The Markdown view, macOS and Linux are missing, as is a high-contrast
  theme.
- Styled spans inside one text.
- On Linux: Wayland as a native backend, pasting text over 64 MB, and displays that
  are not 24 or 32-bit TrueColor.
- Mobile and web.

See the [roadmap](../ROADMAP.md).
