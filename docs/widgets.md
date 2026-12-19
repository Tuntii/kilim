# Widgets

`import github.com/tuntii/kilim` gives you these builders under `Kilim`. Each
returns the widget, so you can keep it and change it later.

<!-- shot: overview | Label, textbox, dropdown, checkbox and buttons together -->

| Builder | What it is |
|---|---|
| `window(title, width, height, child, show:)` | The app window; `.run` starts the event loop. See [Windows, timers and threads](windows.md). |
| `column(children, padding:, spacing:, sizing:)` | Lays its children out top to bottom. See [Layout](layout.md). |
| `row(children, padding:, spacing:, sizing:)` | Lays its children out left to right. |
| `label(text, wrap:, size:, bold:)` | Text. |
| `button(text, on_click:, sizing:)` | A clickable button. |
| `checkbox(text, checked:, on_change:, sizing:)` | A checkbox with a label. |
| `textbox(placeholder, on_change:, on_submit:, sizing:)` | A single-line text field. |
| `text_area(placeholder, on_change:, sizing:)` | A multi-line text field that wraps and scrolls. |
| `dropdown(options, selected:, on_change:, sizing:)` | A choice from a list that opens as an overlay. |
| `slider(min, max, value:, step:, on_change:, sizing:)` | A value in a range, dragged or set with the keys. |
| `progress_bar(value, sizing:)` | How much of something is done, 0 to 1. |
| `list_view(on_select:, sizing:)` | A selectable list of one- or two-line rows. |
| `scroll(child, sizing:)` | A vertically scrolling viewport. |
| `image(img, size:)` | An image, scaled to fit. See [Images](images.md). |
| `confirm(ui, title, message, ok_text, &on_ok)` | A modal confirmation dialog. |

## Label

```iyi
title = Kilim.label("Inbox", size: 22, bold: true)
note = Kilim.label("A long paragraph that wraps to the width it is given.", wrap: true)
title.text = "Inbox (3)"
```

`text =` changes the text. With `wrap: true` it breaks at spaces (and `"\n"`)
to fit its width and grows to as many lines as that takes; give it its width
(a column, or `fill` in a row). `size` and `bold` set its font, and `font =`
changes it later: see [Text and fonts](text.md#fonts).

## Button

```iyi
save = Kilim.button("Save", -> { save_file; nil })
```

Space and Enter click it when it has focus. The block runs on the UI thread
and may change any widget.

## Checkbox

```iyi
done = Kilim.checkbox("Water the plants", on_change: ->(on : Bool) { mark(on); nil })
done.checked = true   # does not call on_change
```

A checked item is drawn struck through. Space toggles it; a held key does not
toggle it again and again.

## Textbox and text area

```iyi
search = Kilim.textbox("Search...", on_change: ->(s : String) { filter(s); nil },
  on_submit: ->(s : String) { open_first(s); nil })
notes = Kilim.text_area("Notes")
```

A textbox is one line; Enter calls `on_submit`. A text area wraps words,
scrolls on its own and takes Enter as a new line. Both have selection, copy and
paste, undo and redo, and a caret API for code: see [Text and fonts](text.md).

## Dropdown

```iyi
status = Kilim.dropdown(["Open", "In progress", "Done"], selected: 0,
  on_change: ->(i : Int32) { set_status(i); nil })
status.selected = 2   # does not call on_change
```

It shows the chosen option; a click, Space or Enter opens the list as an
overlay. Up and Down change the choice, Enter or a click picks, Escape or a
click outside closes (that click does not reach the widget under it). A
dropdown inside a modal opens above it.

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
group the others and cannot be selected. Up, Down, PageUp and PageDown move the
selection; long text ends in an ellipsis; the row under the pointer is marked
in the palette's `row_hover`.

Put it inside `scroll(...)`: on its own it neither scrolls nor keeps the
selection in view. `rows =` keeps the selection on the row with the same `key`,
so read `selected` after it. `selected = i` selects from code without calling
`on_select`. Rows can be dragged between lists: see [Drag and drop](drag-and-drop.md).

<!-- shot: list | A list view with header rows, a selected row and the row under the pointer -->

## Scroll

`Kilim.scroll(child)` shows `child` in a vertically scrolling viewport with a
scrollbar. See [Layout](layout.md#scrolling).

## Confirmation dialog

```iyi
Kilim.confirm(win.ui, "Delete task?", "This cannot be undone.", "Delete") do
  delete_task
end
```

A modal confirmation, centred over a dimmed window, with Cancel and `ok_text`.
OK has the focus, so Enter confirms (Enter on a focused Cancel cancels) and
Escape cancels. Input behind it is ignored, Tab stays inside, window shortcuts
do not fire, and focus goes back to the previous widget on close. The block
runs after the dialog closes.

<!-- shot: dialog | A confirmation dialog over a dimmed window -->

Underneath it is `Context#show_modal(widget)` and `#close_modal`, which show
any widget as a modal.

## Your own widgets

Anything kilim does not have, you can draw: see [Custom widgets](custom-widgets.md).
