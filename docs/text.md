# Text and fonts

kilim's text fields are its own: they behave the same on every platform and
edit Turkish and other non-ASCII text correctly, with an embedded Noto Sans
font. On Windows, characters the font lacks (emoji, CJK) come from the system's
font fallback.

<!-- shot: text | Labels in three fonts and a text area with selected Turkish text -->

## Editing keys

In a textbox and a text area:

| Keys | Does |
|---|---|
| Arrows, Home, End | Move the caret. In a text area Up, Down, Home and End move by visual line. |
| Shift + those keys, or click and drag | Select. |
| Ctrl+Left/Right (Option on macOS) | Move by word; with Shift, select by word. |
| Double-click | Selects the word under the pointer. |
| Ctrl/Cmd+A | Selects all. |
| Ctrl/Cmd+C, X, V | Copy, cut and paste the selection (nothing is copied when it is empty). |
| Ctrl/Cmd+Z | Undo; typing goes back a word at a time. |
| Ctrl+Y or Ctrl/Cmd+Shift+Z | Redo. |
| Enter | A textbox calls `on_submit`; a text area starts a new line. |

Pasting into a textbox turns line breaks and tabs into spaces and drops other
control characters; a text area keeps line breaks (as `"\n"`).

## From code

Both widgets have the same caret API. None of these calls `on_change`:

```iyi
box.text = "draft"          # also clears the undo history
box.caret = 3               # a character index, clamped to the text
box.select_all              # as Ctrl/Cmd+A does, e.g. when focusing a search field
s = box.selected_text       # "" when nothing is selected
```

`text =` on a text area shows the new text from its start. To keep the caret
across a change from outside (a file changed on disk), save and restore it:

```iyi
c = area.caret
area.text = new_text
area.caret = c
```

`on_change` runs on every edit the user makes, with the whole text.

## Input methods (IME)

On macOS the text being composed is drawn in the field, underlined at the
caret, and the candidate window and the emoji picker (Ctrl+Cmd+Space) open
there. On Windows and Linux text typed through an input method arrives when it
is committed; until then the input method shows it in its own window (on
Windows kilim places that window next to the caret). Inline composition on Windows and Linux is on
the [roadmap](../ROADMAP.md).

## Fonts

`Font.new(size, bold)` (in `kilim/canvas`) is a size in logical units and
regular or bold. The default size is `FONT_SIZE` (15). A label takes its font
from the builder or later:

```iyi
title = Kilim.label("Settings", size: 22, bold: true)
title.font = Kilim::Canvas::Font.new(18_f32)
```

A widget of your own draws and measures in a font with
`c.text(x, y, s, colour, font)`, `c.measure(s, font)` and `c.line_height(font)`;
without a font they use the default one.

Every backend draws from the one embedded Noto Sans Regular face and makes
bold itself: DirectWrite, SDL_ttf and Cairo embolden the glyphs, and CoreText
strokes them, so on macOS bold measures as wide as regular. Real bold and
italic faces, styled text spans and a Markdown view are on the
[roadmap](../ROADMAP.md).
