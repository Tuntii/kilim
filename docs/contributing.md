# Contributing

kilim lives at [github.com/Tuntii/kilim](https://github.com/Tuntii/kilim).
Issues and pull requests are welcome; issues labelled
[good first issue](https://github.com/Tuntii/kilim/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
are a good place to start.

## Working on kilim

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
100, 1,000 and 10,000 list rows); CI shows them in the job summary:

```sh
iyi run bench/core.iyi     # layout, draw traversal, hit-testing, typing; no SDL
iyi run bench/render.iyi   # one full frame in a real window, text included
iyi run bench/idle.iyi     # how often an untouched window wakes up, per second
```

The README's pictures come from a real window under X11 (`xvfb-run` works):

```sh
iyi run --release examples/readme_media.iyi -- media   # frames as BMP
python3 scripts/readme_media.py media                   # showcase.png, motion.gif, scroll.gif
python3 scripts/perf_chart.py                           # performance-{light,dark}.svg
```

Kilim Sans is drawn by `scripts/build_font.py`; its Greek, Cyrillic and symbols come
from Noto Sans v2.015.

Tests under `test/` must not import the `kilim` facade: it pulls in the
platform backend, which the test runner on Linux cannot link before the X11
packages are installed.

In CI (`SDL_RENDER_DRIVER=software`), a run that cannot open a window is retried with
`SDL_VIDEO_DRIVER=offscreen`. Screenshots are uploaded as BMP artifacts.

Progress is tracked on the [project board](https://github.com/users/Tuntii/projects/4).

## Commits and releases

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/)
(`feat:`, `fix:`, `perf:`, `docs:`, `ci:`, `bench:` and so on), because releases
are cut from them. After every merge to `master` whose CI passes,
[semantic-release](https://github.com/semantic-release/semantic-release) tags
the next version, publishes the release notes, adds them to the
[changelog](../CHANGELOG.md) and bumps the version the
[quick start](quick-start.md) pins.

Before 1.0, `feat` and breaking changes (`feat!:` or a `BREAKING CHANGE:`
footer) make a minor release and `fix` and `perf` a patch. Other types
(`docs`, `ci`, `test`, `chore`, `refactor`, `bench`) release nothing. Pull
requests are merged with a merge commit rather than squashed, so each commit
keeps its message.

## What CI cannot see

CI runs without a visible display, so check these by hand on a real screen:

- Typing Turkish text from a real keyboard, and AltGr characters such as `@`.
- Scrolling with the mouse wheel and by dragging the scrollbar, and the scroll
  direction on macOS with natural scrolling.
- Resizing the window by dragging: the layout should follow without freezing.
- CPU use while idle should be close to 0 %. CI counts how often an idle window wakes
  up (`bench/idle.iyi`), but not on a real desktop.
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
- File dialogs on Linux: under GNOME and KDE the desktop's own opens, in front of
  the window, with its type menu. In CI, scripts stand in for the portal and zenity.
- On Linux (X11), under a real window manager: with `Xft.dpi: 192` in
  `~/.Xresources` the UI is twice the size and sharp; a Turkish layout types
  ç, ğ, ı, İ, ö, ş and ü both with ibus running and with it stopped (`XMODIFIERS`
  still set); a held key repeats in a text field while a held Enter confirms a
  dialog once; Shift+Tab moves focus backwards; Ctrl+C/V work with a Russian or
  Greek layout active.

## This documentation

These pages are the Markdown files in `docs/`, built by
`scripts/build-docs.py` into a static site; the [API reference](api/index.html)
comes from the doc comments in the source, through `iyi doc --json`. A doc
comment is the `#` comment right above a `pub` definition. The README stays
short: how something works goes on a page here.
