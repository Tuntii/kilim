# Theming

Widgets draw in the window's **palette**, light by default.

```iyi
import github.com/tuntii/kilim/kilim/theme::{DARK, LIGHT}

win.palette = DARK    # and LIGHT back
```

Everything repaints in the new colours, and on Windows and macOS the title bar
turns dark too.

<!-- shot: overview | The same window in the palette that matches this page: switch your system to light or dark to see the other -->

## Following the system

`win.system_dark?` says whether the system is set to dark mode (Windows, macOS
and SDL; X11 has no such setting and answers `false`). kilim does not switch by
itself; ask at start, and on Windows again when `win.hook` sees
`WM_SETTINGCHANGE`:

```iyi
win.palette = win.system_dark? ? DARK : LIGHT
```

## The palette

A `Palette` (in `kilim/canvas`) names each colour by its role:

| Colour | Used for |
|---|---|
| `bg`, `fg`, `muted` | Window background, text, secondary text (detail lines, placeholders). |
| `border` | Field and control borders. |
| `accent`, `on_accent` | The checked box, primary marks, and what is drawn on them. |
| `button_bg`, `button_hover`, `button_pressed` | Buttons in their three states. |
| `focus_ring` | The ring around the focused widget. |
| `scrollbar` | The scrollbar thumb. |
| `popup_bg` | Dropdown lists and dialogs. |
| `row_selected`, `row_hover` | A list's selected row and the row under the pointer. |
| `selection` | Selected text. |
| `scrim` | The dimming behind a modal. |

`Palette.new(dark, bg, fg, muted, border, accent, on_accent, button_bg,
button_hover, button_pressed, focus_ring, scrollbar, popup_bg, row_selected,
selection, scrim, row_hover)` makes your own; `dark` says whether the title bar
should be dark, and `row_hover` may be left out (it is then halfway between
`bg` and `row_selected`). `Palette.light` and `Palette.dark` are the built-in
ones, also as `LIGHT` and `DARK` in `kilim/theme`.

## Colours in your own widgets

A widget of your own draws with `c.palette.fg`, `c.palette.bg` and the rest
rather than fixed colours, so it follows the window's palette. A `Label` given
its own colour keeps it. The old constants (`FG`, `BG`, ...) in `kilim/theme`
are the light palette's colours.

Metrics (padding, control height, scrollbar width) are constants in
`kilim/theme` for now; moving them into the theme, rounded corners and
per-widget styles are on the [roadmap](../ROADMAP.md).
