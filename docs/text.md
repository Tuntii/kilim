# Text and fonts

kilim's text fields are its own: they behave the same on every platform and
edit Turkish and other non-ASCII text correctly, in the embedded Kilim Sans.
Characters it lacks (emoji, CJK) are [up to the backend](#characters-a-typeface-lacks).

This page is the reference. [Text input](text-input.md) shows how to build a form with them.

<!-- shot: text | Labels in three fonts and a text area with selected Turkish text -->

## Editing keys

In a textbox and a text area:

| Keys | Does |
|---|---|
| Arrows, Home, End | Move the caret. In a text area Up, Down, Home and End move by visual line. |
| Shift + those keys, click and drag, or Shift+click | Select. Held above or below a text area, the pointer scrolls it on. |
| Ctrl+Left/Right (Option on macOS) | Move by word; with Shift, select by word. |
| Ctrl+Backspace/Delete (Option on macOS) | Delete to the start or the end of the word. |
| Ctrl+Home/End | Go to the start or the end of the text. |
| Cmd + an arrow, on macOS | Left and Right go to the ends of the line, Up and Down to those of the text; Cmd+Backspace deletes to the start of the line. |
| Double-click, third click | Select the word, and the paragraph, under the pointer; a drag from there goes on by words or paragraphs. |
| Tab into a textbox | Selects its text, so typing replaces it. A text area keeps its caret. |
| Tab in a text area | Goes to the next widget, unless the text area has an [`indent`](#tab-and-indentation). |
| Ctrl/Cmd+A | Selects all. |
| Ctrl/Cmd+C, X, V | Copy, cut and paste the selection (nothing is copied when it is empty). |
| The middle mouse button, on Linux | Pastes what was selected last, in any program, where the pointer is. |
| Ctrl/Cmd+Z | Undo; typing goes back a word at a time. |
| Ctrl+Y or Ctrl/Cmd+Shift+Z | Redo. |
| Enter | A textbox calls `on_submit`; a text area starts a new line. |

A [number field](widgets.md#number-field) and a [colour field](widgets.md#colour-field)
are textboxes with a few more.

What you see as one character is one step: the caret does not stop inside a
flag, a family emoji or a letter with a combining accent, and Backspace and
Delete take all of it. In scripts typed sign by sign, such as Hindi, Thai and
Arabic, Backspace takes only the last sign.

Among right-to-left letters (Hebrew, Arabic) the caret, the selection and a click
are where the letters are drawn, and Left and Right go to that side. The text still
starts at the field's left edge.

A textbox holds one line: a line break in its text becomes a space, pasted or set from
code. Pasting also turns tabs into spaces and drops other control characters. A text
area keeps line breaks, all of them as `"\n"`, also Word's Shift+Enter (U+000B) and
Unicode's line separator (U+2028).

A right click, the Menu key or Shift+F10 opens a menu with Cut, Copy, Paste, Delete and
Select all, unless the app gave the field a [menu](widgets.md#context-menu) of its own.
Its words are English; for other ones, give the field a menu whose rows call `cut`, `copy`,
`paste` and `select_all`.

## From code

Both widgets have the same caret API. None of these calls `on_change`:

```iyi
box.text = "draft"          # also clears the undo history
box.caret = 3               # a character index, clamped to the text; inside an emoji, its start
box.select_all              # as Ctrl/Cmd+A does, e.g. when focusing a search field
s = box.selected_text       # "" when nothing is selected
```

For an Edit menu there are `box.cut(win.ui)`, `copy` and `paste`. They do what the keys
do, so `on_change` runs.

`text =` on a text area shows the new text from its start. To keep the caret
across a change from outside (a file changed on disk), save and restore it:

```iyi
c = area.caret
area.text = new_text
area.caret = c
```

`on_change` runs on every edit the user makes, with the whole text.

### Finding text

A text area finds a text in what it holds, selects it and scrolls it into view:

```iyi
find = Kilim.textbox("Find", on_change: ->(s : String) { notes.find(s); nil },
  on_submit: ->(s : String) { notes.find_next(s); nil })
win.shortcut(Key::F) { win.ui.focus(find) }                      # Ctrl/Cmd+F
win.shortcut(Key::G) { notes.find_next(find.text) }
win.shortcut(Key::G, shift: true) { notes.find_previous(find.text) }
```

`find_next` and `find_previous` go on from the selection, and around the text's ends.
`find` stays at the selection while it still fits, for a search as the user types. All three
return false, and leave the selection, where there is nothing to find. Capital and small
letters are the same, and so are the Turkish i's; an accent counts: "cafe" does not find
"café".

### Tab and indentation

Tab goes on to the next widget, as everywhere. In a text area for code or notes it can
type instead:

```iyi
code = Kilim.text_area("Code", indent: "    ")   # or "\t"
```

Tab then puts that text in at the caret, and moves all the lines a selection goes over;
Shift+Tab takes as many spaces, or a tab, off the start of the lines. Enter starts a line as
far in as the one before it. Ctrl+Tab still goes to the next widget and Ctrl+Shift+Tab to the
one before, so that nobody is stuck in the text without a mouse; tell your users, for example
in the placeholder. `code.indent = nil` gives Tab back.

## Input methods (IME)

The text being composed is drawn in the field as if it was typed, underlined, with what
follows moved on, and the candidate window opens below it (on macOS the emoji picker,
Ctrl+Cmd+Space, too). It is not in the field's `text` until it is committed. On Windows and Linux a click commits it first; any
other change of the focus drops it.

On Linux this takes an input method that hands over what it composes, and a UTF-8 locale.
ibus does so by itself, fcitx5 once "Use On The Spot Style" is on in the settings of its X
Input Method Frontend. Any other shows the text in a window of its own until it is committed.

An input method gets keys only while a text field has the focus, so a shortcut on a plain
letter works with it on.

## Fonts

`Font.new(size, bold)` (in `kilim/canvas`) is a size in logical units and
regular or bold. A label takes its font from the builder or later:

```iyi
title = Kilim.label("Settings", size: 22, bold: true)
title.font = Kilim::Canvas::Font.new(18_f32)
```

A widget of your own draws and measures in a font with
`c.text(x, y, s, colour, font)`, `c.measure(s, font)` and `c.line_height(font)`;
without a font they use the default one. Where the letters of a line are drawn,
right-to-left ones too, `c.letters(s, font)` says: `x(i)` of the place before character
`i`, `near(x)` for a click and `spans(from, upto)` for a selection.

### The size of all text

Text that names no size is 15 units high. `Kilim.font_size =`, before the window opens,
changes that for the whole app, text fields, lists and tabs included, which a stylesheet's
`font-size` does not reach:

```iyi
Kilim.font_size = 12
win = Kilim.window("Notes", 800, 600, root)
```

A `size:` or a `font-size` of its own still wins. Only text changes: a button stays 30
units high until a [stylesheet](styling.md) gives it another `height`.

### The font of one text field

A text field and a text area take a size and a typeface of their own, for code in
[Kilim Mono](#kilim-mono):

```iyi
import github.com/tuntii/kilim/kilim/kilim_mono::{KILIM_MONO}

code = Kilim.text_area("Code", size: 13, face: KILIM_MONO, indent: "    ")
code.font = Kilim::Canvas::Font.new(16_f32, face: KILIM_MONO)   # later, to zoom
```

The placeholder is in that font, too. The other fields made of a text field (number, password,
search, masked, colour) have `font =`. A one-line field stays as high as its style says; for large
text give it a `height`.

### Typefaces

Text is drawn in Kilim Sans, a typeface drawn for kilim: a soft humanist sans
with open shapes for text at 12 to 16 units, figures of one width, and a regular
and a bold. Its Greek, Cyrillic and symbols are Noto Sans's. `Kilim.face =`, before the window opens, changes the
typeface of the whole app; `face:` changes one text's:

```iyi
import github.com/tuntii/kilim/kilim/noto_sans::{NOTO_SANS}

Kilim.face = NOTO_SANS          # what kilim used up to 0.14; adds about 620 KB

MINE = Kilim::Face::Face.new({{ read_file("#{__DIR__}/my.ttf") }})
title = Kilim.label("Settings", size: 22, face: MINE)
```

A `Face` holds the bytes of a TrueType or OpenType file, embedded as above or
read at start (`Face.new(File.read(path))`). `Face.new(regular, bold: Face.new(heavy))`
gives it a bold of its own. Without one the backend makes bold from the regular:
DirectWrite and Cairo embolden the glyphs, and CoreText strokes them, so
on macOS such a bold measures as wide as regular. Make each face once and keep it. A
file the platform cannot read is drawn in Kilim Sans. Load only typefaces you trust: the
platform reads them inside your app, and a damaged one can hold it up. Before Windows 10 1703
no font can be loaded from memory and text is in Segoe UI. A stylesheet cannot
set the typeface yet.

### Kilim Mono

<!-- shot: mono | A text area with code in Kilim Mono, above a label in its bold -->

`KILIM_MONO` is Kilim Sans's monospace sibling, for code, logs and columns: every character
is as wide, the zero has a dot, and `l`, `1`, `I` and `|` are told apart. It has a regular
and a bold. Only a program that imports `kilim/kilim_mono`, as above, carries it (about
200 KB).

It has the letters of the languages of Europe in Latin script, Turkish among them, of
Azerbaijani and Vietnamese, and common punctuation, currency and number signs, but no Greek,
no Cyrillic, no arrows and no box drawing. Those come from the system's fonts, often in
another width.

### Characters a typeface lacks

A character the chosen typeface does not have comes from the system's fonts. One that no
font has is an empty box.

On Linux fontconfig finds the font, among those the system has: Chinese, Japanese and Korean
need one such as Noto Sans CJK (`fonts-noto-cjk` on Debian and Ubuntu), emoji one such as
Noto Color Emoji (`fonts-noto-color-emoji`). Desktops bring both along; a container or a
small system may not. A character that Chinese and Japanese write differently may be drawn in
the other one's form there. A line's pieces follow the direction of its first letter: several
Hebrew words in an English line do not come out in the right order.

### Italic

A [Markdown text](widgets.md#markdown) sets its emphasis in italic: the letters of
the typeface, slanted by about 12 degrees as they are drawn. It measures as wide as
the upright. In a widget of your own, `style.font.slanted` is the same font in italic.

A drawn italic and styled text spans are on the [roadmap](../ROADMAP.md).
