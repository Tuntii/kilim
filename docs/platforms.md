# Platforms and performance

## Backends

| Platform | Default backend | Fallback |
|---|---|---|
| Windows x86-64 | Win32 + Direct2D + DirectWrite, on a D3D11 flip-model swap chain | SDL3 with `-Dsdl` |
| macOS arm64 and x86-64 | AppKit + CoreGraphics + CoreText | SDL3 with `-Dsdl` |
| Linux x86-64 and arm64 | Xlib + Cairo + FreeType + HarfBuzz (X11; Wayland through XWayland) | SDL3 with `-Dsdl` |

The native backends need no libraries beyond what the system has (on Linux,
the X11, Cairo, FreeType and HarfBuzz packages your distribution ships). The
same app code runs on every backend; `-Dsdl` picks SDL3 + SDL3_ttf everywhere,
which then has to be installed: see [Installation](installation.md#sdl3-and-sdl3_ttf-optional).

| Build flag | Does |
|---|---|
| `-Dsdl` | Use the SDL3 backend instead of the native one. |
| `-Dkilim_warp` | Windows: draw with WARP, the software rasterizer, first (less memory, more CPU). |
| `--release` | iyi's optimiser: kilim's own work runs three to five times faster. |

## Release builds

Ship with `iyi build --release main.iyi -o app`. A release build of the to-do
example takes about 9 s to build instead of 1.5 s and is 935 KB instead of
1.1 MB, so keep debug builds for day-to-day work. Every built program embeds
Kilim Sans, regular and bold (about 640 KB).

## What kilim does to stay fast

- **Idle means idle.** The loop sleeps until an event, a timer or an inbox
  send arrives; nothing is drawn when nothing changed.
- **Partial layout.** Only the widgets that changed (and the ones they move)
  are laid out again; widget sizes are cached.
- **Partial redraw.** Each frame is recorded and compared with the one before;
  on Windows, macOS and Linux (X11) only the area where they differ is drawn
  again and handed to the compositor or the X server. SDL draws a changed frame
  whole.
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
the native backend end to end with pixel checks, a self-driving to-do app that
writes a screenshot, and the benchmarks.

| Platform | Runner | Backend |
|---|---|---|
| Windows x86-64 | `windows-latest` | Win32 + Direct2D, and SDL with `-Dsdl` |
| Linux x86-64 | `ubuntu-24.04` + Xvfb | native X11; SDL with `-Dsdl` |
| Linux arm64 | `ubuntu-24.04-arm` + Xvfb (cross-compiled) | native X11 |
| macOS arm64 | `macos-15` | AppKit, and SDL with `-Dsdl` |
| macOS x86-64 | `macos-15-intel` (cross-compiled) | AppKit |

CI has no real screen, so some things are checked by hand before releases:
typing from a real keyboard (Turkish, AltGr), a real IME, wheel and trackpad
scrolling, drag-resizing, idle CPU and display scaling. The checklist is in the
[contributing guide](contributing.md#what-ci-cannot-see).

## Not supported yet

- Multiple windows per process, a menu bar and context menus.
- Accessibility (screen readers) and a high-contrast theme.
- Styled spans inside one text.
- Inline IME composition on Windows and Linux: until text is committed, the input
  method shows it in its own window.
- Wayland as a native backend, mobile and web.

See the [roadmap](../ROADMAP.md).
