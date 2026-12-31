# Layout

A kilim window holds one root widget. Containers hold other widgets, so the
window is a tree: you build it once and then change it in place.

## Rows and columns

`Kilim.column` lays its children out top to bottom and `Kilim.row` left to
right. Both take `padding` (around the children) and `spacing` (between them),
in logical pixels:

```iyi
form = Kilim.column([
  Kilim.label("Name"),
  Kilim.row([Kilim.textbox("First"), Kilim.textbox("Last")] of Widget, spacing: 8),
  Kilim.button("Save", -> { save; nil }),
] of Widget, padding: 12, spacing: 8)
```

Children can change after the window is up: a `Box` (what `row` and `column`
return) has `add`, `insert(i, w)`, `remove`, `clear` and `children`. A widget
is in one container at a time: putting it into another moves it. A form loses the
row with its field; a scroll, a pane of a split or a page of tabs is left empty.

## Grid

`Kilim.grid` lays its children out row by row in columns that line up. `columns` is how
many there are, all as wide as each other, or a list with the [sizing](#sizing) of each:

```iyi
photos = Kilim.grid(thumbnails, columns: 4, padding: 12, spacing: 8)
people = Kilim.grid([
  Kilim.label("Ada"), Kilim.textbox("Role"), Kilim.button("Remove"),
  Kilim.label("Grace"), Kilim.textbox("Role"), Kilim.button("Remove"),
] of Widget, columns: [Kilim.fit, Kilim.fill, Kilim.fixed(120)], spacing: 8, align: :center)
```

A `fit` column is as wide as its widest cell, and the `fill` columns share what the others
leave. No column gets narrower than the largest `min_width` in it; what is too much for the
window is cut off. A row is as high as its tallest cell.

A child fills the width of its cell, unless its own sizing is `fixed`. In the height of its
row it stretches, or stands where [`align`](#alignment) puts it. A hidden child takes no
cell: the ones after it move up. `columns =` changes the columns later, and the children
change as those of a row do.

## Sizing

Each child of a row or column sizes itself **along that box's direction**:

| Sizing | Takes |
|---|---|
| `Kilim.fit` | the size of its content |
| `Kilim.fixed(v)` | `v` logical pixels |
| `Kilim.fill(weight)` | a share of the space that is left, in proportion to its weight |

Across the other direction, children stretch, or stand where [`align`](#alignment) puts
them. Builders take a `sizing:`
argument, and every widget has `sizing =`. Most widgets default to `fit`;
`textbox`, `text_area`, `list_view` and `scroll` default to `fill`.

<!-- shot: layout | Four buttons in a row: fit, fixed(120), fill(1) and fill(2) -->

A `textbox` with `fill` belongs inside a `row`; inside a `column` it would grow
vertically. A label that should wrap needs its width given: put it in a column,
or give it `fill` in a row, and a `max_width` to keep its lines short.

## Smallest and largest sizes

Any widget can have a smallest and a largest size, whatever its sizing. A field that takes
a share of the row, but at least 200 and at most 480:

```iyi
search = Kilim.textbox("Search")
search.min_width = 200
search.max_width = 480
bar = Kilim.row([search, Kilim.button("Find")] of Widget, spacing: 8)
```

There are `min_width`, `max_width`, `min_height` and `max_height`; `nil` takes one away.
What a `fill` child cannot take goes to the other `fill` children, and what it needs above
its share comes from them. Where the smallest sizes do not fit together they hold, and what
is too much is cut off. Across its box a child that stretches does so up to its largest
size, from the start.

A stylesheet has them too, as [`min-width`, `max-width`, `min-height` and
`max-height`](styling.md#properties); what is set in code wins.

## Alignment

Across its direction a row or a column stretches its children: a button in a column is as
wide as the column. With `align:` each child is as large as it asks to be, but never larger
than the box, and stands at the `:start`, in the `:center` or at the `:end`; `:stretch` is
the default:

```iyi
Kilim.row([Kilim.label("Name"), Kilim.textbox, Kilim.button("Save")] of Widget, spacing: 8, align: :center)
```

<!-- shot: align | Four columns with a button in each: stretched, at the start, in the centre and at the end -->

One child can differ from the others with `align_self`; `nil` puts it back with them:

```iyi
save = Kilim.button("Save")
save.align_self = :end
page = Kilim.column([Kilim.text_area, save] of Widget, padding: 12, spacing: 8)
```

A label that wraps becomes as wide as its text, and as the column at most. A click beside a
child is not the child's. A stylesheet has [`align-items` and `align-self`](styling.md#properties)
for the same; what is set in code wins over them.

## Forms

`Kilim.form` takes the labels and their fields. The labels share a column as wide
as the widest of them, so every field starts at the same place, in any language, and
each label stands on its field's text line:

```iyi
settings = Kilim.form(["Lines kept", "Line height", "Shell"],
  [Kilim.number(400, min: 0, max: 5000), Kilim.number(1.5, min: 1, max: 3, step: 0.1), Kilim.textbox] of Widget,
  padding: 16)
```

<!-- shot: form | Four labels in a column and their fields beside them -->

A field's sizing is its width here: a `textbox` fills what the labels leave, a number
field is as wide as it needs. Beside a text area or a radio group the label stands at
the first line. Several widgets for one label go into a `row`. `add(label, field)` puts
a row at the end and returns its label, whose `text =` can change; `insert(i, label, field)`
puts it at row `i`, and `remove(field)` takes a row out.

## On top of each other

`Kilim.stack` puts its children on top of each other, the last one above the others. It is
as large as its largest child, and each child fills it. With `x:` (left to right) and `y:`
(top to bottom) they are as large as they ask to be, but never larger than the stack, and
stand at the `:start`, in the `:center` or at the `:end`. `add` takes both for one child, so
a badge goes into a corner:

```iyi
photo = Kilim.stack([Kilim.image(picture)] of Widget)
photo.add(Kilim.label("New", classes: "badge"), x: :end, y: :start)
```

A sign over a list, shown while it loads:

```iyi
loading = Kilim.label("Loading...")
page = Kilim.stack([Kilim.scroll(list)] of Widget, sizing: Kilim.fill)
page.add(loading, x: :center, y: :center)
loading.visible = false
```

A click, a hover or a turn of the wheel is for the topmost child at that point, also where
that is only a label or an empty part of a container; beside it, for the one below. So give
a child that covers little an `x` and a `y`, rather than a container that fills the stack.
Tab goes through all of them, the lowest first: `list.disabled = true` keeps the keys from a
list that is covered.

`add` with a widget that is already in the stack brings it to the top, and `insert(0, w)`
to the bottom; it keeps its place. `y` is the child's `align_self`, and `align-items` and
`align-self` in a stylesheet are up and down, too, as in a row. A child's `sizing` plays no
part here; its smallest and largest sizes do.

## Scrolling

`Kilim.scroll(child)` is a vertically scrolling viewport with a scrollbar. The
wheel scrolls it, and when it reaches its end the wheel goes on to the parent.
The scrollbar drags too, without taking the focus from what you are typing in, and a
click above or below its thumb moves by a page. The arrows, Page Up, Page Down, Home,
End and Space scroll it when the widget with the focus has no use for them: the scroll
around the focus, or else the one under the pointer.
Tab moves focus into view, and so does a list's keyboard selection.

```iyi
items = Kilim.column(spacing: 4)
list = Kilim.scroll(items)
root = Kilim.column([header, list] of Widget, padding: 12, spacing: 8)
```

`reveal` scrolls to a widget, also to one you have only just added:

```iyi
line = Kilim.label("Ada: see you at nine", wrap: true)
items.add(line)
line.reveal
```

A `list_view` belongs inside a `scroll`: on its own it neither scrolls nor
keeps its selection in view.

## Logical pixels

Every size and position is in logical pixels. On a 150 % or Retina display the
backends scale them to physical pixels, and text and images stay sharp.

## Types and imports

`import github.com/tuntii/kilim` gives you the builders under `Kilim`. The
widget types live in submodules (`kilim/label`, `kilim/button`, `kilim/box`,
...). With only the package import, write them with their qualified names
(`Kilim::Widget::Widget`, `Kilim::Label::Label`). For short names, import the
submodule too:

```iyi
import github.com/tuntii/kilim
import github.com/tuntii/kilim/kilim/widget::{Widget}
import github.com/tuntii/kilim/kilim/label::{Label}
```

An array literal of mixed widgets needs its type, as in `[a, b] of Widget`.

## Focus

Tab and Shift+Tab move focus between the widgets that take it (buttons,
checkboxes, text fields, lists, dropdowns), in tree order, and wrap at the
ends. A focused widget draws a focus ring. A text area can take
[Tab for itself](text.md#tab-and-indentation); Ctrl+Tab goes on from there, too.
