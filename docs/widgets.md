# Widgets

`import github.com/tuntii/kilim` gives you these builders under `Kilim`. Each
returns the widget, so you can keep it and change it later.

<!-- shot: overview | Label, textbox, dropdown, checkbox and buttons together -->

| Builder | What it is |
|---|---|
| `window(title, width, height, child, show:)` | The app window; `.run` starts the event loop. See [Windows, timers and threads](windows.md). |
| `column(children, padding:, spacing:, sizing:)` | Lays its children out top to bottom. See [Layout](layout.md). |
| `row(children, padding:, spacing:, sizing:)` | Lays its children out left to right. |
| `grid(children, columns:, padding:, spacing:, sizing:)` | Children row by row in columns that line up. See [Grid](layout.md#grid). |
| `panel(children, padding:, spacing:, background:, border:, radius:, sizing:)` | A column on a card: background, border, round corners. |
| `label(text, wrap:, size:, bold:, color:, muted:)` | Text. |
| `button(text, on_click:, primary:, sizing:)` | A clickable button; `primary` fills it with the accent. |
| `checkbox(text, checked:, on_change:, sizing:)` | A checkbox with a label. |
| `toggle(text, checked:, on_change:, sizing:)` | An on/off switch. |
| `radio_group(options, selected:, on_change:, sizing:)` | One of a few options, all in view. |
| `textbox(placeholder, on_change:, on_submit:, sizing:)` | A single-line text field. |
| `search(placeholder, on_change:, on_submit:, sizing:)` | A text field with a cross that empties it. |
| `password(placeholder, on_change:, on_submit:, sizing:)` | A text field that shows dots. |
| `number(value, min:, max:, step:, decimals:, on_change:, sizing:)` | A number, typed or stepped, kept in its range. |
| `autocomplete(options, placeholder, on_pick:, on_change:, on_submit:, sizing:)` | A text field that offers matching options. |
| `color(value, alpha:, on_change:, sizing:)` | A colour, typed or picked. |
| `text_area(placeholder, on_change:, sizing:)` | A multi-line text field that wraps and scrolls. |
| `dropdown(options, selected:, on_change:, sizing:)` | A choice from a list that opens as an overlay. |
| `menu(&rows)` | The menu a right click on a widget opens. |
| `menu_item(text, on_click:, shortcut:, checked:)`, `menu_separator` | A row of a menu, and a line between two rows. |
| `slider(min, max, value:, step:, on_change:, sizing:)` | A value in a range, dragged or set with the keys. |
| `progress_bar(value, sizing:)` | How much of something is done, 0 to 1. |
| `spinner(running, sizing:)` | A turning sign that something is going on. |
| `list_view(on_select:, sizing:)` | A selectable list of one- or two-line rows. |
| `table(columns, on_select:, on_open:, sizing:)` | Rows of cells under headings that sort them. |
| `markdown(text, on_link:, sizing:)` | A Markdown text to read, select and copy. |
| `scroll(child, sizing:)` | A vertically scrolling viewport. |
| `stack(children, x:, y:, padding:, sizing:)` | Its children on top of each other. See [On top of each other](layout.md#on-top-of-each-other). |
| `form(labels, fields, padding:, spacing:, sizing:)` | Labels in one column, their fields in the next. See [Forms](layout.md#forms). |
| `split(first, second, at:, min_first:, min_second:, on_change:, sizing:)` | Two panes and a line between them that the user moves. |
| `tabs(titles, pages, selected:, on_change:, sizing:)` | Pages behind a row of tabs, one shown at a time. |
| `image(img, size:)` | An image, scaled to fit. See [Images](images.md). |
| `confirm(ui, title, message, ok_text, cancel_text, &on_ok)` | A modal confirmation dialog. |
| `toast(ui, text, action, bad:, close_text:, &on_action)` | A short message at the bottom of the window. |

Every builder but `window`, `menu`, `menu_separator`, `confirm` and `toast` also takes
`id:`, `classes:` and `style:`, for [stylesheets](styling.md):
`Kilim.button("Save", classes: "wide", style: "radius: 999")`. Those of the
widgets that take input also have `disabled:`: see
[Disabled widgets](#disabled-widgets).

## Label

```iyi
title = Kilim.label("Inbox", size: 22, bold: true)
note = Kilim.label("A long paragraph that wraps to the width it is given.", wrap: true)
title.text = "Inbox (3)"
```

`text =` changes the text. A line break in it (`"\n"`) starts a new line, and a line that
is wider than its place ends in "…". With `wrap: true` the lines break at spaces instead
to fit the width, and it grows to as many lines as that takes; give it its width (a
column, or `fill` in a row). `size` and `bold` set its font, and `font =` changes it
later: see [Text and fonts](text.md#fonts).

```iyi
hint = Kilim.label("Saved two minutes ago", muted: true)
brand = Kilim.label("kilim", bold: true, color: Kilim.hex("#0f766e"))
```

`muted: true` draws it in the palette's secondary colour, for captions and
hints; `color:` gives it a colour of its own, which it keeps in every palette.

## Button

```iyi
save = Kilim.button("Save", -> { save_file; nil })
```

Space and Enter click it when it has focus. The block runs on the UI thread
and may change any widget.

```iyi
send = Kilim.button("Send", -> { send_mail; nil }, primary: true)
```

A primary button is filled with the palette's accent and written in
`on_accent`: give it to the one action a screen leads to. `primary =` changes
it later, and `text =` and `on_click =` make of Play a Pause.

Its text is one line, as are those of checkboxes, toggles, radio groups, dropdowns, tabs,
menus and list rows: a line break in them is drawn as a space.

## Toggle and radio group

```iyi
wifi = Kilim.toggle("Wi-Fi", checked: true, on_change: ->(on : Bool) { set_wifi(on); nil })
size = Kilim.radio_group(["Small", "Medium", "Large"], selected: 1,
  on_change: ->(i : Int32) { set_size(i); nil })
wifi.checked = false   # neither calls on_change
size.selected = 2
```

A toggle is a checkbox drawn as a switch: a click or Space flips it, and it has
the same `checked` and `on_change`. A radio group is one widget for the whole
column and takes the focus as one: Up and Down (or Left and Right) move the
choice, Home and End go to the ends. `selected: -1` starts with none chosen.

<!-- shot: choices | Toggles, a radio group and a primary button -->

## Checkbox

```iyi
done = Kilim.checkbox("Water the plants", on_change: ->(on : Bool) { mark(on); nil })
done.checked = true   # does not call on_change
```

Space toggles it; a held key does not toggle it again and again. For a list of tasks, a
stylesheet can strike a checked one through:

```css
checkbox:checked { text-decoration: line-through }
```

## Textbox and text area

```iyi
search = Kilim.textbox("Search...", on_change: ->(s : String) { filter(s); nil },
  on_submit: ->(s : String) { open_first(s); nil })
notes = Kilim.text_area("Notes")
```

A textbox is one line; Enter calls `on_submit`. A text area wraps words,
scrolls on its own and takes Enter as a new line. Both have selection, copy and
paste, undo and redo, and a caret API for code: see [Text and fonts](text.md).

```iyi
title = Kilim.textbox("Title", max_length: 80)
report = Kilim.text_area(read_only: true)
```

`max_length` is the most characters the user can bring the text to; a longer paste is cut
there. An emoji can count as several, and is never cut in two. A `read_only` text can be
selected and copied, not changed, and stays black where a [disabled](#disabled-widgets)
one is grey. Your code can still set either text to anything. A number field, a masked
field and a colour field have `read_only =` too.

## Number field

```iyi
size = Kilim.number(12, min: 6, max: 72, step: 0.5,
  on_change: ->(v : Float64) { settings.font_size = v; nil })
size.value = 13   # does not call on_change
```

The value changes, and `on_change` runs, when the user is done: on Enter, on
leaving the field and at each step, not while typing. A press elsewhere and a
window shortcut (Ctrl+S) count what is typed before they do anything else. In a
dialog, Enter is also its OK.

| | Does |
|---|---|
| Up, Down, the two arrows | One step; held, they repeat and get faster. |
| Page Up, Page Down | Ten steps. |
| The wheel | A step a notch, only while the field has the focus and the pointer was moved onto it: scrolling a page never changes a number that passes under the pointer. |
| Escape | Takes back what was typed; the next one is the dialog's. |

`0,5` and `0.5` are both read; the field writes a point. It takes as many
decimals as `step`, `min` and `max` have (none for `step: 1`), or `decimals:`.
Nothing is guessed: in a field for whole numbers `1.000`, a thousand to some
readers, is refused rather than read as 1. `min` and `max` may be left out.
`min =`, `max =` and `step =` change them later: the value moves into the new range
without a call of `on_change`. A slider has them too.

A text the field does not take is marked while it is typed, with a red outline
and an exclamation mark. On Enter or on leaving, the old value comes back and a
note says why: "100 is more than 72. 12 stays." A screen reader says it too:
Narrator, NVDA or JAWS on Windows, VoiceOver on macOS, Orca on Linux. For
another language, give the field your words:

```iyi
size.explain = ->(why : Kilim::NumberField::Problem, typed : String) do
  why.too_high? ? "#{typed} çok büyük, en çok 72" : "#{typed} olmadı"
end
```

<!-- shot: number | A number field, one with a text it does not take, and the note that says why -->

## Masked field

```iyi
phone = Kilim.masked("(999) 999-9999", on_change: ->(s : String) { check(s); nil })
phone.complete?   # nothing is left to type

price = Kilim.masked("$#,##0.00")
price.amount = 125050_i64   # shows $1,250.50; does not call on_change
```

A masked field keeps its text in a pattern while it is typed, pasted or set. `9` is a
digit, `a` a letter and `*` either; all other signs are the pattern's own, and the field
puts them in. What does not fit is left out. Without a `placeholder` it shows the
pattern: `(___) ___-____`.

A pattern with a `#` is an amount of money, written as in a spreadsheet:

| Pattern | Shows |
|---|---|
| `$#,##0.00` | `$1,250.50` |
| `₺#.##0,00` | `₺1.250,50` |
| `#.##0,00 €` | `1.250,50 €` |
| `# ##0,00 €` | `1 250,50 €` |
| `¥#,##0` | `¥1,250` |

`amount` is counted in the pattern's smallest unit, 125050 for `$1,250.50`, as a `Float64`
cannot hold 0.10 exactly; it is nil while nothing is typed. `pattern =` changes the
currency and keeps the amount, for a dropdown beside the field.

The point and the comma keys both type the decimal sign, whichever the pattern has. A
thousand may still be written out: in `₺#.##0,00`, `1.25` is 1,25 and `1.250` is 1.250.
The field adds the decimals when the user leaves it. A pasted amount takes the place of
the one there and is read in any of these ways of writing it; nothing is guessed: `1,250`
is refused where a comma is the decimal sign, and a note says so. For another language,
give the field your words:

```iyi
price.explain = ->(pasted : String) { "\"#{pasted}\" bir tutar değil" }
```

A stylesheet reaches it as a `textbox`.

<!-- shot: masked | A phone number half typed, and amounts with their currency before and after them -->

## Autocomplete

```iyi
city = Kilim.autocomplete(cities, "City", on_pick: ->(i : Int32) { show(cities[i]); nil })
```

A text field that offers up to ten of its options (`most =` for another number) as the user
types: first those that start with the text, then those with it further in. Capitals make no
difference. Down marks the first, Up and Down move the mark, Enter or a click picks, Escape
closes the list. With nothing marked Enter keeps the text and submits it. Down also opens
the list, in an empty field with the first options. For a choice from a few, all in
view, a [dropdown](#dropdown) is simpler.

`on_pick` gets the index in `options`; `on_change` hears of a pick like of any other edit.
The user may leave a text that is none of the options, so check `text` if yours has to be.

Options may come later, as from a database: ask for them in `on_change` and give them to
`options =` when they are there, say from an [inbox](windows.md#background-work-the-inbox).
If the user still waits for them, the list opens then.

A stylesheet reaches the field as a `textbox`, and the list as a dropdown's.

<!-- shot: autocomplete | A field with "an" typed in it and the cities that match -->

## Search field

```iyi
find = Kilim.search("Search", on_change: ->(s : String) { show_matches(s); nil })
```

A text field with a cross at its end while it has a text. The cross and Escape empty it, which
calls `on_change`, and undo brings the text back. In an empty field Escape goes on to the
dialog around it. `find.clear` does it from code. A stylesheet reaches it as a `textbox`.

## Password field

```iyi
secret = Kilim.password("Password", on_submit: ->(s : String) { log_in(s); nil })
see = Kilim.checkbox("Show password", on_change: ->(on : Bool) { secret.shown = on; nil })
```

A text field that shows a dot for each character. The user can paste into it but not copy or
cut from it, a double click and Ctrl with an arrow take all of it as one word, and a screen
reader hears that it is a password, not what it is. `text` gives your code the text as typed.

Input methods do not see what is typed into it. Accents typed with a dead key still work.

`shown = true` shows the text, and the field is then one like any other.

kilim keeps the text in memory like any other text and does not wipe it afterwards.

A stylesheet reaches it as a `textbox`.

<!-- shot: password | Two password fields, the second one shown -->

## Colour field

```iyi
heart = Kilim.color("#e5484d", on_change: ->(c : Kilim::Canvas::Color) { settings.heart = c; nil })
heart.value = Kilim.hex("#30a46c")   # does not call on_change
shade = Kilim.color("#00000080", alpha: true)
```

The user types a colour or picks one: a press on the swatch at the field's end, or
Down, opens the picker. The focus stays in the field, so typing goes on while it is
open. The value changes, and `on_change` runs, at each move in the picker, on Enter
and on leaving the field, not while typing.

| Keys while the picker is open | |
|---|---|
| Left, Right | Less and more colour. |
| Up, Down | Brighter and darker. |
| Page Up, Page Down | The hue. |
| Shift with Page Up, Page Down | More and less solid, with `alpha: true`. |
| Shift with an arrow | Ten steps. Held keys repeat and get faster. |
| Enter | Closes it, as a click outside it or going to another window does. |
| Escape | Closes it and brings back the colour from before. |

`#e5484d`, `E5484D` and `#e54` are read; the field writes `#e5484d`. With
`alpha: true` two more digits say how solid the colour is (`#e5484d80`, or `#e548`
for short). A field without it refuses them rather than drop them, and holds solid
colours only.

A text that is no colour is marked while it is typed and refused as in a
[number field](#number-field): the old colour comes back and a note says why.
`explain` puts that in your words:

```iyi
heart.explain = ->(typed : String) { "#{typed} bir renk değil" }
```

<!-- shot: color | A colour field with its picker open -->

## Dropdown

```iyi
status = Kilim.dropdown(["Open", "In progress", "Done"], selected: 0,
  on_change: ->(i : Int32) { set_status(i); nil })
status.selected = 2   # does not call on_change
```

It shows the chosen option; a click, Space or Enter opens the list as an
overlay. Up, Down, Home and End change the choice. In the open list they and the
pointer move one mark, and Enter or a click picks the option it is on. Escape or a
click outside closes (that click does not reach the widget under it), and so does going
to another window. A dropdown inside a modal opens above it.

`options =` gives it, or a radio group, other ones. What is chosen stays chosen if its
text is still there; else nothing is and `selected` is -1. `on_change` is not called. An
open list shows them at once; one added to the array you gave shows when the list opens next.

<!-- shot: dropdown | An open dropdown with three options -->

## Slider and progress bar

```iyi
volume = Kilim.slider(0, 100, value: 40, step: 5,
  on_change: ->(v : Float32) { player.volume = v; nil })
volume.value = 80   # snapped and repainted; does not call on_change

copying = Kilim.progress_bar(0)
copying.value = done.to_f32 / total.to_f32   # 0 to 1
```

A click on the slider's track jumps there and dragging follows the pointer.
With the keyboard, Left and Down step down, Right and Up step up, Page Up and
Page Down move a tenth of the range, Home and End go to the ends. With `step`
the value snaps to `min + n * step`; without it, the arrow keys move a
hundredth. Both are 160 pixels wide when they fit; give them `Kilim.fill` to
take the row's width.

A progress bar has nothing to click. Set its `value` as the work goes on, from
the UI thread (see [background work](windows.md#background-work-the-inbox)).

<!-- shot: slider | A volume slider with its value, and a progress bar two thirds full -->

## Spinner

```iyi
busy = Kilim.spinner
busy.running = false   # over: nothing is drawn, the place stays
large = Kilim.spinner(style: "height: 40; accent-color: #e5484d")
```

For work that nobody can say the length of; where you can, use a progress bar. Give it
`Kilim.fill` to have it in the middle of an empty place, and `visible = false` to give its
place away. Its size is the stylesheet's `height` (20 unless set) and its colour
`accent-color`, for all of them with a rule for `spinner`.

It moves 12.5 times a second and only while it is seen: one that is stopped, hidden, on
another tab or scrolled out of view does not wake the window. With
[animations off](styling.md), by the app or by the system, it is drawn but stands still.

A screen reader is not told of it. Put a label beside it that says what is going on.

## List view

```iyi
list = Kilim.list_view(on_select: ->(i : Int32) { show(i); nil })
list.rows = [
  Kilim::ListView::ListRow.new("Today", header: true),
  Kilim::ListView::ListRow.new("Write the docs", "kilim", key: "42"),
  Kilim::ListView::ListRow.new("Review PRs", key: "43"),
]
scroller = Kilim.scroll(list)
```

Rows have a title, an optional detail line and a `key` (your id). Header rows
group the others and cannot be selected. Up, Down, PageUp, PageDown, Home and End
move the selection; long text ends in an ellipsis; the row under the pointer is marked
in the palette's `row_hover`. Typed letters go to the next row that starts with them, as in
the systems' own lists: "tü" to Türkiye, and the same letter again to the next one. A
shortcut of a single letter goes before that. A dropdown does it too, open or closed.

`on_open: ->(i : Int32) { ... }` runs for a double click on a row and for Enter with one
selected, as for opening a file. `on_select` has run for the first of the two clicks.

Put it inside `scroll(...)`: on its own it neither scrolls nor keeps the
selection in view. `rows =` keeps the selection on the row with the same `key`,
so read `selected` after it. `selected = i` selects from code without calling
`on_select`, and `list.reveal` scrolls to it. Rows can be dragged between lists: see
[Drag and drop](drag-and-drop.md).

<!-- shot: list | A list view with header rows, a selected row and the row under the pointer -->

## Table

```iyi
sales = Kilim.table([
  Kilim.table_column("Customer", 2_f32),
  Kilim.table_column("Amount", right: true),
], on_select: ->(i : Int32) { show(i); nil })
sales.rows = [
  [Kilim.cell("Cem Motors"), Kilim.cell("₺3,175", 3175.0)],
  [Kilim.cell("Zeytin Café"), Kilim.cell("₺2,090", 2090.0)],
]
```

The columns share the width by their weight, 1 unless you give another. A press on a heading
sorts by that column, a second one the other way round, and a third brings back the order
you gave. A cell with a number sorts by it instead of its text; an amount or a date needs
that. Rows that are equal keep their order.

The user drags the edge between two headings to make one column wider and the other narrower;
with a heading focused, Shift and the left or right arrow move the edge at its right. The last
heading has none. A column with a weight of 0 is hidden, and stays so.

`on_resize` gets the columns' weights when the user is done, at the end of a drag and at each
key, so it is the place to save them. Give them back at the next start:

```iyi
sales.on_resize = ->(w : Array(Float32)) { settings.columns = w; settings.save; nil }
sales.weights = settings.columns   # does not call on_resize
```

They are shares and not pixels, so they fit a window of any size. If there are not as many as
the table has columns, say after an update of your app, they are ignored.

`on_select` and `on_open` (a double click, or Enter) get the row's number in `rows`, whatever
the order on the screen, and so do `selected` and `selected =`. `rows =` keeps the sorting,
but selects nothing. `sort_by(1, down: true)` sorts from code.

A text sorts in small letters, those from a to z before all others. For the order of an
alphabet give `sort_key =` a function that turns a text into one that sorts right; it is
called once for each row:

```iyi
sales.sort_key = ->(s : String) { s.downcase.gsub('ç', "c~").gsub('Ç', "c~") }
```

`filter =` leaves only the rows with that text in one of their cells, whatever the capitals,
so a text box above the table makes a search. `filter_columns = [0, 1]` has it look only in
the first two columns. `order.size` says how many rows are left. A selected row that is left out
is no longer selected, also when it comes back, and `on_select` is not called: read `selected`.
`rows =` keeps the filter:

```iyi
search = Kilim.textbox("Search", on_change: ->(s : String) do
  sales.filter = s
  found.text = "#{sales.order.size} of #{sales.rows.size}"
  nil
end)
```

The table scrolls by itself, so it needs no `scroll(...)`, and draws only the rows in view.
Keys and typed letters work as in a list view; the letters go by the column that is sorted,
else the first. `sales.body` is the part with the rows: `win.ui.focus(sales.body)` gives it
the keys and `sales.body.reveal` scrolls to the selected row.

<!-- shot: table | A table sorted by its amounts, one row selected -->

## Markdown

```iyi
notes = Kilim.markdown("## Today\n\n- [x] water the *plants*\n- [ ] read [the docs](https://kilim.tuntii.com)")
page = Kilim.scroll(notes)
notes.text = "Something else"
```

Shows a text written in Markdown. It wraps to its width and is as high as that
takes, so put a long one in a `scroll`. It understands:

| | |
|---|---|
| Headings | `# One` to `###### Six`, or a line of `===` or `---` under the text |
| Emphasis | `*italic*`, `**bold**`, `***both***`, or with `_` |
| Code | `` `in a line` ``, and blocks between lines of ` ``` ` or `~~~`, or indented by four spaces |
| Lists | `- one`, `* one`, `+ one`, `1. one`, and lists in lists |
| Task boxes | `- [ ] to do`, `- [x] done`; they show the text's state and cannot be clicked |
| Quotes | `> quoted`, and quotes in quotes |
| Links | `[text](https://...)`, `<https://...>`, or the bare address |
| Lines | `---`, `***` or `___` |

Everything else stays as it was typed: HTML is never run or hidden, and tables,
images and strikethrough are plain text. A line break in the text is a line break
on the screen. Code is in the typeface of the rest, on a tint.

**Links.** Only `http` and `https` addresses become links; any other, such as
`file:` or `javascript:`, stays text. An address with spaces goes between `<` and `>`,
as in `[plan](<https://example.com/the plan.pdf>)`; they become `%20`, as in a
browser. A click opens the system's browser. On Linux
that is `xdg-open`; without it nothing happens. Give `on_link:` to do something
else with the address:

```iyi
Kilim.markdown(text, on_link: ->(url : String) { open_in_app(url); nil })
```

A link's text can name another address than the one it opens. Show where it leads, in a
status bar say, for texts that others wrote:

```iyi
status = Kilim.label("")
Kilim.markdown(text, on_over: ->(url : String?) { status.text = url || ""; nil })
```

`on_over` gets the address of the link under the pointer, or the one the arrow keys are
on, and nil when there is none any more.

With the focus on the text, the arrow keys go from link to link and Enter opens
the one they are on. Your own code can open an address with `win.ui.open_url(url)`,
which also refuses anything but `http` and `https`.

**Selection.** Drag to select, double-click for a word, Ctrl+A (⌘A) for all and
Ctrl+C (⌘C) to copy. What is copied is the text as shown, without the Markdown
signs; `selected_text` and `select_all` do the same from code.

**Long texts.** A text is read once, when it is set, and only the lines in view are
drawn. Measuring a very long one is spread over frames, a few milliseconds in each:
the window stays responsive, while the height, and with it the scrollbar, is an
estimate until the end is reached.

Its colours, sizes and spaces come from the stylesheet: see its
[parts](styling.md#parts).

<!-- shot: markdown | A note with a heading, a task list, a quote, code and a link -->

## Scroll

`Kilim.scroll(child)` shows `child` in a vertically scrolling viewport with a
scrollbar. See [Layout](layout.md#scrolling).

## Tabs

```iyi
settings = Kilim.tabs(["General", "Appearance"], [general_page, appearance_page] of Kilim::Widget::Widget,
  on_change: ->(i : Int32) { remember_tab(i); nil })
settings.selected = 1   # does not call on_change
settings.add("Keys", keys_page)
settings.rename(0, "General (2)")
settings.remove(1)
```

A click on a tab shows its page; with the focus on the tab bar, Left and Right
switch, Home and End go to the first and last. Only the page in view is in the
widget tree, so a field on a hidden page loses the focus and costs nothing to
lay out. Tabs fill the space they are given, like a scroll.

Titles that do not fit scroll: the selected one comes into view by itself, the wheel over
the titles moves them, and so do the arrows at the ends that have more.

`add(title, page)`, `insert(i, title, page)`, `remove(i)` and `rename(i, title)` change
the pages later. The page in view stays; when it is the one removed, the next one comes.
None of them calls `on_change`: read `selected` after a `remove`.

<!-- shot: tabs | Settings in three tabs, the first one shown -->

## Split pane

```iyi
split = Kilim.split(sidebar, content, at: settings.sidebar, min_first: 160, min_second: 320,
  on_change: ->(at : Float32) { settings.sidebar = at; settings.save; nil })
split.position = 220   # does not call on_change
```

Two panes side by side; the user moves the line between them. `at` is the
first one's width, and the second takes the rest. No pane gets narrower than its
minimum (80 each unless you say otherwise).

The line is a stop for Tab: Left and Right move it by 10, Home and End as far as
it goes. `on_change` gets the new width when the user is done, at the end of a
drag and at each key, so it is the place to save it; give it back as `at` at the
next start.

In a smaller window the first pane gives way while it has to, and gets its width
back in a larger one; `position` and what you saved stay as the user chose. For
three columns, put one split into another.

<!-- shot: split | A list and a note with the line between them, under the pointer -->

## Panel

```iyi
card = Kilim.panel([
  Kilim.label("Storage", bold: true),
  Kilim.label("12.4 GB of 50 GB used", muted: true),
  Kilim.progress_bar(0.25_f32),
] of Kilim::Widget::Widget)
```

A panel is a column (padding and spacing 12 unless given) drawn on a card: the
palette's `popup_bg` with its `border`, corners rounded by its `radius`. Give
`background:`, `border:` or `radius:` to set them yourself; a border with alpha
0 (`Kilim.rgb(0, 0, 0, 0)`) draws none. See [Theming](theming.md#shape-and-colour).

<!-- shot: panels | Two cards: the default one and one with its own colours -->

## Context menu

```iyi
tasks.menu = Kilim.menu do
  [
    Kilim.menu_item("Open", -> { open_task; nil }, shortcut: "Enter"),
    Kilim.menu_item("Urgent", -> { toggle_urgent; nil }, checked: urgent?),
    Kilim.menu_separator,
    Kilim.menu_item("Delete", -> { delete_task; nil }, shortcut: "Del", disabled: locked?),
  ]
end
```

Every widget has a `menu`. A right click opens it (on macOS a Ctrl+click too),
and so do the Menu key and Shift+F10 when the widget has the focus. A widget
without one opens the menu of the container it is in. `menu = nil` takes it away.

The block makes the rows each time the menu opens, so ticks and grey rows are up
to date. With no rows, no menu opens. A list first selects the row under the
pointer, so the block can ask it for `selected`; its headers have no menu.

- `checked: true` draws a tick before the row, `false` leaves room for one.
- `disabled: true` draws the row grey, and the arrow keys pass over it.
- `shortcut:` is only text. [`win.shortcut`](windows.md#keyboard-shortcuts) makes
  the key work, and `Kilim.keys(Key::D)` writes it as the platform does: "Ctrl+D",
  or "⌘D" on macOS.
- `style:` and `classes:` are for a row that stands out, say a red "Delete".

Up, Down, Home and End move, Enter or Space picks, Escape, a click outside or
going to another window closes. The menu does not take the focus. It stays inside
the window, and scrolls when it is too long for it.

<!-- shot: menu | The menu of a list's row, with a ticked row, a disabled one and a red Delete -->

## Confirmation dialog

```iyi
Kilim.confirm(win.ui, "Delete task?", "This cannot be undone.", "Delete") do
  delete_task
end
```

A modal confirmation, centred over a dimmed window, with Cancel and `ok_text`;
`cancel_text:` names the first button something else. OK has the focus, so
Enter confirms (Enter on a focused Cancel cancels) and Escape cancels. Input
behind it is ignored, Tab stays inside, window shortcuts do not fire, and focus
goes back to the previous widget on close. The block runs after the dialog
closes. The same question asked again while it is open stays one dialog, with the
new block.

A long title or message wraps. In a window too low for all of the message, the
message scrolls and the buttons stay in view.

<!-- shot: dialog | A confirmation dialog over a dimmed window -->

Underneath it is `Context#show_modal(widget)`, which shows any widget as a modal.
One shown while another is open covers it, as a question asked from a dialog does.
When it closes, the one below is back as it was, with its focus. `#close_modal`
closes the one on top, `#close_modal(widget)` that one, also when another covers it:
say the app's progress dialog when the job is done. To show one dialog instead of
another, close the first.

## Messages

```iyi
Kilim.toast(win.ui, "Synced 4 tasks")
Kilim.toast(win.ui, "Task deleted", "Undo") { restore(task) }
Kilim.toast(win.ui, "Not saved: the disk is full", bad: true)
```

A message at the bottom of the window that waits for no answer. It does not take the
focus, so who is typing types on, and the window beside it can be clicked as before.

It goes by itself after 8 seconds, but not while the pointer or the focus is on it. With
`bad: true` it has a mark and stays until the user closes it: use that for what the user
must not miss. Up to three are shown, the newest at the bottom; a fourth takes the place of
the oldest that is not `bad`.

With an action it has a button, which closes the message and runs the block. Tab comes to
its buttons after everything else in the window; Escape there closes the message and goes
back to where the user was. While a dialog is open, a message is seen but waits for the
dialog to close.

A screen reader says each one. The same text again, without an action, is not shown or said
twice: its time starts anew. `close_text:` is what a screen reader calls the × button.

<!-- shot: toast | A window with two messages at its bottom: one with an Undo button, one that something went wrong -->

## Disabled widgets

```iyi
save = Kilim.button("Save", -> { save_file; nil }, disabled: true)
title = Kilim.textbox("Title", on_change: ->(s : String) { save.disabled = s.empty?; nil })
```

A disabled widget is drawn grey and takes no clicks, keys or drops, and Tab
passes over it. Your code can still change it.

`disabled =` works on every widget. On a container it holds for all that is
inside: `form.disabled = true` switches off a whole form, which can still be
scrolled. A button in it that you had disabled yourself stays so when the form
is enabled again. `enabled?` says whether a widget takes input, counting the
containers it is in.

If the widget with the focus is disabled, say by the Enter that sends the form,
it gets the focus back when it is enabled, unless the user has moved on.

<!-- shot: disabled | A form, and next to it the same form disabled -->

## Hidden widgets

```iyi
extra = Kilim.textbox("Company")
extra.visible = false
as_company = Kilim.checkbox("I buy for a company", on_change: ->(on : Bool) { extra.visible = on; nil })
```

A hidden widget keeps its place among the others, but takes no room and no gap there.
It is not drawn, and Tab, clicks and screen readers pass over it. On a container it
holds for all that is inside. What is typed or chosen in it stays; the focus does not.

In a form the label goes with its field, and of a split the other pane gets all the
room, while `position` stays for when it is back.

## Screen readers

On Windows a screen reader says what the focus is on, and what changes there:

| Widget | It says |
|---|---|
| Button | its text, "button" |
| Checkbox, toggle | its text, "check box", checked or not |
| Textbox, text area | its name, "edit", its text; then each letter, word or line the caret comes to, what is typed, deleted and selected |
| Number field | its name, "spin button", its number, whether that is refused |
| Colour field | as a textbox; with the picker open the part a key moves and its value, "Hue slider 120°" |
| List view | its name, "list"; the chosen row, and which of how many it is |
| Table | its headings as buttons; its name, "list"; the chosen row, each cell after its column's title, and which of how many it is |
| Dropdown | its name, "combo box", the option chosen; open, the option the keys are at |
| Radio group | its name; the option chosen, "radio button", and which of how many |
| Tabs | the tab chosen, and which of how many |
| Slider | its name, "slider", its value |
| Split pane | the name of its line, "separator", how wide the first pane is |
| Context menu | the row the keys are at, its shortcut, whether it is ticked |
| Confirmation dialog | its title, "dialog", its message, then the button with the focus |
| Message | its text and its action when it comes; its buttons are after the rest of the window |

A disabled one is said to be unavailable. The name of a field is its label in a
[form](layout.md#forms), else its placeholder. Labels are read when the user goes through
the window with the reader's own keys. Where neither says it, or a button is
only a sign, give it a name:

```iyi
tasks.spoken_name = "Tasks"
close = Kilim.button("×")
close.spoken_name = "Close"
panes.divider.spoken_name = "Width of the list"
ink.part_names = ["Sättigung", "Helligkeit", "Farbton", "Deckkraft"]
```

A widget of your own, the Markdown view, images and progress bars are passed over so far,
and macOS and Linux readers hear only messages and the notes kilim says, such as why a
number field did not take a text.

## Your own widgets

Anything kilim does not have, you can draw: see [Custom widgets](custom-widgets.md).
